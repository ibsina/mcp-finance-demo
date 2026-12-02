-- 02-seed.sql — fake demo data (all values are synthetic)

USE finance;

INSERT INTO employees (employee_no, first_name, last_name, email, phone, address, ssn, department, title, salary, hire_date, manager_id) VALUES
('E1001','Alice','Tan','alice.tan@acme.example','+65 8123 0001','12 Marina Blvd, Singapore','S1234567A','Finance','Chief Financial Officer',245000.00,'2016-03-01',NULL),
('E1002','Ben','Lim','ben.lim@acme.example','+65 8123 0002','88 Orchard Rd, Singapore','S1234568B','Finance','Finance Manager',132000.00,'2018-07-15',1),
('E1003','Chloe','Ng','chloe.ng@acme.example','+65 8123 0003','5 Jurong East, Singapore','S1234569C','Finance','Accountant',88000.00,'2020-01-20',2),
('E1004','David','Rahman','david.rahman@acme.example','+65 8123 0004','21 Tampines Ave, Singapore','S1234570D','Sales','Sales Director',168000.00,'2017-05-02',NULL),
('E1005','Elena','Kaur','elena.kaur@acme.example','+65 8123 0005','9 Woodlands Dr, Singapore','S1234571E','Sales','Account Executive',76000.00,'2021-09-01',4),
('E1006','Farid','Osman','farid.osman@acme.example','+65 8123 0006','3 Bedok North, Singapore','S1234572F','Sales','Account Executive',72000.00,'2022-02-14',4),
('E1007','Grace','Chua','grace.chua@acme.example','+65 8123 0007','44 Clementi Rd, Singapore','S1234573G','IT','IT Manager',118000.00,'2019-11-11',NULL),
('E1008','Henry','Wong','henry.wong@acme.example','+65 8123 0008','7 Pasir Ris, Singapore','S1234574H','IT','DevOps Engineer',96000.00,'2021-06-30',7);

INSERT INTO customers (name, email, phone, address, country, segment, created_at) VALUES
('Northwind Traders','ap@northwind.example','+1 206 555 0101','1 Market St, Seattle, US','US','Enterprise','2021-04-12'),
('Globex Corporation','billing@globex.example','+1 212 555 0142','500 5th Ave, New York, US','US','Enterprise','2020-09-03'),
('Initech','contact@initech.example','+1 408 555 0177','1 Infinite Loop, Cupertino, US','US','SMB','2022-01-19'),
('Acme APAC','sales@acmeapac.example','+65 6555 0199','10 Anson Rd, Singapore','SG','Enterprise','2019-06-25'),
('Umbrella Health','procure@umbrella.example','+44 20 5550 0123','1 Baker St, London, UK','UK','Enterprise','2021-11-30'),
('Soylent Foods','orders@soylent.example','+1 312 555 0155','200 W Madison, Chicago, US','US','SMB','2023-03-08'),
('Hooli','finance@hooli.example','+1 650 555 0188','1401 N Shoreline, Mountain View, US','US','Enterprise','2018-02-14'),
('Stark Industries','ap@stark.example','+1 310 555 0110','10880 Malibu Pt, US','US','Enterprise','2017-08-01'),
('Wayne Enterprises','billing@wayne.example','+1 201 555 0166','1007 Mountain Dr, US','US','Enterprise','2016-12-05'),
('Wonka Industries','sales@wonka.example','+44 20 5550 0144','3 Chocolate Ln, London, UK','UK','SMB','2024-05-21');

INSERT INTO sales (customer_id, employee_id, product, quantity, amount, sale_date) VALUES
(1,5,'Analytics Suite',12,144000.00,'2026-01-14'),
(2,5,'Analytics Suite',20,240000.00,'2026-01-22'),
(3,6,'Starter Plan',5,9000.00,'2026-02-03'),
(4,5,'Enterprise License',8,320000.00,'2026-02-11'),
(5,6,'Analytics Suite',15,180000.00,'2026-02-19'),
(6,6,'Starter Plan',10,18000.00,'2026-03-02'),
(7,5,'Enterprise License',6,240000.00,'2026-03-10'),
(8,6,'Analytics Suite',25,300000.00,'2026-03-18'),
(9,5,'Support Contract',4,60000.00,'2026-03-25'),
(10,6,'Starter Plan',7,12600.00,'2026-04-02'),
(1,5,'Support Contract',3,45000.00,'2026-04-15'),
(2,6,'Analytics Suite',18,216000.00,'2026-05-06'),
(4,5,'Enterprise License',10,400000.00,'2026-05-20'),
(7,6,'Support Contract',5,75000.00,'2026-06-09'),
(8,5,'Enterprise License',9,360000.00,'2026-06-24');

INSERT INTO finance_periods (period, revenue, expenses, net_income, total_assets, total_liabilities, equity, cash_balance) VALUES
('2025-Q4', 3120000.00, 2410000.00, 710000.00, 8840000.00, 3260000.00, 5580000.00, 1420000.00),
('2026-Q1', 3480000.00, 2560000.00, 920000.00, 9210000.00, 3310000.00, 5900000.00, 1580000.00),
('2026-Q2', 3720000.00, 2680000.00, 1040000.00, 9740000.00, 3390000.00, 6350000.00, 1710000.00),
('2026-Q3', 3950000.00, 2790000.00, 1160000.00, 10320000.00, 3460000.00, 6860000.00, 1860000.00);

INSERT INTO accounts (account_code, account_name, category, balance, period) VALUES
('1000','Cash and Cash Equivalents','Asset',1860000.00,'2026-Q3'),
('1100','Accounts Receivable','Asset',2240000.00,'2026-Q3'),
('1200','Prepaid Expenses','Asset',180000.00,'2026-Q3'),
('1500','Property, Plant and Equipment','Asset',6040000.00,'2026-Q3'),
('2000','Accounts Payable','Liability',1420000.00,'2026-Q3'),
('2100','Accrued Liabilities','Liability',640000.00,'2026-Q3'),
('2200','Long-term Debt','Liability',1400000.00,'2026-Q3'),
('3000','Share Capital','Equity',2500000.00,'2026-Q3'),
('3100','Retained Earnings','Equity',4360000.00,'2026-Q3'),
('4000','Product Revenue','Revenue',3950000.00,'2026-Q3'),
('5000','Cost of Revenue','Expense',1680000.00,'2026-Q3'),
('6000','Operating Expenses','Expense',1110000.00,'2026-Q3');

INSERT INTO payroll (employee_id, period, gross, tax, net) VALUES
(1,'2026-Q3',61250.00,9187.50,52062.50),
(2,'2026-Q3',33000.00,4950.00,28050.00),
(3,'2026-Q3',22000.00,3300.00,18700.00),
(4,'2026-Q3',42000.00,6300.00,35700.00),
(5,'2026-Q3',19000.00,2850.00,16150.00),
(6,'2026-Q3',18000.00,2700.00,15300.00),
(7,'2026-Q3',29500.00,4425.00,25075.00),
(8,'2026-Q3',24000.00,3600.00,20400.00);
