-- Create tables
CREATE TABLE IF NOT EXISTS stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    company_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS stock_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT NOT NULL,
    price FLOAT NOT NULL,
    timestamp DATETIME NOT NULL,
    FOREIGN KEY (stock_id) REFERENCES stocks(id)
);

-- -- Insert sample stocks
-- INSERT INTO stocks (symbol, company_name) VALUES
-- ('AAPL', 'Apple Inc.'),
-- ('GOOGL', 'Alphabet Inc.'),
-- ('MSFT', 'Microsoft Corporation'),
-- ('AMZN', 'Amazon.com, Inc.'),
-- ('TSLA', 'Tesla, Inc.'),
-- ('FB', 'Meta Platforms, Inc.'),
-- ('NFLX', 'Netflix, Inc.'),
-- ('NVDA', 'NVIDIA Corporation'),
-- ('BABA', 'Alibaba Group Holding Ltd.'),
-- ('ORCL', 'Oracle Corporation');

-- -- Insert sample stock prices
-- INSERT INTO stock_prices (stock_id, price, timestamp) VALUES
-- (1, 150.25, '2025-12-10 10:00:00'),
-- (1, 152.10, '2025-12-10 11:00:00');
-- -- (add the rest)
