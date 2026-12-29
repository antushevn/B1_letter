# telc Deutsch B1: Schreiben

This is practice for **Zertifikat Deutsch / telc Deutsch B1** (not Goethe, DTZ, Beruf or the scaled B1·B2 exam). Grammar drills and the DTZ picture module remain separate supplementary exercises.

- One reply to a German informal or semi-formal email, four Leitpunkte, 30 minutes. The word counter is informational. The timer flags overtime but lets you finish for practice.
- The deck contains 18 practice tasks (9 informal and 9 semi-formal). Each shows the full incoming email, the reply instruction and four Leitpunkte in German. These tasks are AI-authored. The two official samples listed below are references only: their full letters are not in the bank.
- Tasks are drawn without repetition until the deck is exhausted. A new session resumes from completed letters in history.
- The new original inputs are 62–121 words including greeting and sign-off; this is a design target based on the two reference samples, not an official telc length rule. The order and content of Leitpunkte are independent of exact phrasings in the incoming email.
- Sources: [current telc Übungstest 1, PDF p. 19](https://shop.telc.net/media/catalog/product/file/2/0/20201225_5061-b00-010301_web.pdf#page=19); [BAMF archival Zertifikat Deutsch Übungssatz 2, PDF p. 22](https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Integrationskurse/Kurstraeger/uebungssatz-pruefung-zertifikat-deutsch-pdf.pdf?__blob=publicationFile&v=5#page=22). Further licensed sources: telc Übungstests 2–6 and Prüfungstraining (2025), though their writing prompts weren't publicly verified here.
- AI grading checks all four points and assesses communication and accuracy. Python calculates the score from those judgments.
- A/B/C/D are worth 5/3/1/0 per criterion, multiplied by three for a maximum of 45. An off-topic reply scores D/D/D. A wrong situation on the correct topic sets task completion to D but preserves language grades. This is the writing subtest only; no invented pass threshold.
- Optional style suggestions do not count as errors. Previous ratings remain in history, marked Legacy. Automatic grades are estimates, not official telc evaluations.

Reference: [official telc practice test, format, marking criteria and scoring](https://shop.telc.net/media/catalog/product/file/2/0/20201225_5061-b00-010301_web.pdf).

## Run and test

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

Open **Schreiben**, write a reply and select **Check with AI**. If grading fails, retry with the same text. Set `ANTHROPIC_API_KEY` only for real AI ratings. Unit/UI tests mock grading and do not call the API or write to the real history.

Before deploying to a running instance, export its history from Statistics and confirm whether it is using MongoDB or file storage. No schema migration is required.
