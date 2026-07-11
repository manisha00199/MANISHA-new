# Student Feedback System (Flask + MySQL)

A CRUD web application built with Flask and MySQL that manages **Students**,
**Courses**, and **Feedback** records, built for the WebII assignment.

## Project Structure

```
webii_assignment/
├── app.py                  # Flask routes
├── config.py                # App / MySQL configuration
├── database.py               # All DB connection + CRUD functions
├── schema.sql                # Run this first to create DB & tables
├── requirements.txt
├── templates/
│   ├── base.html             # Shared layout, navbar, flash messages
│   ├── index.html            # Dashboard
│   ├── students_list.html
│   ├── students_form.html    # Shared Add/Edit form for Students
│   ├── courses_list.html
│   ├── courses_form.html     # Shared Add/Edit form for Courses
│   ├── feedback_list.html
│   └── feedback_form.html    # Shared Add/Edit form for Feedback
└── static/
    └── css/style.css         # Custom modern styling & animations
```

## 1. Set up the database

Make sure MySQL is installed and running, then run:

```bash
mysql -u root -p < schema.sql
```

This creates the `StudentFeedbackSystem` database along with the `Students`,
`Courses`, and `Feedback` tables (plus a bit of sample data you can delete
later).

## 2. Configure your credentials

Open `config.py` and set your MySQL username/password, or export them as
environment variables before running the app:

```bash
export MYSQL_USER=root
export MYSQL_PASSWORD=your_mysql_password
export MYSQL_DB=StudentFeedbackSystem
```

## 3. Install dependencies

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Features

- **Students, Courses, Feedback** — full Create / Read / Update / Delete for
  all three tables.
- Server-side **validation** on every form (required fields, email format,
  numeric checks, valid date, etc.) with error messages shown via Bootstrap
  alerts.
- **Edit** forms are pre-filled with existing values.
- **Delete** actions open a Bootstrap modal asking for confirmation before
  anything is removed.
- Feedback list shows student & course **names** (joined query) instead of
  raw foreign key IDs.
- Clean, responsive **Bootstrap 5** UI with a custom stylesheet adding
  gradients, hover states, and subtle fade/slide animations.
- Code is organized so all SQL lives in `database.py`, keeping `app.py`
  focused purely on routing.
