"""Offline tasks and deterministic scoring for Zertifikat Deutsch / telc Deutsch B1."""

import json
import random
from functools import lru_cache
from pathlib import Path

RUBRIC = "telc-deutsch-b1-v1"
DURATION_SECONDS = 30 * 60
CRITERIA = ("content", "communicative_structure", "linguistic_accuracy")
BANDS = {"A": 5, "B": 3, "C": 1, "D": 0}
MAX_POINTS = 3 * 3 * BANDS["A"]
SITUATIONS = ("on_task", "wrong_situation", "off_topic")
SOURCE = "https://shop.telc.net/media/catalog/product/file/2/0/20201225_5061-b00-010301_web.pdf"
BANK = Path(__file__).resolve().parents[2] / "data" / "telc_topics.json"


@lru_cache(maxsize=1)
def load_tasks() -> tuple[dict, ...]:
    tasks = json.loads(BANK.read_text(encoding="utf-8"))
    seen = set()
    for task in tasks:
        fields = ("id", "family", "title", "intro", "incoming", "instruction")
        if not all(isinstance(task.get(k), str) and task[k].strip() for k in fields):
            raise ValueError("Invalid telc task fields")
        if task["id"] in seen or task.get("register") not in {"informal", "semiformal"}:
            raise ValueError("Invalid telc task ID or register")
        points = task.get("points", [])
        if len(points) != 4 or not all(isinstance(s, str) and s.strip() for s in points):
            raise ValueError("A telc B1 task needs four Leitpunkte")
        if len(set(points)) != 4:
            raise ValueError("Leitpunkte must be distinct")
        seen.add(task["id"])
    if not tasks:
        raise ValueError("The telc task bank is empty")
    return tuple(tasks)


def next_task(tasks, remaining, previous_id=None, rng=random):
    """Shuffle without replacement; avoid consecutive scenarios of the same family."""
    pool = {t["id"]: t for t in tasks}
    available = [pool[i] for i in remaining if i in pool] or list(tasks)
    last_family = pool.get(previous_id, {}).get("family")
    choices = ([t for t in available if t["family"] != last_family and t["id"] != previous_id]
               or [t for t in available if t["id"] != previous_id]
               or available)
    task = rng.choice(choices)
    return task, [t["id"] for t in available if t["id"] != task["id"]]


def score(situation, covered, communication, accuracy):
    """Apply telc's aggregation and distinguish wrong audience from off-topic."""
    if situation not in SITUATIONS:
        raise ValueError("Invalid task classification")
    if len(covered) != 4 or not all(type(item) is bool for item in covered):
        raise ValueError("Four binary Leitpunkt judgments required")
    if not all(isinstance(band, str) and band in BANDS for band in (communication, accuracy)):
        raise ValueError("Invalid language band")
    content = ("D", "D", "C", "B", "A")[sum(covered)]
    if situation == "wrong_situation":
        content = "D"
    if situation == "off_topic":
        content = communication = accuracy = "D"
        covered = [False] * 4
    bands = dict(zip(CRITERIA, (content, communication, accuracy)))
    return {
        "rubric": RUBRIC,
        "situation": situation,
        "covered": list(covered),
        "criterion_scores": bands,
        "telc_points": 3 * sum(BANDS[band] for band in bands.values()),
    }
