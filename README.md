# 🎓 StudyFlix

StudyFlix is a personal study management web application built with Flask and SQLite.

It helps students organize assignments, track deadlines, manage subjects, monitor progress, and discover useful learning resources.

## 🚀 Features

- ✅ Add study tasks
- ✏️ Edit existing tasks
- 🗑️ Delete tasks
- ✓ Mark tasks as completed
- ↩️ Undo completed tasks
- 📚 Dynamic subject management
- 🔍 Search tasks
- 🎯 Filter tasks
- 📅 Track due dates
- ⚠️ Detect overdue tasks
- 🔥 High-priority task filtering
- 📊 Progress statistics
- ↕️ Sort tasks
- 📖 Search programming and study books
- 🌐 External learning resources
- 📱 Responsive interface
- 🎬 Netflix-inspired UI

## 🛠️ Tech Stack

### Frontend

- HTML5
- CSS3
- Jinja2

### Backend

- Python
- Flask
- SQLite

### API

StudyFlix uses the Open Library API to search for books and retrieve book information and covers.

## 📁 Project Structure

```text
study-planner/
│
├── app.py
├── database.py
├── api_test.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── edit.html
│   └── resources.html
│
└── static/
    └── style.css