# Library Management System

A desktop **Library Management System** built with **Python (Tkinter GUI)** and
**MySQL (MariaDB)** — designed as a Class 12 IP (Informatics Practices) project
and kept as a clean standalone case study.

## Features

- **Books**: Add, view, search, update, delete books
- **Members**: Add, view, search, update, delete library members
- **Issues & Returns**: Issue books to members, record returns, calculate fines
- **Overdue**: List books not returned by their due date (with days overdue)
- **Database**: MySQL/MariaDB backend accessed via [PyMySQL](https://pypi.org/project/PyMySQL/)

## Project structure

```
library-management-system/
├── library.py          # Main application (Tkinter GUI + PyMySQL)
├── library_db.sql      # Database schema + sample data
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── .gitignore          # Files ignored by git
```

## Setup instructions

### 1. Start MySQL / MariaDB

Make sure your MySQL or MariaDB server is running.

### 2. Create the database

Run the SQL schema to create the `library_db` database, tables, and sample data:

```bash
mysql -u libuser -plibpass library_db < library_db.sql
```

*(Adjust `-u` and `-p` to match your MySQL user credentials.)*

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the connection

Credentials are read from environment variables (set these before running) —
they are NOT hardcoded in the source:

```bash
export LIB_DB_HOST=127.0.0.1
export LIB_DB_PORT=3307          # 3306 for default MySQL
export LIB_DB_USER=libuser
export LIB_DB_PASS=libpass
export LIB_DB_NAME=library_db
```

You can edit the defaults inside `DB_CONFIG` in `library.py` if you prefer.

### 5. Run the application

```bash
python3 library.py
```

## Database tables

| Table | Purpose |
|-------|---------|
| `books` | Book details (title, author, ISBN, category, price, qty, status) |
| `members` | Library members (name, email, phone, join date, status) |
| `issues` | Book issue/return records with foreign keys to books and members |

## Requirements

- Python 3.x
- PyMySQL (`pip install pymysql`)
- MySQL or MariaDB server
- Tkinter (bundled with Python on most systems)

## Known limitations

- Requires a running MySQL/MariaDB server (not serverless).
- GUI is desktop-only (Tkinter), not a web app.
- Fine amount is entered manually at return time rather than auto-calculated.

## AI & workflow note

Blueprints were sketched in a notebook first. AI was used to learn concepts,
structure workflows, and debug. Every line was reviewed and can be explained
by the author.

## Author

Class 12 IP Project
