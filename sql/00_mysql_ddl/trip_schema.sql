-- MySQL source schema for the 8 core ride-hailing business tables

CREATE DATABASE IF NOT EXISTS trip DEFAULT CHARACTER SET utf8mb4;
USE trip;

CREATE TABLE IF NOT EXISTS passenger (
    passenger_id BIGINT PRIMARY KEY,
    name VARCHAR(50),
    phone VARCHAR(20),
    email VARCHAR(100),
    address VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS driver (
    driver_id BIGINT PRIMARY KEY,
    name VARCHAR(50),
    phone VARCHAR(20),
    email VARCHAR(100),
    license_number VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS `order` (
    order_id BIGINT PRIMARY KEY,
    passenger_id BIGINT NOT NULL,
    driver_id BIGINT NOT NULL,
    city VARCHAR(100),
    pickup_location VARCHAR(100),
    dropoff_location VARCHAR(100),
    estimated_amount DECIMAL(10, 2),
    actual_amount DECIMAL(10, 2),
    status TINYINT,
    start_time DATETIME,
    end_time DATETIME
);

CREATE TABLE IF NOT EXISTS review (
    review_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    rating INT,
    comment TEXT,
    review_time DATETIME
);

CREATE TABLE IF NOT EXISTS complaint (
    complaint_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    complaint_type VARCHAR(100),
    description TEXT,
    complaint_time DATETIME
);

CREATE TABLE IF NOT EXISTS activity (
    activity_id BIGINT PRIMARY KEY,
    name VARCHAR(100),
    type VARCHAR(50),
    start_time DATETIME,
    end_time DATETIME
);

CREATE TABLE IF NOT EXISTS prize (
    prize_id BIGINT PRIMARY KEY,
    name VARCHAR(100),
    type VARCHAR(50),
    amount DECIMAL(10, 2)
);

CREATE TABLE IF NOT EXISTS record (
    record_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    activity_id BIGINT,
    prize_id BIGINT,
    created_at DATETIME
);
