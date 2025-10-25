-- scripts/init_db.sql

CREATE TABLE users (
    user_id INT PRIMARY KEY,
    name VARCHAR(100),
    location_city VARCHAR(100),
    registration_date TIMESTAMP WITHOUT TIME ZONE
);

CREATE TABLE payments (
    payment_id INT PRIMARY KEY,
    user_id INT REFERENCES users(user_id),
    amount NUMERIC(10, 2),
    status VARCHAR(50), -- e.g., 'COMPLETED', 'FAILED', 'PENDING'
    timestamp TIMESTAMP WITHOUT TIME ZONE
);

CREATE TABLE alerts (
    alert_id INT PRIMARY KEY,
    payment_id INT REFERENCES payments(payment_id),
    reason VARCHAR(255),
    score NUMERIC(5, 2),
    timestamp TIMESTAMP WITHOUT TIME ZONE
);