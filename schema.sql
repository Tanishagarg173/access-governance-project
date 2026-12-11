-- database for access governance project

DROP DATABASE IF EXISTS access_governance_db;
CREATE DATABASE access_governance_db;
USE access_governance_db;

-- Table: admins
CREATE TABLE admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    admin_user VARCHAR(50) NOT NULL UNIQUE,
    admin_pass VARCHAR(255) NOT NULL
);

-- Default admin -> username: admin / password: admin@123
-- (password is stored as a SHA-256 hash)
INSERT INTO admins (admin_user, admin_pass) VALUES
('admin', '7676aaafb027c825bd9abab78b234070e702752f625b752e55e55b48e607e358');

-- Table: departments
CREATE TABLE departments (
    dept_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_title VARCHAR(100) NOT NULL UNIQUE
);

INSERT INTO departments (dept_title) VALUES
('Information Technology'),('Accounts'),('Administration'),('Research & Development');

-- Table: app_users
CREATE TABLE app_users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email_address VARCHAR(100) NOT NULL UNIQUE,
    dept_id INT,
    added_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
);

-- Table: db_catalog
CREATE TABLE db_catalog (
    db_id INT AUTO_INCREMENT PRIMARY KEY,
    database_name VARCHAR(100) NOT NULL,
    database_type VARCHAR(50) NOT NULL,
    host_address VARCHAR(100),
    notes VARCHAR(255)
);

-- Table: access_requests
CREATE TABLE access_requests (
    req_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    db_id INT NOT NULL,
    access_level ENUM('Read','Write','Admin') NOT NULL,
    purpose VARCHAR(255),
    request_status ENUM('Pending','Approved','Rejected') DEFAULT 'Pending',
    requested_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES app_users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (db_id) REFERENCES db_catalog(db_id) ON DELETE CASCADE
);

-- Table: access_grants
CREATE TABLE access_grants (
    grant_id INT AUTO_INCREMENT PRIMARY KEY,
    req_id INT,
    user_id INT NOT NULL,
    db_id INT NOT NULL,
    access_level ENUM('Read','Write','Admin') NOT NULL,
    duration_type ENUM('Permanent','Temporary') NOT NULL,
    granted_on DATE NOT NULL,
    expires_on DATE NULL,
    grant_status ENUM('Active','Expired','Revoked') DEFAULT 'Active',
    FOREIGN KEY (req_id) REFERENCES access_requests(req_id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES app_users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (db_id) REFERENCES db_catalog(db_id) ON DELETE CASCADE
);

-- Table: risk_register
CREATE TABLE risk_register (
    risk_id INT AUTO_INCREMENT PRIMARY KEY,
    risk_title VARCHAR(150) NOT NULL,
    risk_desc VARCHAR(255),
    severity_level ENUM('Low','Medium','High','Critical') DEFAULT 'Low',
    user_id INT NULL,
    db_id INT NULL,
    risk_status ENUM('Open','Resolved') DEFAULT 'Open',
    logged_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES app_users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (db_id) REFERENCES db_catalog(db_id) ON DELETE SET NULL
);

-- Table: activity_log
CREATE TABLE activity_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    activity VARCHAR(150) NOT NULL,
    performed_by VARCHAR(100),
    activity_details VARCHAR(255),
    activity_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Sample database entries so the app is usable immediately
INSERT INTO db_catalog (database_name, database_type, host_address, notes) VALUES
('PAYROLL_DB', 'MySQL', 'localhost:3306', 'Payroll and salary records'),
('CRM_DB', 'MySQL', 'localhost:3306', 'Customer relationship data'),
('WAREHOUSE_DB', 'MySQL', 'localhost:3306', 'Warehouse stock tracking');
