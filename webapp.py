
from flask import Flask, render_template, request, session, redirect, url_for
import csv
import re
from difflib import SequenceMatcher

app = Flask(__name__)
app.secret_key = "college_chatbot_local_key_123"

# LOAD FAQ DATA
with open("faq.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(line for line in file if line.strip())
    data = list(reader)

colleges = sorted(set(row["college"] for row in data))

# CATEGORY LIST
categories_by_college = {}

for row in data:
    college = row["college"]
    category = row["category"]

    if college not in categories_by_college:
        categories_by_college[college] = []

    if category not in categories_by_college[college]:
        categories_by_college[college].append(category)


# NORMALIZE QUESTIONS
def normalize_question(question):
    question = question.lower()
    question = re.sub(r"[^a-z0-9\s]", " ", question)

    synonyms = {
        "branches": "courses",
        "branch": "courses",
        "programs": "courses",
        "program": "courses",
        "degrees": "courses",
        "btech": "courses",
        "engineering": "courses",
        "offer": "available",
        "offers": "available",
        "provide": "available",
        "provides": "available",

        "join": "admission",
        "joining": "admission",
        "get": "apply",
        "want": "",
        "should": "",
        "process": "apply",
        "college": "",
        "pace": "",
        "do": ""
    }

    stop_words = {
        "what", "is", "are", "the", "a", "an",
        "does", "tell", "me", "about",
        "which", "can", "i", "please", "for",
        "how", "to", "my", "your"
    }

    words = question.split()

    words = [synonyms.get(word, word) for word in words]

    words = [
        word for word in words
        if word and word not in stop_words
    ]

    return " ".join(words)


# QUESTION MATCHING
def question_score(user_question, faq_question):
    user_text = normalize_question(user_question)
    faq_text = normalize_question(faq_question)

    if not user_text or not faq_text:
        return 0

    user_words = set(user_text.split())
    faq_words = set(faq_text.split())

    common_words = user_words.intersection(faq_words)

    keyword_score = len(common_words) / len(user_words)

    text_score = SequenceMatcher(
        None, user_text, faq_text
    ).ratio()

    return max(keyword_score, text_score)


# GREETING RESPONSES
greeting_responses = {
    "hi": "Hello! Welcome to PACE College AI Assistant. How can I help you?",
    "hello": "Hi! How can I help you today?",
    "hey": "Hey! Welcome to PACE College AI Assistant.",
    "good morning": "Good morning! How can I assist you?",
    "good afternoon": "Good afternoon! How can I help you?",
    "good evening": "Good evening! Welcome to PACE College AI Assistant.",
    "gd evng": "Good evening! Welcome to PACE College AI Assistant.",
    "gud evening": "Good evening! Welcome to PACE College AI Assistant.",
    "thank you": "You're welcome! Happy to help.",
    "thanks": "You're welcome!",
    "tq": "You're welcome! Happy to help.",
    "thx": "You're welcome!",
    "ty": "You're welcome!",
    "tnx": "You're welcome!",
    "bye": "Goodbye! Have a great day.",
    "greeting": "Hello! Welcome to PACE College AI Assistant.",
    "greetings": "Hello! Welcome to PACE College AI Assistant.",
    "hai": "Hello! How can I help you?",
    "heyy": "Hey! Welcome to PACE College AI Assistant.",
    "good nite": "Good night! Have a nice day.",
    "gm": "Good morning! How can I help you?",
    "morning": "Good morning! How can I assist you?"
}


# HOME PAGE
@app.route("/", methods=["GET", "POST"])
def home():

    chat_history = session.get("chat_history", [])
    selected_college = session.get("selected_college", "")
    selected_category = session.get("selected_category", "")

    if request.method == "POST":

        selected_college = request.form.get(
            "college", selected_college
        )

        selected_category = request.form.get(
            "category", selected_category
        )

        action = request.form.get("action", "send")

        if action == "clear":
            session["chat_history"] = []
            session["selected_college"] = selected_college
            session["selected_category"] = selected_category
            return redirect(url_for("home"))

        user_question = request.form.get(
            "question", ""
        ).strip()

        if user_question:

            # CHECK GREETINGS
            greeting_key = re.sub(
                r"[^a-z\s]", "",
                user_question.lower()
            ).strip()

            best_greeting = None
            best_greeting_score = 0

            for greeting in greeting_responses:

                score = SequenceMatcher(
                    None, greeting_key, greeting
                ).ratio()

                if score > best_greeting_score:
                    best_greeting_score = score
                    best_greeting = greeting

            if best_greeting_score >= 0.75:

                answer = greeting_responses[best_greeting]
                matched_question = "Greeting"

            else:

                # SEARCH FAQ
                best_score = 0
                best_answer = None
                matched_question = None

                for row in data:

                    if row["college"] != selected_college:
                        continue

                    if row["category"] != selected_category:
                        continue

                    score = question_score(
                        user_question,
                        row["question"]
                    )

                    if score > best_score:
                        best_score = score
                        best_answer = row["answer"]
                        matched_question = row["question"]

                if best_score >= 0.45:

                    answer = best_answer

                else:

                    answer = (
                        "Sorry, I could not understand your question. "
                        "Please try asking in a different way."
                    )

                    matched_question = ""

            # SAVE CHAT
            chat_history.append({
                "role": "user",
                "message": user_question
            })

            chat_history.append({
                "role": "bot",
                "message": answer,
                "matched": matched_question
            })

        session["chat_history"] = chat_history
        session["selected_college"] = selected_college
        session["selected_category"] = selected_category

        return redirect(url_for("home"))

    return render_template(
        "index.html",
        colleges=colleges,
        categories_by_college=categories_by_college,
        chat_history=chat_history,
        selected_college=selected_college,
        selected_category=selected_category
    )


# NEW CHAT
@app.route("/new-chat")
def new_chat():

    session["chat_history"] = []
    session["selected_college"] = ""
    session["selected_category"] = ""

    return redirect(url_for("home"))


# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
