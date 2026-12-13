# PACE College AI Chatbot

## About the Project
The PACE College AI Chatbot is a web-based college enquiry assistant developed using Python and Flask. It helps users find answers to common college-related questions through a simple chat interface.

## Features
- Interactive chatbot interface.
- Answers college-related questions using a CSV dataset.
- College and category selection.
- Chat history.
- New conversation option.
- Voice input using the browser microphone (where supported).
- Responsive college website design.

## Technologies Used
- Python
- Flask
- HTML
- CSS
- JavaScript
- CSV

## Project Structure
```text
ai chatbot for college/
│
├── app.py
├── webapp.py
├── faq.csv
└── templates/
    └── index.html
```

## How to Run the Project

### 1. Install Python
Make sure Python is installed on your computer.

### 2. Install Flask
Open the VS Code terminal and run:

```bash
pip install flask
```

### 3. Run the application

```bash
python webapp.py
```

### 4. Open in your browser

Visit:

```text
http://127.0.0.1:5000/
```

## Dataset
The chatbot uses `faq.csv` to store college-related questions and answers.

## Developed As
A student project to demonstrate Python programming, Flask web development, and basic chatbot functionality.