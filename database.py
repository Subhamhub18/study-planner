import sqlite3


def create_database():

    connection = sqlite3.connect("tasks.db")

    cursor = connection.cursor()


    # ==========================================
    # TASKS TABLE
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            task TEXT NOT NULL,

            subject TEXT DEFAULT 'Other',

            completed INTEGER DEFAULT 0,

            priority TEXT DEFAULT 'Medium',

            due_date TEXT

        )
    """)


    # ==========================================
    # SUBJECTS TABLE
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL UNIQUE

        )
    """)


    # ==========================================
    # DEFAULT SUBJECTS
    # ==========================================

    default_subjects = [
        "Python",
        "DSA",
        "Mathematics",
        "College",
        "Other"
    ]


    for subject in default_subjects:

        cursor.execute(
            """
            INSERT OR IGNORE INTO subjects (name)
            VALUES (?)
            """,
            (subject,)
        )


    # ==========================================
    # MAKE SURE OLD DATABASE HAS SUBJECT COLUMN
    # ==========================================

    cursor.execute(
        """
        PRAGMA table_info(tasks)
        """
    )

    columns = [
        row[1]
        for row in cursor.fetchall()
    ]


    if "subject" not in columns:

        cursor.execute(
            """
            ALTER TABLE tasks
            ADD COLUMN subject TEXT DEFAULT 'Other'
            """
        )


    connection.commit()

    connection.close()


if __name__ == "__main__":

    create_database()

    print("Database setup complete.")