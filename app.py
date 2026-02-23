from flask import Flask, render_template, request, redirect
import os
import json

app = Flask(__name__)
app.secret_key = "syllatrack_secret_key"

# Users
users_file = os.path.join(app.root_path, "users.json")
if os.path.exists(users_file):
    with open(users_file, "r") as f:
        users = json.load(f)
else:
    users = {}

def save_users():
    with open(users_file, "w") as f:
        json.dump(users, f)

# Routes
@app.route("/")
def home():
    return redirect("/welcome")

@app.route("/welcome")
def welcome():
    return render_template("welcome.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        if not email or not password:
            return "Email and password required", 400
        if email in users:
            return "User already exists. Please login.", 400
        users[email] = password
        save_users()
        return redirect("/login")
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        if email in users and users[email] == password:
            return redirect("/subjects")
        else:
            return "Invalid login details", 401
    return render_template("login.html")

@app.route("/subjects")
def subjects():
    syllabus_folder = os.path.join(app.root_path, "syllabus_data")
    subjects_list = []

    for filename in os.listdir(syllabus_folder):
        if filename.endswith(".json"):
            parts = filename.replace(".json", "").split("_")
            level = parts[0].capitalize()
            subject_name = " ".join(parts[1:]).capitalize()
            subjects_list.append((level, subject_name, filename))

    subjects_list.sort(key=lambda x: (x[0], x[1]))
    return render_template("index.html", subjects=subjects_list)

@app.route("/subject/<filename>")
def subject_page(filename):
    syllabus_folder = os.path.join(app.root_path, "syllabus_data")
    filepath = os.path.join(syllabus_folder, filename)
    if not os.path.exists(filepath):
        return "Subject not found", 404

    with open(filepath, "r") as f:
        data = json.load(f)

    subject_name = data.get("subject", filename.replace(".json","").capitalize())
    topics = data.get("topics", [])
    return render_template("topics.html", subject=subject_name, topics=topics, filename=filename)

@app.route("/tests/<filename>/<topic_index>/<sub_index>", methods=["GET", "POST"])
def take_test(filename, topic_index, sub_index):
    syllabus_folder = os.path.join(app.root_path, "syllabus_data")
    filepath = os.path.join(syllabus_folder, filename)
    if not os.path.exists(filepath):
        return "Subject not found", 404

    with open(filepath, "r") as f:
        data = json.load(f)

    topics = data.get("topics", [])
    topic_index = int(topic_index)
    sub_index = int(sub_index)
    if topic_index >= len(topics):
        return "Topic not found", 404
    topic = topics[topic_index]
    if sub_index >= len(topic.get("subtopics", [])):
        return "Subtopic not found", 404
    subtopic = topic["subtopics"][sub_index]

    questions = subtopic.get("questions", [])

    if request.method == "POST":
        score = 0
        results = []
        for i, q in enumerate(questions):
            user_answer = request.form.get(f"q{i}")
            correct_answer = q["answer"]
            is_correct = (user_answer == correct_answer)
            if is_correct:
                score += 1
            results.append({
                "question": q["question"],
                "your_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct
            })
        return render_template("results.html", results=results, score=score, total=len(questions))

    return render_template("tests.html", subtopic=subtopic, questions=questions, filename=filename, topic_index=topic_index, sub_index=sub_index)

if __name__ == "__main__":
    app.run(debug=True)