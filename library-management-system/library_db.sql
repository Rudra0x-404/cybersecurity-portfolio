-- =============================================================================
-- Library Management System - Database Schema
-- Class 12 IP Project (Python + MySQL)
-- =============================================================================
-- Run this in MySQL/MariaDB before running library.py:
--   mysql -u libuser -plibpass library_db < library_db.sql
-- =============================================================================

USE library_db;

-- ---------------------------------------------------------
-- Table: books
-- Stores information about every book in the library.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS books (
    book_id     INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(100) NOT NULL,
    author      VARCHAR(100) NOT NULL,
    isbn        VARCHAR(20) UNIQUE,
    category    VARCHAR(50),
    price       DECIMAL(10, 2),
    qty         INT DEFAULT 1,                 -- number of copies available
    status      ENUM('Available', 'Issued') DEFAULT 'Available'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- Table: members
-- Stores information about library members (students/staff).
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS members (
    member_id   INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(100) UNIQUE,
    phone       VARCHAR(15),
    join_date   DATE,
    status      ENUM('Active', 'Inactive') DEFAULT 'Active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- Table: issues
-- Tracks book issues (borrow) and returns.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS issues (
    issue_id    INT AUTO_INCREMENT PRIMARY KEY,
    book_id     INT NOT NULL,
    member_id   INT NOT NULL,
    issue_date  DATE,
    due_date    DATE,
    return_date DATE DEFAULT NULL,
    fine        DECIMAL(10, 2) DEFAULT 0.00,
    FOREIGN KEY (book_id)  REFERENCES books(book_id),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- Sample data (optional - for testing)
-- ---------------------------------------------------------
INSERT IGNORE INTO books (title, author, isbn, category, price, qty, status) VALUES
('Introduction to Python', 'John Doe', 'ISBN-001', 'Computer Science', 450.00, 2, 'Available'),
('Database Systems', 'Jane Smith', 'ISBN-002', 'Computer Science', 600.00, 1, 'Available'),
('Physics Part I', 'H.C. Verma', 'ISBN-003', 'Science', 550.00, 3, 'Available'),
('Chemistry Part I', 'O.P. Tandon', 'ISBN-004', 'Science', 520.00, 2, 'Available');

INSERT IGNORE INTO members (name, email, phone, join_date, status) VALUES
('Alice Johnson', 'alice@school.edu', '9876543210', '2026-01-10', 'Active'),
('Bob Smith', 'bob@school.edu', '9123456789', '2026-01-15', 'Active');

SELECT 'Database and tables created successfully!' AS message;
