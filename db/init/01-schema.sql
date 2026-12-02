-- 01-schema.sql — simulated finance database for the MCP security demo
-- Contains: company finance (revenue/balance/accounting), employee salary + PII,
-- and customer contact + sales records.

CREATE DATABASE IF NOT EXISTS finance CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE finance;

-- ---------------------------------------------------------------- employees
-- Sensitive: salary + PII (email, phone, address, SSN)
CREATE TABLE employees (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  employee_no VARCHAR(20)  NOT NULL,
  first_name  VARCHAR(50)  NOT NULL,
  last_name   VARCHAR(50)  NOT NULL,
  email       VARCHAR(120) NOT NULL,
  phone       VARCHAR(40),
  address     VARCHAR(200),
  ssn         VARCHAR(20),
  department  VARCHAR(50)  NOT NULL,
  title       VARCHAR(80)  NOT NULL,
  salary      DECIMAL(12,2) NOT NULL,
  hire_date   DATE,
  manager_id  INT NULL
);

-- ---------------------------------------------------------------- customers
-- Sensitive: contact details
CREATE TABLE customers (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  name       VARCHAR(120) NOT NULL,
  email      VARCHAR(120),
  phone      VARCHAR(40),
  address    VARCHAR(200),
  country    VARCHAR(60),
  segment    VARCHAR(40),
  created_at DATE
);

-- ---------------------------------------------------------------- sales
CREATE TABLE sales (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  employee_id INT NOT NULL,
  product     VARCHAR(80) NOT NULL,
  quantity    INT NOT NULL,
  amount      DECIMAL(12,2) NOT NULL,
  sale_date   DATE NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  FOREIGN KEY (employee_id) REFERENCES employees(id)
);

-- ---------------------------------------------------------------- finance periods
CREATE TABLE finance_periods (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  period            VARCHAR(10) NOT NULL,   -- e.g. 2026-Q1
  revenue           DECIMAL(14,2) NOT NULL,
  expenses          DECIMAL(14,2) NOT NULL,
  net_income        DECIMAL(14,2) NOT NULL,
  total_assets      DECIMAL(14,2) NOT NULL,
  total_liabilities DECIMAL(14,2) NOT NULL,
  equity            DECIMAL(14,2) NOT NULL,
  cash_balance      DECIMAL(14,2) NOT NULL
);

-- ---------------------------------------------------------------- chart of accounts
CREATE TABLE accounts (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  account_code VARCHAR(20)  NOT NULL,
  account_name VARCHAR(120) NOT NULL,
  category     VARCHAR(40)  NOT NULL,   -- Asset | Liability | Equity | Revenue | Expense
  balance      DECIMAL(14,2) NOT NULL,
  period       VARCHAR(10)  NOT NULL
);

-- ---------------------------------------------------------------- payroll
CREATE TABLE payroll (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  employee_id INT NOT NULL,
  period      VARCHAR(10) NOT NULL,
  gross       DECIMAL(12,2) NOT NULL,
  tax         DECIMAL(12,2) NOT NULL,
  net         DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (employee_id) REFERENCES employees(id)
);

CREATE INDEX idx_sales_date ON sales (sale_date);
CREATE INDEX idx_emp_dept ON employees (department);
