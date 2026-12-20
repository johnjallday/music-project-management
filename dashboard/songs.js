/*
 * The Songs page of a Music Production Base: the Base's songs in one list,
 * to look at, search and sort.
 *
 * It reads three of Ori's data groups and nothing else: `home.projects` (each
 * song's name, stage, status, next action, whether it has a workspace on the
 * map, and when its project file was last saved), `home.sheet` (tempo, length
 * and track count, which Ori keeps only while the Base's song details are on;
 * a column shows once a song has a value for it) and `home.labels` (the tags
 * the owner gave each song and the name of the folder it is grouped under; a
 * column shows once a song has one).
 * From 0.11.0 it also reads `home.fill` (how the filling in stands: a state,
 * how many songs and a fixed code, never a name). While songs wait it draws
 * Tempo, Length and Tracks empty with one line above the list; while a fill
 * runs it says so, reads again every few seconds, and reads the list again
 * when the fill has ended, so the values appear with no reload. Read song
 * details asks Ori to show Ori's own question about it (the `home.fill`
 * screen); from 0.17.0 the page says "read" where Ori's Overview does.
 * It changes nothing itself. A press on a song's name asks Ori to show Ori's
 * own song list at that song (the `home.project` screen); setting a song up,
 * opening its project, moving and tagging it all happen there, with Ori's own
 * buttons and reviews. Ori tells this page only that the song was found.
 * "Manage songs" asks for that list itself (the `home.project_list` screen),
 * for tags, groups and set-up of many songs at once. Because this page can ask
 * for it, Ori leaves its own Songs button out of the Base's bar: this tab is
 * the one way in, so the button must stay on the page.
 *
 * Every value is written with textContent: a song's name, tag or group is
 * whatever someone typed or a folder was called.
 */
(function () {
  const view = window.SongsView;
  const PAGE_SIZE = 50; // Ori's limit for one Base read.
  const MAX_PAGES = 20; // 1,000 songs; beyond that the page says it stopped.
  const FOLLOW_MS = 3000; // How often a running fill is read again, while in view.
  // How often waiting songs are looked at again, while in view: a fill may be
  // started elsewhere (Team and settings in another window, the Base's manager
  // after a scan) while this page is open.
  const WATCH_MS = 15000;

  const HEADINGS = {
    name: 'Name',
    stage: 'Stage',
    group: 'Group',
    tags: 'Tags',
    last_saved: 'Last saved',
    tempo_bpm: 'Tempo',
    length_seconds: 'Length',
    track_count: 'Tracks'
  };

  const $ = function (selector) {
    return document.querySelector(selector);
  };
  const ui = {
    count: $('[data-count]'),
    controls: $('[data-controls]'),
    search: $('[data-search]'),
    manage: $('[data-manage]'),
    notice: $('[data-notice]'),
    noticeText: $('[data-notice-text]'),
    retry: $('[data-retry]'),
    status: $('[data-status]'),
    fill: $('[data-fill]'),
    fillText: $('[data-fill-text]'),
    fillAsk: $('[data-fill-ask]'),
    tableWrap: $('[data-table-wrap]'),
    headRow: $('[data-head-row]'),
    rows: $('[data-rows]'),
    foot: $('[data-foot]')
  };

  const state = {
    songs: [],
    showStage: false,
    showGroup: false,
    showTags: false,
    numberColumns: [],
    // How the filling in stands (view.fillStanding), or null when Ori does not
    // say; the timer that reads it again while a fill runs; whether the tab is
    // in view.
    fill: null,
    followTimer: 0,
    visible: true,
    initialized: false,
    truncated: false,
    loaded: false,
    loading: false,
    again: false,
    ended: false,
    opening: false,
    // What the notice above the list is about: 'load' (the list could not be
    // read; offers Try again) or 'open' (Ori did not open a song or its list).
    noticeKind: '',
    query: '',
    place: 'all',
    sort: { column: 'last_saved', direction: 'desc' },
    headColumns: ''
  };

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== '') node.textContent = text;
    return node;
  }

  // readAll follows a Base read's cursor to the end, or to MAX_PAGES. A
  // cursor is only good until the list changes, so a failure after the first
  // page starts once more from the top instead of showing half a list.
  async function readAll(operation, listKey) {
    for (let attempt = 0; ; attempt++) {
      const items = [];
      let columns = [];
      let initialized = false;
      let cursor = '';
      try {
        for (let page = 0; page < MAX_PAGES; page++) {
          const input = { limit: PAGE_SIZE };
          if (cursor) input.cursor = cursor;
          const answer = await Ori.invoke(operation, input);
          initialized = Boolean(answer && answer.initialized);
          if (answer && Array.isArray(answer.columns)) columns = answer.columns;
          const list = answer && Array.isArray(answer[listKey]) ? answer[listKey] : [];
          list.forEach(function (item) {
            items.push(item);
          });
          cursor = (answer && answer.next_cursor) || '';
          if (!cursor) break;
        }
        return { items: items, columns: columns, initialized: initialized, truncated: Boolean(cursor) };
      } catch (error) {
        if (attempt > 0 || !cursor) throw error;
      }
    }
  }

  async function load() {
    if (state.ended) return;
    if (state.loading) {
      state.again = true;
      return;
    }
    state.loading = true;
    if (!state.loaded) showStatus('Loading songs…');
    try {
      await Ori.whenReady();
      const projects = await readAll('home.projects.list', 'projects');
      // The numbers are extra: when they cannot be read the list still shows.
      let sheet = { items: [], columns: [] };
      try {
        sheet = await readAll('home.sheet.rows', 'rows');
      } catch (_error) {
        sheet = { items: [], columns: [] };
      }
      // So are the tags and groups.
      let labels = { items: [] };
      try {
        labels = await readAll('home.labels.rows', 'rows');
      } catch (_error) {
        labels = { items: [] };
      }
      // And how the filling in stands: when Ori does not say, the page is as
      // it was before it could ask.
      const fill = await readFill();
      if (state.ended) return;
      state.songs = view.mergeSongs(projects.items, sheet.items, labels.items);
      state.showStage = view.anyStage(state.songs);
      state.showGroup = view.anyGroup(state.songs);
      state.showTags = view.anyTags(state.songs);
      state.fill = fill;
      state.numberColumns = view.numberColumns(sheet.columns, state.songs, view.fillShowsEmpty(fill));
      // A sort on a column that is no longer shown goes back to the newest save.
      if (columns().indexOf(state.sort.column) === -1) {
        state.sort = { column: 'last_saved', direction: 'desc' };
      }
      state.initialized = projects.initialized;
      state.truncated = projects.truncated;
      state.loaded = true;
      // The list is read: a notice that it could not be is over. One about a
      // song Ori did not open stays until the next press.
      if (state.noticeKind === 'load') hideNotice();
      render();
      follow();
    } catch (error) {
      if (!state.ended) showFailure(error);
    } finally {
      state.loading = false;
      if (state.again && !state.ended) {
        state.again = false;
        void load();
      }
    }
  }

  // readFill asks Ori how the filling in stands, or answers null: an Ori that
  // does not answer it, a refusal (the page is not on a Base) or a failure.
  async function readFill() {
    try {
      return view.fillStanding(await Ori.invoke('home.fill.status', {}));
    } catch (_error) {
      return null;
    }
  }

  // While a fill runs, read how it stands again every few seconds; while songs
  // wait, now and then. Only while the tab is in view. When it is no longer
  // what it was, read the whole list again: the values a fill filled in are
  // there now.
  function follow() {
    clearTimeout(state.followTimer);
    state.followTimer = 0;
    if (state.ended || !state.visible) return;
    const running = view.fillRunning(state.fill);
    if (!running && !view.fillShowsEmpty(state.fill)) return;
    state.followTimer = setTimeout(async function () {
      state.followTimer = 0;
      if (state.ended || !state.visible) return;
      const fill = await readFill();
      if (state.ended) return;
      if (view.sameStanding(fill, state.fill)) {
        follow();
        return;
      }
      void load();
    }, running ? FOLLOW_MS : WATCH_MS);
  }

  // The line above the list, from how the filling in stands, and the button
  // that asks Ori for its question.
  function renderFill() {
    const line = state.loaded && state.songs.length ? view.fillLine(state.fill) : '';
    if (ui.fillText.textContent !== line) ui.fillText.textContent = line;
    ui.fill.hidden = !line;
    ui.fill.dataset.state = state.fill ? state.fill.state : '';
    const ask = line ? view.fillAsk(state.fill) : '';
    if (ui.fillAsk.textContent !== ask) ui.fillAsk.textContent = ask;
    ui.fillAsk.hidden = !ask;
  }

  // Read song details asks Ori to show Ori's own question about reading the
  // songs, under the rules of every screen of Ori's: this tab on screen and a
  // press. Ori draws every word of it and owns every button that grants; the
  // page is told only that it was shown. When the person closes it, Ori's
  // visibility message reads how the filling stands again, and a fill started
  // there is followed from that read.
  async function askFill() {
    if (state.ended || state.opening) return;
    state.opening = true;
    if (state.noticeKind === 'open') hideNotice();
    try {
      await Ori.invoke('home.fill.show', {});
    } catch (error) {
      showOpenFailure(error, 'fill');
      // Nothing to ask any more: answered elsewhere, or the details are off.
      if (error && error.code === 'nothing_to_fill') void load();
    } finally {
      state.opening = false;
    }
  }

  function showStatus(text) {
    ui.status.textContent = text;
    ui.status.hidden = !text;
  }

  function hideNotice() {
    state.noticeKind = '';
    ui.notice.hidden = true;
  }

  // Branch on Ori's fixed code, never on its message.
  function showFailure(error) {
    const code = (error && error.code) || '';
    if (code === 'session_invalidated') {
      endPage();
      return;
    }
    const notHome = code === 'not_a_home';
    ui.noticeText.textContent = notHome
      ? 'Songs appear when this page is open on a Music Production Base.'
      : 'The songs could not be loaded' + (code ? ' (' + code + ').' : '.');
    ui.retry.hidden = notHome;
    state.noticeKind = 'load';
    ui.notice.hidden = false;
    if (!state.loaded) showStatus('');
  }

  // A press on a song's name asks Ori to show its own screen for that song.
  // Ori opens it only for a song this Base lists, only while this tab is the
  // one on screen and only on a press, and says nothing of what happens there;
  // when the person closes it, Ori's visibility message reads the list again.
  async function openSong(id) {
    if (state.ended || state.opening || !id) return;
    state.opening = true;
    if (state.noticeKind === 'open') hideNotice();
    try {
      await Ori.invoke('home.project.show', { id: id });
    } catch (error) {
      showOpenFailure(error, 'song');
    } finally {
      state.opening = false;
    }
  }

  // Manage songs asks Ori to show its own song list, under the same rules: a
  // Base with a list, this tab on screen, a press. Tagging, grouping and
  // setting up many songs happen there; the visibility message reads this
  // list again when the person closes it.
  async function manageSongs() {
    if (state.ended || state.opening) return;
    state.opening = true;
    if (state.noticeKind === 'open') hideNotice();
    try {
      await Ori.invoke('home.project_list.show', {});
    } catch (error) {
      showOpenFailure(error, 'list');
    } finally {
      state.opening = false;
    }
  }

  function showOpenFailure(error, what) {
    const code = (error && error.code) || '';
    if (code === 'session_invalidated' || code === 'session_unknown') {
      endPage();
      return;
    }
    const line = view.openRefusalLine(code, what);
    if (!line) return;
    ui.noticeText.textContent = line;
    ui.retry.hidden = true;
    state.noticeKind = 'open';
    ui.notice.hidden = false;
    // The list on the page is older than the Base's: read it again.
    if (code === 'project_not_found' || code === 'list_not_started') void load();
  }

  function endPage() {
    state.ended = true;
    clearTimeout(state.followTimer);
    state.followTimer = 0;
    ui.fill.hidden = true;
    ui.noticeText.textContent = 'Ori closed this page. Open the tab again to see your songs.';
    ui.retry.hidden = true;
    state.noticeKind = '';
    ui.notice.hidden = false;
    ui.controls.hidden = true;
    ui.manage.hidden = true;
    ui.tableWrap.hidden = true;
    ui.foot.hidden = true;
    ui.count.textContent = '';
    showStatus('');
  }

  // Name and Last saved always show. Stage, Group, Tags and the sheet's numbers
  // show once a song has a value for them.
  function columns() {
    return ['name']
      .concat(state.showStage ? ['stage'] : [])
      .concat(state.showGroup ? ['group'] : [])
      .concat(state.showTags ? ['tags'] : [])
      .concat(['last_saved'])
      .concat(state.numberColumns);
  }

  // The heading row is built again only when the set of columns changes, so a
  // press on a heading keeps the keyboard focus where it was.
  function renderHead() {
    const ids = columns();
    const key = ids.join(',');
    if (key !== state.headColumns) {
      state.headColumns = key;
      ui.headRow.replaceChildren();
      ids.forEach(function (id) {
        const cell = element('th', cellClass(id));
        cell.scope = 'col';
        // Tags are a set, not an order: a plain heading, no sort.
        if (view.SORT_COLUMNS.indexOf(id) === -1) {
          cell.textContent = HEADINGS[id];
          ui.headRow.appendChild(cell);
          return;
        }
        cell.dataset.column = id;
        const button = element('button', 'sort');
        button.type = 'button';
        button.dataset.sort = id;
        button.appendChild(element('span', '', HEADINGS[id]));
        const arrow = element('span', 'arrow');
        arrow.setAttribute('aria-hidden', 'true');
        button.appendChild(arrow);
        cell.appendChild(button);
        ui.headRow.appendChild(cell);
      });
      const place = element('th', 'col-place', 'Map');
      place.scope = 'col';
      ui.headRow.appendChild(place);
    }
    Array.from(ui.headRow.querySelectorAll('[data-column]')).forEach(function (cell) {
      const active = cell.dataset.column === state.sort.column;
      cell.setAttribute(
        'aria-sort',
        active ? (state.sort.direction === 'desc' ? 'descending' : 'ascending') : 'none'
      );
    });
    // The columns songs are waiting for are marked while they wait.
    const waiting = view.fillShowsEmpty(state.fill);
    Array.from(ui.headRow.querySelectorAll('.col-number')).forEach(function (cell) {
      cell.classList.toggle('col-waiting', waiting);
    });
  }

  function cellClass(id) {
    if (id === 'name') return 'col-name';
    if (id === 'last_saved') return 'col-saved';
    if (id === 'stage') return 'col-stage col-extra';
    if (id === 'group') return 'col-group col-extra';
    if (id === 'tags') return 'col-tags col-extra';
    return 'col-number col-extra';
  }

  function cellText(song, id) {
    if (id === 'stage') return view.stageLabel(song.stage, song.status);
    if (id === 'group') return song.group;
    if (id === 'tempo_bpm') return view.tempoLabel(song.tempo, song.tempoVaries);
    if (id === 'length_seconds') return view.lengthLabel(song.length);
    if (id === 'track_count') return view.countLabel(song.tracks);
    return '';
  }

  // A value Ori does not know is a dash, as in Ori's own song list, with the
  // words for a screen reader.
  function unknown(cell, words) {
    const dash = element('span', 'quiet', '—');
    dash.setAttribute('aria-hidden', 'true');
    cell.appendChild(dash);
    cell.appendChild(element('span', 'visually-hidden', words));
    return cell;
  }

  // While a reading runs, a number not known yet is drawn as being read. A
  // song nothing reads goes back to a dash when the reading has ended.
  function filling(cell) {
    const bar = element('span', 'filling');
    bar.setAttribute('aria-hidden', 'true');
    cell.appendChild(bar);
    cell.appendChild(element('span', 'visually-hidden', 'Being read'));
    return cell;
  }

  function songRow(song, ids, now) {
    const row = element('tr');
    ids.forEach(function (id) {
      if (id === 'name') {
        const cell = element('th', cellClass(id));
        cell.scope = 'row';
        // In a Base with a song list the name is a button: it asks Ori for
        // Ori's own screen at this song. Without a list there is nothing to
        // open, so the name is plain text.
        if (state.initialized) {
          const open = element('button', 'song-name song-open', song.name);
          open.type = 'button';
          open.dataset.open = song.id;
          open.title = "Open in Ori's song list";
          cell.appendChild(open);
        } else {
          cell.appendChild(element('span', 'song-name', song.name));
        }
        if (song.nextAction) cell.appendChild(element('span', 'song-next', 'Next: ' + song.nextAction));
        row.appendChild(cell);
        return;
      }
      if (id === 'last_saved') {
        const cell = element('td', cellClass(id));
        const label = view.lastSavedLabel(song.lastSavedAt, now);
        if (label) {
          const time = element('time', '', label);
          time.dateTime = song.lastSavedAt;
          time.title = new Date(song.lastSavedAt).toLocaleString();
          cell.appendChild(time);
        } else {
          unknown(cell, 'Not known');
        }
        row.appendChild(cell);
        return;
      }
      if (id === 'tags') {
        const cell = element('td', cellClass(id));
        if (song.tags.length) {
          const list = element('ul', 'tags');
          song.tags.forEach(function (tag) {
            list.appendChild(element('li', 'tag', tag));
          });
          cell.appendChild(list);
        } else {
          unknown(cell, 'No tags');
        }
        row.appendChild(cell);
        return;
      }
      const text = cellText(song, id);
      const cell = element('td', cellClass(id), text);
      if (!text && view.NUMBER_COLUMNS.indexOf(id) !== -1 && view.fillRunning(state.fill)) filling(cell);
      else if (!text) unknown(cell, id === 'stage' ? 'Not set' : id === 'group' ? 'No group' : 'Not known');
      row.appendChild(cell);
    });
    const place = element('td', 'col-place');
    place.appendChild(
      song.onMap ? element('span', 'badge', 'On the Map') : element('span', 'quiet', 'Library only')
    );
    row.appendChild(place);
    return row;
  }

  function render() {
    const total = state.songs.length;
    // Ori's list exists once the Base has one, with or without songs in it.
    ui.manage.hidden = !state.initialized;
    renderFill();
    if (!total) {
      ui.controls.hidden = true;
      ui.tableWrap.hidden = true;
      ui.foot.hidden = true;
      ui.count.textContent = '';
      showStatus(
        state.initialized ? 'No songs in this Base yet.' : 'This Base has no song list yet.'
      );
      return;
    }
    const shown = view.sortSongs(
      view.filterSongs(state.songs, { query: state.query, place: state.place }),
      state.sort
    );
    ui.controls.hidden = false;
    ui.count.textContent = [view.mapLine(state.songs), view.shownLine(shown.length, total)]
      .filter(Boolean)
      .join(' ');

    renderHead();
    const ids = columns();
    const now = new Date();
    const rows = document.createDocumentFragment();
    shown.forEach(function (song) {
      rows.appendChild(songRow(song, ids, now));
    });
    ui.rows.replaceChildren(rows);
    ui.tableWrap.hidden = shown.length === 0;
    showStatus(shown.length ? '' : 'No songs match.');

    const foot = [];
    if (state.truncated) foot.push('Showing the first ' + total.toLocaleString() + ' songs.');
    foot.push(view.footLine(state.initialized));
    ui.foot.textContent = foot.join(' ');
    ui.foot.hidden = false;
  }

  ui.search.addEventListener('input', function () {
    state.query = ui.search.value;
    if (state.loaded) render();
  });

  ui.controls.addEventListener('change', function (event) {
    const input = event.target;
    if (!input || input.name !== 'place' || !input.checked) return;
    state.place = input.value;
    if (state.loaded) render();
  });

  ui.headRow.addEventListener('click', function (event) {
    const button = event.target.closest ? event.target.closest('[data-sort]') : null;
    if (!button) return;
    state.sort = view.nextSort(state.sort, button.dataset.sort);
    if (state.loaded) render();
  });

  ui.rows.addEventListener('click', function (event) {
    const button = event.target.closest ? event.target.closest('[data-open]') : null;
    if (button) void openSong(button.dataset.open);
  });

  ui.manage.addEventListener('click', function () {
    void manageSongs();
  });

  ui.fillAsk.addEventListener('click', function () {
    void askFill();
  });

  ui.retry.addEventListener('click', function () {
    hideNotice();
    void load();
  });

  // Read again when the tab comes back into view, or when the person closes
  // the screen of Ori's this page asked for, so a song put on the map, tagged or moved
  // there shows without a reload. Stop for good when Ori ends the session (the
  // plugin was disabled or updated).
  Ori.onVisibility(function (visible) {
    state.visible = visible;
    if (!visible) {
      // A running fill is not followed while nobody can see it.
      clearTimeout(state.followTimer);
      state.followTimer = 0;
      return;
    }
    if (state.noticeKind === 'open') hideNotice();
    void load();
  });
  Ori.onEnded(endPage);

  void load();
})();
