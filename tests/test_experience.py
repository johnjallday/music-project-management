"""Validate the Music declaration locally. Eligibility and saves belong to Ori."""

import hashlib
import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validator", ROOT / "scripts/validate-package.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class ExperienceTests(unittest.TestCase):
    def setUp(self):
        self.claude = validator.load_json(ROOT / ".claude-plugin/plugin.json")
        self.ori = validator.load_json(ROOT / ".ori-plugin/plugin.json")
        self.home = self.ori["assistant_program_homes"][0]
        self.profile = self.home["home_profile"]
        self.questions = self.profile["studio_questions"]
        self.answers = self.questions["template_answers"]
        self.experience = self.home["experience"]
        self.art = self.experience["artwork"]
        self.setup = self.experience["setup_intro"]
        self.overview = self.experience["overview"]
        self.actions = self.experience["manager_actions"]
        self.offers = self.actions["suggestions"]

    def validate(self):
        validator.validate_ori_manifest(self.ori, self.claude)

    def reject(self, section, field, *values):
        for value in values:
            with self.subTest(field=field, value=value), patch.dict(section, {field: value}):
                with self.assertRaises(validator.ValidationError):
                    self.validate()

    def test_candidate_and_feature_order(self):
        validator.validate_claude_manifest(ROOT, self.claude)
        self.validate()
        self.assertEqual(self.ori["version"], "0.16.1")
        features = self.ori["requires_host_features"]
        self.assertEqual(len(features), 22)
        self.assertEqual(features[18:], ["home_setup_intro_v1", "home_overview_v1", "home_manager_actions_v1",
                                         "home_studio_questions_v1"])
        for feature in features[18:]:
            self.reject(self.ori, "requires_host_features", [f for f in features if f != feature])
        self.reject(self.ori, "requires_host_features", features[:18] + features[18:][::-1], features + features[-1:])
        self.reject(self.ori, "version", "0.15.0")
        self.reject(self.claude, "version", "0.15.0")

    def test_album_icon_requires_the_reviewed_local_export(self):
        validator.validate_icon(ROOT)
        original = ROOT / "icon.png"
        data = original.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            icon = root / "icon.png"
            with self.assertRaises(validator.ValidationError):
                validator.validate_icon(root)
            for bad in (data[:16] + struct.pack(">I", 257) + data[20:], data[:-1], bytes(128 * 1024 + 1)):
                icon.write_bytes(bad)
                with self.assertRaises(validator.ValidationError):
                    validator.validate_icon(root)
            icon.unlink()
            icon.symlink_to(original)
            with self.assertRaises(validator.ValidationError):
                validator.validate_icon(root)

    def test_schema_and_protocol_need_integer_versions(self):
        for section in (self.ori, self.home, self.experience, self.home["home_profile"],
                        self.home["project_card"], self.home["project_sheet"]):
            self.reject(section, "schema_version", True, 1.0, "1", 2)
        for section in (self.home, self.ori["blueprints"][0]):
            self.reject(section, "version", True, 1.0, 2)
        self.reject(self.ori["protocol"], "max", True, 1.0, 2)
        for attachment in self.home["allowed_project_attachments"]:
            self.reject(attachment, "project_team_schema_version", True, 1.0, 2)

    def test_only_one_home_with_one_experience(self):
        self.reject(self.ori, "assistant_program_homes", [], [self.home, self.home])
        self.reject(self.ori, "experience", self.experience)
        self.reject(self.home, "experience", None, [], "studio")
        del self.home["experience"]
        with self.assertRaisesRegex(validator.ValidationError, "missing keys: experience"):
            self.validate()

    def test_every_object_is_closed_and_all_keys_required(self):
        for section in (self.profile, self.questions, self.answers, self.experience, self.art, self.setup, self.overview,
                        self.overview["stages"][0], self.actions, self.offers[0]):
            self.reject(section, "extra", {"read": "home.projects"})
            for key in list(section):
                with self.subTest(key=key), patch.dict(section):
                    del section[key]
                    with self.assertRaisesRegex(validator.ValidationError, "missing keys"):
                        self.validate()

    def test_interview_only_adds_words_to_the_four_profile_rows(self):
        rows = self.profile["fields"]
        self.assertEqual([row["kind"] for row in rows], ["apps", "main_app", "templates", "defaults"])
        self.reject(self.profile, "fields", rows[:-1], rows[::-1], rows + [rows[0]])
        self.reject(rows[1], "id", "other_daws")
        self.reject(rows[1], "label", "DAWs")
        self.reject(self.profile, "studio_questions", None, [])
        self.reject(self.questions, "template_answers", None, [])
        self.reject(self.questions, "action", "detect")
        self.reject(self.answers, "default", "uses_templates")
        self.reject(self.answers, "read", True)

    def test_prompts_and_template_labels_are_distinct_bounded_plain_text(self):
        prompts = {"main_daw", "other_daws", "templates", "template_picks", "resources", "workflow", "goal", "review"}
        self.assertEqual(set(self.questions), prompts | {"template_answers"})
        self.assertEqual(set(self.answers), {"uses_templates", "wants_to_try_templates", "scratch"})
        self.reject(self.questions, "review", self.questions["goal"])
        self.reject(self.answers, "scratch", self.answers["uses_templates"])
        for section, fields, limit in ((self.questions, prompts, 120), (self.answers, list(self.answers), 60)):
            for field in fields:
                with self.subTest(field=field), patch.dict(section, {field: "é" * limit}):
                    self.validate()
                    self.reject(section, field, "é" * (limit + 1), "", " Ask", "a\nb", "\u202ehi", "<b>Hi</b>",
                                "~/Music", "https://example.org", "{path}", None, {"grant": True})

    def test_repeated_json_keys_do_not_override_earlier_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plugin.json"
            path.write_text('{"experience":{"action":"run","action":"recap"}}', encoding="utf-8")
            with self.assertRaisesRegex(validator.ValidationError, "duplicate JSON key"):
                validator.load_json(path)

    def test_visible_copy_is_inert_single_line_text(self):
        self.reject(self.setup, "title", "", " ", " song", "song ", None, 5, [], "a\nb", "a\tb",
                    "a\u0085b", "a\u2028b", "a\u2029b", "a\u202eb", "a\u200bb", "a\ud800b",
                    "<b>Go</b>", "**Go**", "[Go]", "https://example.org", "www.example.org",
                    "mailto:name@example.org", "a/b", "a\\b", "a{song}", "$song", "%s")
        self.reject(self.setup, "benefits", ["Valid", "a\nb"], ["<label>"])
        self.reject(self.actions, "steps", ["Listen", "Edit", "{{name}}"])
        self.reject(self.overview["stages"][0], "label", "a<b", "a>b", "a{b", "a}b")
        self.reject(self.art, "alt", "", "studio.png", "A studio\nwith a guitar")

    def test_copy_limits_count_characters(self):
        fields = [(self.art, "alt", 240), (self.setup, "intro", 240), (self.overview, "intro", 240),
                  (self.overview["stages"][0], "label", 40), (self.setup, "title", 120),
                  (self.actions, "default_goal", 120), (self.offers[-1], "label", 120),
                  (self.offers[-1], "title", 120)]
        for key in ("welcome", "active", "recent", "team", "other", "empty"):
            fields.append((self.overview, key, 120))
        for section, field, limit in fields:
            with self.subTest(field=field), patch.dict(section, {field: "é" * limit}):
                self.validate()
                self.reject(section, field, "é" * (limit + 1), "", None)

    def test_benefits_and_session_steps_have_independent_bounds(self):
        self.setup["benefits"] = ["é" * 120]
        self.actions["steps"] = ["Listen", "é" * 100, "Leave a note"]
        self.validate()
        self.reject(self.setup, "benefits", [], ["a", "b", "c", "d"], ["a", "a"], ["a" * 121], "one")
        self.reject(self.actions, "steps", None, ["a", "b"], ["a", "b", "c", "d"],
                    ["a", "b", "a"], ["a", "b", "c" * 101], ["a", "b", {}])

    def test_overview_panel_order_and_stage_vocabulary(self):
        self.assertEqual(self.overview["panels"], ["projects", "team"])
        self.assertEqual(self.overview["other"], "Other suggestions")
        self.overview["panels"].reverse()
        self.overview["stages"] = [{"id": "writing", "label": "Writing"}]
        self.validate()
        self.reject(self.overview, "panels", ["projects"], ["team", "team"], ["team", "files"], None)
        stage = self.overview["stages"][0]
        self.reject(self.overview, "stages", [], [None], [stage, stage], [stage] * 7)
        self.reject(stage, "id", "helper", "active", "review", [])

    def test_one_ordered_path_from_recap_to_manual_planning_and_separate_details(self):
        self.assertEqual([(s["evidence"], s["action"]) for s in self.offers], [
            ("open_goal", "recap"), ("no_active", "choose_active"), ("recap", "plan_session"),
            ("priority", "plan_session"), ("next_action", "plan_session"), ("active", "plan_session"),
            ("details_available", "review_details"),
        ])
        self.assertEqual(self.offers[1]["label"], "Choose active songs")
        self.assertEqual(self.offers[-1]["label"], "Review song details")
        for index in range(len(self.offers) - 1):
            swapped = self.offers.copy()
            swapped[index], swapped[index + 1] = swapped[index + 1], swapped[index]
            self.reject(self.actions, "suggestions", swapped)

    def test_missing_duplicate_or_unsupported_suggestions(self):
        self.reject(self.actions, "suggestions", [], self.offers[:-1], self.offers + self.offers[-1:],
                    self.offers[:1] + self.offers[:-1], self.offers[:-1] + [None])
        self.reject(self.offers[0], "action", "plan_session", "open_daw", "run", None)
        self.reject(self.offers[3], "evidence", "last_saved", "recent", "recap", [])
        self.reject(self.offers[-1], "action", "read_details", "plan_session")

    def test_manager_and_skill_preserve_evidence_and_approval_boundaries(self):
        validator.validate_skill(ROOT)
        manager = self.home["roles"][0]
        prompt = manager["system_prompt"]
        for words in ("recent save", "editable goal", "exact-link", "canonical host confirmation"):
            self.reject(manager, "system_prompt", prompt.replace(words, ""))
        with tempfile.TemporaryDirectory() as folder:
            relative = Path("skills/music-project-management/SKILL.md")
            skill = Path(folder) / relative
            skill.parent.mkdir(parents=True)
            text = (ROOT / relative).read_text(encoding="utf-8")
            for words in ("switch songs", "timed manual plan", "exact link", "goal or recap",
                          "confirmed preferences", "Never read drafts", "Never ask for paths in chat",
                          "Add and review", "Approve and inspect", "Review sources → Approve and inspect",
                          "Interest grants no access", "Canceling leaves it saved but grants no new access",
                          "numbered versions beside the current one"):
                skill.write_text(text.replace(words, "", 1), encoding="utf-8")
                with self.subTest(words=words), self.assertRaises(validator.ValidationError):
                    validator.validate_skill(Path(folder))

    def test_dashboard_keeps_its_existing_reads_and_screens(self):
        dashboard = self.ori["dashboard"]
        validator.validate_dashboard_page(ROOT)
        self.assertEqual(dashboard["reads"], ["home.projects", "home.sheet", "home.labels", "home.fill"])
        self.assertEqual(dashboard["screens"], ["home.project", "home.project_list", "home.fill"])
        self.reject(dashboard, "reads", dashboard["reads"] + ["home.overview"])
        self.reject(dashboard, "screens", ["home.project", "home.fill"], dashboard["screens"] + ["plan_session"])
        self.reject(self.ori, "services", [{"id": "studio"}])
        self.reject(self.ori, "capabilities", ["read_details"])
        self.reject(self.home, "suggestion_required_capabilities", ["read_details"])

    def test_only_the_reviewed_png_path_and_digest(self):
        self.assertEqual(self.art["path"], "artwork/studio.png")
        digest = hashlib.sha256((ROOT / self.art["path"]).read_bytes()).hexdigest()
        self.assertEqual(self.art["sha256"], digest)
        self.reject(self.art, "path", "/studio.png", "../studio.png", "artwork/../artwork/studio.png",
                    "artwork\\studio.png", "artwork/studio.svg", "https://example.org/studio.png")
        self.reject(self.art, "sha256", digest.upper(), digest[:-1], "0" * 64, None)


class StudioArtworkTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.path = self.root / "artwork/studio.png"
        self.path.parent.mkdir()
        self.original = ROOT / "artwork/studio.png"
        self.png = self.original.read_bytes()

    def test_approved_transparent_export(self):
        validator.validate_studio_png(ROOT)
        self.assertEqual(struct.unpack_from(">IIBB", self.png, 16), (1100, 940, 8, 6))
        self.assertLessEqual(len(self.png), 1 << 20)

    def test_missing_non_file_or_extra_assets(self):
        with self.assertRaises(validator.ValidationError):
            validator.validate_studio_png(self.root)
        self.path.mkdir()
        with self.assertRaises(validator.ValidationError):
            validator.validate_studio_png(self.root)
        self.path.rmdir()
        self.path.write_bytes(self.png)
        self.path.with_suffix(".svg").write_text("<svg/>", encoding="utf-8")
        with self.assertRaisesRegex(validator.ValidationError, "only studio.png"):
            validator.validate_studio_png(self.root)

    def test_file_and_parent_symlinks_even_with_correct_content(self):
        self.path.symlink_to(self.original)
        with self.assertRaises(validator.ValidationError):
            validator.validate_studio_png(self.root)
        self.path.unlink()
        self.path.parent.rmdir()
        self.path.parent.symlink_to(self.original.parent, target_is_directory=True)
        with self.assertRaises(validator.ValidationError):
            validator.validate_studio_png(self.root)

    def test_size_format_dimensions_and_integrity(self):
        for data, reason in (
            (bytes((1 << 20) + 1), "1 MiB"), (b"<svg/>", "PNG header"), (self.png[:24], "PNG header"),
            (self.png[:16] + struct.pack(">II", 0, 940) + self.png[24:], "dimensions"),
            (self.png[:16] + struct.pack(">II", 1601, 940) + self.png[24:], "dimensions"),
            (self.png[:16] + struct.pack(">II", 1100, 1601) + self.png[24:], "dimensions"),
            (self.png[:25] + b"\x02" + self.png[26:], "RGBA"),
            (self.png[:-1], "differs"), (self.png + b"unexpected", "differs"),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(validator.ValidationError, reason):
                self.path.write_bytes(data)
                validator.validate_studio_png(self.root)
