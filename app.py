
import csv
from difflib import SequenceMatcher

# Load FAQ dataset
with open("faq.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(
        line for line in file if line.strip()
    )
    data = list(reader)

# Get available colleges
colleges = sorted(set(row["college"] for row in data))

print("================================")
print(" AI COLLEGE ENQUIRY CHATBOT")
print("================================")

# College selection
print("\nAvailable Colleges:")

for i, college in enumerate(colleges, 1):
    print(i, ".", college)

choice = input("\nSelect your college number: ")

if not choice.isdigit() or not (1 <= int(choice) <= len(colleges)):
    print("Invalid college selection!")
    exit()

selected_college = colleges[int(choice) - 1]

print("\nSelected College:", selected_college)

# Get categories for selected college
categories = sorted(set(
    row["category"] for row in data
    if row["college"] == selected_college
))

print("\nAvailable Categories:")

for i, category in enumerate(categories, 1):
    print(i, ".", category)

category_choice = input("\nSelect category number: ")

if not category_choice.isdigit() or not (
    1 <= int(category_choice) <= len(categories)
):
    print("Invalid category selection!")
    exit()

selected_category = categories[int(category_choice) - 1]

print("\nSelected Category:", selected_category)

# Ask student question
user_question = input("\nAsk your college question: ")

best_score = 0
best_answer = None
best_question = None

# Match question within selected college and category

# Improve question matching

def clean_text(text):
    text = text.lower()

    # Remove common words
    stop_words = {
        "how", "can", "i", "the", "is", "a", "an",
        "what", "are", "do", "does", "me", "about",
        "for", "my", "your", "please", "tell"
    }

    words = text.replace("?", "").replace(".", "").split()

    # Convert similar words into common words
    synonyms = {
        "join": "admission",
        "joining": "admission",
        "apply": "admission",
        "fees": "fee",
        "available": "provide"
    }

    words = [
        synonyms.get(word, word)
        for word in words
        if word not in stop_words
    ]

    return " ".join(words)


best_score = 0
best_answer = None
best_question = None

for row in data:

    if (row["college"] != selected_college or
        row["category"] != selected_category):
        continue

    question = row["question"]

    user_clean = clean_text(user_question)
    faq_clean = clean_text(question)

    # Compare cleaned questions
    similarity = SequenceMatcher(
        None,
        user_clean,
        faq_clean
    ).ratio()

    # Compare common keywords
    user_words = set(user_clean.split())
    faq_words = set(faq_clean.split())

    if user_words or faq_words:
        keyword_score = (
            len(user_words & faq_words) /
            len(user_words | faq_words)
        )
    else:
        keyword_score = 0

    score = max(similarity, keyword_score)

    if score > best_score:
        best_score = score
        best_answer = row["answer"]
        best_question = question


# Display answer
if best_score >= 0.30:

    print("\nChatbot:")
    print(best_answer)

    print("\nMatched question:", best_question)

else:

    print("\nChatbot:")
    print("Sorry, I could not understand your question.")
    print("Please try another question.")

print("\nThank you for using our chatbot!")
