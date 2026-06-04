import sqlite3
import json
import pandas as pd
import matplotlib.pyplot as plt
import csv
import os

# Create charts folder if it doesn't exist
if not os.path.exists("charts"):
    os.makedirs("charts")

# Connect to database
conn = sqlite3.connect("students.db")

# Create cursor
cur = conn.cursor()

# Create table
cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number TEXT UNIQUE,
    name TEXT,
    subject TEXT,
    marks INTEGER,
    attendance INTEGER
)
""")


# Function to add student
def add_student():

    roll_number = input("Enter roll number: ")
    name = input("Enter student name: ")
    subject = input("Enter subject: ")

    marks = int(input("Enter marks: "))
    attendance = int(input("Enter attendance percentage: "))

    # Validation
    if marks < 0 or marks > 100:
        print("\nMarks must be between 0 and 100!")
        return

    if attendance < 0 or attendance > 100:
        print("\nAttendance must be between 0 and 100!")
        return

    try:

        cur.execute("""
        INSERT INTO students
        (roll_number, name, subject, marks, attendance)
        VALUES (?, ?, ?, ?, ?)
        """, (
            roll_number,
            name,
            subject,
            marks,
            attendance
        ))

        conn.commit()

        print("\nStudent added successfully!")

    except sqlite3.IntegrityError:
        print("\nRoll number already exists!")


# Function to display students
def display_students():

    cur.execute("SELECT * FROM students")

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nNo student records found!")
        return

    print("\n===== STUDENT RECORDS =====")

    for row in rows:

        print("\nID:", row[0])
        print("Roll Number:", row[1])
        print("Name:", row[2])
        print("Subject:", row[3])
        print("Marks:", row[4])
        print("Attendance:", str(row[5]) + "%")


# Function to show analytics
def show_analytics():

    cur.execute("SELECT * FROM students")

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nNo student data found!")
        return

    total_marks = 0
    highest_marks = 0
    topper = ""

    pass_count = 0

    highest_attendance = 0
    best_attendance_student = ""

    for row in rows:

        marks = row[4]
        attendance = row[5]

        total_marks += marks

        if marks >= 40:
            pass_count += 1

        if marks > highest_marks:
            highest_marks = marks
            topper = row[2]

        if attendance > highest_attendance:
            highest_attendance = attendance
            best_attendance_student = row[2]

    average_marks = total_marks / len(rows)

    pass_percentage = (pass_count / len(rows)) * 100

    print("\n===== ANALYTICS =====")

    print("Average Marks:", round(average_marks, 2))

    print("Topper:", topper)
    print("Highest Marks:", highest_marks)

    print("Best Attendance:", best_attendance_student)
    print("Attendance:", str(highest_attendance) + "%")

    print("Pass Percentage:", round(pass_percentage, 2), "%")


# Function to visualize student marks
def visualize_marks():

    cur.execute("SELECT name, marks FROM students")

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nNo data found!")
        return

    names = []
    marks = []

    for row in rows:
        names.append(row[0])
        marks.append(row[1])

    plt.figure(figsize=(8, 5))

    plt.bar(names, marks)

    plt.title("Student Marks Analysis")

    plt.xlabel("Students")

    plt.ylabel("Marks")

    # Save chart
    plt.savefig("charts/student_marks_chart.png")

    plt.show()

    print("\nChart saved in charts/student_marks_chart.png")


# Function to export data to JSON
def export_to_json():

    cur.execute("""
    SELECT roll_number, name, subject, marks, attendance
    FROM students
    """)

    rows = cur.fetchall()

    students_list = []

    for row in rows:

        student = {
            "roll_number": row[0],
            "name": row[1],
            "subject": row[2],
            "marks": row[3],
            "attendance": row[4]
        }

        students_list.append(student)

    with open("data.json", "w") as file:
        json.dump(students_list, file, indent=4)

    print("\nData exported to data.json successfully!")


# Function to import JSON data into database
def import_from_json():

    try:

        with open("data.json", "r") as file:

            students = json.load(file)

        for student in students:

            try:

                cur.execute("""
                INSERT INTO students
                (roll_number, name, subject, marks, attendance)
                VALUES (?, ?, ?, ?, ?)
                """, (
                    student["roll_number"],
                    student["name"],
                    student["subject"],
                    student["marks"],
                    student["attendance"]
                ))

            except sqlite3.IntegrityError:
                pass

        conn.commit()

        print("\nData imported successfully!")

    except FileNotFoundError:
        print("\nJSON file not found!")


# Function to search student
def search_student():

    search_name = input("Enter student name to search: ")

    cur.execute("""
    SELECT * FROM students
    WHERE name = ?
    """, (search_name,))

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nStudent not found!")

    else:

        print("\n===== SEARCH RESULTS =====")

        for row in rows:

            print("\nID:", row[0])
            print("Roll Number:", row[1])
            print("Name:", row[2])
            print("Subject:", row[3])
            print("Marks:", row[4])
            print("Attendance:", str(row[5]) + "%")


# Function to update student marks
def update_student():

    student_id = int(input("Enter student ID to update: "))

    new_marks = int(input("Enter new marks: "))

    if new_marks < 0 or new_marks > 100:
        print("\nMarks must be between 0 and 100!")
        return

    cur.execute("""
    UPDATE students
    SET marks = ?
    WHERE id = ?
    """, (new_marks, student_id))

    conn.commit()

    print("\nStudent marks updated successfully!")


# Function to delete student
def delete_student():

    student_id = int(input("Enter student ID to delete: "))

    cur.execute("""
    DELETE FROM students
    WHERE id = ?
    """, (student_id,))

    conn.commit()

    print("\nStudent deleted successfully!")


# Function for subject-wise analytics
def subject_analysis():

    cur.execute("""
    SELECT subject, marks FROM students
    """)

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nNo student data found!")
        return

    subject_totals = {}
    subject_counts = {}

    for row in rows:

        subject = row[0]
        marks = row[1]

        if subject in subject_totals:

            subject_totals[subject] += marks
            subject_counts[subject] += 1

        else:

            subject_totals[subject] = marks
            subject_counts[subject] = 1

    print("\n===== SUBJECT ANALYSIS =====")

    subjects = []
    averages = []

    for subject in subject_totals:

        average = subject_totals[subject] / subject_counts[subject]

        print(subject, "Average Marks:", round(average, 2))

        subjects.append(subject)
        averages.append(average)

    plt.figure(figsize=(8, 5))

    plt.bar(subjects, averages)

    plt.title("Subject-wise Average Marks")

    plt.xlabel("Subjects")

    plt.ylabel("Average Marks")

    # Save chart
    plt.savefig("charts/subject_analysis_chart.png")

    plt.show()

    print("\nChart saved in charts/subject_analysis_chart.png")


# Function for ranking system
def show_rankings():

    cur.execute("""
    SELECT name, subject, marks
    FROM students
    ORDER BY marks DESC
    """)

    rows = cur.fetchall()

    if len(rows) == 0:
        print("\nNo student data found!")
        return

    print("\n===== STUDENT RANKINGS =====")

    rank = 1

    for row in rows:

        print(
            str(rank) + ".",
            row[0],
            "-",
            row[1],
            "-",
            row[2]
        )

        rank += 1


# Function to export CSV
def export_to_csv():

    cur.execute("SELECT * FROM students")

    rows = cur.fetchall()

    with open("students.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Roll Number",
            "Name",
            "Subject",
            "Marks",
            "Attendance"
        ])

        writer.writerows(rows)

    print("\nData exported to students.csv successfully!")


# Function for pandas analytics
def pandas_analysis():

    query = """
    SELECT * FROM students
    """

    df = pd.read_sql_query(query, conn)

    if df.empty:
        print("\nNo student data found!")
        return

    print("\n===== PANDAS DATAFRAME =====")
    print(df)

    print("\n===== ADVANCED ANALYTICS =====")

    print("\nAverage Marks:")
    print(df["marks"].mean())

    print("\nHighest Marks:")
    print(df["marks"].max())

    print("\nLowest Marks:")
    print(df["marks"].min())

    print("\nAverage Attendance:")
    print(df["attendance"].mean())

    print("\nSubject-wise Average Marks:")
    print(df.groupby("subject")["marks"].mean())


# Menu system
while True:

    print("\n===== STUDENT ANALYTICS SYSTEM =====")

    print("1. Add Student")
    print("2. View Students")
    print("3. Show Analytics")
    print("4. Visualize Marks")
    print("5. Export to JSON")
    print("6. Import from JSON")
    print("7. Search Student")
    print("8. Update Student")
    print("9. Delete Student")
    print("10. Subject Analysis")
    print("11. Student Rankings")
    print("12. Export to CSV")
    print("13. Pandas Analytics")
    print("14. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_student()

    elif choice == "2":
        display_students()

    elif choice == "3":
        show_analytics()

    elif choice == "4":
        visualize_marks()

    elif choice == "5":
        export_to_json()

    elif choice == "6":
        import_from_json()

    elif choice == "7":
        search_student()

    elif choice == "8":
        update_student()

    elif choice == "9":
        delete_student()

    elif choice == "10":
        subject_analysis()

    elif choice == "11":
        show_rankings()

    elif choice == "12":
        export_to_csv()

    elif choice == "13":
        pandas_analysis()

    elif choice == "14":
        print("\nExiting program...")
        break

    else:
        print("\nInvalid choice!")


# Close database connection
conn.close()