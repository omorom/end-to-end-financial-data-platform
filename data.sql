CREATE TABLE raw.customers_raw (
    CustomerID INT,
    FullName TEXT,
    DOB DATE,
    Gender TEXT,
    Region TEXT,
    Email TEXT,
    Status TEXT,
    JoinDate DATE
);

CREATE TABLE raw.accounts_raw (
    AccountID INT,
    CustomerID INT,
    AccountType TEXT,
    OpenDate DATE,
    ClosedDate DATE,
    Status TEXT,
    RegistrationID INT,
    Balance FLOAT
);

CREATE TABLE raw.transactions_raw (
    TransactionID INT,
    AccountID INT,
    TransactionDate DATE,
    TransactionAmount FLOAT,
    TransactionType TEXT,
    TransactionChannel TEXT,
    ProductID INT,
    Status TEXT
);

CREATE TABLE raw.products_raw (
    ProductID INT,
    ProductSubcategoryID INT,
    ProductName TEXT
);

CREATE TABLE raw.productcategory_raw (
    ProductCategoryID INT,
    ProductCategoryName TEXT
);

CREATE TABLE raw.productsubcategory_raw (
    ProductSubCategoryID INT,
    ProductCategoryID INT,
    ProductSubCategoryName TEXT
);