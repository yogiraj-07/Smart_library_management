CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS Fines;
DROP TABLE IF EXISTS Returns;
DROP TABLE IF EXISTS Loans;
DROP TABLE IF EXISTS Book_Copies;
DROP TABLE IF EXISTS Books;
DROP TABLE IF EXISTS Authors;
DROP TABLE IF EXISTS Members;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE Authors (
    author_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE Members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone CHAR(10),
    join_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    status ENUM('Active','Suspended','Expired') NOT NULL DEFAULT 'Active',
    CONSTRAINT chk_members_email CHECK (email LIKE '%_@_%._%'),
    CONSTRAINT chk_members_phone CHECK (phone IS NULL OR phone REGEXP '^[0-9]{10}$')
) ENGINE=InnoDB;

CREATE TABLE Books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    isbn CHAR(13) UNIQUE,
    author_id INT NOT NULL,
    category VARCHAR(50) NOT NULL,
    publish_year SMALLINT,
    CONSTRAINT fk_books_author FOREIGN KEY (author_id) REFERENCES Authors(author_id)
) ENGINE=InnoDB;

CREATE TABLE Book_Copies (
    copy_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    status ENUM('Available','Issued','Lost') NOT NULL DEFAULT 'Available',
    CONSTRAINT fk_copies_book FOREIGN KEY (book_id) REFERENCES Books(book_id)
) ENGINE=InnoDB;

CREATE TABLE Loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    copy_id INT NOT NULL,
    member_id INT NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    CONSTRAINT fk_loans_copy FOREIGN KEY (copy_id) REFERENCES Book_Copies(copy_id),
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES Members(member_id),
    CONSTRAINT chk_loans_dates CHECK (due_date >= issue_date)
) ENGINE=InnoDB;

CREATE TABLE Returns (
    return_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL UNIQUE,
    return_date DATE NOT NULL,
    CONSTRAINT fk_returns_loan FOREIGN KEY (loan_id) REFERENCES Loans(loan_id)
) ENGINE=InnoDB;

CREATE TABLE Fines (
    fine_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL UNIQUE,
    amount DECIMAL(8,2) NOT NULL,
    paid ENUM('Y','N') NOT NULL DEFAULT 'N',
    CONSTRAINT fk_fines_loan FOREIGN KEY (loan_id) REFERENCES Loans(loan_id),
    CONSTRAINT chk_fines_amt CHECK (amount >= 0)
) ENGINE=InnoDB;

CREATE INDEX idx_books_title ON Books(title);
CREATE INDEX idx_copies_status ON Book_Copies(book_id, status);
CREATE INDEX idx_loans_due_date ON Loans(due_date);

INSERT INTO Authors (name) VALUES
('J.K. Rowling'),
('George Orwell'),
('Robert Kiyosaki'),
('Chetan Bhagat'),
('A.P.J. Abdul Kalam');

INSERT INTO Members (name, email, phone, join_date, status) VALUES
('Rahul Sharma','rahul@gmail.com','9876543210','2026-01-10','Active'),
('Priya Patel','priya@gmail.com','9876543211','2026-02-15','Active'),
('Amit Verma','amit@gmail.com','9876543212','2026-03-20','Active'),
('Sneha Desai','sneha@gmail.com','9876543213','2026-04-05','Suspended'),
('Karan Shah','karan@gmail.com','9876543214','2026-05-12','Active');

INSERT INTO Books (title, isbn, author_id, category, publish_year) VALUES
('Harry Potter','9780747532699',1,'Fantasy',1997),
('1984','9780451524935',2,'Fiction',1949),
('Rich Dad Poor Dad','9781612680194',3,'Finance',1997),
('Five Point Someone','9788129104595',4,'Fiction',2004),
('Wings of Fire','9788173711466',5,'Biography',1999);

INSERT INTO Book_Copies (book_id, status) VALUES
(1,'Issued'),(1,'Available'),(1,'Available'),
(2,'Issued'),(2,'Available'),(2,'Available'),
(3,'Issued'),(3,'Available'),(3,'Available'),
(4,'Issued'),(4,'Available'),(4,'Available'),
(5,'Issued'),(5,'Available'),(5,'Available');

INSERT INTO Loans (copy_id, member_id, issue_date, due_date) VALUES
(1,1,'2026-12-01','2026-12-15'),
(4,2,'2026-12-03','2026-12-17'),
(7,3,'2026-12-05','2026-12-19'),
(10,4,'2026-12-07','2026-12-21'),
(13,5,'2026-12-10','2026-12-24');

-- Three sample returns; the remaining two loans are still active.
INSERT INTO Returns (loan_id, return_date) VALUES
(1,'2026-12-12'),
(2,'2026-12-16'),
(3,'2026-12-18');

UPDATE Book_Copies SET status='Available' WHERE copy_id IN (1,4,7);


INSERT INTO Fines (loan_id, amount, paid) VALUES
(2,10.00,'N');
