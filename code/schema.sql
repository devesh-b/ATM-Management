CREATE DATABASE IF NOT EXISTS ATM;
USE ATM;

CREATE TABLE IF NOT EXISTS cust_details (
    acct_no       BIGINT       NOT NULL,
    name          VARCHAR(100) NOT NULL UNIQUE,
    amt_savings   DOUBLE       NOT NULL,
    amt_checkings DOUBLE       NOT NULL
);
