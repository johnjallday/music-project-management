/*
 * What the Songs page says, with no page in it: how a song's values read, how
 * the list is joined, filtered and sorted, and the line that counts the songs
 * on the map. Everything here is a pure function, so
 * `node --test tests/songs-view.test.js` checks it without a browser.
 *
 * The page loads this file before songs.js; it defines the global `SongsView`.
 * Under Node it is `module.exports`.
 *
 * The words follow Ori's own song list, so a value reads the same on the page
 * as in the Files tab: "92", "92, varies", "3:41", "14", "3 days ago".
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.SongsView = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  // The stages a song moves through, in order. "unknown" is the unset state,
  // not a claim about the song, so it has no words and sorts last.
  const STAGES = ['idea', 'writing', 'recording', 'editing', 'mixing', 'mastering'];
  // A status is only worth a word when it changes how the row should be read.
  // Active is the owner's own choice of what they work on, in the words of
  // Ori's Overview (from 0.17.0).
  const STATUS_WORDS = { active: 'Active', on_hold: 'On hold', complete: 'Complete', archived: 'Archived' };

  const NUMBER_COLUMNS = ['tempo_bpm', 'length_seconds', 'track_count'];
  // Tags are a set, not an order, so the Tags column does not sort.
  const SORT_COLUMNS = ['name', 'stage', 'group', 'last_saved'].concat(NUMBER_COLUMNS);
  // Ori keeps at most eight tags on a song.
  const MAX_TAGS = 8;

  function finite(value) {
    return typeof value === 'number' && Number.isFinite(value);
  }

  function plural(count, word) {
    return count + ' ' + word + (count === 1 ? '' : 's');
  }

  function savedDate(isoTime) {
    if (typeof isoTime !== 'string' || !isoTime) return null;
    const date = new Date(isoTime);
    return Number.isNaN(date.getTime()) ? null : date;
  }

  // lastSavedLabel says when the song's project file was last saved, by the
  // calendar day where the person is: "Today", "3 days ago", "Mar 2025". It is
  // '' when Ori knows no save time.
  function lastSavedLabel(isoTime, now) {
    const saved = savedDate(isoTime);
    if (!saved) return '';
    const today = now instanceof Date ? now : new Date();
    const days = Math.round(
      (Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()) -
        Date.UTC(saved.getFullYear(), saved.getMonth(), saved.getDate())) /
        86400000
    );
    // A file saved "in the future" (a clock that ran ahead) is still today's.
    if (days <= 0) return 'Today';
    if (days === 1) return 'Yesterday';
    if (days < 14) return days + ' days ago';
    if (days < 45) return Math.floor(days / 7) + ' weeks ago';
    if (days < 335) return plural(Math.max(1, Math.round(days / 30.44)), 'month') + ' ago';
    return MONTHS[saved.getMonth()] + ' ' + saved.getFullYear();
  }

  // lengthLabel is m:ss, or h:mm:ss from an hour on, rounded to the second.
  function lengthLabel(seconds) {
    if (!finite(seconds) || seconds < 0) return '';
    const total = Math.round(seconds);
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    const secs = String(total % 60).padStart(2, '0');
    return hours > 0
      ? hours + ':' + String(minutes).padStart(2, '0') + ':' + secs
      : minutes + ':' + secs;
  }

  // tempoLabel is the tempo to at most one decimal, with ", varies" when the
  // project changes tempo.
  function tempoLabel(bpm, varies) {
    if (!finite(bpm) || bpm <= 0) return '';
    const rounded = Math.round(bpm * 10) / 10;
    return String(rounded) + (varies === true ? ', varies' : '');
  }

  function countLabel(count) {
    return finite(count) && count >= 0 ? String(Math.round(count)) : '';
  }

  function sentence(word) {
    return word.charAt(0).toUpperCase() + word.slice(1);
  }

  // stageLabel is the stage in plain words, with the status when the song is
  // active, on hold, complete or archived: "Mixing", "Mixing · Active",
  // "On hold".
  function stageLabel(stage, status) {
    const parts = [];
    if (STAGES.indexOf(stage) !== -1) parts.push(sentence(stage));
    if (Object.prototype.hasOwnProperty.call(STATUS_WORDS, status)) parts.push(STATUS_WORDS[status]);
    return parts.join(' · ');
  }

  // anyStage says whether a Stage column is worth showing: some song has a
  // stage, or a status, that has words. A new list has none, and a column of
  // dashes says nothing.
  function anyStage(songs) {
    return (Array.isArray(songs) ? songs : []).some(function (song) {
      return stageLabel(song.stage, song.status) !== '';
    });
  }

  const NUMBER_FIELDS = { tempo_bpm: 'tempo', length_seconds: 'length', track_count: 'tracks' };

  // numberColumns lists the number columns worth showing, in the page's own
  // order: the ones the Base's sheet declares and at least one song has a
  // value for. Ori names the sheet's columns whether or not the Base's song
  // details are on, but keeps values only while they are, so a Base with them
  // off shows no Tempo, Length or Tracks column here, as on Ori's Files tab.
  // With showEmpty (songs are waiting to be filled in, fillShowsEmpty) every
  // declared one shows, empty, so what is missing can be seen.
  function numberColumns(columns, songs, showEmpty) {
    const sent = {};
    (Array.isArray(columns) ? columns : []).forEach(function (column) {
      if (column && typeof column.id === 'string') sent[column.id] = true;
    });
    const list = Array.isArray(songs) ? songs : [];
    return NUMBER_COLUMNS.filter(function (id) {
      return (
        sent[id] === true &&
        (showEmpty === true ||
          list.some(function (song) {
            return song[NUMBER_FIELDS[id]] !== null;
          }))
      );
    });
  }

  // anyTags and anyGroup say whether the Tags and Group columns are worth
  // showing: some song has a tag, or is filed under a group.
  function anyTags(songs) {
    return (Array.isArray(songs) ? songs : []).some(function (song) {
      return song.tags.length > 0;
    });
  }

  function anyGroup(songs) {
    return (Array.isArray(songs) ? songs : []).some(function (song) {
      return song.group !== '';
    });
  }

  // labelsById reads Ori's tags-and-groups rows: for each song its tags, as the
  // owner typed them, and the name of the folder it is grouped under. A tag
  // that is not text, is empty or is listed twice is dropped.
  function labelsById(labelRows) {
    const labels = {};
    (Array.isArray(labelRows) ? labelRows : []).forEach(function (row) {
      if (!row || typeof row.id !== 'string') return;
      const tags = [];
      (Array.isArray(row.tags) ? row.tags : []).forEach(function (tag) {
        if (typeof tag !== 'string') return;
        const text = tag.trim();
        if (text && tags.indexOf(text) === -1 && tags.length < MAX_TAGS) tags.push(text);
      });
      labels[row.id] = { tags: tags, group: typeof row.group === 'string' ? row.group.trim() : '' };
    });
    return labels;
  }

  // mergeSongs joins the Base's project list with its sheet rows and its tags
  // and groups by id. The list decides which songs there are and their order;
  // a sheet or label row with no song is dropped.
  function mergeSongs(projects, sheetRows, labelRows) {
    const labels = labelsById(labelRows);
    const cells = {};
    (Array.isArray(sheetRows) ? sheetRows : []).forEach(function (row) {
      if (!row || typeof row.id !== 'string') return;
      const values = {};
      (Array.isArray(row.cells) ? row.cells : []).forEach(function (cell) {
        if (!cell || typeof cell.column !== 'string') return;
        if (finite(cell.number)) values[cell.column] = cell.number;
        else if (typeof cell.flag === 'boolean') values[cell.column] = cell.flag;
      });
      cells[row.id] = values;
    });
    const seen = {};
    const songs = [];
    (Array.isArray(projects) ? projects : []).forEach(function (project) {
      if (!project || typeof project.id !== 'string' || typeof project.name !== 'string') return;
      if (!project.id || !project.name || seen[project.id]) return;
      seen[project.id] = true;
      const values = cells[project.id] || {};
      const label = labels[project.id] || { tags: [], group: '' };
      songs.push({
        tags: label.tags,
        group: label.group,
        id: project.id,
        name: project.name,
        stage: typeof project.stage === 'string' ? project.stage : '',
        status: typeof project.status === 'string' ? project.status : '',
        nextAction: typeof project.next_action === 'string' ? project.next_action : '',
        onMap: project.connection === 'connected',
        lastSavedAt: savedDate(project.last_saved_at) ? project.last_saved_at : '',
        tempo: finite(values.tempo_bpm) ? values.tempo_bpm : null,
        tempoVaries: values.tempo_varies === true,
        length: finite(values.length_seconds) ? values.length_seconds : null,
        tracks: finite(values.track_count) ? values.track_count : null
      });
    });
    return songs;
  }

  // filterSongs keeps the songs whose name, group or one of whose tags contains
  // the search words and that are in the chosen place: "all", "active" (the
  // songs the owner is working on), "map" (has a workspace on the Map) or
  // "library" (listed only).
  function filterSongs(songs, options) {
    const query = String((options && options.query) || '')
      .trim()
      .toLowerCase();
    const place = (options && options.place) || 'all';
    const holds = function (text) {
      return text.toLowerCase().indexOf(query) !== -1;
    };
    return songs.filter(function (song) {
      if (place === 'active' && song.status !== 'active') return false;
      if (place === 'map' && !song.onMap) return false;
      if (place === 'library' && song.onMap) return false;
      return !query || holds(song.name) || holds(song.group) || song.tags.some(holds);
    });
  }

  function sortValue(song, column) {
    if (column === 'stage') {
      const index = STAGES.indexOf(song.stage);
      return index === -1 ? null : index;
    }
    if (column === 'last_saved') {
      const saved = savedDate(song.lastSavedAt);
      return saved ? saved.getTime() : null;
    }
    if (column === 'tempo_bpm') return song.tempo;
    if (column === 'length_seconds') return song.length;
    if (column === 'track_count') return song.tracks;
    return null;
  }

  function byName(a, b) {
    return (
      a.name.localeCompare(b.name, undefined, { numeric: true, sensitivity: 'base' }) ||
      (a.id < b.id ? -1 : a.id > b.id ? 1 : 0)
    );
  }

  // Groups sort by their names, like the songs; songs with no group come last
  // in both directions, and songs in one group stay in name order.
  function byGroup(a, b, descending) {
    if (!a.group && !b.group) return byName(a, b);
    if (!a.group) return 1;
    if (!b.group) return -1;
    const order = a.group.localeCompare(b.group, undefined, { numeric: true, sensitivity: 'base' });
    if (order !== 0) return descending ? -order : order;
    return byName(a, b);
  }

  // sortSongs returns a sorted copy. A song with no value for the column comes
  // last in both directions, so turning the order round never buries the songs
  // that have one. Ties fall back to the name.
  function sortSongs(songs, sort) {
    const column = sort && SORT_COLUMNS.indexOf(sort.column) !== -1 ? sort.column : 'name';
    const descending = Boolean(sort && sort.direction === 'desc');
    const sorted = songs.slice();
    sorted.sort(function (a, b) {
      if (column === 'name') return descending ? byName(b, a) : byName(a, b);
      if (column === 'group') return byGroup(a, b, descending);
      const left = sortValue(a, column);
      const right = sortValue(b, column);
      if (left === null && right === null) return byName(a, b);
      if (left === null) return 1;
      if (right === null) return -1;
      if (left !== right) return descending ? right - left : left - right;
      return byName(a, b);
    });
    return sorted;
  }

  // nextSort is the order after a press on a column heading: the same column
  // turns round; a new column starts with what is most useful first (newest
  // save, otherwise ascending).
  function nextSort(current, column) {
    if (SORT_COLUMNS.indexOf(column) === -1) return current;
    if (current && current.column === column) {
      return { column: column, direction: current.direction === 'desc' ? 'asc' : 'desc' };
    }
    return { column: column, direction: column === 'last_saved' ? 'desc' : 'asc' };
  }

  // mapLine counts the songs that have a workspace on the Map, named as Ori's
  // tab is: "1 of 8 on the Map.", "All 8 on the Map.".
  function mapLine(songs) {
    const total = songs.length;
    if (!total) return '';
    const onMap = songs.filter(function (song) {
      return song.onMap;
    }).length;
    return onMap === total
      ? 'All ' + total + ' on the Map.'
      : onMap + ' of ' + total + ' on the Map.';
  }

  // shownLine says how many songs the search and the place choice leave, when
  // they leave fewer than all: "3 of 8 songs shown.". It is '' otherwise.
  function shownLine(shown, total) {
    if (!total || shown >= total) return '';
    return shown + ' of ' + plural(total, 'song') + ' shown.';
  }

  // How reading song details stands, from Ori's `home.fill.status` read (Ori's
  // docs/plugin-dashboards.md, "Filling in a Base's projects"): a state, how
  // many songs, a fixed code, and what the last reading came to. Never a name.
  // The words are those of Ori's Overview: "Read song details", "Details read
  // for 7 songs" (from 0.17.0).
  const FILL_STATES = ['none', 'offer', 'waiting', 'running', 'needs_owner'];

  function count(value) {
    return typeof value === 'number' && Number.isInteger(value) && value > 0 ? value : 0;
  }

  // fillStanding reads Ori's answer, or is null when there is none to read: an
  // Ori that does not answer it, a refusal, or a state Ori never sends. The
  // page then stays as it was before it could read this.
  function fillStanding(answer) {
    if (!answer || typeof answer !== 'object' || FILL_STATES.indexOf(answer.state) === -1) return null;
    const standing = {
      state: answer.state,
      rows: answer.state === 'none' ? 0 : count(answer.rows),
      reason: answer.state === 'needs_owner' && typeof answer.reason === 'string' ? answer.reason : '',
      last: null
    };
    const last = answer.last;
    if (last && typeof last === 'object' && answer.state !== 'running') {
      const rows = count(last.rows);
      const filled = count(last.filled);
      const empty = count(last.empty);
      const unread = count(last.unread);
      if (rows && filled + empty + unread === rows) {
        standing.last = { rows: rows, filled: filled, empty: empty, unread: unread };
      }
    }
    return standing;
  }

  // sameStanding says two readings of how the filling stands say the same, so
  // the page has nothing to draw again.
  function sameStanding(a, b) {
    if (!a || !b) return !a && !b;
    const lastA = a.last || {};
    const lastB = b.last || {};
    return (
      a.state === b.state &&
      a.rows === b.rows &&
      a.reason === b.reason &&
      Boolean(a.last) === Boolean(b.last) &&
      lastA.rows === lastB.rows &&
      lastA.filled === lastB.filled &&
      lastA.empty === lastB.empty &&
      lastA.unread === lastB.unread
    );
  }

  // fillRunning says a fill is running now, so the page reads again soon.
  function fillRunning(standing) {
    return Boolean(standing && standing.state === 'running');
  }

  // fillShowsEmpty says songs are waiting to be filled in, or are being filled
  // in now: Tempo, Length and Tracks are then drawn, empty where there is no
  // value yet.
  function fillShowsEmpty(standing) {
    if (!standing) return false;
    if (standing.state === 'offer' || standing.state === 'waiting' || standing.state === 'running') return true;
    return standing.state === 'needs_owner' && standing.rows > 0;
  }

  // fillResult is what the last reading came to: "Details read for 7 songs",
  // "Details read for 6 of 8 songs · 1 had no details · 1 could not be read".
  // A song read with nothing in it is never counted as read for its details.
  function fillResult(last) {
    if (!last || !last.rows) return '';
    const parts = [];
    if (last.empty && !last.filled) {
      parts.push(
        'No details were found in ' +
          (last.empty === last.rows ? plural(last.rows, 'song') : last.empty + ' of ' + plural(last.rows, 'song'))
      );
    } else {
      parts.push(
        'Details read for ' +
          (last.filled === last.rows ? plural(last.rows, 'song') : last.filled + ' of ' + plural(last.rows, 'song'))
      );
      if (last.empty) parts.push(last.empty + ' had no details');
    }
    if (last.unread) parts.push(last.unread + ' could not be read');
    return parts.join(' · ');
  }

  // Why song details cannot be read until the owner does something, from
  // Ori's fixed code. Ori's own screen says exactly what and offers it.
  const NEEDS_OWNER = {
    no_model: 'until your assistant has a model',
    no_assistant: 'until an assistant is added to do it',
    assistant_missing: 'until the assistant is added again',
    plugin_update: 'until a plugin is updated',
    package_update: 'until an update is reviewed'
  };

  // fillAsk is the button beside the line, or '' for none: it asks Ori to show
  // Ori's own question (or, when something is needed first, Ori's own line and
  // its one action). The page holds none of Ori's words; it only asks. Nothing
  // is offered while a fill runs or when nothing waits.
  function fillAsk(standing) {
    if (!standing) return '';
    if (standing.state === 'offer' || standing.state === 'waiting') return standing.rows ? 'Read song details' : '';
    if (standing.state === 'needs_owner') return 'See what to do';
    return '';
  }

  // fillLine is the one line above the list, or '' when there is nothing to
  // say (and the page is as it was before it could read this).
  function fillLine(standing) {
    if (!standing) return '';
    const songs = function (n) {
      return plural(n, 'song');
    };
    const done = fillResult(standing.last);
    const after = done ? done + '. ' : '';
    switch (standing.state) {
      case 'running':
        return 'Reading details' + (standing.rows ? ' for ' + songs(standing.rows) : '') + '…';
      case 'offer':
      case 'waiting':
        return standing.rows
          ? after + 'Tempo, length and tracks are not read for ' + songs(standing.rows) + ' yet.'
          : done
            ? done + '.'
            : '';
      case 'needs_owner': {
        const why = Object.prototype.hasOwnProperty.call(NEEDS_OWNER, standing.reason)
          ? ' ' + NEEDS_OWNER[standing.reason]
          : ' yet';
        return after + "Song details can't be read" + (standing.rows ? ' for ' + songs(standing.rows) : '') + why + '.';
      }
      default:
        return done ? done + '.' : '';
    }
  }

  // footLine says what a press on a song's name does, and what Manage songs is
  // for. A Base with no song list yet has nothing for Ori to open, so there the
  // names are plain text. This page stands where Ori's own Songs button was:
  // the other way to the same list is on Team and settings.
  function footLine(canOpen) {
    return canOpen
      ? "Press a song's name to open it in Ori's song list, where you put it on the Map, open its project or organise it. Manage songs opens that list to tag, group or put many on the Map at once. Choose the songs you're working on from Overview."
      : 'This list is for looking. To put a song on the Map, open or organise it, use Browse songs on Team and settings.';
  }

  // fillRefusalLine says why Ori did not show its question about filling in,
  // from Ori's fixed code. '' means say nothing: the page was not the one on
  // screen, or there is nothing to ask now (the page reads again).
  function fillRefusalLine(code) {
    switch (code) {
      case 'tab_not_open':
      case 'nothing_to_fill':
        return '';
      case 'press_required':
        return "Press Read song details to see Ori's question.";
      case 'screen_busy':
        return 'Ori is already showing something. Close it, then press Read song details again.';
      case 'not_a_home':
        return 'Song details are read when this page is on a Music Production Base.';
      case 'screen_not_declared':
      case 'operation_unknown':
        return 'This Ori cannot ask from this page. Use Team and settings to read song details.';
      default:
        return "Ori's question could not be shown" + (code ? ' (' + code + ').' : '.') + ' Use Team and settings to read song details.';
    }
  }

  // openRefusalLine says why Ori did not show its own screen, from Ori's fixed
  // code. `what` is 'song' (one song's screen, the default), 'list' (Ori's
  // own song list, from Manage songs) or 'fill' (Ori's question about reading
  // song details, from Read song details). '' means say nothing: the page was not the one on
  // screen, so nobody is looking at it.
  function openRefusalLine(code, what) {
    if (what === 'fill') return fillRefusalLine(code);
    const list = what === 'list';
    const elsewhere = ' Use Browse songs on Team and settings.';
    switch (code) {
      case 'tab_not_open':
        return '';
      case 'project_not_found':
        return "That song is no longer in this Base's list.";
      case 'list_not_started':
        return 'This Base has no song list yet.';
      case 'screen_busy':
        return list
          ? 'Ori is already showing something. Close it, then press Manage songs again.'
          : 'Ori is already showing something. Close it, then press the song again.';
      case 'press_required':
        return list ? "Press Manage songs to open Ori's song list." : "Press the song's name to open it.";
      case 'not_a_home':
        return 'Songs open when this page is on a Music Production Base.';
      case 'screen_not_declared':
      case 'operation_unknown':
        return (
          (list
            ? 'This Ori cannot open its song list from this page.'
            : 'This Ori cannot open a song from this page.') + elsewhere
        );
      default:
        return (
          (list ? "Ori's song list could not be opened" : 'The song could not be opened') +
          (code ? ' (' + code + ').' : '.') +
          elsewhere
        );
    }
  }

  return {
    NUMBER_COLUMNS: NUMBER_COLUMNS,
    SORT_COLUMNS: SORT_COLUMNS,
    footLine: footLine,
    openRefusalLine: openRefusalLine,
    lastSavedLabel: lastSavedLabel,
    lengthLabel: lengthLabel,
    tempoLabel: tempoLabel,
    countLabel: countLabel,
    stageLabel: stageLabel,
    anyStage: anyStage,
    anyTags: anyTags,
    anyGroup: anyGroup,
    numberColumns: numberColumns,
    mergeSongs: mergeSongs,
    filterSongs: filterSongs,
    sortSongs: sortSongs,
    nextSort: nextSort,
    mapLine: mapLine,
    shownLine: shownLine,
    fillStanding: fillStanding,
    sameStanding: sameStanding,
    fillRunning: fillRunning,
    fillShowsEmpty: fillShowsEmpty,
    fillResult: fillResult,
    fillLine: fillLine,
    fillAsk: fillAsk
  };
});
