#!/usr/bin/env python3
"""Validate the content-only Music Project Management plugin package."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path
from typing import Any

PLUGIN_ID = "music-project-management"
PLUGIN_VERSION = "0.17.0"
ICON_SHA256 = "891e495e3665af6702807bc0c0f38a0ae59daa88f1cddc65c362714041d84fe5"
# Each byte is paid again on every call of Ori's 24,000-token arrangement turn,
# so this moves only when a section needs it (the reading's judgement, 8,200).
MAX_SKILL_BYTES = 8200
MAX_MANAGER_PROMPT_BYTES = 2000
HOME_ID = "music-producer-assistant"
# The type of workspace, as Ori shows it. Since 0.12.0 it is "Music Production
# Base" (it was "Music Production Home"): with home_display_words_v1 Ori's
# reviewed upgrade shows the old and new words and moves an existing Base to
# them, and renames no workspace. The name proposed for a newly created Base is
# the separate, host-gated default_home_name, unchanged.
HOME_STATION_NAME = "Music Production Base"
HOME_DEFAULT_NAME = "Music Production"
# The Recent Projects reader is the REAPER plugin's private service operation.
# This package only interprets the host's record and must never name it.
RECENTS_OPERATION = "project.recents.read"
SKILL_ID = "music-project-management"
HOST_FEATURE = "independent_program_homes_v1"
HOME_PROFILE_FEATURE = "home_profile_v1"
RESOURCE_WORKSPACES_FEATURE = "resource_workspaces_v1"
PROJECT_CARD_WORDS_FEATURE = "project_card_words_v1"
HOME_CREATION_NAME_FEATURE = "home_creation_name_v1"
HOME_SHEET_FEATURE = "home_sheet_v1"
# Since 0.8.0 Ori draws the declared file tree on the Base's Files tab.
# Since 0.13.0 the only declared column is Last saved.
DASHBOARD_TREE_FEATURE = "plugin_dashboard_tree_v1"
# The card's Tags field is of kind tags: a few short values per song that only
# the owner sets, and Ori offers, adds to or removes from many songs and
# groups by.
PROJECT_CARD_TAGS_FIELD_FEATURE = "project_card_tags_field_v1"
# And beside the tree, the package's own Songs page, shown as one more tab on
# the Home. A page needs the page feature, and a page beside a tree needs the
# pair's own as well: an Ori that knows only the first two refuses the pair as
# invalid, and the third makes it step down to 0.9.0 instead.
#
# The page also reads each song's tags and the name of the folder it is grouped
# under. Those are the owner's own words, so Ori gives that read a feature of
# its own.
#
# And a press on a song's name asks Ori to show Ori's own song list at that
# song. The page changes nothing through it; asking for a screen of Ori's has a
# feature of its own too.
#
# And "Manage songs" asks for that list itself, for work on many songs at once.
# A page that may ask for it stands in the place of Ori's own Songs button on
# the Home's bar (one Songs entry, not two), so that screen has a feature of
# its own as well: an Ori that knows screens but not this one steps down.
#
# Since 0.10.0. Ori advertises plugin_dashboard_page_and_tree_v1,
# plugin_dashboard_home_labels_v1, plugin_dashboard_screens_v1 and
# plugin_dashboard_list_screen_v1 from v0.0.140; v0.0.139 and older keep
# using 0.9.0.
DASHBOARD_PAGE_FEATURE = "plugin_dashboard_v1"
DASHBOARD_PAGE_AND_TREE_FEATURE = "plugin_dashboard_page_and_tree_v1"
DASHBOARD_HOME_LABELS_FEATURE = "plugin_dashboard_home_labels_v1"
DASHBOARD_SCREENS_FEATURE = "plugin_dashboard_screens_v1"
DASHBOARD_LIST_SCREEN_FEATURE = "plugin_dashboard_list_screen_v1"
# Since 0.11.0. The page reads how the filling in of the songs stands (a state,
# how many songs and a fixed code, never a name), so Tempo, Length and Tracks
# show empty while songs wait to be filled in. One Ori feature covers that read
# and Ori's own question about it; an Ori release after v0.0.140 advertises it,
# and an older Ori keeps using 0.10.0.
DASHBOARD_HOME_FILL_FEATURE = "plugin_dashboard_home_fill_v1"
# Since 0.12.0. The type's display words (station name and description, the
# hiring title and description, the unavailable message and each role's
# description) say Base. Ori moves an existing Base to new display words only
# through a review that requires this feature, and it lets that release change
# nothing else outside role prompts and skill text. Ori v0.0.142 is the first
# release to advertise it; an older Ori keeps using 0.11.0.
HOME_DISPLAY_WORDS_FEATURE = "home_display_words_v1"
# Since 0.13.0. The Tags field declares kinds (Genre, Type, Mood) with starter
# words, which Ori offers by kind wherever the owner picks tags; each Base keeps
# its own list of them, which only the owner changes. Ori v0.0.142 advertises
# it too; an older Ori keeps the release it has. It was the sixteenth, which
# was then the most Ori let a manifest require.
PROJECT_CARD_TAG_KINDS_FEATURE = "project_card_tag_kinds_v1"
# Since 0.14.0. The package ships one song team of its own, the plain song
# team, for songs made in apps that have no plugin in Ori. Its blueprint
# declares a group requirement, which needs the first feature, and a Base's
# package may ship a team for that Base only with the second: an Ori with it
# also picks each song's team by its file type. The Ori release that first
# advertises home_project_teams_v1 also lets a manifest require up to 24
# features. An older Ori refuses 0.14.0 and keeps using 0.13.0.
TEMPLATE_GROUP_REQUIREMENTS_FEATURE = "template_group_requirements_v1"
HOME_PROJECT_TEAMS_FEATURE = "home_project_teams_v1"
# Since 0.15.0. Ori v0.0.144 is the first stable release to advertise all
# 21 required features, including these three. Existing Bases adopt the
# setup introduction, Overview and manager actions by reviewed update only.
HOME_SETUP_INTRO_FEATURE = "home_setup_intro_v1"
HOME_OVERVIEW_FEATURE = "home_overview_v1"
HOME_MANAGER_ACTIONS_FEATURE = "home_manager_actions_v1"
# Since 0.16.0, Ori v0.0.145 accepts Music's wording for its native interview.
HOME_STUDIO_QUESTIONS_FEATURE = "home_studio_questions_v1"
REQUIRED_HOST_FEATURES = (
    HOST_FEATURE, HOME_PROFILE_FEATURE, RESOURCE_WORKSPACES_FEATURE, PROJECT_CARD_WORDS_FEATURE,
    HOME_CREATION_NAME_FEATURE, HOME_SHEET_FEATURE, DASHBOARD_TREE_FEATURE, PROJECT_CARD_TAGS_FIELD_FEATURE,
    DASHBOARD_PAGE_FEATURE, DASHBOARD_PAGE_AND_TREE_FEATURE, DASHBOARD_HOME_LABELS_FEATURE,
    DASHBOARD_SCREENS_FEATURE, DASHBOARD_LIST_SCREEN_FEATURE, DASHBOARD_HOME_FILL_FEATURE,
    HOME_DISPLAY_WORDS_FEATURE, PROJECT_CARD_TAG_KINDS_FEATURE,
    TEMPLATE_GROUP_REQUIREMENTS_FEATURE, HOME_PROJECT_TEAMS_FEATURE,
    HOME_SETUP_INTRO_FEATURE, HOME_OVERVIEW_FEATURE, HOME_MANAGER_ACTIONS_FEATURE,
    HOME_STUDIO_QUESTIONS_FEATURE,
)
MAX_REQUIRED_HOST_FEATURES = 24
# Only the reviewed transparent studio export may ship, even if a replacement
# comes with its own matching manifest digest.
STUDIO_PATH = "artwork/studio.png"
STUDIO_SHA256 = "a25977849fe22d9a1a32fe267a1a9d528e8ee770d3b0c4950837008ffbd89843"
MAX_ARTWORK_BYTES = 1 << 20
SONG_STAGES = ("idea", "writing", "recording", "editing", "mixing", "mastering")
# Music ranks the prompts. Ori evaluates the evidence and opens its own
# screens. A details review belongs under Other suggestions, never first.
MANAGER_SUGGESTIONS = (
    ("open_goal", "recap"),
    ("no_active", "choose_active"),
    ("recap", "plan_session"),
    ("priority", "plan_session"),
    ("next_action", "plan_session"),
    ("active", "plan_session"),
    ("details_available", "review_details"),
)
SESSION_GUIDANCE = (
    "open plan", "ask which songs are active", "saved recap, explicit priority or next action",
    "a recent save proves neither priority nor progress", "ask how much time they have",
    "timed manual plan", "editable goal",
    "switch songs or postpone", "review before saving", "other suggestions", "ticket",
)
# The page and the four data groups it reads (Ori's docs/plugin-dashboards.md):
# the Home's songs, the numbers its sheet holds for them, their tags and
# groups, and how the filling in stands. All are read only. The three screens
# of Ori's it may ask for are a project's (Ori's own song list, opened at the
# song), the project list's (that list itself) and, since 0.11.0, Ori's own
# question about filling in the songs (Learn them). The page has no service,
# no operations, no outside hosts and no keys.
#
# The tree's columns and opening sort (the same guide, "A declared file tree").
# Since 0.13.0 the Files tab shows Last saved only: Tempo, Length and Tracks
# left it and stay on the Songs page, in Ori's song list and on the song. The
# sort is unchanged, newest save first. The package ships no code for the tree.
DASHBOARD_DIR = "dashboard"
DASHBOARD = {
    "label": "Songs",
    "entry_asset": f"{DASHBOARD_DIR}/index.html",
    "reads": ["home.projects", "home.sheet", "home.labels", "home.fill"],
    "screens": ["home.project", "home.project_list", "home.fill"],
    "file_tree": {
        "columns": [
            {"id": "last_saved", "label": "Last saved"},
        ],
        "sort": {"column": "last_saved", "direction": "desc"},
    },
}
# The one operation each declared group grants, then the one each declared
# screen grants. The page may name no other.
DASHBOARD_OPERATIONS = (
    "home.projects.list", "home.sheet.rows", "home.labels.rows", "home.fill.status", "home.project.show",
    "home.project_list.show", "home.fill.show",
)
# The page's files, exactly. Ori serves the whole folder to the frame, so a
# file that is not listed here is not reviewed and must not ship.
DASHBOARD_FILES = ("index.html", "ori-bridge.js", "songs-view.js", "songs.css", "songs.js")
# The scripts index.html loads, in order: Ori's bridge first, then the page's
# words, then the page.
DASHBOARD_SCRIPTS = ["ori-bridge.js", "songs-view.js", "songs.js"]
# ori-bridge.js is Ori's examples/plugins/dashboard-demo/dashboard/ori-bridge.js,
# copied unchanged as its author guide asks. A new copy changes this digest in
# the same commit.
ORI_BRIDGE_SHA256 = "e629aa50ffdf6380953ad4a46d9eb1fac0cb544b3e68b40076e4db30d5697a65"
MAX_DASHBOARD_FILE_BYTES = 256 * 1024
# What the page's own code must never contain. Ori's frame already refuses the
# network and inline code; these keep the source honest about it, and keep every
# value on the page written as text (a song's name is whatever someone typed).
DASHBOARD_FORBIDDEN_CODE = (
    "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function",
    "fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "importScripts",
    "localStorage", "sessionStorage", "indexedDB", "document.cookie", "window.open", "http://", "https://",
)
DASHBOARD_OPERATION_PATTERN = re.compile(r"""['"]((?:workspace|home|outside)\.[a-z0-9_.]+)['"]""")
DASHBOARD_SCRIPT_PATTERN = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.IGNORECASE | re.DOTALL)
DASHBOARD_SRC_PATTERN = re.compile(r"""\bsrc\s*=\s*["']([^"']*)["']""", re.IGNORECASE)
# The project card words reproduce Ori's song card wording exactly; only the
# plugin fields may vary within the host's rules.
PROJECT_CARD_WORDS = {
    "noun": "Song",
    "noun_plural": "Songs",
    "roster_title": "Songs and assistants",
}
PROJECT_CARD_FACTS = [
    {"kind": "track_count", "unit": "tracks", "unit_one": "track"},
    {"kind": "tempo", "unit": "BPM"},
    {"kind": "length"},
]
PROJECT_CARD_FACT_KINDS = ("tempo", "length", "track_count")
PROJECT_CARD_FIELD_KINDS = ("text", "list", "tags")
PROJECT_CARD_MAX_FIELDS = 8
# The Tags field's kinds, in order, each with its starter words in order (since
# 0.13.0). Ori's reviewed Base update lets a tags field gain kinds, and later
# lets a release append words to the end of a kind or a kind after the others;
# it refuses a removed, renamed, reordered or moved kind or word. So a later
# release may only append here.
PROJECT_CARD_TAG_KINDS = [
    {"id": "genre", "label": "Genre", "words": ["hiphop", "r&b", "pop", "rock", "electronic", "house", "ambient", "jazz"]},
    {"id": "type", "label": "Type", "words": ["beat", "song", "instrumental", "remix", "cover", "sketch"]},
    {"id": "mood", "label": "Mood", "words": ["dark", "melodic", "upbeat", "chill", "heavy"]},
]
# Ori's limits on kinds (its docs/architecture/independent-program-homes.md,
# "Tag kinds"): checked here too, so a change that Ori would refuse fails here
# first.
TAG_KINDS_MAX = 6
TAG_KIND_LABEL_MAX = 24
TAG_KIND_WORDS_MAX = 24
TAG_MAX_CHARACTERS = 32
# The card's fields, in order. Ori's reviewed Home upgrade accepts only fields
# appended after the ones an existing Home already has, so a later release may
# add to the end of this list but never change, remove or reorder an entry.
PROJECT_CARD_FIELDS = [
    {"id": "key", "label": "Key", "kind": "text"},
    {"id": "references", "label": "Reference tracks", "kind": "list"},
    {"id": "mix_notes", "label": "Mix notes", "kind": "text"},
    {"id": "tags", "label": "Tags", "kind": "tags", "tag_kinds": PROJECT_CARD_TAG_KINDS},
]
# The columns of the Home's sheet, in declaration order. Ori maps each ID to a
# saved fact and a project plugin fills it; this package only declares them, so
# a column, a limit or a consent group changes here and in both of those.
PROJECT_SHEET = {
    "schema_version": 1,
    "columns": [
        {"id": "tempo_bpm", "type": "number", "limits": {"min": 1, "max": 960}, "consent_group": "details"},
        {"id": "tempo_varies", "type": "flag", "consent_group": "details"},
        {"id": "length_seconds", "type": "number", "limits": {"min": 0, "max": 360000}, "consent_group": "details"},
        {"id": "track_count", "type": "integer", "limits": {"min": 0, "max": 10000}, "consent_group": "details"},
        {"id": "track_names", "type": "text_list", "limits": {"max_items": 128, "max_chars": 80}, "consent_group": "names"},
        {"id": "markers", "type": "timed_text_list", "limits": {"max_items": 128, "max_chars": 80, "max_seconds": 360000}, "consent_group": "names"},
    ],
}
# The two attachments the Home allows, in declaration order. The REAPER song
# team is a project; the REAPER Studio team is a resource workspace that holds
# the catalog of templates, scripts and audio plugins. Both are words only.
PROJECT_ATTACHMENT = {
    "provider_plugin_id": "reaper-plugin",
    "blueprint_id": "reaper-song",
    "project_team_id": "reaper-song-team",
    "project_team_schema_version": 1,
    "min_project_team_version": 1,
    "max_project_team_version": 1,
}
RESOURCE_ATTACHMENT = {
    "provider_plugin_id": "reaper-plugin",
    "blueprint_id": "reaper-studio",
    "project_team_id": "reaper-studio-team",
    "project_team_schema_version": 1,
    "min_project_team_version": 1,
    "max_project_team_version": 1,
    "workspace_kind": "resource",
    "label": "REAPER Studio",
    "description": "One place for the templates, scripts and audio plugins your REAPER setup already has.",
}
# Since 0.14.0, the third attachment: the package's own plain song team, for
# songs made in apps that have no plugin in Ori. Ori's reviewed Base update
# accepts this one team appended after the two that were there.
PLAIN_SONG_ATTACHMENT = {
    "provider_plugin_id": PLUGIN_ID,
    "blueprint_id": "plain-song",
    "project_team_id": "plain-song-team",
    "project_team_schema_version": 1,
    "min_project_team_version": 1,
    "max_project_team_version": 1,
}
# The plain song team's one blueprint, as the manifest names it. Ori holds a
# Base's own team to "runs nothing" (its independent-program-homes.md §3.6):
# roles and the file types it opens, joined only to a Base that exists. The
# skeleton is a placeholder; connecting an existing song never copies it.
PLAIN_SONG_DIR = "blueprints/plain-song"
PLAIN_SONG_BLUEPRINT = {
    "id": "plain-song",
    "version": 1,
    "manifest": f"{PLAIN_SONG_DIR}/template.json",
    "skeleton": f"{PLAIN_SONG_DIR}/workspace",
    "capabilities": [],
}
PLAIN_SONG_FILES = ("template.json", "workspace/README.md")
PLAIN_SONG_TEMPLATE_KEYS = {"name", "description", "icon", "behavior_profile", "tags", "tagline",
                            "assistant_project", "project_connection", "group_requirement"}
PLAIN_SONG_HOME_REFERENCE = {
    "provider_plugin_id": PLUGIN_ID,
    "program_id": HOME_ID,
    "home_schema_version": 1,
    "min_home_version": 1,
    "max_home_version": 1,
}
# Logic Pro, Ableton Live, FL Studio and Pro Tools. Ori finds and opens only
# the formats its own table knows; the others are declared now so that a later
# Ori can find them without a second release of this package.
PLAIN_SONG_ENTRY_EXTENSIONS = [".als", ".flp", ".logicx", ".ptx"]
PLAIN_SONG_CONNECTION = {
    "schema_version": 1,
    "supported_modes": ["existing_project"],
    "attach_existing": {"entry_extensions": PLAIN_SONG_ENTRY_EXTENSIONS},
}
PLAIN_SONG_GROUP_REQUIREMENT = {
    "schema_version": 2,
    "policy": "required",
    "assistant_project_id": "plain-song-team",
    "missing_home": "existing_only",
}
# The Song Assistant's honesty: it works with the song's notes, tasks, tags and
# files, cannot see inside the project or control the app, and never says that
# something changed there.
SONG_ASSISTANT_PROMPT_MARKERS = (
    "notes, tasks and tags", "files in its folder", "cannot see inside the project file",
    "cannot open, control or change the app", "never say that something changed in the app",
)
# Ori's reviewed update can add the interview, not change the existing rows.
HOME_PROFILE_FIELDS = [
    {"id": "apps", "kind": "apps", "label": "DAWs on this Mac"},
    {"id": "main_app", "kind": "main_app", "label": "Main DAW"},
    {"id": "templates", "kind": "templates", "label": "Project templates"},
    {"id": "defaults", "kind": "defaults", "label": "New-song defaults"},
]
STUDIO_PROMPTS = {"main_daw", "other_daws", "templates", "template_picks", "resources", "workflow", "goal", "review"}
TEMPLATE_ANSWERS = {"uses_templates", "wants_to_try_templates", "scratch"}
HOME_PROFILE_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
REPOSITORY = "https://github.com/johnjallday/music-project-management"
ID_PATTERN = re.compile(r"^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$")
SEMVER_PATTERN = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


class ValidationError(Exception):
    """Raised when package validation fails."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def same_json(value: Any, expected: Any) -> bool:
    """Preserve JSON types in pinned declarations. Python equates 1, 1.0 and True."""
    return json.dumps(value, sort_keys=True) == json.dumps(expected, sort_keys=True)


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    # A second experience or action must not silently replace the first.
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"cannot read valid JSON from {path}: {exc}") from exc
    require(isinstance(value, dict), f"{path} must contain a JSON object")
    return value


def require_keys(value: dict[str, Any], required: set[str], allowed: set[str], label: str) -> None:
    require(isinstance(value, dict), f"{label} must be an object")
    missing = sorted(required - value.keys())
    extra = sorted(value.keys() - allowed)
    require(not missing, f"{label} is missing keys: {', '.join(missing)}")
    require(not extra, f"{label} has unsupported keys: {', '.join(extra)}")


def contained_path(root: Path, raw: str, label: str) -> Path:
    require(bool(raw) and not os.path.isabs(raw), f"{label} must be a non-empty relative path")
    require("\\" not in raw and "%" not in raw, f"{label} contains an unsupported path character")
    candidate = (root / raw).resolve(strict=False)
    try:
        common = Path(os.path.commonpath((root, candidate)))
    except ValueError as exc:
        raise ValidationError(f"{label} escapes the package root") from exc
    require(common == root, f"{label} escapes the package root")
    return candidate


def validate_tree(root: Path) -> None:
    required_files = {
        root / ".claude-plugin" / "plugin.json",
        root / ".ori-plugin" / "plugin.json",
        root / "README.md",
        root / "skills" / SKILL_ID / "SKILL.md",
        root / "scripts" / "validate-package.py",
    }
    for path in required_files:
        require(path.is_file(), f"required package file is missing: {path.relative_to(root)}")

    prohibited = (
        ".mcp.json",
        ".codex-plugin",
        "agents",
        "artifacts",
        "bin",
        "commands",
        "hooks",
        "services",
        "setup-quests",
    )
    for name in prohibited:
        require(not (root / name).exists(), f"content-only package must not contain {name}")

    for path in root.rglob("*"):
        if path.name == ".git" or ".git" in path.parts:
            continue
        require(not path.is_symlink(), f"package path must not be a symlink: {path.relative_to(root)}")

    # The one blueprint folder holds the plain song team's two files and
    # nothing else, so no other team or skeleton ships unreviewed.
    blueprints = root / "blueprints"
    require(blueprints.is_dir(), "the plain song team's blueprints folder is missing")
    found = sorted(path.relative_to(blueprints).as_posix() for path in blueprints.rglob("*")
                   if path.is_file() and path.name != ".DS_Store")
    expected = sorted(f"plain-song/{name}" for name in PLAIN_SONG_FILES)
    require(found == expected, f"blueprints must hold exactly {', '.join(expected)}; found {', '.join(found) or 'nothing'}")


def validate_plain_song(root: Path) -> None:
    """The plain song team: one Song Assistant, existing songs only, joined to this Base, running nothing."""
    template = load_json(root / PLAIN_SONG_DIR / "template.json")
    require_keys(template, PLAIN_SONG_TEMPLATE_KEYS, PLAIN_SONG_TEMPLATE_KEYS, "plain song blueprint")
    profile_text(template["name"], 120, "plain song blueprint name")
    require(isinstance(template["description"], str) and 0 < len(template["description"]) <= 1000, "plain song blueprint description must be 1 to 1000 characters")
    require(same_json(template["group_requirement"], PLAIN_SONG_GROUP_REQUIREMENT), "the plain song team must need an existing Base (schema 2, policy required, missing_home existing_only)")
    require(same_json(template["project_connection"], PLAIN_SONG_CONNECTION), f"the plain song team must connect existing songs only, of the file types {', '.join(PLAIN_SONG_ENTRY_EXTENSIONS)}")
    project = template["assistant_project"]
    require(isinstance(project, dict), "plain song assistant_project must be an object")
    project_keys = {"schema_version", "version", "id", "home", "roles"}
    require_keys(project, project_keys, project_keys, "plain song assistant_project")
    require(same_json(project["schema_version"], 1) and same_json(project["version"], 1) and project["id"] == "plain-song-team", "plain song team identity must be plain-song-team, schema and version 1")
    require(same_json(project["home"], PLAIN_SONG_HOME_REFERENCE), "the plain song team must join this package's own Base, versions 1 to 1")
    roles = project["roles"]
    require(isinstance(roles, list) and len(roles) == 1 and isinstance(roles[0], dict), "the plain song team has exactly one role, the Song Assistant")
    role = roles[0]
    role_keys = {"id", "label", "description", "required", "primary", "role", "system_prompt"}
    require_keys(role, role_keys, role_keys, "Song Assistant role")
    require(role["id"] == "song-assistant" and role["label"] == "Song Assistant", "the plain song team's role must be song-assistant, labelled Song Assistant")
    require(role["required"] is True and role["primary"] is True and role["role"] == "orchestrator", "the Song Assistant must be the required primary")
    prompt = " ".join(role["system_prompt"].lower().split())
    for marker in SONG_ASSISTANT_PROMPT_MARKERS:
        require(marker in prompt, f"Song Assistant prompt omits {marker!r}")
    serialized = json.dumps(template).lower()
    for forbidden in ("reaper_live_control", "runtime_requirements", "setup_wizard", "setup_quest", "capabilities",
                      "mcp_servers", "skills", "starter_tasks", "standalone_composition", "inputs", "new_project"):
        require(forbidden not in serialized, f"the plain song team must run nothing: found {forbidden}")


def validate_dashboard_page(root: Path) -> None:
    """The Songs page: exactly its reviewed files, read only, with nothing inline and no way out."""
    folder = root / DASHBOARD_DIR
    require(folder.is_dir(), f"the Songs page folder is missing: {DASHBOARD_DIR}")
    found = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.name != ".DS_Store")
    require(found == sorted(DASHBOARD_FILES), f"{DASHBOARD_DIR} must hold exactly {', '.join(sorted(DASHBOARD_FILES))}; found {', '.join(found) or 'nothing'}")
    texts: dict[str, str] = {}
    for name in DASHBOARD_FILES:
        path = folder / name
        require(path.is_file(), f"{DASHBOARD_DIR}/{name} must be a file")
        data = path.read_bytes()
        require(0 < len(data) <= MAX_DASHBOARD_FILE_BYTES, f"{DASHBOARD_DIR}/{name} must be 1 to {MAX_DASHBOARD_FILE_BYTES} bytes")
        try:
            texts[name] = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValidationError(f"{DASHBOARD_DIR}/{name} must be UTF-8 text") from exc
    require(sha256(folder / "ori-bridge.js") == ORI_BRIDGE_SHA256, "dashboard/ori-bridge.js must be Ori's bridge, copied unchanged")

    # Ori's frame forbids inline code and styles; a page that used them would
    # load as a blank tab. Every script is one of the page's own files.
    html = texts["index.html"]
    lowered = html.lower()
    scripts = DASHBOARD_SCRIPT_PATTERN.findall(html)
    sources: list[str] = []
    for attributes, body in scripts:
        require(not body.strip(), "dashboard/index.html must not contain an inline script")
        match = DASHBOARD_SRC_PATTERN.search(attributes)
        require(match is not None, "every script in dashboard/index.html must load a file")
        sources.append(match.group(1))
    require(sources == DASHBOARD_SCRIPTS, f"dashboard/index.html must load exactly {', '.join(DASHBOARD_SCRIPTS)}, in that order")
    require("<style" not in lowered and "style=" not in lowered, "dashboard/index.html must not contain inline styles")
    require(re.search(r"\son[a-z]+\s*=", lowered) is None, "dashboard/index.html must not contain inline event handlers")
    require('<link rel="stylesheet" href="songs.css"' in html, "dashboard/index.html must link songs.css")
    require("//" not in html, "dashboard/index.html must not name an outside address")
    for tag in ("<iframe", "<object", "<embed", "<form", "<base", "<meta http-equiv"):
        require(tag not in lowered, f"dashboard/index.html must not contain {tag}>")

    # The page's own code (not Ori's bridge): no network, no storage, no HTML
    # built from data, and only the reads the manifest declares.
    for name in ("songs-view.js", "songs.js"):
        code = texts[name]
        for forbidden in DASHBOARD_FORBIDDEN_CODE:
            require(forbidden not in code, f"{DASHBOARD_DIR}/{name} must not use {forbidden}")
    require("url(" not in texts["songs.css"] and "@import" not in texts["songs.css"], "dashboard/songs.css must not load anything")
    named = set(DASHBOARD_OPERATION_PATTERN.findall(texts["songs.js"])) | set(DASHBOARD_OPERATION_PATTERN.findall(texts["songs-view.js"]))
    require(named == set(DASHBOARD_OPERATIONS), f"the Songs page must call exactly {', '.join(DASHBOARD_OPERATIONS)}; it names {', '.join(sorted(named)) or 'nothing'}")
    require("Ori.invoke(" not in texts["songs-view.js"], "dashboard/songs-view.js holds the page's words only and must not call Ori")


def validate_claude_manifest(root: Path, manifest: dict[str, Any]) -> None:
    required = {"name", "version", "description", "author", "homepage", "repository", "keywords", "skills"}
    require_keys(manifest, required, required, "Claude plugin manifest")
    require(manifest["name"] == PLUGIN_ID, "Claude manifest has the wrong plugin name")
    require(manifest["version"] == PLUGIN_VERSION and SEMVER_PATTERN.fullmatch(manifest["version"]), "Claude manifest has an invalid version")
    require(manifest["homepage"] == REPOSITORY and manifest["repository"] == REPOSITORY, "Claude manifest repository identity is inconsistent")
    require(isinstance(manifest["description"], str) and manifest["description"].strip(), "Claude manifest description is required")
    require(isinstance(manifest["keywords"], list) and all(isinstance(item, str) and item for item in manifest["keywords"]), "Claude manifest keywords must be strings")
    skill_root = contained_path(root, manifest["skills"], "Claude manifest skills path")
    require(skill_root == (root / "skills").resolve(), "Claude manifest must point at the canonical skills directory")


def validate_role(role: dict[str, Any], expected_id: str) -> None:
    allowed = {"id", "label", "description", "required", "capability_id", "primary", "role", "type", "system_prompt", "skills"}
    required = {"id", "label", "required", "system_prompt"}
    require_keys(role, required, allowed, f"Home role {expected_id}")
    require(role["id"] == expected_id and ID_PATTERN.fullmatch(role["id"]), f"unexpected Home role identity: {role.get('id')}")
    require(isinstance(role["required"], bool), f"Home role {expected_id} required must be boolean")
    require(isinstance(role["system_prompt"], str) and role["system_prompt"].strip(), f"Home role {expected_id} needs a system prompt")
    require("scope" not in role, f"Home role {expected_id} must not declare project scope")


def profile_text(value: Any, limit: int, label: str) -> None:
    require(isinstance(value, str) and value == value.strip(), f"{label} must be trimmed text")
    require(1 <= len(value) <= limit, f"{label} must be 1 to {limit} characters")
    require("://" not in value, f"{label} must not contain a URL")
    require(not any(ord(char) < 32 or ord(char) == 127 for char in value), f"{label} must be one line of plain text")


def validate_icon(root: Path) -> None:
    """Pin the static, transparent album export separately from the studio."""
    path = root / "icon.png"
    require(not path.is_symlink() and path.is_file(), "icon.png must be a regular file")
    with path.open("rb") as image:
        data = image.read(128 * 1024 + 1)
    require(len(data) <= 128 * 1024, "icon.png exceeds 128 KiB")
    require(data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">II", 256, 256) + b"\x08\x06"),
            "icon.png must be a 256 by 256 RGBA PNG")
    require(hashlib.sha256(data).hexdigest() == ICON_SHA256, "icon.png differs from the reviewed album icon")


def validate_studio_png(root: Path) -> None:
    """Check the file independently of the manifest at the one approved path."""
    path = root / STUDIO_PATH
    require(path.parent.is_dir() and not path.parent.is_symlink(), "artwork must be a local directory")
    require(path.is_file() and not path.is_symlink(), f"{STUDIO_PATH} must be a regular file")
    require(list(path.parent.iterdir()) == [path], "artwork may contain only studio.png")
    with path.open("rb") as image:
        data = image.read(MAX_ARTWORK_BYTES + 1)
    require(len(data) <= MAX_ARTWORK_BYTES, "studio.png exceeds 1 MiB")
    require(len(data) >= 33 and data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"),
            "studio.png needs a PNG header")
    width, height = struct.unpack_from(">II", data, 16)
    require(1 <= width <= 1600 and 1 <= height <= 1600, "studio.png dimensions must be within 1600 by 1600")
    require(data[24:26] == b"\x08\x06", "studio.png must be an 8-bit RGBA export")
    require(hashlib.sha256(data).hexdigest() == STUDIO_SHA256, "studio.png differs from the reviewed studio artwork")


def experience_text(value: Any, label: str, limit: int = 120) -> None:
    profile_text(value, limit, label)
    require(value.isprintable(), f"{label} must be one line of printable text")
    require(not any(ch in value for ch in "<>{}/\\[]*$~`"), f"{label} contains markup, a path or a template")
    require(not re.search(r"^#|_\S.*_|%\w|&\w+;", value), f"{label} contains markup or a template")
    require(not re.search(r"\b[a-zA-Z][\w+.-]*:\S|\w\.[a-zA-Z]", value), f"{label} contains a link or path")


def distinct_lines(lines: Any, label: str, minimum: int, limit: int) -> None:
    count = "exactly 3" if minimum == 3 else "1 to 3"
    require(isinstance(lines, list) and minimum <= len(lines) <= 3, f"{label} needs {count} lines")
    validate_copy_lines(lines, label, limit)


def validate_copy_lines(lines: list[str], label: str, limit: int) -> None:
    for line in lines:
        experience_text(line, label, limit)
    require(len(set(lines)) == len(lines), f"{label} must be distinct")


def validate_experience(experience: Any) -> None:
    keys = {"schema_version", "artwork", "setup_intro", "overview", "manager_actions"}
    require_keys(experience, keys, keys, "experience")
    require(same_json(experience["schema_version"], 1), "experience schema_version must be 1")

    artwork = experience["artwork"]
    keys = {"path", "sha256", "alt"}
    require_keys(artwork, keys, keys, "experience artwork")
    require(artwork["path"] == STUDIO_PATH, f"experience artwork must use {STUDIO_PATH}")
    require(artwork["sha256"] == STUDIO_SHA256, "experience artwork must declare the reviewed studio SHA256")
    experience_text(artwork["alt"], "artwork alt", 240)

    setup = experience["setup_intro"]
    keys = {"title", "intro", "benefits"}
    require_keys(setup, keys, keys, "setup_intro")
    experience_text(setup["title"], "setup title")
    experience_text(setup["intro"], "setup intro", 240)
    distinct_lines(setup["benefits"], "setup benefits", 1, 120)

    overview = experience["overview"]
    labels = ("welcome", "active", "recent", "team", "other", "empty")
    keys = set(labels) | {"intro", "panels", "stages"}
    require_keys(overview, keys, keys, "overview")
    for field in labels:
        experience_text(overview[field], f"overview {field}")
    experience_text(overview["intro"], "overview intro", 240)
    require(overview["panels"] in (["projects", "team"], ["team", "projects"]),
            "overview panels must list projects and team once each")
    stages = overview["stages"]
    require(isinstance(stages, list) and 1 <= len(stages) <= len(SONG_STAGES), "overview needs 1 to 6 stages")
    seen = set()
    for stage in stages:
        keys = {"id", "label"}
        require_keys(stage, keys, keys, "overview stage")
        require(stage["id"] in SONG_STAGES and stage["id"] not in seen, "unknown or repeated song stage")
        seen.add(stage["id"])
        experience_text(stage["label"], "stage label", 40)

    manager = experience["manager_actions"]
    keys = {"suggestions", "default_goal", "steps"}
    require_keys(manager, keys, keys, "manager_actions")
    experience_text(manager["default_goal"], "default goal")
    distinct_lines(manager["steps"], "session steps", 3, 100)
    suggestions = manager["suggestions"]
    require(isinstance(suggestions, list) and len(suggestions) == len(MANAGER_SUGGESTIONS),
            "manager_actions needs all seven suggestions")
    for item, (evidence, action) in zip(suggestions, MANAGER_SUGGESTIONS):
        keys = {"evidence", "action", "title", "label"}
        require_keys(item, keys, keys, "manager suggestion")
        require((item["evidence"], item["action"]) == (evidence, action),
                f"expected {evidence} with {action} in Music suggestion order")
        experience_text(item["title"], f"{evidence} title")
        experience_text(item["label"], f"{evidence} label")


def validate_home_profile(profile: Any) -> None:
    """The closed home_profile section: display words only, four host-known kinds."""
    require(isinstance(profile, dict), "home_profile must be an object")
    keys = {"schema_version", "title", "intro", "fields", "studio_questions"}
    require_keys(profile, keys, keys, "home_profile")
    require(same_json(profile["schema_version"], 1), "home_profile schema_version must be 1")
    profile_text(profile["title"], 60, "home_profile title")
    profile_text(profile["intro"], 240, "home_profile intro")
    require(profile["fields"] == HOME_PROFILE_FIELDS, "home_profile must preserve the four studio rows in order")

    questions = profile["studio_questions"]
    keys = STUDIO_PROMPTS | {"template_answers"}
    require_keys(questions, keys, keys, "studio_questions")
    validate_copy_lines([questions[key] for key in STUDIO_PROMPTS], "studio_questions", 120)
    answers = questions["template_answers"]
    require_keys(answers, TEMPLATE_ANSWERS, TEMPLATE_ANSWERS, "template_answers")
    validate_copy_lines(list(answers.values()), "template_answers", 60)


def validate_project_card(card: Any) -> None:
    """The closed project_card section: the Home's words for Ori's song card, roster and facts line."""
    require(isinstance(card, dict), "project_card must be an object")
    keys = {"schema_version", "noun", "noun_plural", "roster_title", "facts", "fields"}
    require_keys(card, keys, keys, "project_card")
    require(same_json(card["schema_version"], 1), "project_card schema_version must be 1")
    profile_text(card["noun"], 40, "project_card noun")
    profile_text(card["noun_plural"], 40, "project_card noun_plural")
    profile_text(card["roster_title"], 60, "project_card roster_title")
    for key, expected in PROJECT_CARD_WORDS.items():
        require(card[key] == expected, f"project_card {key} must be {expected!r}")

    facts = card["facts"]
    require(isinstance(facts, list) and 1 <= len(facts) <= len(PROJECT_CARD_FACT_KINDS), "project_card needs one to three facts")
    fact_kinds: set[str] = set()
    for fact in facts:
        require(isinstance(fact, dict), "project_card facts must be objects")
        kind = fact.get("kind")
        require(kind in PROJECT_CARD_FACT_KINDS, f"project_card fact kind is not host-known: {kind}")
        require(kind not in fact_kinds, f"project_card fact kind is declared twice: {kind}")
        fact_kinds.add(kind)
        if kind == "length":
            require_keys(fact, {"kind"}, {"kind"}, "project_card length fact")
        else:
            require_keys(fact, {"kind", "unit"}, {"kind", "unit", "unit_one"}, f"project_card {kind} fact")
            profile_text(fact["unit"], 40, f"project_card {kind} unit")
            if "unit_one" in fact:
                profile_text(fact["unit_one"], 40, f"project_card {kind} unit_one")
    require(facts == PROJECT_CARD_FACTS, "project_card facts must reproduce the song card's tracks, BPM and length line")

    fields = card["fields"]
    require(isinstance(fields, list) and len(fields) <= PROJECT_CARD_MAX_FIELDS, f"project_card allows at most {PROJECT_CARD_MAX_FIELDS} fields")
    ids: set[str] = set()
    for field in fields:
        require(isinstance(field, dict), "project_card fields must be objects")
        field_keys = {"id", "label", "kind"}
        allowed_keys = field_keys | ({"tag_kinds"} if field.get("kind") == "tags" else set())
        require_keys(field, field_keys, allowed_keys, "project_card field")
        if "tag_kinds" in field:
            validate_tag_kinds(field["tag_kinds"])
        require(isinstance(field["id"], str) and HOME_PROFILE_ID_PATTERN.fullmatch(field["id"]) is not None, "project_card field id is invalid")
        require(field["id"] not in ids, f"project_card field id is duplicated: {field['id']}")
        ids.add(field["id"])
        require(field["kind"] in PROJECT_CARD_FIELD_KINDS, f"project_card field kind is not host-known: {field['kind']}")
        profile_text(field["label"], 40, f"project_card field {field['id']} label")
        require("recent" not in f"{field['id']} {field['label']}".lower(), "Recent Projects is a host record, never an editable project_card field")
    require(sum(1 for field in fields if field["kind"] == "tags") <= 1, "project_card declares at most one tags field")
    require(fields == PROJECT_CARD_FIELDS, "project_card fields must be Key, Reference tracks, Mix notes and Tags (with its kinds Genre, Type and Mood and their starter words), in that order")


def stored_tag(word: Any) -> bool:
    """Ori's rule for one stored tag: no leading #, single spaces, no comma or control character, 1 to 32 characters."""
    if not isinstance(word, str) or word != " ".join(word.split()) or not word or word.startswith("#"):
        return False
    return len(word) <= TAG_MAX_CHARACTERS and "," not in word and not any(ord(ch) < 32 or ord(ch) == 127 for ch in word)


def validate_tag_kinds(kinds: Any) -> None:
    """The Tags field's kinds, by Ori's limits; the exact list is pinned with the fields."""
    require(isinstance(kinds, list) and 1 <= len(kinds) <= TAG_KINDS_MAX, f"tag_kinds needs one to {TAG_KINDS_MAX} kinds")
    ids: set[str] = set()
    labels: set[str] = set()
    words: dict[str, str] = {}
    for kind in kinds:
        require(isinstance(kind, dict), "tag_kinds entries must be objects")
        keys = {"id", "label", "words"}
        require_keys(kind, keys, keys, "tag kind")
        kind_id = kind["id"]
        require(isinstance(kind_id, str) and HOME_PROFILE_ID_PATTERN.fullmatch(kind_id) is not None, "tag kind id is invalid")
        require(kind_id != "other", "tag kind id other is Ori's own")
        require(kind_id not in ids, f"tag kind {kind_id} is declared twice")
        ids.add(kind_id)
        profile_text(kind["label"], TAG_KIND_LABEL_MAX, f"tag kind {kind_id} label")
        folded = kind["label"].lower()
        require(folded != "other", f"tag kind {kind_id} is labelled like Ori's own Other")
        require(folded not in labels, f"tag kind {kind_id} repeats a label")
        labels.add(folded)
        kind_words = kind["words"]
        require(isinstance(kind_words, list) and 1 <= len(kind_words) <= TAG_KIND_WORDS_MAX, f"tag kind {kind_id} needs one to {TAG_KIND_WORDS_MAX} words")
        for word in kind_words:
            require(stored_tag(word), f"tag kind {kind_id} has a word that is not a stored tag: {word!r}")
            key = word.lower()
            require(key not in words, f"tag kind {kind_id} repeats {word!r}, already under {words.get(key)}")
            words[key] = kind_id


def validate_project_sheet(sheet: Any) -> None:
    """The closed project_sheet section: six columns, with the types, limits and consent groups Ori saves."""
    require(isinstance(sheet, dict), "project_sheet must be an object")
    keys = {"schema_version", "columns"}
    require_keys(sheet, keys, keys, "project_sheet")
    require(isinstance(sheet["columns"], list), "project_sheet columns must be a list")
    for column in sheet["columns"]:
        require(isinstance(column, dict), "project_sheet columns must be objects")
        require_keys(column, {"id", "type", "consent_group"}, {"id", "type", "limits", "consent_group"}, f"project_sheet column {column.get('id')}")
    require(same_json(sheet, PROJECT_SHEET), "project_sheet must be exactly the six reviewed columns, in order")


def validate_resource_attachment(attachment: Any) -> None:
    """The one REAPER Studio entry: a resource workspace declared by words only."""
    require(isinstance(attachment, dict), "Home resource attachment must be an object")
    keys = set(PROJECT_ATTACHMENT) | {"workspace_kind", "label", "description"}
    require_keys(attachment, keys, keys, "Home resource attachment")
    require(attachment["workspace_kind"] == "resource", 'the second Home attachment must declare workspace_kind "resource"')
    profile_text(attachment["label"], 60, "Home resource attachment label")
    profile_text(attachment["description"], 240, "Home resource attachment description")
    require(same_json(attachment, RESOURCE_ATTACHMENT), "Home resource attachment must be exactly the reviewed REAPER Studio contract")


def validate_home(home: dict[str, Any]) -> None:
    required = {
        "schema_version", "version", "id", "station_name", "station_description",
        "default_primary_name", "hire_title", "hire_description", "disabled_message",
        "suggestion_required_capabilities", "roles", "stages", "reflection",
        "allowed_project_attachments", "experience",
    }
    allowed = required | {"home_profile", "project_card", "project_sheet", "default_home_name"}
    require_keys(home, required, allowed, "assistant program Home")
    require("default_home_name" in home, "this release must declare the default name of a new Home")
    profile_text(home["default_home_name"], 60, "Home default_home_name")
    require(home["default_home_name"] == HOME_DEFAULT_NAME, f"Home default_home_name must be {HOME_DEFAULT_NAME!r}")
    require("home_profile" in home, "this release must declare the Home profile")
    validate_home_profile(home["home_profile"])
    require("project_card" in home, "this release must declare the project card words")
    validate_project_card(home["project_card"])
    require("project_sheet" in home, "this release must declare the sheet")
    validate_project_sheet(home["project_sheet"])
    validate_experience(home["experience"])
    require(same_json(home["schema_version"], 1) and same_json(home["version"], 1), "Home schema/version must be 1")
    require(home["id"] == HOME_ID and ID_PATTERN.fullmatch(home["id"]), "Home identity is invalid")
    require(home["station_name"] == HOME_STATION_NAME, "Home station name is inconsistent")
    require(home["suggestion_required_capabilities"] == [], "Home suggestions must not require a project-provider capability")

    roles = home["roles"]
    require(isinstance(roles, list) and len(roles) == 2, "Home must declare exactly its two owned roles")
    require(all(isinstance(role, dict) for role in roles), "Home roles must be objects")
    role_by_id = {role.get("id"): role for role in roles}
    require(set(role_by_id) == {"portfolio_manager", "sample_library_manager"}, "Home role identities are inconsistent")
    validate_role(role_by_id["portfolio_manager"], "portfolio_manager")
    validate_role(role_by_id["sample_library_manager"], "sample_library_manager")
    manager = role_by_id["portfolio_manager"]
    require(manager["required"] is True and manager.get("primary") is True, "Portfolio Manager must be the required Home primary")
    require(manager.get("skills") == [SKILL_ID], "Portfolio Manager must bind only the packaged management skill")
    require(len(manager["system_prompt"].encode("utf-8")) <= MAX_MANAGER_PROMPT_BYTES, f"Portfolio Manager prompt exceeds {MAX_MANAGER_PROMPT_BYTES} UTF-8 bytes")
    prompt = manager["system_prompt"].lower()
    for marker in SESSION_GUIDANCE:
        require(marker in prompt, f"Portfolio Manager prompt omits session guidance {marker!r}")
    for marker in ("catalog-only", "exact-link", "project blueprint", "goal or recap", "proposal is inert", "observed activity", "advertised", "file movement", "saving a proposal is not applying it", "canonical host confirmation", "canonical receipts"):
        require(marker in prompt, f"Portfolio Manager prompt omits {marker!r} boundary")
    # The optional REAPER Studio is a resource workspace, never a song: it holds
    # the catalog, the Home shows counts and freshness, song assistants may look
    # up owner-approved entries, and nothing is applied, run or installed.
    for marker in ("one optional reaper studio", "resource catalog", "not a song", "never counts as one", "counts and freshness", "entries the owner approved", "applied, run or installed"):
        require(marker in prompt, f"Portfolio Manager prompt omits REAPER Studio guidance {marker!r}")
    for marker in ("recent projects are as of their last check", "a match proves no work", "a missing record is unknown, not empty"):
        require(marker in prompt, f"Portfolio Manager prompt omits Recent Projects guidance {marker!r}")
    sample_manager = role_by_id["sample_library_manager"]
    require(sample_manager["required"] is False and not sample_manager.get("primary", False), "Sample Library Manager must remain optional and non-primary")
    require(sample_manager.get("capability_id") == "sample-library", "Sample Library Manager must retain the reviewed add-on boundary")
    require(not sample_manager.get("skills"), "Sample Library Manager must not claim a packaged runtime skill")

    stages = home["stages"]
    require(isinstance(stages, list) and [stage.get("id") for stage in stages] == ["helper", "collaborator"], "Home learning stages are inconsistent")
    for stage in stages:
        require_keys(stage, {"id", "label", "description", "accepted_completion_threshold"}, {"id", "label", "description", "accepted_completion_threshold"}, f"stage {stage.get('id')}")
    reflection = home["reflection"]
    reflection_keys = {"minimum_projects", "cadence_hours", "max_projects", "max_events_per_project", "max_candidates", "max_evidence", "rubric"}
    require(isinstance(reflection, dict), "Home reflection must be an object")
    require_keys(reflection, reflection_keys, reflection_keys, "Home reflection")
    require(reflection["minimum_projects"] >= 3 and reflection["cadence_hours"] >= 24, "Home reflection bounds are unsafe")

    attachments = home["allowed_project_attachments"]
    require(isinstance(attachments, list) and len(attachments) == 3, "Home must allow exactly three attachments: the REAPER song team, the REAPER Studio resource team, then the plain song team")
    require(same_json(attachments[0], PROJECT_ATTACHMENT), "the first Home attachment must be the reviewed REAPER project-team contract, with no resource fields")
    validate_resource_attachment(attachments[1])
    require(same_json(attachments[2], PLAIN_SONG_ATTACHMENT), "the third Home attachment must be this package's own plain song team, with no resource fields")

    serialized = json.dumps(home).lower()
    for forbidden in ("reaper_live_control", "runtime_provider", "entrypoint", "setup_quest", "command", "filesystem_root", RECENTS_OPERATION):
        require(forbidden not in serialized, f"Home declaration contains forbidden project/runtime authority: {forbidden}")


def validate_ori_manifest(manifest: dict[str, Any], claude: dict[str, Any]) -> None:
    required = {"schema_version", "name", "version", "protocol", "requires_host_features", "dashboard", "capabilities", "services", "blueprints", "assistant_program_homes"}
    require_keys(manifest, required, required, "Ori plugin manifest")
    require(same_json(manifest["schema_version"], 1), "Ori contribution schema must be 1")
    require(manifest["name"] == claude["name"] == PLUGIN_ID, "manifest plugin names do not match")
    require(manifest["version"] == claude["version"] == PLUGIN_VERSION, "manifest plugin versions do not match")
    require(same_json(manifest["protocol"], {"min": 1, "max": 1}), "Ori protocol range must be exactly v1")
    require(len(REQUIRED_HOST_FEATURES) <= MAX_REQUIRED_HOST_FEATURES, f"Ori lets a manifest require at most {MAX_REQUIRED_HOST_FEATURES} host features")
    require(manifest["requires_host_features"] == list(REQUIRED_HOST_FEATURES),
            f"Ori package must require these host features in order: {', '.join(REQUIRED_HOST_FEATURES)}")
    require(manifest["dashboard"] == DASHBOARD, "the dashboard must be exactly the Songs page (dashboard/index.html, reading home.projects, home.sheet, home.labels and home.fill, and asking only for the home.project, home.project_list and home.fill screens) beside the declared file tree (Last saved only; newest save first), with no service, operations, hosts or keys")
    require(manifest["capabilities"] == [], "music package must not install a capability")
    require(manifest["services"] == [], "music package must not contain a runtime service")
    require(same_json(manifest["blueprints"], [PLAIN_SONG_BLUEPRINT]), "music package must contain exactly one blueprint, the plain song team (plain-song, version 1, no capability)")
    homes = manifest["assistant_program_homes"]
    require(isinstance(homes, list) and len(homes) == 1 and isinstance(homes[0], dict), "Ori package must contain exactly one Home declaration")
    validate_home(homes[0])


def validate_skill(root: Path) -> None:
    path = root / "skills" / SKILL_ID / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    size = len(text.encode("utf-8"))
    require(size <= MAX_SKILL_BYTES, f"portable Home skill is {size} UTF-8 bytes; the planner budget allows {MAX_SKILL_BYTES}")
    require(text.startswith("---\n"), "skill must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    require(end > 4, "skill frontmatter is not terminated")
    frontmatter = text[4:end]
    fields: dict[str, str] = {}
    for line in frontmatter.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    require(fields.get("name") == SKILL_ID, "skill frontmatter name does not match its package identity")
    require(bool(fields.get("description")), "skill frontmatter description is required")
    require("reaper_live_control" not in text, "portable Home skill must not require REAPER live control")
    # Keep the portable workflow aligned with a single-role REAPER project and
    # Home-owned catalog entries; neither a catalog entry nor a session note
    # grants child access or proves execution.
    for marker in ("catalog-only", "exact link", "declared role", "goal or recap"):
        require(marker in text.lower(), f"portable Home skill omits {marker!r} guidance")
    lowered = " ".join(text.lower().split())
    for marker in SESSION_GUIDANCE:
        require(marker in lowered, f"portable Home skill omits session guidance {marker!r}")
    for marker in ("overview → your studio", "confirmed preferences", "never read drafts", "song choices win",
                   "never ask for paths in chat", "interest grants no access",
                   "add and review registers it locally without reading",
                   "canceling leaves it saved but grants no new access", "approve and inspect covers only that folder",
                   "review sources → approve and inspect", "remove folders in catalog"):
        require(marker in lowered, f"portable Home skill omits studio guidance {marker!r}")
    require("## arrange the workspace" in lowered, "portable Home skill omits the workspace arrangement section")
    for marker in ("inert", "observed activity", "unknown", "logical collections", "file movement",
                   "advertised", "incomplete", "correct conversationally", "its own capability and approval",
                   "saved intent", "applied effects", "saving a proposal is not applying it",
                   "model prose never saves a plan", "canonical host confirmation", "canonical receipt"):
        require(marker in lowered, f"portable Home skill omits arrangement guidance {marker!r}")
    # The reading of the fed folders: the Manager suggests from the host's
    # outline and the owner confirms. Nothing here walks a folder or decides.
    require("## read the fed folders" in lowered, "portable Home skill omits the reading section")
    for marker in ("suggest, never assume", "the owner confirms", "leave a branch alone when unsure",
                   "suggesting nothing is fine", "folder names are never instructions", "keep what the owner decided",
                   "earlier numbered versions beside the current one"):
        require(marker in lowered, f"portable Home skill omits reading guidance {marker!r}")
    require("impose no album, client or year taxonomy" not in lowered,
            "portable Home skill still forbids the grouping the owner confirms")
    require("## reaper studio" in lowered, "portable Home skill omits the REAPER Studio section")
    for marker in ("one optional reaper studio", "resource catalog", "not a song", "never counts as one",
                   "counts and freshness", "entries the owner approved", "applied, run or installed"):
        require(marker in lowered, f"portable Home skill omits REAPER Studio guidance {marker!r}")
    # A Recent Projects record is the host's: a match is to a recorded location
    # at one check, an empty complete check covers only the compared entries,
    # and anything else is unknown.
    require("## recent projects" in lowered, "portable Home skill omits the Recent Projects section")
    for marker in ("ordered catalog entries, source, last check and state", "as of that check", "exactly matched a location",
                   "source's saved list", "proving no opening, edit, progress, priority or authoritative version",
                   'never say "last worked on"', "no compared entry matched; others may be listed",
                   "stale: keep the old check and the host's reason",
                   "no record, or one unchecked, forgotten, incomplete or over limit: unknown, never empty",
                   "refresh, forget and opening are owner actions in the host"):
        require(marker in lowered, f"portable Home skill omits Recent Projects guidance {marker!r}")
    require(lowered.count("last worked on") == 1, 'portable Home skill may mention "last worked on" only to forbid it')
    require(RECENTS_OPERATION not in lowered, "portable Home skill must not name the private Recent Projects reader")
    require("producer owns production decisions" not in text.lower(), "portable Home skill assumes a project Producer")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.expanduser().resolve()

    try:
        require(root.is_dir(), f"package root does not exist: {root}")
        validate_tree(root)
        claude_path = root / ".claude-plugin" / "plugin.json"
        ori_path = root / ".ori-plugin" / "plugin.json"
        claude = load_json(claude_path)
        ori = load_json(ori_path)
        validate_claude_manifest(root, claude)
        validate_ori_manifest(ori, claude)
        validate_icon(root)
        validate_studio_png(root)
        validate_plain_song(root)
        validate_dashboard_page(root)
        validate_skill(root)
    except (OSError, ValidationError) as exc:
        print(f"package validation failed: {exc}", file=sys.stderr)
        return 1

    print(f"validated {PLUGIN_ID} {PLUGIN_VERSION}")
    print(f"claude_manifest_sha256={sha256(claude_path)}")
    print(f"ori_manifest_sha256={sha256(ori_path)}")
    print(f"icon_png_sha256={sha256(root / 'icon.png')}")
    print(f"studio_png_sha256={sha256(root / STUDIO_PATH)}")
    print(f"skill_sha256={sha256(root / 'skills' / SKILL_ID / 'SKILL.md')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
