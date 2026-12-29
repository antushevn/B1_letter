import random
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.grammar.logic import check_exercise
from src.letter.telc import load_tasks, next_task, resume_deck, score
from src.letter.telc_grader import parse_assessment


class ScoringTests(unittest.TestCase):
    def test_content_counts_and_scale(self):
        for count, band, total in [(4, "A", 33), (3, "B", 27), (2, "C", 21),
                                   (1, "D", 18), (0, "D", 18)]:
            with self.subTest(count=count):
                r = score("on_task", [True] * count + [False] * (4 - count), "B", "B")
                self.assertEqual((r["criterion_scores"]["content"], r["telc_points"]),
                                 (band, total))
        self.assertEqual(score("on_task", [True] * 4, "A", "A")["telc_points"], 45)

    def test_situation_rules(self):
        self.assertEqual(score("wrong_situation", [True] * 4, "A", "B")["telc_points"], 24)
        self.assertEqual(score("off_topic", [True] * 4, "A", "B")["telc_points"], 0)
        self.assertEqual(score("on_task", [True] * 4, "B", "D")["telc_points"], 24)

    def test_deck_has_no_repeats(self):
        tasks = load_tasks()
        self.assertEqual(len(tasks), 20)
        official = [t for t in tasks if t["source_kind"] == "official_link"]
        self.assertEqual(len(official), 2)
        original = [t for t in tasks if t["source_kind"] == "original"]
        self.assertEqual(len(original), 18)
        self.assertTrue(all(60 <= len(t["incoming"].split()) <= 125 for t in original))
        self.assertEqual(sum(t["register"] == "informal" for t in original), 9)
        self.assertEqual({t["register"] for t in tasks}, {"informal", "semiformal"})
        for seed in range(25):
            remaining, previous, drawn = [], None, []
            rng = random.Random(seed)
            for _ in tasks:
                task, remaining = next_task(tasks, remaining, previous, rng)
                drawn.append(task["id"])
                previous = task["id"]
            self.assertEqual(len(set(drawn)), len(tasks))
            self.assertEqual(set(drawn[:2]), {t["id"] for t in official})
            self.assertTrue(all(t["source_kind"] == "original"
                                for t in tasks if t["id"] in drawn[2:]))
            self.assertNotEqual(next_task(tasks, remaining, previous, rng)[0]["id"], previous)

    def test_resume_deck_from_completed_tasks(self):
        tasks = load_tasks()
        ids = [t["id"] for t in tasks]
        first, rest = next_task(tasks, [], rng=random.Random(1))
        remaining, previous = resume_deck(tasks, [
            {"task_id": "legacy"}, {"task_id": first["id"]},
            {"task_id": first["id"]}, {},
        ])
        self.assertEqual(set(remaining), set(rest))
        self.assertEqual(previous, first["id"])
        second, _ = next_task(tasks, remaining, previous, rng=random.Random(2))
        self.assertNotEqual(second["id"], first["id"])
        self.assertEqual(second["source_kind"], "official_link")
        remaining, previous = resume_deck(tasks, [{"task_id": x} for x in ids])
        self.assertEqual(remaining, ids)
        self.assertEqual(previous, ids[-1])
        remaining, previous = resume_deck(tasks, [{"task_id": x} for x in ids + [ids[0]]])
        self.assertEqual(remaining, ids[1:])
        self.assertEqual(previous, ids[0])

    def test_grammar_word_order(self):
        ex = {"type": "gap", "prompt": "Ich lerne Deutsch, weil ich in Deutschland ___. (arbeiten)",
              "accepted": ["arbeite"]}
        self.assertTrue(check_exercise(ex, "arbeite"))
        self.assertTrue(check_exercise(ex, "Ich lerne Deutsch, weil ich in Deutschland arbeite."))
        self.assertFalse(check_exercise(ex, "Ich lerne Deutsch, weil ich arbeite in Deutschland."))
        ex = {"type": "gap", "prompt": "Ich sehe ___ Mann.", "accepted": ["den"]}
        self.assertTrue(check_exercise(ex, "den Mann"))
        self.assertFalse(check_exercise(ex, "Mann den"))

    def test_ai_evidence_and_no_fake_total(self):
        data = {"situation": "on_task", "points": [{"covered": True, "quote": "am Freitag"}]
                + [{"covered": False}] * 3, "communicative_structure": "B",
                "linguistic_accuracy": "A", "feedback": "Gut verständlich.",
                "rationales": {"communicative_structure": "Klar.", "linguistic_accuracy": "Korrekt."},
                "telc_points": 999, "style_tips": ["Eine Alternative"], "errors": [
                    {"original": "Erfunden", "correction": "Korrektur"},
                    {"original": "am Freitag", "correction": "am Freitag"},
                    {"original": "danke shön", "correction": "danke schön", "severity": "minor"}]}
        result = parse_assessment(data, "Ich komme am Freitag, danke shön!")
        self.assertEqual(result["telc_points"], 24)
        self.assertEqual(len(result["errors"]), 1)
        self.assertEqual(result["style_tips"], ["Eine Alternative"])
        data["points"][0]["quote"] = "am Donnerstag"
        with self.assertRaises(ValueError):
            parse_assessment(data, "Ich komme am Freitag.")


class AppTests(unittest.TestCase):
    def test_completed_official_tasks_continue_to_inline_practice(self):
        official = [t for t in load_tasks() if t["source_kind"] == "official_link"]
        history = [{"module": "letter", "task_id": t["id"]} for t in official]
        with patch("src.common.storage.load_attempts", return_value=history) as load:
            at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                   default_timeout=20).run()
            at.button(key="telc_start").click().run()
            self.assertFalse(at.exception)
            task = at.session_state["telc_practice"]["task"]
            self.assertEqual(task["source_kind"], "original")
            self.assertTrue(any(task["incoming"].splitlines()[0] in item.value
                                for item in at.markdown))
            for point in task["points"]:
                self.assertTrue(any(point in item.value for item in at.markdown))
            self.assertFalse(at.get("link_button"))
            self.assertFalse(at.radio)
            load.assert_called_once_with(module="letter")

    def test_ai_grading_retries_same_reply_and_saves_once(self):
        with patch("src.common.storage.load_attempts", return_value=[]), patch("src.common.storage.save_attempt") as save, patch(
            "src.ui.letter_view.auto_grade"
        ) as grade:
            grade.side_effect = [
                ValueError("invalid result"),
                {**score("on_task", [True] * 4, "B", "A"), "style_tips": [],
                 "rationales": {}, "feedback": "OK", "evidence": [{}] * 4},
            ]
            at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()
            self.assertFalse(at.exception)
            at.button(key="telc_start").click().run()
            self.assertFalse(at.exception)
            task = at.session_state["telc_practice"]["task"]
            old_task = task["id"]
            self.assertEqual(task["source_kind"], "official_link")
            self.assertEqual(len(at.get("link_button")), 1)
            self.assertEqual(at.get("link_button")[0].proto.url, task["source_url"])
            at.button(key="telc_skip").click().run()
            self.assertNotEqual(old_task, at.session_state["telc_practice"]["task"]["id"])
            self.assertTrue(at.button(key="telc_finish").disabled)
            at.text_area[0].set_value("Danke!").run()
            self.assertFalse(at.button(key="telc_finish").disabled)
            at.button(key="telc_finish").click().run()
            self.assertFalse(at.exception)
            self.assertFalse(at.tabs)
            self.assertFalse(at.radio)
            self.assertFalse(at.checkbox)
            self.assertEqual(grade.call_count, 1)
            self.assertTrue(at.error)
            save.assert_not_called()
            at.button(key="telc_retry").click().run()
            self.assertFalse(at.exception)
            self.assertFalse(at.error)
            self.assertEqual(grade.call_args.args[1], "Danke!")
            self.assertEqual(save.call_args.args[0]["telc_points"], 39)
            self.assertEqual(save.call_args.args[0]["mode"], "auto")
            at.run()
            self.assertEqual(grade.call_count, 2)
            self.assertEqual(grade.call_args_list[0], grade.call_args_list[1])
            save.assert_called_once()
            at.button(key="telc_new").click().run()
            self.assertEqual(at.text_area[0].value, "")
