CREATE DATABASE IF NOT EXISTS stock_service;
USE stock_service;

CREATE TABLE IF NOT EXISTS stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL UNIQUE,
    company_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS stock_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT NOT NULL,
    price FLOAT NOT NULL,
    timestamp DATETIME NOT NULL,
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE CASCADE
);

-- -- Sample stocks
-- INSERT INTO stocks (symbol, company_name) VALUES
-- ('AAPL', 'Apple Inc.'),
-- ('GOOGL', 'Alphabet Inc.'),
-- ('TSLA', 'Tesla Inc.')
-- ON DUPLICATE KEY UPDATE symbol=symbol;

-- -- Sample prices
-- INSERT INTO stock_prices (stock_id, price, timestamp) VALUES
-- ((SELECT id FROM stocks WHERE symbol='AAPL'), 150.25, '2025-12-10 10:00:00'),
-- ((SELECT id FROM stocks WHERE symbol='AAPL'), 152.10, '2025-12-10 11:00:00'),
-- ((SELECT id FROM stocks WHERE symbol='GOOGL'), 2800.50, '2025-12-10 10:00:00'),
-- ((SELECT id FROM stocks WHERE symbol='TSLA'), 720.75, '2025-12-10 10:00:00');