# AGENTS.md

Guidance for an agent session working in this repository. It is authoritative
for what this package is, how it is validated and released, and where the
boundary with Ori lies. Standalone builders start in a worktree of this
repository. A paired Ori builder (Claude, Codex or Pi) must read this file
too; its permissions come from the Ori session (Claude's feature profile,
Codex's launch flags), not this repo's `.claude/settings.json`.

## What this repository is

`music-project-management` is a content-only Ori package and a portable agent
skill. Five files and two folders are the product:

| File | Role |
| --- | --- |
| `skills/music-project-management/SKILL.md` | The portable Portfolio Manager workflow |
| `.claude-plugin/plugin.json` | Portable identity: name, version, skill discovery |
| `.ori-plugin/plugin.json` | The Music Production Base declaration that Ori installs |
| `artwork/studio.png` | The verified studio illustration for setup and Overview (from `0.15.0`) |
| `dashboard/` | The Songs page Ori shows as a tab on the Base (from `0.10.0`) |
| `blueprints/plain-song/` | The plain song team, for songs made in apps with no plugin in Ori (from `0.14.0`) |
| `scripts/validate-package.py` | The package check. CI also runs the Python and Songs tests. |

The package ships one blueprint, the plain song team (from `0.14.0`): one
Song Assistant with no skills, the file types it connects, joined only to a
Base that exists. It runs nothing, and Ori refuses a Base's own team that
declares a capability, tools, a runtime, a setup or a new project. There is no
other blueprint, runtime, MCP server, setup quest, filesystem grant or DAW
capability, and the validator rejects every one of them. Ori
(`github.com/johnjallday/ori-agent`) is the host: it implements the project
library, studio sessions, the studio profile and every reviewed action. This
package supplies the illustration, words, roles and bounds. `AGENTS.md`, `.claude/`,
`.github/` and `tests/` are repository tooling, not package content.

## Setup, Overview and manager actions

From `0.15.0` the Base declares one `experience`. Music supplies the local
studio artwork, alternative text and benefits for setup, the panel order and
labels for Overview, and ranked suggestions with supported action IDs.
Ori verifies the artwork, shows counts, access changes and disclosures, and
asks for confirmation. It scopes Overview to the current Base and approved
provider, checks eligibility on every press and opens its own reviews or
editors. These declarations grant no access and perform no writes. Existing
Bases adopt them only through Ori's reviewed Base update.

## The Songs page

`dashboard/` is the package's own page, from `0.10.0`: `index.html`, `songs.css`, `songs.js`,
`songs-view.js` and Ori's `ori-bridge.js`, copied unchanged. Ori shows it as a
**Songs** tab on the Base, in a sandboxed frame with no network. It reads the
Base's songs (`home.projects`), the numbers of its sheet (`home.sheet`),
each song's tags and group (`home.labels`) and, from `0.11.0`, how the filling
in of tempo, length and tracks stands (`home.fill`: a state and counts, never a
name), and changes nothing itself: Ori
gives a page no way to set up, open, move or tag a song. A press on a song's
name asks Ori to show Ori's own song list at that song (the `home.project`
screen, `home.project.show`); everything that changes a song happens there,
with Ori's buttons and reviews. Ori tells the page only that the song was
found, and tells it to read again when the person closes that screen. In a
Base with no song list yet the names are plain text.

From `0.11.0`, while songs wait to be filled in, a button beside the fill line
(**Read song details** from `0.17.0`, in the words of Ori's Overview; **Learn
them** before) asks Ori to show Ori's own question about reading the project files
(the `home.fill` screen, `home.fill.show`). The page holds none of that
question's words and never answers it: Ori draws it and owns Allow and Not
now, tells the page only that it was shown, and the page learns the result
from its own `home.fill` read when it is told it is in view again.

**Manage songs** asks for that list itself (the `home.project_list` screen,
`home.project_list.show`), for tags, groups and set-up of many songs at once.
Because the page may ask for it, Ori leaves its own **Songs** button out of the
Base's bar: this tab is the Base's one Songs entry (the owner's choice,
2026-12-07). So the button must stay on the page and stay visible whenever the
Base has a song list, and the page's words must never send anyone to "the
Songs button"; the other way to Ori's list is **Browse songs** on Team and
settings.

The manifest's one `dashboard` declares the page beside the `0.8.0` file tree,
including the columns and sort order on the Base's Files tab. From `0.13.0`
the only declared column is Last saved. Tempo, Length and Tracks stay on
the Songs page.
Ori takes the pair only with `plugin_dashboard_page_and_tree_v1`,
the tags-and-groups read only with `plugin_dashboard_home_labels_v1`, a
screen only with `plugin_dashboard_screens_v1`, and the list's screen only
with `plugin_dashboard_list_screen_v1` as well.

Ori advertises those four features from `v0.0.140`, so `0.10.0` needs Ori
`v0.0.140` or later: an older Ori refuses the package
(`host_feature_unsupported`) and keeps using `0.9.0`.

- `dashboard/songs-view.js` holds what the page says (labels, joining,
  filtering, sorting, the count line, why Ori did not open a song) as pure
  functions. `node --test tests/songs-view.test.js` checks it, and CI runs it.
- `dashboard/songs.js` is the page itself: it reads, draws and listens.
- The page writes every value with `textContent`. The validator pins the
  folder's exact files, the bridge's digest, the four reads and the three
  screens, and refuses inline code, the network, storage and HTML built from
  data.
- Branch on Ori's fixed codes, never its messages. A page must ask for the
  screen from a press (a click or key handler): Ori refuses an ask on load or
  on a timer with `press_required`.

## Checkouts and worktrees

- Main checkout: `/Users/jjdev/Projects/ori/plugins/music-project-management`,
  beside the REAPER plugin's checkout and still its own repository. It is kept
  on `main`. Use it to read and to `git fetch`; never commit there.
- Work happens in its own worktree under
  `/Users/jjdev/Projects/ori/plugins/music-project-management-worktrees/<name>`,
  on a branch cut from `origin/main`:

  ```bash
  git -C /Users/jjdev/Projects/ori/plugins/music-project-management fetch origin
  git -C /Users/jjdev/Projects/ori/plugins/music-project-management worktree add \
    ../music-project-management-worktrees/<name> -b <type>/<name> origin/main
  ```

- `release-v0.1.1` is a clean candidate that Ori's harness specs stage. Leave
  it alone.
- `tasks/` is ignored. Checklists (`tasks/tasks-<feature>.md`), findings and
  evidence live there and never land in a commit.
- The Ori feature's builder (Claude, Codex or Pi) may edit **only this
  plugin's prepared feature worktree**. The approved plan must name
  `music-project-management` for paired editing, and the handoff must name
  exactly that registered path, on the matching `feature/<name>` branch, as
  the builder's verified scope. The builder's access must match too. Claude:
  the feature-local profile grants exactly that path. Codex: one `--add-dir`
  for it, with Ori as the working root and the sandbox and approval policy
  unchanged. Pi: nothing enforces the path, so the builder reports that scope
  as instruction-only. A handoff that keeps the builder to one worktree wins.
  Verify the path, branch and sole writer on resume. Never add the source
  checkout, parent directory, released candidate or installed plugin. A
  standalone builder here still edits neither Ori nor the REAPER plugin.

## Validate

```bash
python3 scripts/validate-package.py
python3 -m unittest discover -s tests -v
node --test tests/songs-view.test.js
```

The validator is non-installing and reads no user state. It pins the package version
(`PLUGIN_VERSION`), the 22 required host features, the Base's `experience`
(including the studio PNG digest and suggestion order), the `dashboard` page
and its files, the plain song team's blueprint (its two files, its one role
and the honesty phrases of its prompt, its file types, its placement and the
absence of anything it would run), the Home identity
(`music-producer-assistant`, the station name, the default name of a new Base,
exactly two roles, the stages, the reflection bounds, the three attachments
(the two REAPER ones, then the plain song team), the four-row `home_profile`
and its display-only `studio_questions`, the `project_card` words and its
four fields in order (Ori's Home upgrade accepts only fields appended at the
end), the Tags field's kinds and starter words (a later release may only append
words to a kind or a kind after the others), and the `project_sheet` columns),
the skill's frontmatter, boundary phrases and byte
budgets, path containment and the absence of runtime components. When a change needs a new value, change the
validator in the same commit; a validator that no longer matches the manifests
is a red CI on every push to `main` and every pull request.

## Versions

Bumping the package version touches all of these, in one commit:

- `.claude-plugin/plugin.json` `version`
- `.ori-plugin/plugin.json` `version`
- `scripts/validate-package.py` `PLUGIN_VERSION`
- the `README.md` compatibility note
- a new `## <version> — <title>` section at the top of `RELEASE_NOTES.md`

The Home's `schema_version` and `version` stay `1`; Ori's reviewed floor
expects Home schema `1`, so a schema change is an Ori contract change first.
The package version follows semver: a new required host feature or a changed
Home declaration is a minor bump.

## Release

The owner may dispatch `release.yml` or explicitly ask an agent (including
an authorized paired builder) to dispatch it for one version after the version
PR merges. A merge, green CI or a request to prepare a release is not approval
to publish. Use the policy on `main`, not a proposed change on a branch.

Before dispatch, verify the version PR merged into `main` and CI passed for
its current remote tip. At that SHA, check that both manifests match the
approved version. If the version or intended commit is unclear, ask the owner.
Check for an existing tag, release or queued, waiting or running release for
that version. Report any existing result or conflict instead of dispatching
again. Recheck `main` immediately before dispatch; stop if it moved.

Replace `vX.Y.Z` with the approved tag and dispatch once:

```bash
gh workflow run release.yml --repo johnjallday/music-project-management --ref main -f version=vX.Y.Z
```

The workflow runs the validator, creates the annotated tag and publishes the
deterministic archive and checksum. Agents must not create, push, move or
delete tags manually, mutate releases directly, or approve or bypass the
`release` environment on the owner's behalf. Share the run URL if approval
is pending. Report success only when the workflow succeeded, the run and
published tag both point to the verified SHA, and the downloaded archive
matches the published checksum. On failure, report the run and any partial
publication; do not retry automatically.

Updating Ori's reviewed floor (`MinimumVersion` and `FallbackCommit` in
`internal/reviewedintegration/entries.go`) is a separate, owner-approved
change in Ori after publication, never part of a plugin release.

## Contract with Ori

- `requires_host_features` in `.ori-plugin/plugin.json` must list features
  that exist as constants in Ori's `internal/plugin/surface_descriptor.go`.
  Today: `independent_program_homes_v1`, `home_profile_v1`,
  `resource_workspaces_v1`, `project_card_words_v1`, from `0.6.0`
  `home_creation_name_v1`, from `0.7.0` `home_sheet_v1`, from `0.8.0`
  `plugin_dashboard_tree_v1` (the `dashboard` file tree) and, from `0.9.0`,
  `project_card_tags_field_v1` (the card's Tags field). From `0.10.0` the
  Songs page adds `plugin_dashboard_v1` (a page),
  `plugin_dashboard_page_and_tree_v1` (a page beside a tree),
  `plugin_dashboard_home_labels_v1` (the page reads tags and groups),
  `plugin_dashboard_screens_v1` (the page asks Ori for its own song screen)
  and `plugin_dashboard_list_screen_v1` (the page asks for Ori's song list and
  takes the place of Ori's Songs button);
  the last four are first in Ori `v0.0.140`. From `0.11.0` the page's read of
  how the filling in stands adds `plugin_dashboard_home_fill_v1`, first in an
  Ori release after `v0.0.140`. From `0.12.0` the type's display words
  (station name and description, hiring words, unavailable message, role
  descriptions) say Base, which adds `home_display_words_v1`: Ori moves an
  existing Base to new display words only through its reviewed upgrade, and
  renames no workspace. First in Ori `v0.0.142`. From `0.13.0` the Tags
  field's kinds and starter words add `project_card_tag_kinds_v1`, also first
  in Ori `v0.0.142`. That was the sixteenth feature, then the bound. From
  `0.14.0` the plain song team adds `template_group_requirements_v1` (its
  blueprint's group requirement) and `home_project_teams_v1` (a Base's package
  shipping a team for that Base, and Ori picking each song's team by file
  type), first in an Ori release after `v0.0.143`, which also lets a manifest
  require up to 24. From `0.15.0` the Base adds `home_setup_intro_v1`,
  `home_overview_v1` and `home_manager_actions_v1`, in that order after the
  first 18 features. Ori `v0.0.144` is the first stable release to advertise
  all 21. From `0.16.0`, `home_studio_questions_v1` comes last, first in
  Ori `v0.0.145`. Music supplies eight prompts and three template answer
  labels; Ori owns the interview and all permissions. Existing Bases need
  a reviewed update. Older hosts keep a compatible package. Only require a new feature
  once an Ori release advertises it and name that release in the README
  compatibility note.
- `protocol` stays `{min 1, max 1}`.
- `allowed_project_attachments` names exactly the REAPER plugin's
  `reaper-song` blueprint with `reaper-song-team` v1, then its `reaper-studio`
  resource blueprint with `reaper-studio-team` v1, then, from `0.14.0`, this
  package's own `plain-song` blueprint with `plain-song-team` v1. Changing the
  first two changes the REAPER contract too. Ori's reviewed Base update accepts
  only an attachment appended last, so a later team goes after these.
- The plain song team's file types must not overlap another installed team's
  for the same Base: Ori leaves a song whose file type two teams declare
  unplaced (`provider_ambiguous`). `.rpp` stays REAPER's.
- The skill text keeps its boundary phrases (catalog-only, exact link,
  declared role, goal or recap) because the validator and Ori's harness specs
  look for them.

When a feature spans repositories, the Ori integration owner writes the
`Cross-Repository Contract` section of the Ori task list (host features,
versions, releases, candidate path, order) and tells this session which fields
changed. Keep this repo's checklist, commits, validation and PR separate,
including when one paired builder owns both sides. A standalone builder here
uses its own checklist, not the Ori checklist.

## How Ori tests a candidate

From an Ori worktree:

```bash
./scripts/music-home-demo.sh serve --source /path/to/this/worktree
./scripts/music-home-demo.sh test  --source /path/to/this/worktree
./scripts/reaper-demo.sh test --music-source /path/to/this/worktree --install-order music-first
```

The harness refuses a dirty worktree and stages the committed `HEAD` tree into
a disposable sandbox, so commit before handing the path over; uncommitted
edits are invisible to it. Nothing is installed under the real `HOME`. A
candidate staged this way is evidence for an Ori task; the published release
and the reviewed floor are later, separately approved states.

## Commits and pull requests

- The branch prefix says intent: `feature/`, `fix/`, `docs/`, `chore/`.
- Commit subjects are present tense and specific ("Add the Your studio card
  labels", not "Updates").
- Pull requests target `main` and are squash-merged, so the PR title is the
  durable message. The PR body states what changed in the manifests, the
  validator and the skill, and which Ori version the package now requires.
- Push and open the PR only when the owner asks. Never force-push `main`.
