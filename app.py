from flask import Flask, render_template, request, session
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "interviewbuddy-secret-key"  # required for session to store data

# Load the question bank once when the app starts
QUESTIONS_PATH = os.path.join(os.path.dirname(__file__), "data", "questions.json")
with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
    questions = json.load(f)

# Where completed interviews get logged (simple JSON storage)
HISTORY_PATH = os.path.join(os.path.dirname(__file__), "data", "history.json")


def save_history(role, difficulty, interview_type, scores):
    """Append a record of the completed interview to a JSON file."""
    record = {
        "role": role,
        "difficulty": difficulty,
        "interview_type": interview_type,
        "scores": scores,
        "average": round(sum(scores) / len(scores), 1) if scores else 0,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            history = json.load(f)
    else:
        history = []

    history.append(record)

    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/setup")
def setup():
    return render_template("setup.html")


@app.route("/start-interview", methods=["POST"])
def start_interview():

    role = request.form.get("role")
    difficulty = request.form.get("difficulty")
    interview_type = request.form.get("interview_type")
    question_count = int(request.form.get("question_count"))

    role_questions = questions.get(role, {})

    # FIX: use the interview_type the user actually picked, instead of
    # always hardcoding "Technical". "Mixed" combines both categories.
    if interview_type == "Mixed":
        selected_questions = role_questions.get("Technical", []) + role_questions.get("HR", [])
    else:
        selected_questions = role_questions.get(interview_type, [])

    # Try to match the chosen difficulty; if nothing matches, fall back
    # to the full list rather than showing zero questions.
    filtered = [q for q in selected_questions if q.get("difficulty") == difficulty]
    if filtered:
        selected_questions = filtered

    selected_questions = selected_questions[:question_count]

    if not selected_questions:
        return render_template(
            "setup.html",
            error="No questions found for that combination. Please try different options."
        )

    # Store interview information in the session
    session["role"] = role
    session["difficulty"] = difficulty
    session["interview_type"] = interview_type
    session["questions"] = selected_questions
    session["current_question"] = 0
    session["scores"] = []

    return render_template(
        "interview.html",
        role=role,
        difficulty=difficulty,
        questions=selected_questions,
        current_question=0
    )


@app.route("/evaluate", methods=["POST"])
def evaluate():

    answer = request.form.get("answer", "").lower().strip()

    current_index = session.get("current_question", 0)
    all_questions = session.get("questions", [])

    # Get the CURRENT question
    current_question = all_questions[current_index]
    keywords = current_question["keywords"]

    matched_keywords = []
    for keyword in keywords:
        if keyword.lower() in answer:
            matched_keywords.append(keyword)

    # Calculate score
    if len(keywords) > 0:
        score = (len(matched_keywords) / len(keywords)) * 10
    else:
        score = 0

    score = round(score, 1)

    # Save score
    scores = session.get("scores", [])
    scores.append(score)
    session["scores"] = scores

    # Feedback
    if score >= 8:
        feedback = "Excellent answer! You covered most important concepts."
    elif score >= 5:
        feedback = "Good attempt. Try adding more important concepts."
    else:
        feedback = "Your answer needs improvement. Try explaining the core concepts."

    return render_template(
        "feedback.html",
        score=score,
        matched_keywords=matched_keywords,
        feedback=feedback,
        question_number=current_index + 1
    )


@app.route("/next-question")
def next_question():

    current_index = session.get("current_question", 0)
    all_questions = session.get("questions", [])

    next_index = current_index + 1

    # If there are no more questions, show the final result
    if next_index >= len(all_questions):
        scores = session.get("scores", [])
        role = session.get("role")
        difficulty = session.get("difficulty")
        interview_type = session.get("interview_type")

        save_history(role, difficulty, interview_type, scores)

        return render_template(
            "result.html",
            scores=scores,
            role=role
        )

    # Save the new question index
    session["current_question"] = next_index

    return render_template(
        "interview.html",
        role=session.get("role"),
        difficulty=session.get("difficulty"),
        questions=all_questions,
        current_question=next_index
    )


if __name__ == "__main__":
    app.run(debug=True)
