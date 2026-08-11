from flask import Flask, render_template, request, redirect
import sqlite3
import requests
from datetime import date
from database import create_database

app = Flask(__name__)

create_database()
# ==================================================
# DATABASE
# ==================================================

def get_database():
    connection = sqlite3.connect("tasks.db")
    connection.row_factory = sqlite3.Row
    return connection


# ==================================================
# HOME
# ==================================================

@app.route("/")
def home():

    filter_type = request.args.get("filter", "all")
    subject_filter = request.args.get("subject", "all")
    search = request.args.get("search", "").strip()
    sort_type = request.args.get("sort", "due")

    today = date.today().isoformat()

    connection = get_database()

    subjects = connection.execute(
        """
        SELECT *
        FROM subjects
        ORDER BY name
        """
    ).fetchall()

    subjects_with_tasks_rows = connection.execute(
        """
        SELECT DISTINCT subject
        FROM tasks
        WHERE subject IS NOT NULL
        AND subject != ''
        """
    ).fetchall()

    subjects_with_tasks = [
        row["subject"]
        for row in subjects_with_tasks_rows
    ]

    query = """
        SELECT *
        FROM tasks
        WHERE 1=1
    """

    parameters = []

    # SEARCH

    if search:

        query += """
            AND task LIKE ?
        """

        parameters.append(
            f"%{search}%"
        )

    # SUBJECT FILTER

    if subject_filter != "all":

        query += """
            AND subject = ?
        """

        parameters.append(
            subject_filter
        )

    # FILTERS

    if filter_type == "pending":

        query += """
            AND completed = 0
        """

    elif filter_type == "completed":

        query += """
            AND completed = 1
        """

    elif filter_type == "high":

        query += """
            AND priority = 'High'
        """

    elif filter_type == "overdue":

        query += """
            AND completed = 0
            AND due_date IS NOT NULL
            AND due_date != ''
            AND due_date < ?
        """

        parameters.append(today)

    elif filter_type == "today":

        query += """
            AND due_date = ?
        """

        parameters.append(today)

    # SORT

    if sort_type == "due":

        query += """
            ORDER BY
            CASE
                WHEN due_date IS NULL
                OR due_date = ''
                THEN 1
                ELSE 0
            END,
            due_date ASC
        """

    elif sort_type == "priority":

        query += """
            ORDER BY
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
                ELSE 4
            END
        """

    elif sort_type == "newest":

        query += """
            ORDER BY id DESC
        """

    elif sort_type == "oldest":

        query += """
            ORDER BY id ASC
        """

    else:

        query += """
            ORDER BY id DESC
        """

    tasks = connection.execute(
        query,
        parameters
    ).fetchall()

    # STATISTICS

    total_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        """
    ).fetchone()[0]

    completed_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE completed = 1
        """
    ).fetchone()[0]

    pending_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE completed = 0
        """
    ).fetchone()[0]

    high_priority_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE priority = 'High'
        """
    ).fetchone()[0]

    overdue_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE completed = 0
        AND due_date IS NOT NULL
        AND due_date != ''
        AND due_date < ?
        """,
        (today,)
    ).fetchone()[0]

    today_tasks = connection.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE due_date = ?
        """,
        (today,)
    ).fetchone()[0]

    # PROGRESS

    if total_tasks > 0:

        progress = round(
            (completed_tasks / total_tasks) * 100
        )

    else:

        progress = 0

    connection.close()

    return render_template(
        "index.html",
        tasks=tasks,
        subjects=subjects,
        subjects_with_tasks=subjects_with_tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        high_priority_tasks=high_priority_tasks,
        overdue_tasks=overdue_tasks,
        today_tasks=today_tasks,
        progress=progress,
        today=today,
        current_filter=filter_type,
        subject_filter=subject_filter,
        search=search,
        sort_type=sort_type
    )


# ==================================================
# ADD TASK
# ==================================================

@app.route("/add", methods=["POST"])
def add_task():

    task = request.form.get(
        "task",
        ""
    ).strip()

    subject = request.form.get(
        "subject",
        "Other"
    )

    priority = request.form.get(
        "priority",
        "Medium"
    )

    due_date = request.form.get(
        "due_date",
        ""
    )

    if not task:

        return redirect("/")

    connection = get_database()

    connection.execute(
        """
        INSERT INTO tasks
        (
            task,
            subject,
            priority,
            due_date,
            completed
        )
        VALUES (?, ?, ?, ?, 0)
        """,
        (
            task,
            subject,
            priority,
            due_date
        )
    )

    connection.commit()
    connection.close()

    return redirect("/")


# ==================================================
# ADD SUBJECT
# ==================================================

@app.route("/add_subject", methods=["POST"])
def add_subject():

    subject_name = request.form.get(
        "subject_name",
        ""
    ).strip()

    if not subject_name:

        return redirect("/")

    connection = get_database()

    try:

        connection.execute(
            """
            INSERT INTO subjects (name)
            VALUES (?)
            """,
            (subject_name,)
        )

        connection.commit()

    except sqlite3.IntegrityError:

        pass

    connection.close()

    return redirect("/")


# ==================================================
# COMPLETE / UNDO
# ==================================================

@app.route("/toggle/<int:task_id>")
def toggle_task(task_id):

    connection = get_database()

    connection.execute(
        """
        UPDATE tasks
        SET completed =
            CASE
                WHEN completed = 0 THEN 1
                ELSE 0
            END
        WHERE id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()

    return redirect("/")


# ==================================================
# DELETE TASK
# ==================================================

@app.route("/delete/<int:task_id>")
def delete_task(task_id):

    connection = get_database()

    connection.execute(
        """
        DELETE FROM tasks
        WHERE id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()

    return redirect("/")


# ==================================================
# EDIT TASK
# ==================================================

@app.route("/edit/<int:task_id>")
def edit_task(task_id):

    connection = get_database()

    task = connection.execute(
        """
        SELECT *
        FROM tasks
        WHERE id = ?
        """,
        (task_id,)
    ).fetchone()

    subjects = connection.execute(
        """
        SELECT *
        FROM subjects
        ORDER BY name
        """
    ).fetchall()

    connection.close()

    if task is None:

        return redirect("/")

    return render_template(
        "edit.html",
        task=task,
        subjects=subjects
    )


# ==================================================
# UPDATE TASK
# ==================================================

@app.route("/update/<int:task_id>", methods=["POST"])
def update_task(task_id):

    task = request.form.get(
        "task",
        ""
    ).strip()

    subject = request.form.get(
        "subject",
        "Other"
    )

    priority = request.form.get(
        "priority",
        "Medium"
    )

    due_date = request.form.get(
        "due_date",
        ""
    )

    if not task:

        return redirect("/")

    connection = get_database()

    connection.execute(
        """
        UPDATE tasks
        SET
            task = ?,
            subject = ?,
            priority = ?,
            due_date = ?
        WHERE id = ?
        """,
        (
            task,
            subject,
            priority,
            due_date,
            task_id
        )
    )

    connection.commit()
    connection.close()

    return redirect("/")


# ==================================================
# CLEAR FILTERS
# ==================================================

@app.route("/clear")
def clear_filters():

    return redirect("/")


# ==================================================
# RESOURCE RECOMMENDATIONS
# ==================================================

def get_resource_links(search):

    topic = search.lower()

    resources = []

    # PYTHON

    if "python" in topic:

        resources.extend([
            {
                "icon": "🐍",
                "title": "Python Documentation",
                "description": "Official Python language documentation and standard library reference.",
                "url": "https://docs.python.org/3/"
            },
            {
                "icon": "💻",
                "title": "Python Tutorial",
                "description": "Official Python tutorial covering the fundamentals.",
                "url": "https://docs.python.org/3/tutorial/"
            },
            {
                "icon": "🎓",
                "title": "Learn Python",
                "description": "Interactive Python learning resources and programming courses.",
                "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"
            }
        ])

    # C++

    elif "c++" in topic or "cpp" in topic:

        resources.extend([
            {
                "icon": "⚙️",
                "title": "C++ Reference",
                "description": "Detailed reference for the C++ language and standard library.",
                "url": "https://en.cppreference.com/"
            },
            {
                "icon": "💻",
                "title": "Learn C++",
                "description": "C++ programming tutorials and examples.",
                "url": "https://www.learncpp.com/"
            },
            {
                "icon": "🎓",
                "title": "C++ Programming",
                "description": "Free programming lessons and practice resources.",
                "url": "https://www.freecodecamp.org/news/tag/c-plus-plus/"
            }
        ])

    # DSA / ALGORITHMS

    elif (
        "dsa" in topic
        or "data structure" in topic
        or "algorithm" in topic
    ):

        resources.extend([
            {
                "icon": "🧠",
                "title": "GeeksforGeeks DSA",
                "description": "Data structures, algorithms, explanations and practice problems.",
                "url": "https://www.geeksforgeeks.org/data-structures/"
            },
            {
                "icon": "💻",
                "title": "VisuAlgo",
                "description": "Interactive visualizations for data structures and algorithms.",
                "url": "https://visualgo.net/"
            },
            {
                "icon": "🏆",
                "title": "LeetCode",
                "description": "Practice programming and algorithm problems.",
                "url": "https://leetcode.com/"
            }
        ])

    # MATHEMATICS

    elif (
        "math" in topic
        or "mathematics" in topic
        or "calculus" in topic
        or "algebra" in topic
    ):

        resources.extend([
            {
                "icon": "📐",
                "title": "Khan Academy Math",
                "description": "Free mathematics lessons from basic concepts to advanced topics.",
                "url": "https://www.khanacademy.org/math"
            },
            {
                "icon": "🧮",
                "title": "Wolfram MathWorld",
                "description": "Extensive mathematical reference and explanations.",
                "url": "https://mathworld.wolfram.com/"
            },
            {
                "icon": "🎓",
                "title": "MIT Mathematics",
                "description": "Open educational resources from MIT.",
                "url": "https://ocw.mit.edu/search/?q=mathematics"
            }
        ])

    # JAVA

    elif "java" in topic:

        resources.extend([
            {
                "icon": "☕",
                "title": "Java Documentation",
                "description": "Official Java documentation and development resources.",
                "url": "https://docs.oracle.com/en/java/"
            },
            {
                "icon": "💻",
                "title": "Learn Java",
                "description": "Java programming tutorials and examples.",
                "url": "https://www.w3schools.com/java/"
            },
            {
                "icon": "🎓",
                "title": "Java Programming",
                "description": "Free Java programming learning resources.",
                "url": "https://www.freecodecamp.org/news/tag/java/"
            }
        ])

    # WEB DEVELOPMENT

    elif (
        "html" in topic
        or "css" in topic
        or "javascript" in topic
        or "web" in topic
    ):

        resources.extend([
            {
                "icon": "🌐",
                "title": "MDN Web Docs",
                "description": "High-quality documentation for HTML, CSS and JavaScript.",
                "url": "https://developer.mozilla.org/"
            },
            {
                "icon": "💻",
                "title": "freeCodeCamp",
                "description": "Free web development courses and projects.",
                "url": "https://www.freecodecamp.org/"
            },
            {
                "icon": "📚",
                "title": "W3Schools",
                "description": "Beginner-friendly web development tutorials.",
                "url": "https://www.w3schools.com/"
            }
        ])

    # MACHINE LEARNING / AI

    elif (
        "machine learning" in topic
        or "ml" in topic
        or "artificial intelligence" in topic
        or topic == "ai"
    ):

        resources.extend([
            {
                "icon": "🤖",
                "title": "Google Machine Learning",
                "description": "Practical machine learning courses and guides.",
                "url": "https://developers.google.com/machine-learning"
            },
            {
                "icon": "🧠",
                "title": "Scikit-learn",
                "description": "Official documentation for machine learning in Python.",
                "url": "https://scikit-learn.org/stable/"
            },
            {
                "icon": "🎓",
                "title": "Kaggle Learn",
                "description": "Short practical courses for machine learning and data science.",
                "url": "https://www.kaggle.com/learn"
            }
        ])

    # DEFAULT

    else:

        resources.extend([
            {
                "icon": "🎓",
                "title": "Khan Academy",
                "description": "Free educational resources across many subjects.",
                "url": "https://www.khanacademy.org/"
            },
            {
                "icon": "💻",
                "title": "freeCodeCamp",
                "description": "Free programming and technology courses.",
                "url": "https://www.freecodecamp.org/"
            },
            {
                "icon": "📚",
                "title": "W3Schools",
                "description": "Tutorials and references for programming and web technologies.",
                "url": "https://www.w3schools.com/"
            }
        ])

    return resources


# ==================================================
# STUDY RESOURCES
# OPEN LIBRARY API
# ==================================================

@app.route("/resources")
def resources():

    search = request.args.get(
        "q",
        ""
    ).strip()

    books = []

    api_error = False

    # Dynamic resources

    resource_links = []

    if search:

        resource_links = get_resource_links(search)

        # Open Library

        url = "https://openlibrary.org/search.json"

        params = {
            "q": search,
            "limit": 8
        }

        headers = {
            "User-Agent": "StudyPlanner/1.0"
        }

        try:

            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            for book in data.get("docs", []):

                title = book.get(
                    "title",
                    "Unknown title"
                )

                authors = book.get(
                    "author_name",
                    ["Unknown author"]
                )

                cover_id = book.get(
                    "cover_i"
                )

                cover_url = None

                if cover_id:

                    cover_url = (
                        "https://covers.openlibrary.org/"
                        f"b/id/{cover_id}-M.jpg"
                    )

                books.append({
                    "title": title,
                    "authors": authors,
                    "cover": cover_url
                })

        except requests.RequestException:

            api_error = True

    return render_template(
        "resources.html",
        books=books,
        search=search,
        api_error=api_error,
        resource_links=resource_links
    )


# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )