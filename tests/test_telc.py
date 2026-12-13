import random
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.grammar.logic import check_exercise
from src.letter.telc import load_tasks, next_task, score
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
        self.assertEqual(len(tasks), 12)
        self.assertEqual({t["register"] for t in tasks}, {"informal", "semiformal"})
        for seed in range(25):
            remaining, previous, drawn = [], None, []
            rng = random.Random(seed)
            for _ in tasks:
                task, remaining = next_task(tasks, remaining, previous, rng)
                drawn.append(task["id"])
                previous = task["id"]
            self.assertEqual(len(set(drawn)), len(tasks))
            self.assertNotEqual(next_task(tasks, remaining, previous, rng)[0]["id"], previous)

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
    def test_app_manual_and_mock_ai_same_frozen_reply(self):
        with patch("src.common.storage.save_attempt") as save, patch(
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
            old_task = at.session_state["telc_practice"]["task"]["id"]
            at.button(key="telc_skip").click().run()
            self.assertNotEqual(old_task, at.session_state["telc_practice"]["task"]["id"])
            self.assertTrue(at.button(key="telc_finish").disabled)
            at.text_area[0].set_value("Danke!").run()
            self.assertFalse(at.button(key="telc_finish").disabled)
            at.button(key="telc_finish").click().run()
            self.assertFalse(at.exception)
            self.assertEqual(grade.call_count, 0)
            at.radio[0].set_value("on_task")
            for box in at.checkbox:
                box.check()
            at.selectbox(key="telc_band_2_communicative_structure").set_value("B")
            at.selectbox(key="telc_band_2_linguistic_accuracy").set_value("A")
            next(b for b in at.button if b.key and b.key.startswith("FormSubmitter")).click().run()
            self.assertFalse(at.exception)
            self.assertEqual(save.call_args.args[0]["telc_points"], 39)
            self.assertEqual(save.call_args.args[0]["mode"], "manual")

            at.button(key="telc_auto").click().run()
            self.assertFalse(at.exception)
            self.assertTrue(at.error)
            self.assertEqual(save.call_count, 1)
            at.button(key="telc_auto").click().run()
            self.assertFalse(at.exception)
            self.assertFalse(at.error)
            self.assertEqual(grade.call_args.args[1], "Danke!")
            self.assertEqual(save.call_args.args[0]["telc_points"], 39)
            self.assertEqual(save.call_args.args[0]["mode"], "auto")
            self.assertEqual(save.call_count, 2)
