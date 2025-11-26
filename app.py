from flask import Flask, render_template, request, redirect, url_for
import json
import random
import os

app = Flask(__name__)

# -----------------------------
# LOAD JSON DATA
# -----------------------------
def load_json(filename):
    path = os.path.join("data", filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

lessons = load_json("lessons.json")
exercises = load_json("exercises.json")
tests = load_json("tests.json")  # If missing, app will still run without tests


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html")


# -----------------------------
# LESSONS
# -----------------------------
@app.route("/lessons")
def lessons_page():
    return render_template("lessons.html", lessons=lessons)


@app.route("/lesson/<lesson_id>")
def lesson_detail(lesson_id):
    # lesson_id is a string -> convert to int
    lesson_id = int(lesson_id)

    # find lesson by id
    selected = next((l for l in lessons if l["id"] == lesson_id), None)
    return render_template("lesson_detail.html", lesson=selected)


# -----------------------------
# EXERCISES LIST (choose category)
# -----------------------------
@app.route("/exercises")
def exercises_page():
    categories = sorted(set([ex["category"] for ex in exercises]))
    return render_template("exercises.html", categories=categories)


# -----------------------------
# EXERCISES FOR A CATEGORY
# -----------------------------
@app.route("/exercises/<category>")
def exercise_category(category):
    filtered = [ex for ex in exercises if ex["category"] == category]

    # generate random order every time
    random.shuffle(filtered)

    return render_template("exercise_category.html",
                           category=category,
                           exercises=filtered)


# -----------------------------
# TEST MENU (A1 → C2)
# -----------------------------
@app.route("/tests")
def tests_page():
    levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
    return render_template("tests.html", levels=levels)


# -----------------------------
# TEST GENERATOR — 100 ITEMS PER LEVEL
# -----------------------------
@app.route("/tests/<level>")
def test_level(level):
    # verify level exists in tests.json
    if level not in tests:
        return f"No test data available for level {level}"

    test_items = tests[level]

    # choose max 100 questions
    if len(test_items) > 100:
        test_items = random.sample(test_items, 100)

    random.shuffle(test_items)

    return render_template("test_level.html",
                           level=level,
                           questions=test_items)


# -----------------------------
# SCORE CALCULATION
# -----------------------------
@app.route("/score", methods=["POST"])
def score():
    level = request.form.get("level")
    correct_answers = 0
    total = int(request.form.get("total"))

    for i in range(total):
        user_answer = request.form.get(f"q{i}")
        correct = request.form.get(f"a{i}")

        if user_answer == correct:
            correct_answers += 1

    score_value = round((correct_answers / total) * 100)

    return render_template("score.html",
                           level=level,
                           correct=correct_answers,
                           total=total,
                           score=score_value)


# -----------------------------
# SIMPLE AI CHATBOT (EN ↔ RO)
# -----------------------------
@app.route("/chatbot")
def chatbot_page():
    return render_template("chatbot.html")


@app.route("/chatbot", methods=["POST"])
def chatbot_answer():
    text = request.form.get("text").strip()

    # mini dictionary translation
    dictionary = {
        "cat": "pisică",
        "dog": "câine",
        "house": "casă",
        "school": "școală",
        "car": "mașină",
        "apple": "măr",
        "book": "carte",
        "water": "apă",
        "love": "iubire",
        "friend": "prieten",

        # reverse too
        "pisică": "cat",
        "câine": "dog",
        "casă": "house",
        "școală": "school",
        "mașină": "car",
        "măr": "apple",
        "carte": "book",
        "apă": "water",
        "iubire": "love",
        "prieten": "friend"
    }

    answer = dictionary.get(text.lower(), "Nu am găsit traducerea. Încearcă alt cuvânt.")
    return render_template("chatbot.html", answer=answer)


# -----------------------------
# WEB DEPLOY MODE
# -----------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
