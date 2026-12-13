"""telc Deutsch B1 writing practice, with independent manual and AI ratings."""

import time

import streamlit as st

from ..common import storage
from ..letter.telc import BANDS, CRITERIA, DURATION_SECONDS, MAX_POINTS, SOURCE, SITUATIONS
from ..letter.telc import load_tasks, next_task, score
from ..letter.telc_grader import auto_grade
from .widgets import render_assessment

LABELS = {
    "ru": ("30 минут · один ответ на письмо · четыре пункта",
           "Время вышло. Можно закончить текст, но это уже сверх 30 минут.",
           "Другое задание", "Закончить письмо", "Оценить вручную", "Оценить с ИИ",
           "Это тренировочная оценка письма, не результат всего экзамена.",
           "Отметьте пункты, которые раскрыты понятно и по делу.",
           "Ситуация подходит", "Тема подходит, но ситуация понята неверно", "Не по теме",
           "Не удалось получить оценку ИИ. Текст сохранён на этой странице; можно повторить или оценить вручную.",
           "Необязательные варианты (без штрафа)", "Есть ответ", "Не раскрыто",
           "Сохранить ручную оценку", "Официальный пробный тест и критерии"),
    "de": ("30 Minuten · eine Antwort per E-Mail · vier Leitpunkte",
           "Die Zeit ist abgelaufen. Weiterschreiben zählt als Üben außerhalb der 30 Minuten.",
           "Andere Aufgabe", "Text abschließen", "Manuell bewerten", "Mit KI bewerten",
           "Übungsbewertung für Schreiben, kein Gesamtergebnis der Prüfung.",
           "Markiere die verständlich und passend bearbeiteten Leitpunkte.",
           "Situation getroffen", "Thema getroffen, Situation verfehlt", "Thema verfehlt",
           "Die KI-Bewertung ist fehlgeschlagen. Dein Text ist noch da. Versuche es erneut oder bewerte ihn manuell.",
           "Optionale Stilvarianten (ohne Abzug)", "Bearbeitet", "Nicht bearbeitet",
           "Manuelle Bewertung speichern", "Offizieller Übungstest mit Kriterien"),
    "en": ("30 minutes · one email reply · four points",
           "Time is up. You can finish the text, but that is outside the 30-minute practice window.",
           "Different task", "Finish writing", "Manual rating", "AI rating",
           "Practice writing score only, not the result of the full exam.",
           "Check each point addressed clearly and appropriately.",
           "On task", "Right topic, wrong situation", "Off topic",
           "Could not obtain an AI rating. Your text is still here; retry or rate it manually.",
           "Optional alternatives (not penalized)", "Covered", "Not covered",
           "Save manual rating", "Official practice test and criteria"),
}

# Paraphrases of the telc bands for use by a human assessor.
BAND_GUIDE = {
    "communicative_structure": {
        "A": "Gut zusammenhängend, angemessen für den Empfänger; ausreichend vielfältige Ausdrucksmittel.",
        "B": "Passende, verständlich verbundene einfache Sätze; Ausdruck reicht für die Alltagssituation.",
        "C": "Einfacher Austausch mit begrenzten Mitteln und meist nur sehr einfachen Verbindungen.",
        "D": "Überwiegend einzelne Wendungen oder Wörter, kaum zusammenhängend.",
    },
    "linguistic_accuracy": {
        "A": "Grammatik meist sicher; einzelne Fehler stören die Verständlichkeit kaum.",
        "B": "Insgesamt ausreichend sicher; trotz wiederkehrender Fehler überwiegend klar.",
        "C": "Einfache Formen teilweise korrekt, viele grundlegende Fehler; Sinn oft noch erkennbar.",
        "D": "Sehr begrenzte sprachliche Kontrolle; der Sinn bleibt größtenteils unklar.",
    },
}

STATE = "telc_practice"
DECK = "telc_deck"


def _start():
    deck = st.session_state.get(DECK, {})
    task, remaining = next_task(load_tasks(), deck.get("remaining", []), deck.get("previous"))
    st.session_state[DECK] = {"remaining": remaining, "previous": task["id"],
                              "serial": deck.get("serial", 0) + 1}
    st.session_state[STATE] = {
        "task": task, "started": time.monotonic(), "letter": None, "auto": None, "manual": None,
    }


@st.fragment(run_every="1s")
def _timer(started, expired):
    seconds = max(0, DURATION_SECONDS - int(time.monotonic() - started))
    st.metric("⏱", f"{seconds // 60:02}:{seconds % 60:02}")
    if not seconds:
        st.warning(expired)


def _task_view(T, task):
    st.subheader(T["task"])
    st.write(task["intro"])
    st.text(task["incoming"])
    st.write(task["instruction"])
    for point in task["points"]:
        st.markdown(f"- {point}")
    st.caption("Wählen Sie eine sinnvolle Reihenfolge. Denken Sie an einen passenden Betreff, "
               "eine Anrede, eine Einleitung und einen passenden Schluss.")


def _save(practice, result, mode):
    task = practice["task"]
    storage.save_attempt({
        "topic": task["title"], "task_id": task["id"], "user_letter": practice["letter"],
        "elapsed_seconds": practice["elapsed_seconds"], "mode": mode,
        "language": st.session_state.language, "task": task, **result,
    }, module="letter")


def _assessment(T, L, result, task, manual=False):
    points = f"{result['telc_points']} / {MAX_POINTS}"
    st.caption(L[6])
    notes = []
    for covered, point, detail in zip(result["covered"], task["points"],
                                      result.get("evidence", [{}] * 4)):
        detail_line = detail.get("quote") if covered else detail.get("reason")
        notes.append(f"{'✓' if covered else '○'} {point} · {L[12 if covered else 13]}"
                     + (f" — {detail_line}" if isinstance(detail_line, str) and detail_line else ""))
    if manual:
        st.metric(T["result"], points)
        st.write(" · ".join(f"{T['letter_criterion_labels'][k]}: {v}"
                            for k, v in result["criterion_scores"].items()))
    else:
        render_assessment(T, {**result, "score": points}, CRITERIA, T["letter_criterion_labels"],
                          T["missing"], show_error_weight=False)
        for key in CRITERIA[1:]:
            reason = result["rationales"].get(key)
            if reason:
                st.caption(f"{T['letter_criterion_labels'][key]}: {reason}")
        if result["style_tips"]:
            with st.expander(L[11]):
                for tip in result["style_tips"]:
                    st.write(tip)
    if result["situation"] != "on_task":
        st.caption(L[9 if result["situation"] == "wrong_situation" else 10])
    for note in notes:
        st.text(note)


def _manual(T, L, practice, key):
    task = practice["task"]
    if practice["manual"] is None:
        with st.form(f"telc_manual_{key}"):
            situation = st.radio(T["task"], SITUATIONS, index=None,
                                 format_func=lambda value: L[8 + SITUATIONS.index(value)])
            st.caption(L[7])
            covered = [st.checkbox(point, key=f"telc_check_{key}_{n}")
                       for n, point in enumerate(task["points"])]
            bands = {}
            st.caption("A: B1 gut erfüllt · B: B1 erfüllt · C: A2 · D: A1 oder darunter")
            for criterion, guide in BAND_GUIDE.items():
                with st.expander(T["letter_criterion_labels"][criterion]):
                    for band, description in guide.items():
                        st.write(f"{band}: {description}")
                bands[criterion] = st.selectbox(
                    T["letter_criterion_labels"][criterion], list(BANDS),
                    index=None, key=f"telc_band_{key}_{criterion}",
                )
            if st.form_submit_button(L[14]):
                if situation is None or (situation != "off_topic" and None in bands.values()):
                    st.warning(f"{T['task']} (I) · {T['criteria']} (II, III)")
                else:
                    result = score(situation, covered, bands[CRITERIA[1]] or "D",
                                   bands[CRITERIA[2]] or "D")
                    _save(practice, result, "manual")
                    practice["manual"] = result
                    st.rerun()
    else:
        _assessment(T, L, practice["manual"], task, manual=True)


def render(T):
    L = LABELS.get(st.session_state.language, LABELS["en"])
    st.header("telc Deutsch B1 · Schreiben")
    st.caption(L[0])
    st.markdown(f"[{L[15]}]({SOURCE})")
    practice = st.session_state.get(STATE)
    if practice is None:
        if st.button(T["start_button"], type="primary", key="telc_start"):
            _start()
            st.rerun()
        return

    task = practice["task"]
    key = st.session_state[DECK]["serial"]
    _task_view(T, task)
    if practice["letter"] is None:
        _timer(practice["started"], L[1])
        letter = st.text_area(T["letter_label"], height=320, key=f"telc_letter_{key}")
        st.caption(f"{T['words']}: {len(letter.split())}")
        a, b = st.columns(2)
        if a.button(L[3], type="primary", disabled=not letter.strip(), key="telc_finish"):
            practice["letter"] = letter.strip()
            practice["elapsed_seconds"] = int(time.monotonic() - practice["started"])
            st.rerun()
        if b.button(L[2], key="telc_skip"):
            _start()
            st.rerun()
        return

    with st.expander(T["your_letter"], expanded=True):
        st.text(practice["letter"])
    manual, automatic = st.tabs([L[4], L[5]])
    with manual:
        _manual(T, L, practice, key)
    with automatic:
        if practice["auto"] is None and st.button(L[5], key="telc_auto", type="primary"):
            with st.spinner(T["evaluating"]):
                try:
                    result = auto_grade(task, practice["letter"], st.session_state.language)
                except Exception:
                    st.error(L[10])
                else:
                    _save(practice, result, "auto")
                    practice["auto"] = result
        if practice["auto"] is not None:
            _assessment(T, L, practice["auto"], task)
    if st.button(T["new_exercise"], key="telc_new"):
        _start()
        st.rerun()
