# Library Management System (MySQL + Python Tkinter)

## 1. Database
1. Open MySQL Workbench / your SQL editor.
2. Open `library_db.sql`.
3. Read the warning at the top: it drops and recreates the project tables.
4. Execute the full script once. It creates `library_db`, tables, indexes and sample data.

## 2. Python setup (Windows)
Install Python 3.10+ and make sure Tkinter is included (it is normally included with the Windows Python installer).

Open Command Prompt in this folder:
```bat
py -m pip install -r requirements.txt
```

## 3. Configure MySQL
Open `library_app.py` and edit `DB_CONFIG`:
```python
"user": "root",
"password": "YOUR_MYSQL_PASSWORD",
"host": "localhost",
"database": "library_db",
"port": 3306,
```
Use the same MySQL username/password that works in your SQL application. Do not share your password.

## 4. Run
```bat
py library_app.py
```

## Features
- Dashboard counts and active-loan list
- Search books
- Add books (creates author if needed)
- Add members
- Issue an available copy to an active member
- Return a loan; automatically releases the copy
- Automatic fine at ₹10 per day overdue
- Mark fines as paid

## Notes
- This is a desktop GUI built with Python Tkinter, connected directly to MySQL.
- `FINE_PER_DAY` is configurable at the top of `library_app.py`.
- The sample data contains five authors, five books, five members, fifteen copies, five loans, three returns and one sample fine.
- The database uses simple project-level rules. For a production system, use authentication, role permissions, audit logs, stronger transaction/concurrency handling and backups.
