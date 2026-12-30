import random
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.grammar.logic import check_exercise
from src.letter.telc import load_tasks, next_task, resume_deck, score
from src.letter.telc_grader import CONTENT, LANGUAGE, auto_grade, parse_assessment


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
        self.assertEqual(len(tasks), 30)
        practice = [t for t in tasks if t["source_kind"] == "original"]
        self.assertEqual(len(practice), 28)
        for task in practice:
            self.assertEqual(task["source_kind"], "original")
            lines = task["incoming"].splitlines()
            self.assertIn(lines[0], {"Hallo,", "Guten Tag,"})
            self.assertGreaterEqual(len(lines), 4)  # greeting, body, closing, sender
            self.assertTrue(60 <= len(task["incoming"].split()) <= 125)
        self.assertEqual(sum(t["register"] == "informal" for t in practice), 14)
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

    def test_changing_task_points_only_affects_content(self):
        task = load_tasks()[0]
        letter = "Liebe Marianne, im Mai ist es schön. Bring bitte eine Jacke mit!"
        two_points = [{"covered": True, "quote": "im Mai"},
                      {"covered": True, "quote": "eine Jacke"}]
        content = {"situation": "on_task", "points": two_points + [{"covered": False}] * 2,
                   "feedback": "Zwei Punkte."}
        wording = {"communicative_structure": "B", "linguistic_accuracy": "A",
                   "rationales": {"communicative_structure": "Eine Empfehlung.",
                                  "linguistic_accuracy": "Gut verständlich."}}
        other_task = {**task, "points": ["Anreise", "Jahreszeit", "Unterkunft", "Vorbereitung"]}
        other_content = {**content, "points": [{"covered": False}, two_points[0],
                                               {"covered": False}, {"covered": False}]}

        with patch("src.letter.telc_grader._request_assessment",
                   side_effect=[content, wording, other_content, wording]) as request:
            first = auto_grade(task, letter, "de")
            second = auto_grade(other_task, letter, "de")

        calls = request.call_args_list
        self.assertEqual([call.args[0] for call in calls], [CONTENT, LANGUAGE] * 2)
        self.assertEqual(calls[0].args[1]["task"], task)
        self.assertEqual(calls[2].args[1]["task"], other_task)
        self.assertEqual(calls[1], calls[3])
        self.assertEqual(set(calls[1].args[1]), {"candidate_submission", "feedback_language",
                         "register", "situation_context", "allowed_error_categories"})
        self.assertEqual(calls[1].args[1]["situation_context"], task["intro"])
        self.assertEqual((first["telc_points"], second["telc_points"]), (27, 24))


class AppTests(unittest.TestCase):
    def test_retired_summary_in_history_continues_to_full_letter(self):
        history = [{"module": "letter", "task_id": task_id} for task_id in
                   ("official-bamf-archival-2", "telc-2021-uebungstest-1-marianne")]
        with patch("src.common.storage.load_attempts", return_value=history) as load:
            at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                   default_timeout=20).run()
            at.button(key="telc_start").click().run()
            self.assertFalse(at.exception)
            task = at.session_state["telc_practice"]["task"]
            self.assertEqual(task["source_kind"], "official_link")
            self.assertTrue(task["incoming"].endswith("Herzliche Grüße\nIhre Irmgard Gärtner"))
            self.assertTrue(any(item.value.split() == task["incoming"].split() for item in at.markdown))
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
            self.assertFalse(at.get("link_button"))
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
