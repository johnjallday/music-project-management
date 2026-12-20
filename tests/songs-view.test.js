// Checks what the Songs page says, without a browser:
//
//   node --test tests/songs-view.test.js
//
// CI runs the same command.
'use strict';

const assert = require('node:assert/strict');
const { test } = require('node:test');
const view = require('../dashboard/songs-view.js');

const noon = (year, month, day) => new Date(year, month - 1, day, 12, 0, 0);
const NOW = noon(2026, 12, 7);
const savedOn = (year, month, day) => noon(year, month, day).toISOString();

test('last saved reads by the calendar day, like Ori\'s own song list', () => {
  const cases = [
    [savedOn(2026, 12, 7), 'Today'],
    [savedOn(2026, 12, 8), 'Today'], // a clock that ran ahead is still today's
    [savedOn(2026, 12, 6), 'Yesterday'],
    [savedOn(2026, 12, 4), '3 days ago'],
    [savedOn(2026, 11, 24), '13 days ago'],
    [savedOn(2026, 11, 23), '2 weeks ago'],
    [savedOn(2026, 10, 25), '6 weeks ago'],
    [savedOn(2026, 10, 1), '2 months ago'],
    [savedOn(2026, 2, 1), '10 months ago'],
    [savedOn(2025, 3, 9), 'Mar 2025']
  ];
  for (const [saved, label] of cases) assert.equal(view.lastSavedLabel(saved, NOW), label, saved);
});

test('an unknown or unreadable save time has no words', () => {
  for (const value of ['', undefined, null, 'not a time', 42]) {
    assert.equal(view.lastSavedLabel(value, NOW), '');
  }
});

test('length is m:ss, and h:mm:ss from an hour on', () => {
  assert.equal(view.lengthLabel(0), '0:00');
  assert.equal(view.lengthLabel(221.4), '3:41');
  assert.equal(view.lengthLabel(59.6), '1:00');
  assert.equal(view.lengthLabel(3600), '1:00:00');
  assert.equal(view.lengthLabel(3725), '1:02:05');
  for (const value of [null, undefined, -1, NaN, Infinity, '221']) assert.equal(view.lengthLabel(value), '');
});

test('tempo keeps one decimal at most and says when it varies', () => {
  assert.equal(view.tempoLabel(92), '92');
  assert.equal(view.tempoLabel(92, true), '92, varies');
  assert.equal(view.tempoLabel(120.04), '120');
  assert.equal(view.tempoLabel(87.56), '87.6');
  for (const value of [0, -5, null, undefined, NaN, '92']) assert.equal(view.tempoLabel(value), '');
});

test('a track count is a whole number, and zero is a value', () => {
  assert.equal(view.countLabel(14), '14');
  assert.equal(view.countLabel(0), '0');
  for (const value of [null, undefined, -1, NaN]) assert.equal(view.countLabel(value), '');
});

test('a stage has words; "unknown" and an ordinary status have none', () => {
  // Active is the owner's choice on Ori's Overview, worded the same (0.17.0).
  assert.equal(view.stageLabel('mixing', 'active'), 'Mixing · Active');
  assert.equal(view.stageLabel('', 'active'), 'Active');
  assert.equal(view.stageLabel('mixing', 'planning'), 'Mixing');
  assert.equal(view.stageLabel('mixing', 'on_hold'), 'Mixing · On hold');
  assert.equal(view.stageLabel('unknown', 'archived'), 'Archived');
  assert.equal(view.stageLabel('unknown', 'unknown'), '');
  assert.equal(view.stageLabel('', ''), '');
  assert.equal(view.stageLabel('toString', 'constructor'), '');
});

test('Overview and Songs use the same six production stages', () => {
  const home = require('../.ori-plugin/plugin.json').assistant_program_homes[0];
  const stages = home.experience.overview.stages;
  assert.deepEqual(stages.map(stage => stage.id),
    ['idea', 'writing', 'recording', 'editing', 'mixing', 'mastering']);
  for (const stage of stages) assert.equal(stage.label, view.stageLabel(stage.id, ''));
});

test('a Stage column is worth showing only once a song has a stage or a worded status', () => {
  assert.equal(view.anyStage([{ stage: 'unknown', status: 'unknown' }, { stage: '', status: 'planning' }]), false);
  assert.equal(view.anyStage([{ stage: '', status: 'active' }]), true);
  assert.equal(view.anyStage([]), false);
  assert.equal(view.anyStage(undefined), false);
  assert.equal(view.anyStage([{ stage: 'unknown', status: 'unknown' }, { stage: 'mixing', status: '' }]), true);
  assert.equal(view.anyStage([{ stage: '', status: 'on_hold' }]), true);
});

test('a number column shows only when the sheet declares it and a song has a value', () => {
  const declared = [
    { id: 'track_count', type: 'integer' },
    { id: 'tempo_varies', type: 'flag' },
    { id: 'length_seconds', type: 'number' },
    { id: 'tempo_bpm', type: 'number' },
    { id: 'made_up', type: 'number' }
  ];
  const song = values => ({ tempo: null, length: null, tracks: null, ...values });
  // Song details off: Ori still names the columns but keeps no value.
  assert.deepEqual(view.numberColumns(declared, [song({}), song({})]), []);
  assert.deepEqual(view.numberColumns(declared, []), []);
  assert.deepEqual(view.numberColumns(declared, undefined), []);
  // The page's own order, and a zero track count is a value.
  assert.deepEqual(view.numberColumns(declared, [song({ tracks: 0 }), song({ tempo: 92 })]), [
    'tempo_bpm',
    'track_count'
  ]);
  // A value for a column the sheet does not declare is not shown.
  assert.deepEqual(view.numberColumns([{ id: 'tempo_bpm' }], [song({ tempo: 92, length: 221 })]), [
    'tempo_bpm'
  ]);
  assert.deepEqual(view.numberColumns(undefined, [song({ tempo: 92 })]), []);
});

test('while songs wait to be filled in, every declared number column shows, empty', () => {
  const declared = [{ id: 'track_count' }, { id: 'tempo_varies' }, { id: 'length_seconds' }, { id: 'tempo_bpm' }];
  const empty = { tempo: null, length: null, tracks: null };
  assert.deepEqual(view.numberColumns(declared, [empty], true), ['tempo_bpm', 'length_seconds', 'track_count']);
  assert.deepEqual(view.numberColumns(declared, [], true), ['tempo_bpm', 'length_seconds', 'track_count']);
  // Only what the sheet declares; with no sheet to read there is nothing to draw.
  assert.deepEqual(view.numberColumns([{ id: 'tempo_bpm' }], [empty], true), ['tempo_bpm']);
  assert.deepEqual(view.numberColumns(undefined, [empty], true), []);
  // Anything but true is the 0.10.0 rule.
  assert.deepEqual(view.numberColumns(declared, [empty], 'yes'), []);
});

test('how the filling stands is read from Ori\'s fixed states only', () => {
  assert.deepEqual(view.fillStanding({ state: 'offer', rows: 7 }), { state: 'offer', rows: 7, reason: '', last: null });
  assert.deepEqual(view.fillStanding({ state: 'needs_owner', rows: 3, reason: 'no_model' }), {
    state: 'needs_owner',
    rows: 3,
    reason: 'no_model',
    last: null
  });
  assert.deepEqual(view.fillStanding({ state: 'none', last: { rows: 8, filled: 6, empty: 1, unread: 1 } }), {
    state: 'none',
    rows: 0,
    reason: '',
    last: { rows: 8, filled: 6, empty: 1, unread: 1 }
  });
  // Nothing to read: no answer, a state Ori never sends, a refusal's shape.
  for (const answer of [null, undefined, {}, { state: 'done' }, { code: 'operation_unknown' }, 'none', 7]) {
    assert.equal(view.fillStanding(answer), null, JSON.stringify(answer));
  }
  // Counts that are not whole and positive are none; a reason only with needs_owner;
  // a last fill that does not add up, or while one runs, is left out.
  assert.equal(view.fillStanding({ state: 'waiting', rows: -2 }).rows, 0);
  assert.equal(view.fillStanding({ state: 'waiting', rows: 2.5 }).rows, 0);
  assert.equal(view.fillStanding({ state: 'waiting', rows: 2, reason: 'no_model' }).reason, '');
  assert.equal(view.fillStanding({ state: 'none', last: { rows: 5, filled: 2 } }).last, null);
  assert.equal(view.fillStanding({ state: 'running', rows: 2, last: { rows: 2, filled: 2, empty: 0, unread: 0 } }).last, null);
});

test('two readings that say the same are the same, so nothing is drawn again', () => {
  const read = answer => view.fillStanding(answer);
  const last = { rows: 7, filled: 6, empty: 0, unread: 1 };
  assert.equal(view.sameStanding(read({ state: 'waiting', rows: 7 }), read({ state: 'waiting', rows: 7 })), true);
  assert.equal(view.sameStanding(read({ state: 'none', last }), read({ state: 'none', last: { ...last } })), true);
  assert.equal(view.sameStanding(null, null), true);
  for (const [a, b] of [
    [{ state: 'waiting', rows: 7 }, { state: 'running', rows: 7 }],
    [{ state: 'waiting', rows: 7 }, { state: 'waiting', rows: 6 }],
    [{ state: 'needs_owner', rows: 2, reason: 'no_model' }, { state: 'needs_owner', rows: 2, reason: 'no_assistant' }],
    [{ state: 'none', last }, { state: 'none', last: { ...last, filled: 7, unread: 0 } }],
    [{ state: 'none' }, { state: 'none', last }],
    [{ state: 'offer', rows: 7 }, null]
  ]) {
    assert.equal(view.sameStanding(read(a), read(b)), false, JSON.stringify([a, b]));
  }
});

test('the empty columns show while songs wait or are being filled in', () => {
  const standing = answer => view.fillStanding(answer);
  for (const answer of [{ state: 'offer', rows: 7 }, { state: 'waiting', rows: 1 }, { state: 'running', rows: 7 }, { state: 'needs_owner', rows: 2, reason: 'no_model' }]) {
    assert.equal(view.fillShowsEmpty(standing(answer)), true, JSON.stringify(answer));
  }
  for (const answer of [{ state: 'none' }, { state: 'needs_owner', reason: 'package_update' }, null]) {
    assert.equal(view.fillShowsEmpty(standing(answer)), false, JSON.stringify(answer));
  }
  assert.equal(view.fillRunning(standing({ state: 'running', rows: 7 })), true);
  assert.equal(view.fillRunning(standing({ state: 'waiting', rows: 7 })), false);
  assert.equal(view.fillRunning(null), false);
});

test('the line says how many songs wait, are being read, or what is needed', () => {
  const line = answer => view.fillLine(view.fillStanding(answer));
  assert.equal(line({ state: 'offer', rows: 7 }), 'Tempo, length and tracks are not read for 7 songs yet.');
  assert.equal(line({ state: 'waiting', rows: 1 }), 'Tempo, length and tracks are not read for 1 song yet.');
  assert.equal(line({ state: 'waiting', rows: 1200 }), 'Tempo, length and tracks are not read for 1200 songs yet.');
  // The words of Ori's Overview while a reading runs.
  assert.equal(line({ state: 'running', rows: 7 }), 'Reading details for 7 songs…');
  assert.equal(line({ state: 'running' }), 'Reading details…');
  assert.equal(
    line({ state: 'needs_owner', rows: 3, reason: 'no_model' }),
    "Song details can't be read for 3 songs until your assistant has a model."
  );
  assert.equal(
    line({ state: 'needs_owner', rows: 3, reason: 'no_assistant' }),
    "Song details can't be read for 3 songs until an assistant is added to do it."
  );
  assert.equal(
    line({ state: 'needs_owner', rows: 3, reason: 'assistant_missing' }),
    "Song details can't be read for 3 songs until the assistant is added again."
  );
  assert.equal(
    line({ state: 'needs_owner', rows: 2, reason: 'plugin_update' }),
    "Song details can't be read for 2 songs until a plugin is updated."
  );
  assert.equal(
    line({ state: 'needs_owner', reason: 'package_update' }),
    "Song details can't be read until an update is reviewed."
  );
  assert.equal(line({ state: 'needs_owner', rows: 2 }), "Song details can't be read for 2 songs yet.");
  // Quiet, or nothing to read: no line, and the page is as it was in 0.10.0.
  assert.equal(line({ state: 'none' }), '');
  assert.equal(view.fillLine(null), '');
});

test('afterwards the line gives the counts, never counting an empty song as read for its details', () => {
  const after = last => view.fillLine(view.fillStanding({ state: 'none', last }));
  // The words of Ori's Overview once a reading is done.
  assert.equal(after({ rows: 7, filled: 7, empty: 0, unread: 0 }), 'Details read for 7 songs.');
  assert.equal(after({ rows: 1, filled: 1, empty: 0, unread: 0 }), 'Details read for 1 song.');
  assert.equal(
    after({ rows: 8, filled: 6, empty: 1, unread: 1 }),
    'Details read for 6 of 8 songs · 1 had no details · 1 could not be read.'
  );
  assert.equal(after({ rows: 2, filled: 0, empty: 2, unread: 0 }), 'No details were found in 2 songs.');
  assert.equal(after({ rows: 3, filled: 0, empty: 2, unread: 1 }), 'No details were found in 2 of 3 songs · 1 could not be read.');
  assert.equal(after({ rows: 4, filled: 0, empty: 0, unread: 4 }), 'Details read for 0 of 4 songs · 4 could not be read.');
  // What still waits follows what the last reading came to.
  assert.equal(
    view.fillLine(view.fillStanding({ state: 'waiting', rows: 1, last: { rows: 7, filled: 6, empty: 0, unread: 1 } })),
    'Details read for 6 of 7 songs · 1 could not be read. Tempo, length and tracks are not read for 1 song yet.'
  );
  assert.equal(view.fillResult(null), '');
});

const projects = [
  { id: 'a', name: 'Album-10', stage: 'mixing', status: 'active', connection: 'connected', last_saved_at: savedOn(2026, 12, 1), next_action: 'Bounce stems' },
  { id: 'b', name: 'Album-2', stage: 'unknown', status: 'unknown', connection: 'catalog_only', last_saved_at: savedOn(2026, 12, 6) },
  { id: 'c', name: 'Logic Sketch', connection: 'catalog_only' },
  { id: 'd', name: 'album-1', stage: 'idea', status: 'on_hold', connection: 'connected', last_saved_at: savedOn(2026, 11, 2) }
];
const sheetRows = [
  { id: 'a', name: 'Album-10', cells: [{ column: 'tempo_bpm', number: 92 }, { column: 'tempo_varies', flag: true }, { column: 'length_seconds', number: 221 }, { column: 'track_count', number: 14 }] },
  { id: 'b', name: 'Album-2', cells: [{ column: 'tempo_bpm', number: 140 }, { column: 'track_count', number: 0 }] },
  { id: 'zz', name: 'No such song', cells: [{ column: 'tempo_bpm', number: 60 }] }
];

test('the project list decides the songs; the sheet only adds their numbers', () => {
  const songs = view.mergeSongs(projects, sheetRows);
  assert.deepEqual(songs.map(song => song.id), ['a', 'b', 'c', 'd']);
  assert.deepEqual(songs[0], {
    id: 'a', name: 'Album-10', stage: 'mixing', status: 'active', nextAction: 'Bounce stems',
    onMap: true, lastSavedAt: projects[0].last_saved_at,
    tempo: 92, tempoVaries: true, length: 221, tracks: 14,
    tags: [], group: ''
  });
  assert.deepEqual(
    { tempo: songs[1].tempo, varies: songs[1].tempoVaries, length: songs[1].length, tracks: songs[1].tracks },
    { tempo: 140, varies: false, length: null, tracks: 0 }
  );
  assert.deepEqual(
    { onMap: songs[2].onMap, saved: songs[2].lastSavedAt, tempo: songs[2].tempo, stage: songs[2].stage },
    { onMap: false, saved: '', tempo: null, stage: '' }
  );
});

test('last saved sorts songs without assigning a status, stage or next action', () => {
  const songs = view.mergeSongs([
    { id: 'a', name: 'Earlier', last_saved_at: savedOn(2026, 11, 4), next_action: 'Compare takes' },
    { id: 'b', name: 'Recent', last_saved_at: savedOn(2026, 12, 6) }
  ], []);
  const sorted = view.sortSongs(songs, { column: 'last_saved', direction: 'desc' });
  assert.deepEqual(sorted.map(song => [song.id, song.status, song.stage, song.nextAction]), [
    ['b', '', '', ''], ['a', '', '', 'Compare takes']
  ]);
  assert.equal(view.anyStage(sorted), false);
});

test('rows Ori would never send are dropped, not shown broken', () => {
  const songs = view.mergeSongs(
    [null, { id: '', name: 'No id' }, { id: 'x' }, { id: 'a', name: 'First' }, { id: 'a', name: 'Twice' }, { id: 'y', name: 'Bad time', last_saved_at: 'soon' }],
    [null, { id: 'a', cells: [null, { column: 'tempo_bpm', number: NaN }, { column: 'track_count', number: 3 }] }]
  );
  assert.deepEqual(songs.map(song => [song.id, song.name]), [['a', 'First'], ['y', 'Bad time']]);
  assert.equal(songs[0].tempo, null);
  assert.equal(songs[0].tracks, 3);
  assert.equal(songs[1].lastSavedAt, '');
  assert.deepEqual(view.mergeSongs(undefined, undefined), []);
});

test('search matches the name in any case; the place choice narrows it', () => {
  const songs = view.mergeSongs(projects, sheetRows);
  const names = options => view.filterSongs(songs, options).map(song => song.name);
  assert.deepEqual(names({}), ['Album-10', 'Album-2', 'Logic Sketch', 'album-1']);
  assert.deepEqual(names({ query: '  ALBUM ' }), ['Album-10', 'Album-2', 'album-1']);
  assert.deepEqual(names({ place: 'map' }), ['Album-10', 'album-1']);
  assert.deepEqual(names({ place: 'library' }), ['Album-2', 'Logic Sketch']);
  assert.deepEqual(names({ query: 'sketch', place: 'map' }), []);
});

test('names sort the way a person counts: Album-2 before Album-10', () => {
  const songs = view.mergeSongs(projects, sheetRows);
  const names = sort => view.sortSongs(songs, sort).map(song => song.name);
  assert.deepEqual(names({ column: 'name', direction: 'asc' }), ['album-1', 'Album-2', 'Album-10', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'name', direction: 'desc' }), ['Logic Sketch', 'Album-10', 'Album-2', 'album-1']);
  assert.deepEqual(names({ column: 'made_up' }), ['album-1', 'Album-2', 'Album-10', 'Logic Sketch']);
  assert.deepEqual(songs.map(song => song.id), ['a', 'b', 'c', 'd'], 'the list itself is not reordered');
});

test('a song with no value comes last whichever way the column is turned', () => {
  const songs = view.mergeSongs(projects, sheetRows);
  const names = sort => view.sortSongs(songs, sort).map(song => song.name);
  assert.deepEqual(names({ column: 'last_saved', direction: 'desc' }), ['Album-2', 'Album-10', 'album-1', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'last_saved', direction: 'asc' }), ['album-1', 'Album-10', 'Album-2', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'tempo_bpm', direction: 'asc' }), ['Album-10', 'Album-2', 'album-1', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'tempo_bpm', direction: 'desc' }), ['Album-2', 'Album-10', 'album-1', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'track_count', direction: 'asc' }), ['Album-2', 'Album-10', 'album-1', 'Logic Sketch']);
  assert.deepEqual(names({ column: 'stage', direction: 'asc' }), ['album-1', 'Album-10', 'Album-2', 'Logic Sketch']);
});

const labelRows = [
  { id: 'a', name: 'Album-10', tags: ['hiphop', ' melodic ', 'hiphop', '', 7], group: ' Albums ' },
  { id: 'b', name: 'Album-2', tags: [], group: 'Albums' },
  { id: 'c', name: 'Logic Sketch', tags: ['Sketch'] },
  { id: 'zz', name: 'No such song', tags: ['lost'], group: 'Nowhere' }
];

test('tags and groups join by id; a tag that is empty, twice or not text is dropped', () => {
  const songs = view.mergeSongs(projects, sheetRows, labelRows);
  assert.deepEqual(songs.map(song => [song.id, song.tags, song.group]), [
    ['a', ['hiphop', 'melodic'], 'Albums'],
    ['b', [], 'Albums'],
    ['c', ['Sketch'], ''],
    ['d', [], '']
  ]);
  // No more than Ori keeps on a song.
  const many = view.mergeSongs([{ id: 'a', name: 'Many' }], [], [{ id: 'a', tags: 'abcdefghijkl'.split('') }]);
  assert.equal(many[0].tags.length, 8);
  // Rows Ori would never send leave the song without tags or a group.
  const broken = view.mergeSongs([{ id: 'a', name: 'First' }], [], [null, { id: 'a', tags: 'hiphop', group: 3 }]);
  assert.deepEqual([broken[0].tags, broken[0].group], [[], '']);
});

test('the Tags and Group columns show only once a song has one', () => {
  const plain = view.mergeSongs(projects, sheetRows);
  assert.equal(view.anyTags(plain), false);
  assert.equal(view.anyGroup(plain), false);
  const labelled = view.mergeSongs(projects, sheetRows, labelRows);
  assert.equal(view.anyTags(labelled), true);
  assert.equal(view.anyGroup(labelled), true);
  assert.equal(view.anyTags(undefined), false);
  assert.equal(view.anyGroup(undefined), false);
});

test('search also matches a tag or the group, in any case', () => {
  const songs = view.mergeSongs(projects, sheetRows, labelRows);
  const names = options => view.filterSongs(songs, options).map(song => song.name);
  assert.deepEqual(names({ query: 'HipHop' }), ['Album-10']);
  assert.deepEqual(names({ query: 'albums' }), ['Album-10', 'Album-2']);
  assert.deepEqual(names({ query: 'sketch' }), ['Logic Sketch']);
  assert.deepEqual(names({ query: 'albums', place: 'library' }), ['Album-2']);
});

test('groups sort by name; songs with no group come last both ways', () => {
  const songs = view.mergeSongs(projects, sheetRows, [
    { id: 'a', tags: [], group: 'Singles' },
    { id: 'b', tags: [], group: 'albums' },
    { id: 'd', tags: [], group: 'Albums' }
  ]);
  const names = direction => view.sortSongs(songs, { column: 'group', direction }).map(song => song.name);
  assert.deepEqual(names('asc'), ['album-1', 'Album-2', 'Album-10', 'Logic Sketch']);
  assert.deepEqual(names('desc'), ['Album-10', 'album-1', 'Album-2', 'Logic Sketch']);
  assert.deepEqual(view.nextSort({ column: 'name', direction: 'asc' }, 'group'), { column: 'group', direction: 'asc' });
  // Tags are a set, not an order.
  assert.deepEqual(view.nextSort({ column: 'name', direction: 'asc' }, 'tags'), { column: 'name', direction: 'asc' });
});

test('pressing a heading turns that column round, or starts a new one', () => {
  const start = { column: 'last_saved', direction: 'desc' };
  assert.deepEqual(view.nextSort(start, 'last_saved'), { column: 'last_saved', direction: 'asc' });
  assert.deepEqual(view.nextSort({ column: 'last_saved', direction: 'asc' }, 'last_saved'), start);
  assert.deepEqual(view.nextSort(start, 'name'), { column: 'name', direction: 'asc' });
  assert.deepEqual(view.nextSort({ column: 'name', direction: 'asc' }, 'last_saved'), start);
  assert.deepEqual(view.nextSort(start, 'made_up'), start);
});

test('the count line names the Map as Ori\'s tab does', () => {
  const songs = view.mergeSongs(projects, sheetRows);
  assert.equal(view.mapLine(songs), '2 of 4 on the Map.');
  assert.equal(view.mapLine(songs.filter(song => song.onMap)), 'All 2 on the Map.');
  assert.equal(view.mapLine(songs.filter(song => !song.onMap)), '0 of 2 on the Map.');
  assert.equal(view.mapLine([]), '');
});

test('Active shows the songs the owner is working on, whether or not they are on the Map', () => {
  const songs = view.mergeSongs(
    [
      { id: 'a', name: 'A', status: 'active', connection: 'connected' },
      { id: 'b', name: 'B', status: 'active', connection: 'catalog_only' },
      { id: 'c', name: 'C', status: 'on_hold', connection: 'connected' },
      { id: 'd', name: 'D', status: 'unknown', connection: 'catalog_only' }
    ],
    []
  );
  assert.deepEqual(view.filterSongs(songs, { place: 'active' }).map(song => song.id), ['a', 'b']);
  assert.deepEqual(view.filterSongs(songs, { place: 'map' }).map(song => song.id), ['a', 'c']);
  assert.deepEqual(view.filterSongs(songs, { place: 'all' }).map(song => song.id), ['a', 'b', 'c', 'd']);
});

test('the foot says what a press on a name and Manage songs do, or that the list is for looking', () => {
  assert.match(view.footLine(true), /^Press a song's name to open it in Ori's song list/);
  assert.match(view.footLine(true), /Manage songs opens that list to tag, group or put many on the Map at once\./);
  assert.match(view.footLine(true), /Choose the songs you're working on from Overview\.$/);
  assert.match(view.footLine(true), /where you put it on the Map, open its project or organise it\./);
  assert.match(view.footLine(false), /To put a song on the Map, open or organise it,/);
  // The owner's word for giving a song its workspace (2026-12-08).
  assert.doesNotMatch(view.footLine(true) + view.footLine(false), /set (it )?up/);
  assert.match(view.footLine(false), /^This list is for looking\./);
  // Ori leaves its own Songs button out while this page is there: the other
  // way to the same list is on Team and settings.
  assert.match(view.footLine(false), /use Browse songs on Team and settings\.$/);
  assert.doesNotMatch(view.footLine(true) + view.footLine(false), /Songs button/);
});

test('a song Ori did not open is explained from Ori\'s code, never its message', () => {
  assert.equal(view.openRefusalLine('tab_not_open'), '', 'nobody is looking at a hidden page');
  assert.equal(view.openRefusalLine('project_not_found'), "That song is no longer in this Base's list.");
  assert.match(view.openRefusalLine('screen_busy'), /^Ori is already showing something\. Close it/);
  assert.equal(view.openRefusalLine('press_required'), "Press the song's name to open it.");
  assert.match(view.openRefusalLine('not_a_home'), /Music Production Base\.$/);
  // An Ori that does not know the screen still leaves a way to the song.
  for (const code of ['screen_not_declared', 'operation_unknown']) {
    assert.equal(
      view.openRefusalLine(code),
      'This Ori cannot open a song from this page. Use Browse songs on Team and settings.'
    );
  }
  assert.equal(
    view.openRefusalLine('service_timeout'),
    'The song could not be opened (service_timeout). Use Browse songs on Team and settings.'
  );
  assert.equal(
    view.openRefusalLine(''),
    'The song could not be opened. Use Browse songs on Team and settings.'
  );
  // Asked plainly for a song, as before.
  assert.equal(view.openRefusalLine('press_required', 'song'), "Press the song's name to open it.");
});

test('Manage songs that Ori did not open is explained in its own words', () => {
  assert.equal(view.openRefusalLine('tab_not_open', 'list'), '');
  assert.equal(view.openRefusalLine('list_not_started', 'list'), 'This Base has no song list yet.');
  assert.equal(
    view.openRefusalLine('screen_busy', 'list'),
    'Ori is already showing something. Close it, then press Manage songs again.'
  );
  assert.equal(
    view.openRefusalLine('press_required', 'list'),
    "Press Manage songs to open Ori's song list."
  );
  assert.match(view.openRefusalLine('not_a_home', 'list'), /Music Production Base\.$/);
  for (const code of ['screen_not_declared', 'operation_unknown']) {
    assert.equal(
      view.openRefusalLine(code, 'list'),
      'This Ori cannot open its song list from this page. Use Browse songs on Team and settings.'
    );
  }
  assert.equal(
    view.openRefusalLine('service_timeout', 'list'),
    "Ori's song list could not be opened (service_timeout). Use Browse songs on Team and settings."
  );
  assert.equal(
    view.openRefusalLine('', 'list'),
    "Ori's song list could not be opened. Use Browse songs on Team and settings."
  );
});

test('Read song details shows while songs wait; See what to do while something is needed; nothing else', () => {
  const ask = answer => view.fillAsk(view.fillStanding(answer));
  assert.equal(ask({ state: 'offer', rows: 7 }), 'Read song details');
  assert.equal(ask({ state: 'waiting', rows: 1, last: { rows: 7, filled: 6, empty: 0, unread: 1 } }), 'Read song details');
  assert.equal(ask({ state: 'needs_owner', rows: 3, reason: 'no_model' }), 'See what to do');
  assert.equal(ask({ state: 'needs_owner', reason: 'package_update' }), 'See what to do');
  for (const answer of [{ state: 'running', rows: 7 }, { state: 'none', last: { rows: 7, filled: 7, empty: 0, unread: 0 } }, { state: 'none' }, { state: 'waiting' }, null]) {
    assert.equal(ask(answer), '', JSON.stringify(answer));
  }
});

test("Ori's question that was not shown is explained from Ori's code, never its message", () => {
  for (const code of ['tab_not_open', 'nothing_to_fill']) assert.equal(view.openRefusalLine(code, 'fill'), '', code);
  assert.equal(view.openRefusalLine('press_required', 'fill'), "Press Read song details to see Ori's question.");
  assert.equal(
    view.openRefusalLine('screen_busy', 'fill'),
    'Ori is already showing something. Close it, then press Read song details again.'
  );
  assert.match(view.openRefusalLine('not_a_home', 'fill'), /Music Production Base\.$/);
  for (const code of ['screen_not_declared', 'operation_unknown']) {
    assert.equal(
      view.openRefusalLine(code, 'fill'),
      'This Ori cannot ask from this page. Use Team and settings to read song details.'
    );
  }
  assert.equal(
    view.openRefusalLine('service_timeout', 'fill'),
    "Ori's question could not be shown (service_timeout). Use Team and settings to read song details."
  );
  // The page never words Ori's question itself.
  for (const code of ['press_required', 'screen_busy', 'operation_unknown', '']) {
    assert.doesNotMatch(view.openRefusalLine(code, 'fill'), /Allow|reads tempo|audio/);
  }
});

test('the shown line appears only when the search or place hides songs', () => {
  assert.equal(view.shownLine(3, 8), '3 of 8 songs shown.');
  assert.equal(view.shownLine(0, 1), '0 of 1 song shown.');
  assert.equal(view.shownLine(8, 8), '');
  assert.equal(view.shownLine(0, 0), '');
});
