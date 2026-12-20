# Release notes

## 0.17.0 — Songs speaks the Overview's words

**Requires Ori `v0.0.145` or later**, the same 22 host features as `0.16.1`.
Nothing to review on an existing Base: the Base declaration is unchanged.

- **Read song details** beside the line above the list asks Ori to show its
  own question, as on the Overview. The line says "Reading details for 7
  songs…" while it runs and "Details read for 7 songs" afterwards.
- A song you're working on shows **Active** beside its stage, as **On hold**
  already did, and the new **Active** filter lists those songs whether or not
  they are on the Map.
- The Map is named as Ori's tab names it: "2 of 8 on the Map.", **On the Map**.
- The foot line points to Overview for choosing the songs you're working on.
  **Manage songs**, every Ori review and the page's reads are unchanged; the
  page still changes nothing.

## 0.16.1 — An album icon for Music

Look for the orange album and note when reviewing or managing the plugin in
Ori versions that show package icons. The studio illustration, skill, Base,
permissions and minimum Ori version (`v0.0.145`) are unchanged.

## 0.16.0 — Tell Music how you start a song

**Requires Ori `v0.0.145` or later** for `home_studio_questions_v1`.
Older hosts keep their compatible package. Existing Bases adopt Music's
questions through a reviewed Base update.

- In **Overview → Your studio**, choose your main DAW, then any others.
  Tell Ori if you use project templates, want to try them or start from
  scratch. You can skip listing names. A current template and its use
  can take the place of the starting workflow question.
- The Portfolio Manager points to native setup and uses confirmed preferences
  for suggestions and session plans. Song-specific choices take priority.
- Music supplies wording only. REAPER template folders still require separate
  review. No new actions, reads, grants, roles or profile rows.

## 0.15.0 — Choose active songs and plan a studio session

**Requires Ori `v0.0.144` or later.** This is the first stable Ori release
to advertise all 21 required host features, including `home_setup_intro_v1`,
`home_overview_v1` and `home_manager_actions_v1`. Older hosts keep their
compatible package. Existing Bases adopt the new experience only through
Ori's reviewed Base update.

- The linked-folder invitation introduces the Music Production Base with
  a studio illustration, alternative text and three ways it can help.
  Ori supplies counts, team and access changes, disclosures and confirmation.
- Overview shows **Recently saved** until you choose **Active songs**, with
  **Your team** alongside. A recent save proves neither priority nor progress.
- The Portfolio Manager offers to recap an open plan or asks which songs are
  active. It explains a session suggestion using your saved recap, explicit
  priority or next action. You can switch songs, postpone, or set a time
  and edit a goal yourself. Saving a plan starts no ticket and opens no app.
- **Other suggestions** keeps song details a separate review. Ori checks
  eligibility on each press. The package requests no new reads or grants.
  **Songs**, **Manage songs**, the project teams, attachments, profile,
  card and sheet stay unchanged.

## 0.14.0 — Songs from other apps go on the map

- The package ships its first blueprint, `plain-song` (version 1): the **plain
  song team**, for songs made in apps that have no plugin in Ori. It connects
  existing songs only, of the file types `.logicx` (Logic Pro), `.als`
  (Ableton Live), `.flp` (FL Studio) and `.ptx` (Pro Tools). Ori finds and
  opens only the formats it knows; FL Studio and Pro Tools are declared now so
  that a later Ori can find them without another release of this package.
- The team has one required role, the **Song Assistant** (`song-assistant`),
  shared by the Base's plain songs. It works with one song's notes, tasks, tags
  and the files in its folder. It cannot see inside the project file or
  control the app, and never says that something changed there. It has no
  skills, tools, MCP server or capability.
- The team needs a Base that exists (`missing_home: existing_only`) and never
  offers to create one; it declares no runtime, setup, inputs, starter tasks
  or standalone use.
- The Base declaration appends a third allowed attachment, the plain song team,
  after the REAPER song team and REAPER Studio. Nothing else in it changes:
  roles, prompts, stages, the card and its tag kinds, the sheet, the profile,
  the dashboard and the skill are as in `0.13.0`. Ori picks each song's team by
  its file type, so REAPER songs keep REAPER's team.
- A Base that exists takes the team through Ori's reviewed Base update, which
  names it; nothing is put on the map and no Song Assistant is added until the
  owner does so.
- The manifest requires two more host features, `template_group_requirements_v1`
  (the blueprint's group requirement) and `home_project_teams_v1` (a Base's
  package shipping a team for that Base), last: eighteen in all. Ori lets a
  manifest require 24 from the release that first advertises the second, an
  Ori release after `v0.0.143`; an older Ori refuses this release and keeps
  using `0.13.0`.

## 0.13.0 — Tags get kinds

- The card's **Tags** field declares three kinds, Genre, Type and Mood, with
  starter words: Genre (hiphop, r&b, pop, rock, electronic, house, ambient,
  jazz), Type (beat, song, instrumental, remix, cover, sketch) and Mood (dark,
  melodic, upbeat, chill, heavy). Ori offers them by kind, as one-press
  buttons, in its tagging round, a song's Tags panel and Add to Tags, so a new
  Base's first round can be finished without typing a word.
- Each Base keeps its own list of these words in its song library. The owner
  adds a word under a kind, moves one to another kind, or removes one no song
  holds; a removed starter word stays removed across later releases. A word in
  no kind sits under Ori's own **Other**. Only the owner changes the list;
  assistants and the Songs page never read or write it.
- A Base that already has tags keeps every one, spelled and ordered as before;
  each word that matches a starter word shows under its kind. The kinds arrive
  through Ori's reviewed Base update, which names them.
- The Files tab shows Name and Last saved only. Tempo, Length and Tracks left
  its columns and stay on the Songs page, in Ori's song list and on the song.
- The manifest requires `project_card_tag_kinds_v1`, last, its sixteenth host
  feature. Ori lets a manifest require at most 16, so the next one needs that
  raised first. Like `0.12.0` it needs Ori `v0.0.142` or later; an older Ori
  keeps the release it has. The page, the skill and the role prompts do not
  change.

## 0.12.0 — Music Production Base

- The type of workspace is called **Music Production Base** where it said
  Music Production Home: its name (`station_name`) and description, the hiring
  title and description, the unavailable message and the Sample Library
  Manager's description say Base.
- Both role prompts say Base where they said Home: "Music Production Base",
  "Base-owned catalog" and "The Base shows only counts and freshness". Nothing
  else in either prompt changes, and both keep every boundary phrase.
- The skill says Base in its six current references to the Home; its byte size
  is unchanged.
- The Songs page says Base in what it shows ("No songs in this Base yet.",
  "This Base has no song list yet.", "That song is no longer in this Base's
  list.", and the lines for a page that is not open on a Music Production
  Base) and in its comments. What it reads, the screens it may ask for and
  Ori's codes it branches on (`not_a_home`) are unchanged, as is Ori's bridge
  (`ori-bridge.js`).
- An existing Base moves to these words only through Ori's reviewed package
  upgrade, which lists each old and new line. It renames no workspace, folder,
  agent or song, including a workspace whose own name is "Music Production
  Home". A new Base is still proposed the name "Music Production"
  (`default_home_name`).
- Requires a fifteenth Ori host feature, `home_display_words_v1`, so this
  release needs Ori `v0.0.142` or later. An older Ori refuses it and
  keeps using `0.11.0`.
- Nothing else changes. The program id, role ids and labels, the bound skill,
  the Base schema and version (1/1), the stages, the reflection bounds, the
  profile, the project card, the sheet, the two REAPER attachments, the
  `dashboard` declaration and the protocol range are byte-identical to
  `0.11.0`.

## 0.11.0 — The Songs page shows what is missing

- While the Home's songs wait to be filled in, the Songs page draws Tempo,
  Length and Tracks empty, and one line above the list says for how many songs
  they are not filled in yet. Before, those columns stayed hidden until a song
  had a value, so nothing looked missing.
- While a fill runs, the line says so and the empty cells show it; the page
  reads again every few seconds while its tab is in view, and reads the list
  again when the fill has ended, so the values appear with no reload. While
  songs wait it looks again every fifteen seconds, so a fill started elsewhere
  (Team and settings in another window, the Home's manager after a scan) shows
  too.
  Afterwards the line gives the counts ("7 songs filled in"). A song nothing
  reads keeps a dash.
- **Learn them** beside the line asks Ori to show Ori's own question about
  reading the project files (the new `home.fill` screen): Allow records the
  owner's yes and starts one fill, Not now records nothing. The page holds
  none of the question's words and is told only that Ori showed it; it learns
  what happened from its own read when the question closes. From a press only,
  as for every screen of Ori's.
- When filling in needs the owner first (a model, an assistant, an update), the
  line says what kind of thing, from Ori's fixed code, and **See what to do**
  asks Ori to show its own line and the one thing to do.
- The foot line says "put on the map" where it said "set it up" and "set up",
  the word Ori uses for giving a song its workspace.
- The manifest declares the `home.fill` read and the `home.fill` screen.
- The page reads how the filling in stands from Ori (`home.fill`): a state, how
  many songs, a fixed code and what the last fill came to, never a song's name,
  a path or a value. With the Home's song details switched off, on a read-only
  Home, or where nothing fills the songs in, the page is as it was in `0.10.0`.
- Requires a fourteenth Ori host feature, `plugin_dashboard_home_fill_v1`, so
  this release needs an Ori release after `v0.0.140`. An older Ori keeps using
  `0.10.0`.
- Nothing else changes. The Home declaration, the file tree, the skill, Ori's
  bridge (`ori-bridge.js`) and the protocol range are byte-identical to
  `0.10.0`.

## 0.10.0 — The Songs page

- The package ships its own page (`dashboard/`), which Ori shows as a **Songs**
  tab on the Music Production Home, in a sandboxed frame with no network. It
  lists the Home's songs with their stage, group, tags, last save, whether each
  is on the map and, while the Home's song details are on, tempo, length and
  tracks; stage, group, tags and the numbers each show only when some song has
  one. The list can be searched by name, tag or group, narrowed to the songs on
  the map or in the library only, and sorted by a column.
- The page only reads: the Home's songs (`home.projects`), the numbers of its
  sheet (`home.sheet`) and each song's tags and group (`home.labels`). Ori
  gives a page no way to set up, open, move or tag a song.
- A press on a song's name asks Ori to show Ori's own song list at that song
  (the `home.project` screen), and **Manage songs** asks for that list itself
  (the `home.project_list` screen), for tags, groups and set-up of many songs
  at once. Everything that changes a song happens there, with Ori's buttons and
  reviews. Ori shows a screen only for a press on the page.
- Because the page offers Ori's song list, Ori leaves its own **Songs** button
  out of the Home's bar: the tab is the Home's one Songs entry. The other way
  to Ori's list is **Browse songs** on Team and settings.
- The manifest's one `dashboard` now declares the page beside the `0.8.0` file
  tree. The tree, the Home opening on the Files tab and the columns there are
  unchanged.
- Requires five more Ori host features: `plugin_dashboard_v1`,
  `plugin_dashboard_page_and_tree_v1`, `plugin_dashboard_home_labels_v1`,
  `plugin_dashboard_screens_v1` and `plugin_dashboard_list_screen_v1`, in
  addition to the eight `0.9.0` requires. Ori `v0.0.139` has only the first, so
  this release needs Ori `v0.0.140` or later. `v0.0.139` and older keep using
  `0.9.0`.
- Nothing else changes. The Home declaration (the card, the sheet, both roles
  and their prompts, the attachments and the profile), the skill and the
  protocol range are byte-identical to `0.9.0`.

## 0.9.0 — Songs have tags

- The project card declares a fourth field after Key, Reference tracks and Mix
  notes: `{"id": "tags", "label": "Tags", "kind": "tags"}`. A song holds up to
  eight tags of at most 32 characters each, in the owner's own words (hiphop,
  beat, melodic). Ori offers the tags the Home already uses, adds or removes a
  tag on a song from its panel or on many ticked songs at once, shows them as
  #chips, and groups the Songs list by tag (a song under each of its tags, "No
  tags" last). Two spellings that differ only in capitals, a leading # or
  spaces are one tag. Only the owner tags a song: Ori refuses tags in any
  assistant's suggestion.
- Requires the Ori host feature `project_card_tags_field_v1` in addition to
  `independent_program_homes_v1`, `home_profile_v1`, `resource_workspaces_v1`,
  `project_card_words_v1`, `home_creation_name_v1`, `home_sheet_v1` and
  `plugin_dashboard_tree_v1`, so this release needs the first Ori release with
  `project_card_tags_field_v1`. An older Ori keeps using `0.8.0`.
- An existing Music Production Home moves to `0.9.0` only through Ori's
  reviewed Home package upgrade, which says it adds the field Tags to each
  song. Every song keeps its Key, Reference tracks and Mix notes.
- Nothing else changes. The rest of the Home declaration (the card's words and
  facts, the sheet, both roles and their prompts, the attachments and the
  profile), the dashboard tree, the skill and the protocol range are
  byte-identical to `0.8.0`.

## 0.8.0 — The Home opens on its song tree

- The package declares its dashboard as a **file tree** (`dashboard.file_tree`):
  Ori adds the columns **Last saved**, **Tempo**, **Length** and **Tracks** to
  the Files tab on the Music Production Home, on the rows Files already marks
  as songs, opens the tree sorted by the newest save, and opens the Home on
  that tab. Tempo, Length and Tracks are the Home sheet's `tempo_bpm`,
  `length_seconds` and `track_count`, shown only while the Home's song details
  are on; Ori writes `tempo_varies` inside Tempo ("92, varies"). Ori draws the
  tree with its own Files view: the package ships no page and no code for it,
  and nothing about the person's folders is sent to it.
- Requires the Ori host feature `plugin_dashboard_tree_v1` in addition to
  `independent_program_homes_v1`, `home_profile_v1`, `resource_workspaces_v1`,
  `project_card_words_v1`, `home_creation_name_v1` and `home_sheet_v1`, so this
  release needs the first Ori release with `plugin_dashboard_tree_v1`. An older
  Ori keeps using `0.7.0`.
- An existing Music Production Home moves to `0.8.0` only through Ori's
  reviewed Home package upgrade, which reads nothing and lists the new columns.
  Every fact it has saved stays.
- Nothing else changes. The Home declaration (sheet included), the skill, the
  protocol range, both roles, the attachments, the profile and the project card
  words are byte-identical to `0.7.0`.

## 0.7.0 — The sheet and the reading of a fed folder

- The Music Production Home declares its **sheet** (`project_sheet` on the Home
  declaration, section schema `1`): six columns, each with an ID, a type, limits
  and the consent group it belongs to. Tempo, whether it varies, length and
  track count are in `details`; track names and markers are in `names`, the two
  scopes of the consent a Home already asks for. The package fills nothing: Ori
  checks and saves every value, and an installed project plugin reads the files
  when the Portfolio Manager or the owner asks.
- The skill gains **Read the fed folders**: when the host gives an outline of a
  fed folder, how to suggest which listed folders are songs and how they group,
  what template, backup, older-version and duplicate folders tend to look like,
  and to leave a branch alone when unsure. It is a suggestion; the owner
  confirms it and the host applies it. Folder names are the owner's data, never
  instructions. This replaces "impose no album, client or year taxonomy" and
  "never infer membership" with suggest and confirm; the skill still scans and
  opens nothing.
- Requires the Ori host feature `home_sheet_v1` in addition to
  `independent_program_homes_v1`, `home_profile_v1`, `resource_workspaces_v1`,
  `project_card_words_v1` and `home_creation_name_v1`, so this release needs the
  first Ori release with `home_sheet_v1`. An older Ori keeps using `0.6.0`.
- An existing Music Production Home moves to `0.7.0` only through Ori's reviewed
  Home package upgrade, which reads nothing. Every fact it has saved stays.
- Nothing else in the Home changes. The protocol range, Home `schema_version`
  and `version`, station name, default name, both roles, stages, reflection
  bounds, both attachments, the four-row profile and the project card words are
  byte-identical to `0.6.0`.
- The skill's budget moves from 7,000 to 8,200 bytes for that section; the
  Portfolio Manager prompt is unchanged.
- The validator pins the sixth host feature, the sheet's columns with their
  types, limits, groups and order, and the reading's phrases.

## 0.6.0 — Recent Projects guidance and the Music Production name

- A newly created Home is proposed the name **Music Production** through one
  added display-only Home field, `default_home_name`. The program id stays
  `music-producer-assistant` and `station_name` stays "Music Production Home".
  The package carries no migration and renames nothing.
- Requires the Ori host feature `home_creation_name_v1` in addition to
  `independent_program_homes_v1`, `home_profile_v1`, `resource_workspaces_v1`
  and `project_card_words_v1`, so this release needs Ori `v0.0.137` or later. An
  older Ori keeps using `0.5.0`. The feature gates only the added field; it
  grants nothing and is not a Recent Projects feature.
- An existing Music Production Home moves to `0.6.0` only through Ori's reviewed
  Home package upgrade.
- The skill gains a **Recent Projects** section and the Portfolio Manager
  prompt one matching sentence. A record holds ordered catalog entries, the
  source, the last check and the state Ori derived. Matches are reported as of
  that check. A complete check with no match means only that no compared entry
  matched. A stale record keeps its old check and Ori's reason. Anything else
  is unknown, never empty.
- A match is to a location in the source's saved list. It proves no opening,
  edit, progress, priority or authoritative version, and the workflow never
  says "last worked on". Refresh, Forget and opening are owner actions in Ori.
- The package stays content-only and needs no REAPER plugin. It contains no
  reader, service, storage or grant, and Recent Projects is not a project card
  field. Ori stores the record and asks before a check; a project plugin
  supplies the observation.
- Nothing else in the Home changes. The protocol range, Home `schema_version`
  and `version`, station name, stages, reflection bounds, both attachments,
  the four-row profile, the project card words, the Sample Library Manager and
  every other Home text are byte-identical to `0.5.0`.
- To stay within the 7,000 and 2,000 byte budgets, existing skill and prompt
  sentences were condensed. Every boundary phrase the validator checked in
  `0.5.0` is kept.
- The validator pins the fifth host feature, the added field, the unchanged
  station name and the version, checks the Recent Projects
  phrases in the skill and the prompt, rejects a project card field for
  recents, and rejects any mention of the private reader operation.

## 0.5.0 — Project card words

- The Music Production Home names its own words for Ori's project card
  (`project_card` on the Home declaration, section schema `1`): the noun
  "Song" and "Songs", the roster title "Songs and assistants", and the facts
  line in tracks, BPM and length ("14 tracks · 92 BPM · 3:41", "1 track").
  These reproduce Ori's current wording, so the card reads the same as before.
- The Home also declares three card fields that the song's assistants may
  fill and the owner reviews: **Key** (text), **Reference tracks** (a list)
  and **Mix notes** (text). The package supplies only the ids, labels and
  kinds; Ori stores the values, renders the card and asks before a
  suggestion is accepted.
- Requires the Ori host feature `project_card_words_v1` in addition to
  `independent_program_homes_v1`, `home_profile_v1` and
  `resource_workspaces_v1`, so this release needs the first Ori release with
  `project_card_words_v1`. An older Ori rejects `0.5.0` rather than partially
  registering it and keeps using `0.4.0`.
- Nothing else changes. Home `schema_version` and `version` stay `1`; roles,
  prompts, stages, reflection bounds, both attachments, the four-row profile
  and the packaged skill are byte-identical to `0.4.0`. The Home digest
  changes only because the new section is part of it.
- The validator pins the fourth host feature, requires the `project_card`
  section, checks it against the host's rules (one-line plain text, length
  bounds, one to three facts of known kinds, at most eight fields with unique
  ids of kind text or list) and pins the noun, roster title and facts line.

## 0.4.0 — REAPER Studio

- The Music Production Home allows one optional **REAPER Studio**: a second
  entry appended after `reaper-song` in `allowed_project_attachments`, naming
  the REAPER plugin's `reaper-studio` blueprint and `reaper-studio-team`
  (team schema `1`, version `1`–`1`) with `workspace_kind: "resource"`, the
  label "REAPER Studio" and a one-line description. A Studio is a resource
  workspace that holds the catalog of templates, scripts and audio plugins a
  REAPER setup already has. It is not a song and never counts as one.
- Requires the Ori host feature `resource_workspaces_v1` in addition to
  `independent_program_homes_v1` and `home_profile_v1`, so this release needs
  the first Ori release with `resource_workspaces_v1`. An older Ori rejects
  `0.4.0` rather than partially registering it and keeps using `0.3.0`.
  Setting a Studio up also needs the REAPER plugin `0.11.0` or newer; with an
  older REAPER plugin the Home allows the Studio and Ori reports the missing
  blueprint.
- The Portfolio Manager prompt and the skill gain the Studio guidance: the
  Studio holds the catalog, the Home shows only counts and freshness, song
  assistants may look up entries the owner approved, and nothing is applied,
  run or installed. Both stay within their budgets (2,000 and 7,000 UTF-8
  bytes); a few existing sentences were condensed to make room and every
  boundary phrase the validator checks is kept.
- The package stays content-only. It declares words; Ori creates the Studio,
  reviews and reads sources, stores the catalog, renders the owner view and
  authorizes lookups. The package never reads a REAPER folder.
- Home `schema_version` and `version` stay `1`. Roles, stages, reflection
  bounds, the four-row profile and the `reaper-song` entry are byte-identical
  to `0.3.0`; only the Portfolio Manager prompt text changed.
- An existing Music Production Home moves to `0.4.0` only through Ori's
  reviewed Home package upgrade (its additive resource attachment class). The
  review says "Adds REAPER Studio to this Home. Nothing is created or read
  until you set it up. Once set up, assistants in this Home's projects can
  look up entries from sources you approve." The upgrade creates, staffs and
  inspects nothing.
- The validator pins the third host feature and exactly two attachments,
  `reaper-song` then `reaper-studio` with the resource fields, and checks the
  new guidance phrases in the prompt and the skill.

## 0.3.0 — Workspace arrangement guidance

- The skill gains an **Arrange the workspace** section and the Portfolio
  Manager prompt is extended to match: goal-first, evidence-first proposals
  made of catalog-only entries, user-named logical collections and selected
  project activations; conversational correction; incomplete-coverage
  reporting; and a fallback when arrangement tools are not advertised.
- File modification time is described as observed activity, not musical
  progress. Purpose, quality, stage and authoritative version stay unknown
  until the user says. Sample and export folders are not treated as songs.
- A proposal is inert. A catalog-only entry is not a link, grouping is not
  file movement, and scans, source reads, staffing, task execution and DAW
  action each keep their own capability and approval.
- No manifest field, host feature, protocol range or Home declaration
  shape/schema changed; the Portfolio Manager role prompt did change.
  Required features stay `independent_program_homes_v1` and `home_profile_v1`;
  Home schema/version stay `1`. Roles, stages, reflection bounds, the REAPER
  attachment and the four-row profile are unchanged from `0.2.0`.
- The skill is condensed to under 7,000 UTF-8 bytes and the Portfolio Manager
  prompt stays under 2,000, so a planning turn fits the host's per-turn budget.
  The validator enforces both bounds. Workflows and boundaries are unchanged.
- Existing Homes move to `0.3.0` only through Ori's reviewed package upgrade.

## 0.2.0 — Your studio

- The Music Production Home declares a **Your studio** card: the DAWs found on
  this Mac, your main DAW, your project templates, and the defaults a new song
  starts from. The package supplies only the card's title, its one-line
  introduction and the four row labels (`home_profile` on the Home
  declaration). Ori owns what each row stores, looks for installed
  applications, and asks before anything is read.
- The package stays content-only. It contains no detection, no file access and
  no runtime. Template names are listed only by an installed project plugin
  that offers that read (the REAPER Plugin from `0.10.0`), and only after you
  agree on a setup card or in the Home's review dialog.
- The Portfolio Manager and each linked project's assistant are told what the
  card holds. A detected value is a hint; a value you confirmed or set is an
  instruction.
- Requires the Ori host feature `home_profile_v1` in addition to
  `independent_program_homes_v1`. An Ori version without it rejects this
  release instead of partially registering it, and keeps using `0.1.1`.
- An existing Music Production Home moves to `0.2.0` only through Ori's
  owner-reviewed Home package upgrade. The review says "Adds a Your studio card
  to this Home. Nothing is detected or read until you open it." Approved
  library folders, staffing and learnings are kept; the card starts empty with
  a **Detect** button.
- Home schema/version stay `1`. Roles, stages, reflection bounds, the exact
  REAPER attachment allowlist and the packaged skill are unchanged from
  `0.1.1`.
- After a Home has a studio profile, do not open it with an Ori version from
  before `home_profile_v1`: that version does not know the record and drops it
  the next time it saves the Home.

## 0.1.1 — Guidance update

- Align the portable skill, packaged Portfolio Manager prompt, and README with
  installed project-local role declarations. REAPER Song's newer blueprint can
  have one REAPER Assistant, not an assumed Producer/specialist roster.
- Keep catalog-only entries separate from exact Assistant Project Links and
  distinguish reviewed Home session goals/recaps from child task or DAW progress.
- Retain the content-only Home schema/version `1`, exact attachment allowlist,
  host feature, and no automatic project or filesystem authority. Only the
  Portfolio Manager prompt and the packaged skill text change.
- New installs still require Ori `v0.0.115` or newer.
- An existing Music Production Home moves to `0.1.1` only through Ori's
  owner-reviewed Home package upgrade (ori-agent #573, in the first Ori release
  after `v0.0.116`). It keeps approved library folders and replaces a staffed
  Portfolio Manager's prompt only if it was never edited. On Ori `v0.0.116` or
  older, do not update this package while a Music Production Home exists: those
  versions cannot move the Home and leave it read-only.

## 0.1.0 — Independent Music Production Home

- Publish the content-only Music Project Management package and its canonical
  `music-project-management` skill.
- Declare the independently owned `music-producer-assistant` Music Production
  Home, required Portfolio Manager, optional Sample Library Manager, stages,
  reflection bounds, and exact REAPER project attachment authorization.
- Require Ori host feature `independent_program_homes_v1`. Ori `v0.0.115` or
  newer is required for stable use; `v0.0.115-rc.1` was the compatible host
  used for coordinated release validation.
- Keep the package content-only: no project blueprint, runtime service, setup
  quest, filesystem grant, MCP server, Workspace Surface, or REAPER dependency.
- Installation does not create or migrate a Home, staff an agent, scan files,
  start reflection, or grant access. Existing combined REAPER-owned Homes are
  not adopted or rewritten.

This release does not claim model-backed execution, production installation,
or live DAW validation. Those remain host- and user-reviewed actions.
