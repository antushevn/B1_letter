"""telc Deutsch B1 writing practice with AI grading."""

import time

import streamlit as st

from ..common import storage
from ..letter.telc import CRITERIA, DURATION_SECONDS, MAX_POINTS, SOURCE, load_tasks, next_task, resume_deck
from ..letter.telc_grader import auto_grade
from .widgets import render_assessment

LABELS = {
    "ru": {
        "intro": "30 минут · один ответ на письмо · четыре пункта",
        "expired": "Время вышло. Можно закончить текст, но это уже сверх 30 минут.",
        "skip": "Другое задание", "check": "Проверить с ИИ", "retry": "Повторить проверку",
        "notice": "Это тренировочная оценка письма, не результат всего экзамена.",
        "wrong_situation": "Тема подходит, но ситуация понята неверно", "off_topic": "Не по теме",
        "error": "Не удалось проверить письмо. Текст остался на странице. Попробуйте ещё раз.",
        "tips": "Необязательные варианты (без штрафа)", "covered": "Есть ответ", "missing": "Не раскрыто",
        "source": "Официальный пробный тест и критерии",
        "original": "Тренировочное задание · сгенерировано по формату telc, не официальное",
        "official": "Задание по официальному материалу · ниже дан пересказ, PDF можно открыть для справки",
        "official_instruction": "Напишите ответ адресату и раскройте все четыре пункта. Ссылка на исходный PDF — дополнительная.",
        "summary_notice": "Проверка по кратко переформулированному содержанию оригинального задания.",
    },
    "de": {
        "intro": "30 Minuten · eine Antwort per E-Mail · vier Leitpunkte",
        "expired": "Die Zeit ist abgelaufen. Weiterschreiben zählt als Üben außerhalb der 30 Minuten.",
        "skip": "Andere Aufgabe", "check": "Mit KI bewerten", "retry": "Erneut versuchen",
        "notice": "Übungsbewertung für Schreiben, kein Gesamtergebnis der Prüfung.",
        "wrong_situation": "Thema getroffen, Situation verfehlt", "off_topic": "Thema verfehlt",
        "error": "Die KI-Bewertung ist fehlgeschlagen. Dein Text ist noch da. Versuche es erneut.",
        "tips": "Optionale Stilvarianten (ohne Abzug)", "covered": "Bearbeitet", "missing": "Nicht bearbeitet",
        "source": "Offizieller Übungstest mit Kriterien",
        "original": "KI-erstellte Übungsaufgabe im telc-Format · keine Originalprüfungsaufgabe",
        "official": "Aufgabe nach offiziellem Material · die Zusammenfassung steht hier, das PDF ist optional",
        "official_instruction": "Antworte der Person und gehe auf alle vier Punkte ein. Das Original-PDF ist eine zusätzliche Quelle.",
        "summary_notice": "Die Bewertung nutzt eine sinngemäße Zusammenfassung der Originalaufgabe.",
    },
    "en": {
        "intro": "30 minutes · one email reply · four points",
        "expired": "Time is up. You can finish the text, but that is outside the 30-minute practice window.",
        "skip": "Different task", "check": "Check with AI", "retry": "Try again",
        "notice": "Practice writing score only, not the result of the full exam.",
        "wrong_situation": "Right topic, wrong situation", "off_topic": "Off topic",
        "error": "Could not obtain an AI rating. Your text is still here. Please try again.",
        "tips": "Optional alternatives (not penalized)", "covered": "Covered", "missing": "Not covered",
        "source": "Official practice test and criteria",
        "original": "AI-authored practice scenario in telc format · not an official exam item",
        "official": "Based on official material · the paraphrased task is below; the PDF is optional",
        "official_instruction": "Reply to the sender and cover all four points. The source PDF is optional.",
        "summary_notice": "Grading uses a paraphrased summary of the original task.",
    },
}

STATE = "telc_practice"
DECK = "telc_deck"


def _start():
    tasks = load_tasks()
    deck = st.session_state.get(DECK)
    if deck is None:
        # Resume across browser sessions from completed letters when available.
        # History is read-only here; an unavailable backend must not block practice.
        try:
            remaining, previous = resume_deck(tasks, storage.load_attempts(module="letter"))
        except Exception:
            remaining, previous = [], None
        deck = {"remaining": remaining, "previous": previous}
    task, remaining = next_task(tasks, deck.get("remaining", []), deck.get("previous"))
    st.session_state[DECK] = {"remaining": remaining, "previous": task["id"],
                              "serial": deck.get("serial", 0) + 1}
    st.session_state[STATE] = {
        "task": task, "started": time.monotonic(), "letter": None, "auto": None,
    }


@st.fragment(run_every="1s")
def _timer(started, expired):
    seconds = max(0, DURATION_SECONDS - int(time.monotonic() - started))
    st.metric("⏱", f"{seconds // 60:02}:{seconds % 60:02}")
    if not seconds:
        st.warning(expired)


def _task_view(T, labels, task):
    st.subheader(T["task"])
    if task.get("source_kind") == "official_link":
        st.caption(labels["official"])
        st.write(task["intro"])
        st.markdown(task["incoming"].replace("\n", "  \n"))
        st.write(labels["official_instruction"])
        for point in task["points"]:
            st.markdown(f"- {point}")
        st.link_button(task["source_label"], task["source_url"])
        return
    st.caption(labels["original"])
    st.write(task["intro"])
    st.markdown(task["incoming"].replace("\n", "  \n"))
    st.write(task["instruction"])
    for point in task["points"]:
        st.markdown(f"- {point}")
    st.caption("Wählen Sie eine sinnvolle Reihenfolge. Denken Sie an einen passenden Betreff, "
               "eine Anrede, eine Einleitung und einen passenden Schluss.")


def _save(practice, result):
    task = practice["task"]
    storage.save_attempt({
        "topic": task["title"], "task_id": task["id"], "user_letter": practice["letter"],
        "elapsed_seconds": practice["elapsed_seconds"], "mode": "auto",
        "language": st.session_state.language, "task": task, **result,
    }, module="letter")


def _assessment(T, labels, result, task):
    points = f"{result['telc_points']} / {MAX_POINTS}"
    st.caption(labels["notice"])
    if task.get("source_kind") == "official_link":
        st.caption(labels["summary_notice"])
    render_assessment(T, {**result, "score": points}, CRITERIA, T["letter_criterion_labels"],
                      T["missing"], show_error_weight=False)
    for key in CRITERIA[1:]:
        reason = result["rationales"].get(key)
        if reason:
            st.caption(f"{T['letter_criterion_labels'][key]}: {reason}")
    if result["style_tips"]:
        with st.expander(labels["tips"]):
            for tip in result["style_tips"]:
                st.write(tip)
    if result["situation"] != "on_task":
        st.caption(labels[result["situation"]])
    for covered, point, detail in zip(result["covered"], task["points"], result["evidence"]):
        detail_line = detail.get("quote") if covered else detail.get("reason")
        status = labels["covered" if covered else "missing"]
        st.text(f"{'✓' if covered else '○'} {point} · {status}"
                + (f" — {detail_line}" if isinstance(detail_line, str) and detail_line else ""))


def _grade(T, practice):
    with st.spinner(T["evaluating"]):
        try:
            result = auto_grade(practice["task"], practice["letter"], st.session_state.language)
        except Exception:
            return
        practice["auto"] = result
        _save(practice, result)


def render(T):
    labels = LABELS.get(st.session_state.language, LABELS["en"])
    st.header("telc Deutsch B1 · Schreiben")
    st.caption(labels["intro"])
    st.markdown(f"[{labels['source']}]({SOURCE})")
    practice = st.session_state.get(STATE)
    if practice is None:
        if st.button(T["start_button"], type="primary", key="telc_start"):
            _start()
            st.rerun()
        return

    task = practice["task"]
    key = st.session_state[DECK]["serial"]
    _task_view(T, labels, task)
    if practice["letter"] is None:
        _timer(practice["started"], labels["expired"])
        letter = st.text_area(T["letter_label"], height=320, key=f"telc_letter_{key}")
        st.caption(f"{T['words']}: {len(letter.split())}")
        check, skip = st.columns(2)
        if check.button(labels["check"], type="primary", disabled=not letter.strip(), key="telc_finish"):
            practice["letter"] = letter.strip()
            practice["elapsed_seconds"] = int(time.monotonic() - practice["started"])
            _grade(T, practice)
            st.rerun()
        if skip.button(labels["skip"], key="telc_skip"):
            _start()
            st.rerun()
        return

    with st.expander(T["your_letter"], expanded=True):
        st.text(practice["letter"])
    if practice["auto"] is None:
        st.error(labels["error"])
        if st.button(labels["retry"], key="telc_retry", type="primary"):
            _grade(T, practice)
            st.rerun()
    else:
        _assessment(T, labels, practice["auto"], task)
    if st.button(T["new_exercise"], key="telc_new"):
        _start()
        st.rerun()
