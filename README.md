# VisitLog — Tkinter Hostel Visitor Management System

A simple desktop hostel visitor-management application built with **Python + Tkinter**.

## Technology
- Python 3.8+
- Tkinter (desktop interface)
- SQLite (`sqlite3`, included with Python) for saving records
- No Flask, Django, HTML, CSS, JavaScript, JSON, or third-party packages

## Run
1. Install Python 3.8 or newer.
2. Make sure Tkinter is included in your Python installation.
3. Extract this ZIP.
4. Open a terminal in the `VisitLog_Tkinter` folder.
5. Run:

   ```bash
   python app.py
   ```

The `visitlog.db` database is created automatically in the same folder.

## Demo login
- Username: `warden`
- Password: `warden123`

## Features
- Staff login
- Dashboard with visitor, resident, currently-inside, and today's-visit counts
- Visitor check-in with resident selection
- Visitor log with search
- One-click visitor check-out
- Delete visitor records
- Add, update, and delete residents
- SQLite persistence

## Data storage
The application uses a local SQLite database named `visitlog.db`. It does not create or read JSON files. Keep this file to retain your records; deleting it resets the database.

## Notes
This project uses only Python's standard library. On some Linux distributions, Tkinter may need to be installed separately through the operating system package manager.
