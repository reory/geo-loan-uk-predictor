--Create the main database for the app
--if it doesn't already exist.
CREATE DATABASE IF NOT EXISTS geoloan_db;
USE geoloan_db;

-- Reference table - Stores economic baseline data for the UK postcode areas
-- eg (eg, ls11)
CREATE TABLE uk_regions (
    -- Unique UK outcode for joining up with data for later on.
    outcode VARCHAR(5) PRIMARY KEY,
    -- Use DECIMAL here for precise financial values.
    avg_income DECIMAL(10,2),
    -- Statistical percentage for SciPY analysis.
    employment_rate FLOAT
);

-- Transactional table - Stores individual loan records and their status
CREATE TABLE loans (
    -- Unique identifier for every loan
    id INT AUTO_INCREMENT PRIMARY KEY,
    -- Identifiable info for the record
    borrower_name VARCHAR(100),
    -- Loan principal amount
    amount DECIMAL(15,2),
    -- Link to a geographical region
    outcode VARCHAR(5),
    -- Targe variable for our predictor (0 0r 1)
    is_defaulted BOOLEAN DEFAULT FALSE,
    -- The probability calculated via SciPy
    risk_score FLOAT,
    -- Ensures data is consistent
    FOREIGN KEY (outcode) REFERENCES uk_regions(outcode)
);