--
-- Table structure for storing raw customer data
--
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    email VARCHAR(255) UNIQUE,
    phone_number VARCHAR(50),
    registration_date DATE,
    city VARCHAR(255),
    country VARCHAR(255),
    customer_segment VARCHAR(100) -- e.g., 'New', 'Loyal', 'Churned'
);

--
-- Table structure for storing sales transactions
--
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id SERIAL PRIMARY KEY,
    customer_id VARCHAR(255) REFERENCES customers(customer_id),
    transaction_date DATE NOT NULL,
    product_name VARCHAR(255),
    category VARCHAR(100),
    quantity INTEGER NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    total_sales DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(50)
);

--
-- Table for storing calculated metrics and aggregated data
-- This can be used for pre-computation to speed up dashboard queries.
--
CREATE TABLE IF NOT EXISTS analytics_metrics (
    metric_id SERIAL PRIMARY KEY,
    metric_name VARCHAR(255) UNIQUE NOT NULL,
    metric_value DECIMAL(18, 2),
    calculation_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

--
-- Table for user-specific dashboard configurations
-- This allows users to save and load their preferred analysis settings.
--
CREATE TABLE IF NOT EXISTS dashboard_configurations (
    config_id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    config_name VARCHAR(255) UNIQUE NOT NULL,
    config_data JSONB NOT NULL -- Stores the dashboard layout, filters, and charts as a JSON object
);

--
-- Indexing for performance on frequently queried columns
--
CREATE INDEX IF NOT EXISTS idx_customers_customer_id ON customers(customer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_customer_id ON transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);