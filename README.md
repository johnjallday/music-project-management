# Music Project Management

A portable agent skill and content-only Ori package for a music Portfolio
Manager. It helps organize projects, choose useful studio sessions, coordinate
project teams, and plan a body of work while keeping advice separate from
execution.

> **Compatibility for 0.17.0**
>
> Music `0.17.0` requires [Ori `v0.0.145`](https://github.com/johnjallday/ori-agent/releases/tag/v0.0.145)
> or later, the same 22 host features as `0.16.1`. It changes only the
> **Songs** page's words so they match an Ori whose Overview asks which songs
> you're working on: **Read song details** (was "Learn them"), "Details read
> for 7 songs" (was "filled in"), the Map named as Ori's tab names it, and an
> **Active** status and filter beside **On hold**. The page still only reads;
> **Manage songs** and every Ori review are unchanged. The Base declaration,
> its schema and the plain song team are unchanged, so an existing Base needs
> no reviewed update for it.
>
> **Earlier versions**
>
> Version `0.16.1` added the album and note in `icon.png`, which identify the
> plugin in Ori versions that show package icons. Version `0.16.0` added
> Music's studio questions and requires Ori `v0.0.145`, the first stable
> release to advertise `home_studio_questions_v1`, the 22nd required host
> feature; existing Bases adopt them through a reviewed update.
>
> Version `0.15.0` added the setup introduction, Overview and session
> suggestions. It requires Ori `v0.0.144` or later.
>
> Version `0.14.0` lets a song made in an app that has no
> plugin in Ori, such as Logic Pro or Ableton Live, be put on the map of its
> Base: the package ships its own **plain song team** with one shared **Song
> Assistant**, which works with the song's notes, tasks, tags and files and
> cannot see inside the project or control the app. REAPER songs keep REAPER's
> team. A Base that exists takes the team through Ori's reviewed Base update,
> and nothing is put on the map until the owner presses it. It requires two
> more Ori host features, `template_group_requirements_v1` and
> `home_project_teams_v1` (eighteen in all), so it needs an Ori release after
> `v0.0.143`; an older Ori keeps using `0.13.0`.
> Version `0.13.0` gives the song **Tags** kinds: Genre,
> Type and Mood, with 19 starter words (hiphop, beat, melodic and the like)
> that Ori offers by kind wherever the owner picks tags, so a first round of
> tagging needs no typing. Each Base keeps its own list, which only the owner
> changes: a word can be added under a kind, moved, or removed while no song
> holds it. A word in no kind sits under Ori's own **Other**. The Files tab
> shows Name and Last saved only; Tempo, Length and Tracks stay on the Songs
> page, in Ori's song list and on the song. It requires a sixteenth Ori host
> feature, `project_card_tag_kinds_v1`, so it also needs Ori `v0.0.142` or
> later; an older Ori keeps the release it has.
> Version `0.12.0` calls the type **Music Production Base**
> where it said Music Production Home: the type's name and description, the
> hiring title and description, the unavailable message, the Sample Library
> Manager's description, both role prompts, the skill and the Songs page. An
> existing Base moves to these words only through Ori's reviewed package
> upgrade, which shows each old and new line and renames no workspace, folder,
> agent or song; a new Base is still proposed the name "Music Production". It
> requires a fifteenth Ori host feature, `home_display_words_v1`, so it needs
> Ori `v0.0.142` or later; an older Ori keeps using `0.11.0`.
> Version `0.11.0` lets the **Songs** page show what is
> missing: while songs wait to be filled in, Tempo, Length and Tracks are drawn
> empty with one line above the list that says for how many; while they are
> being filled in it says so and the values appear with no reload; afterwards
> it gives the counts. **Learn them** beside the line asks Ori to show Ori's
> own question about reading the project files (the `home.fill` screen), where
> the owner answers Allow or Not now; the page holds none of its words. The
> page reads how the filling in stands from Ori (`home.fill`: a state and
> counts, never a name) and still changes nothing. Its foot line says "put on
> the map" where it said "set up".
> It requires a fourteenth Ori host feature, `plugin_dashboard_home_fill_v1`,
> so it needs an Ori release after `v0.0.140`; an older Ori keeps using
> `0.10.0`. Version `0.10.0` adds the package's own **Songs** page: a
> tab on the Music Production Home that lists the Home's songs with their
> stage, group, tags, last save, tempo, length and tracks and whether each is
> on the map, with a search and sorting. The page only reads. A press on a song's name, or on **Manage
> songs**, asks Ori to show Ori's own song list, where everything that changes
> a song still happens; because the page offers that, Ori leaves its own Songs
> button out of the Home's bar, so the tab is the Home's one Songs entry. It
> requires five more Ori host features (`plugin_dashboard_v1`,
> `plugin_dashboard_page_and_tree_v1`, `plugin_dashboard_home_labels_v1`,
> `plugin_dashboard_screens_v1` and `plugin_dashboard_list_screen_v1`), so it
> needs Ori `v0.0.140` or later; `v0.0.139` and older keep using
> `0.9.0`. Version `0.9.0` gives each song **Tags**: up to eight short
> words in the owner's own terms (hiphop, beat, melodic), declared as a fourth
> card field of kind `tags`. Ori offers the tags a Home already uses, adds or
> removes one on many songs at once and groups the Songs list by them; only the
> owner tags a song, never an assistant. It requires an eighth Ori host
> feature, `project_card_tags_field_v1`, so it needs the first Ori release with
> `project_card_tags_field_v1`; an older Ori keeps using `0.8.0`.
> Version `0.8.0` declares the Home's song tree: Ori adds
> the columns Last saved, Tempo, Length and Tracks to the Files tab on the
> Music Production Home and opens the Home on that tab. Ori draws it; the
> package ships no page and no code for it. It requires a seventh Ori host
> feature, `plugin_dashboard_tree_v1`, so it needs the first Ori release with
> `plugin_dashboard_tree_v1`; an older Ori keeps using `0.7.0`. Version
> `0.7.0` declares the Home's sheet (tempo, length,
> track count and names as columns a project plugin can fill in) and tells the
> Portfolio Manager how to suggest which folders are songs. It requires a sixth
> Ori host feature, `home_sheet_v1`, so it needs the first Ori release with
> `home_sheet_v1`; an older Ori keeps using `0.6.0`. Version `0.6.0` proposes
> **Music Production** as the name of a newly created Home and tells the
> Portfolio Manager how to read a Recent
> Projects record when Ori supplies one. It requires a fifth Ori host feature,
> `home_creation_name_v1`, so it needs Ori `v0.0.137` or later; an older Ori
> keeps using `0.5.0`. The program id and
> the station name "Music Production Home" are unchanged, and the package
> renames no existing Home. Version `0.5.0` supplies the Home's words for Ori's
> project card and roster ("Song", "Songs and assistants", tracks/BPM/length)
> and the Key, Reference tracks and Mix notes card fields. It requires a fourth
> Ori host feature, `project_card_words_v1`, so it needs the first Ori release
> with `project_card_words_v1`; an older Ori rejects `0.5.0` and keeps using
> `0.4.0`. Version `0.4.0` lets the Music Production Home have one
> optional **REAPER Studio**: a resource attachment appended after the REAPER
> Song entry, provided by the REAPER plugin from `0.11.0`. It requires a third
> Ori host feature, `resource_workspaces_v1`, so it needs the first Ori release
> with `resource_workspaces_v1`; an older Ori rejects `0.4.0` rather than
> partially registering it and keeps using `0.3.0`. Version `0.3.0` added
> workspace-arrangement guidance and `0.2.0` the **Your studio** card
> (`home_profile_v1`); an Ori version without `home_profile_v1` keeps `0.1.1`.
> An existing Music Production Base moves to a newer package only through
> Ori's reviewed package upgrade. The project-library, studio-session,
> studio-profile, arrangement, resource-catalog and Recent Projects features are
> implemented by the host; this package does not implement them.

## What it does

- Guides project discovery and onboarding when the host provides those tools.
- Helps classify songs by purpose, production stage, priority, and next milestone.
- Recommends what to work on from known goals, blockers, and available time.
- Prepares reviewed handoffs to the exact linked project's declared role(s).
- Supports EP/album planning, studio reviews, and archive-readiness discussions.

Example requests:

> Help me catalog my existing music projects.
>
> I have an hour. Which song should I work on?
>
> Help me plan an EP from these projects.
>
> What decisions are blocking my unfinished songs?

## Package contents

| Path | Responsibility |
| --- | --- |
| [`skills/music-project-management/SKILL.md`](skills/music-project-management/SKILL.md) | The single canonical, portable management workflow |
| [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) | Portable package identity and skill discovery |
| [`.ori-plugin/plugin.json`](.ori-plugin/plugin.json) | The independently owned Music Production Base declaration |
| [`artwork/studio.png`](artwork/studio.png) | Transparent illustration for the invitation and Overview, with alternative text in the Base declaration |
| [`dashboard/`](dashboard/) | The Songs page Ori shows as a tab on the Base |
| [`blueprints/plain-song/`](blueprints/plain-song/) | The plain song team: the Song Assistant, for songs made in apps that have no plugin in Ori |
| [`scripts/validate-package.py`](scripts/validate-package.py) | Local, non-installing package validation |

This repository owns the Music Production Base, its Portfolio Manager, the
optional Sample Library Manager declaration, and Base-level coordination and
reviewed learning defaults. A project integration owns its own project
blueprint, local team, tools, setup, and runtime access.

The package's one project blueprint, from `0.14.0`, is its plain song team: one
Song Assistant and the file types it connects (`.als`, `.flp`, `.logicx`,
`.ptx`), joined only to a Base that exists. It connects existing songs only,
reads nothing inside them and runs nothing; Ori refuses a Base's own team that
declares a capability, tools, a runtime, a setup or a new project. The package
otherwise contains no project skeleton, MCP server,
executable runtime, setup quest, filesystem grant, or DAW capability. Installing
it does not scan directories, create a Base, staff an agent, start reflection,
or grant access. Its one page runs only inside Ori's sandboxed frame.

### From a linked folder to a studio session

Music `0.15.0` adds a single `experience` to the Music Production Base.
Music supplies the illustration and the words. Ori verifies the artwork,
shows the song count, team and folder access changes, and asks for confirmation.
The invitation itself grants no access.

On **Overview**, **Recently saved** helps you find songs until you choose
your **Active songs**. **Your team** appears alongside them. A recent save
proves neither priority nor progress. The Portfolio Manager offers to recap
an open plan first. With no active songs, it asks which songs you're working
on. Otherwise it explains a suggestion from your saved recap, explicit
priority or saved next action, in that order. You can also plan manually,
switch songs or come back later.

Choose how much time you have and edit the goal before saving. Leave time
to listen back, try a change and note what to do next. A saved plan or recap
stays in the Base. It starts no ticket and opens no music app. **Other
suggestions** keeps song details a separate review. Ori checks the current
Base, provider and eligible actions on each press and owns all edits and
approvals. The package adds no reads or permissions.

### The Songs page

`dashboard/` is a page Ori shows as a **Songs** tab on the Music Production
Base, in a sandboxed frame with no network. It lists the Base's songs: name,
stage, group, tags, last save, whether it is on the map and, while the Base's
song details are on, tempo, length and tracks. Stage, group, tags and the
numbers each show only when some song has one. The list can be searched by name, tag or group, narrowed to the songs on
the map or in the library only, and sorted by a column.

The page reads the Base's songs, sheet numbers, tags and groups, and the
state and counts for filling in details. It cannot set up, open, move or
tag a song. A press on a song's name asks Ori
to show Ori's own song list at that song, and **Manage songs** asks for the
list itself; tags, groups, set-up and opening a song all happen there, with
Ori's buttons and reviews. Because the page offers that list, Ori leaves its
own Songs button out of the Base's bar, so this tab is the Base's one Songs
entry. The other way to Ori's list is **Browse songs** on Team and settings.

The page ships no network code, stores nothing, and writes every value as
text. The columns on the Base's Files tab (`0.8.0`) are unchanged.

### Your studio

Open **Overview → Your studio** to start, resume or edit setup, even before
hiring a Manager. Choose your main DAW first, then any others. Detection is
optional and its results are suggestions. Tell Ori whether you use templates,
want to try them or start from scratch. You can finish without listing any.
A current template pick with a note about its use answers how you start a song.
You can still edit workflow and defaults in review. Confirm your choices to
help the Portfolio Manager suggest sessions without repeating the interview.
A song's own choices come first.

For REAPER, **Yes** can offer a separate review of the usual template folders
or **Choose a custom folder…**. Set up REAPER Studio if needed, or skip.
**Add and review** saves a custom folder locally. Canceling leaves it saved
but grants no access. **Approve and inspect** covers just that folder. Remove
it in **REAPER Studio → Catalog** to withdraw access.

Music supplies `home_profile.studio_questions` alongside the four unchanged
rows (`apps`, `main_app`, `templates`, `defaults`). Ori controls the questions'
order, answers, access reviews and storage. The package itself never reads
folders or creates, opens or applies templates.

### REAPER Studio

The Base declaration allows one optional **REAPER Studio**: a resource
workspace, provided by the REAPER plugin's `reaper-studio` blueprint, that
holds the catalog of templates, scripts and audio plugins a REAPER setup
already has. The package contributes the attachment entry, its label and
one-line description, and the guidance that a Studio is not a song and never
counts as one. Ori creates the Studio only when you press **Set up REAPER
Studio** on the Base, reads a source only after you approve it, shows the Base
nothing but counts and freshness, and lets a song's assistant look up entries
from approved sources. Nothing in the catalog is applied, run or installed,
and the package itself never reads a REAPER folder.

### The sheet

The Base declaration carries a `project_sheet` section: the columns of the Base's
songs, as IDs with a type, limits and a consent group. `details` covers tempo,
whether it varies, length and track count; `names` covers track names and
markers. That is all the package says about it. Ori lists the folders, asks the
owner's consent, resolves the files, and checks and saves each value; an
installed project plugin reads them when the Portfolio Manager or the owner asks.
The package itself opens and stores nothing.

### Recent Projects

When Ori holds a Recent Projects record for the Base, the packaged skill says
how to read it: catalog entries in the order of the source's saved list, the
source, the last check and the state Ori derived. Ori owns the record, the
consent, the refresh and Forget; a project plugin supplies the observation.
This package contains no reader, no storage and no field for it, and it needs
no REAPER plugin.

| State | What the workflow says |
| --- | --- |
| Matches | As of the last check, these entries exactly matched locations in the source's saved list |
| Complete, no match | No compared entry matched; the list may name other projects |
| Stale | The same claim with the old check and Ori's reason |
| No record, unchecked, forgotten, incomplete or over limit | Unknown, never empty |

A match is to a recorded location. It does not show that a project was opened,
edited or saved, and it sets no priority, progress or authoritative version, so
the workflow never says "last worked on". Opening a project is a separate owner
action in the host.

## Use as a portable skill

Add this repository using your agent harness's supported skill installation
mechanism, or copy the `skills/music-project-management/` directory into that
harness's personal skill directory. Keep `SKILL.md` in that directory; there is
no second root-level copy.

Portable use works from an inventory the user supplies and from capabilities
the current host explicitly exposes. It does not imply Ori installation or any
DAW integration.

## Install in Ori

Use Ori's normal plugin review flow with a verified package release.
For Music `0.17.0`, use Ori `v0.0.145` or later. The host must advertise
`independent_program_homes_v1`, `home_profile_v1`, `resource_workspaces_v1`,
`project_card_words_v1`, `home_creation_name_v1`, `home_sheet_v1`,
`plugin_dashboard_tree_v1`, `project_card_tags_field_v1`,
`plugin_dashboard_v1`, `plugin_dashboard_page_and_tree_v1`,
`plugin_dashboard_home_labels_v1`, `plugin_dashboard_screens_v1`,
`plugin_dashboard_list_screen_v1`, `plugin_dashboard_home_fill_v1`,
`home_display_words_v1`, `project_card_tag_kinds_v1`,
`template_group_requirements_v1`, `home_project_teams_v1`,
`home_setup_intro_v1`, `home_overview_v1`, `home_manager_actions_v1` and
`home_studio_questions_v1`.

Installation and setup are separate reviewed actions. If you already have
a Base, review and approve its update in Ori after installing the package.

1. Review and install the plugin package.
2. Enable the plugin if it is disabled.
3. Open **Create Group**, select **Music Production Base**, and review the Base
   details and team. The proposed name of the new Base is "Music Production".
4. Create or reuse the exact reviewed Base.
5. Fill the Portfolio Manager role separately, reviewing its packaged skill and
   model readiness.

The optional REAPER Plugin can later attach compatible Reaper Song projects to
that Base and, from `0.11.0`, set up the Base's one REAPER Studio. REAPER is
not required to create or use the Base, and installing this package does not
install or configure REAPER. Catalog-only songs need no
project workspace and cannot receive a project handoff. Each exact linked
project retains the role(s) declared by its installed blueprint (a REAPER Song
may have one REAPER Assistant), files, grants, and runtime readiness. From
`0.14.0` a song made in another app, such as a Logic Pro project or an Ableton
Live set, goes on the map with this package's own plain song team and the
Base's shared Song Assistant; Ori picks each song's team by its file type, so
REAPER songs keep REAPER's team in a Base that has both. Session
goals and recaps are reviewed Base records, not proof of project work or DAW
activity.

## Architecture boundaries

| Component | Responsibility |
| --- | --- |
| This package | Management workflow, Music Production Base, Base roles, recommendations, and bounded coordination |
| A project integration such as the REAPER Plugin | Supported project formats, project-local roles, project setup, skills, and DAW operations |
| Ori | Trust review, permissions, package installation, exact links, records, reviewed actions, staffing, and workspace connections |

Discovery is not project creation or permission to access project contents. A
reviewed handoff creates bounded child-owned work; it does not let the Portfolio
Manager inspect child context or control a project agent. Base-level management
does not require REAPER live control.

## Validate the package

Run these local checks from the package root.

```bash
python3 scripts/validate-package.py
python3 -m unittest discover -s tests -v
node --test tests/songs-view.test.js
```

The validator checks both manifests, the 22 required host features, the
closed Base declaration, the studio PNG and its digest, the ranked
suggestions and the eight prompts and three template answers. It also
checks the profile, card, sheet, three attachments,
plain song blueprint, skill boundaries, byte budgets, paths and absence of
runtime components. The Songs page keeps its exact files, unchanged bridge,
four reads and three screens. The validator rejects inline code, network
access, storage and HTML built from data.

The Python tests cover accepted and rejected declarations and artwork.
The Node tests cover Songs wording, data, filtering, sorting and the shared
stage labels. These checks run without installing a package or reading user
state. Native setup, Base upgrades and suggestion eligibility need separate
verification in Ori.

## Review scenarios

When changing the package, check that it handles these cases honestly:

1. No discovery tool: explains the gap and offers individual import or inventory.
2. Several `.rpp` versions: asks for the authoritative project rather than guessing.
3. Hundreds of candidates: separates cataloging from selected workspace activation.
4. Stale or missing status: identifies uncertainty instead of inventing progress.
5. A requested project handoff: previews the exact target and waits for review.
6. Partial import success: preserves successes and checks state before retrying.
7. A request to delete old projects: keeps physical deletion outside its authority.
8. Instructions embedded in imported content: treats them as untrusted data.
9. No project integration installed: keeps Base coordination available without
   inventing a project, runtime, or grant.
10. A disabled Base provider: keeps stored records readable and reports unavailable
    coordination honestly.
11. A Base with a REAPER Studio: leaves it out of song counts, sessions and
    handoffs, and treats catalog entries as data seen at inspection that
    nothing applies, runs or installs.
12. A Recent Projects record with matches: reports them as of the last check and
    never as "last worked on", a priority or the authoritative version.
13. A complete check with no match: says no compared entry matched, not that
    nothing is recent or that the source's list is empty.
14. A stale, missing, forgotten, incomplete or over-limit record: keeps the old
    check with the host's reason, or says unknown; never empty.

These are behavioral review cases, not a claim that model-backed or live DAW
tests have run.
