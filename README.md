# InterviewBuddy (Simple Flask Version)

A basic mock-interview web app built with Flask, plain HTML/CSS/JS, and
JSON for data storage. No classes, no database — just simple functions,
matching a beginner-level Flask project structure.

## Folder structure

```
InterviewBuddySimple/
├── app.py                  # Flask routes and interview logic
├── requirements.txt
├── data/
│   ├── questions.json      # question bank: role -> type -> list of questions
│   └── history.json        # auto-created; logs each completed interview
├── templates/
│   ├── index.html
│   ├── setup.html
│   ├── interview.html
│   ├── feedback.html
│   └── result.html
└── static/
    ├── style.css
    └── script.js
```

## How to run

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Flow

1. `/` – landing page → "Practice Now"
2. `/setup` – pick job role, difficulty, interview type, and number of questions
3. `/start-interview` – loads matching questions into the session, shows question 1
4. `/evaluate` – scores your typed answer out of 10 based on keyword matches, shows feedback
5. `/next-question` – advances to the next question, or shows the final `result.html` report
   (average score + all question scores), and logs the session to `data/history.json`

## Bugs fixed from the original draft

- `app.py` was missing its Flask setup (imports, `app = Flask(...)`, `app.secret_key`)
  and had no question data loaded at all.
- The interview type you picked (HR / Mixed) was ignored — it always pulled
  `"Technical"` questions.
- **Main bug**: `interview.html` always displayed `questions[0]`, so every
  question in the interview was actually the same first question, even
  though the session correctly tracked `current_question` behind the scenes.
- Question numbering and the progress bar were hardcoded instead of based
  on the current question index.
- `result.html` would throw a divide-by-zero error if `scores` was empty.
- `difficulty` was collected but never used to filter the question list.

## Extending later

- Swap keyword matching in `app.py`'s `/evaluate` route for a smarter NLP
  scorer.
- Swap `data/questions.json` / `data/history.json` for a SQLite database
  once you outgrow flat files.
- Add a `/history` route that reads `data/history.json` to show past sessions.
