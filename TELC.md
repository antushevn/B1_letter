# telc Deutsch B1: Schreiben

This is practice for **Zertifikat Deutsch / telc Deutsch B1** (not Goethe, DTZ, Beruf or the scaled B1·B2 exam). Grammar drills and the DTZ picture module remain separate supplementary exercises.

- One reply to a German informal or semi-formal email, four Leitpunkte, 30 minutes. The word counter is informational. The timer flags overtime but lets you finish for practice.
- 12 new practice scenarios, with no repeats until the session deck is exhausted. No API is used to select a task. Practice scenarios are original, not official telc exam questions.
- Manual marking takes four coverage judgments and separate A–D grades for communication and accuracy. Automatic marking makes one model call and supplies language judgments and evidence. Both use the same deterministic scoring rules.
- A/B/C/D are worth 5/3/1/0 per criterion, multiplied by three for a maximum of 45. An off-topic reply scores D/D/D. A wrong situation on the correct topic sets task completion to D but preserves language grades. This is the writing subtest only; no invented pass threshold.
- Optional style suggestions do not count as errors. Previous ratings remain in history, marked Legacy. Automatic grades are estimates, not official telc evaluations.

Reference: [official telc practice test, format, marking criteria and scoring](https://shop.telc.net/media/catalog/product/file/2/0/20201225_5061-b00-010301_web.pdf).

## Run and compare

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

Open **Schreiben** and finish a response. Rate it manually first, before looking at the AI tab, to keep the comparison independent. Run the automatic rating on the identical frozen text, then compare the four content flags, the two language grades, and the total. For real model calibration try a clear short B1 reply, an incomplete reply, one with mostly minor errors, a wrong-recipient reply, and an off-topic reply. Set `ANTHROPIC_API_KEY` only for real AI ratings. Unit/UI tests mock grading and do not call the API or write to the real history.

Before deploying to a running instance, export its history from Statistics and confirm whether it is using MongoDB or file storage. No schema migration is required.
