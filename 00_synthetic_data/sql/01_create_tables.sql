-- 01_create_tables.sql
-- Creates the 5 source tables in Azure SQL database `restaurantops`, schema dbo.
-- Safe to re-run: drops a table only if it exists (run BEFORE enabling CT/CDC).

DROP TABLE IF EXISTS dbo.reviews;
DROP TABLE IF EXISTS dbo.historical_orders;
DROP TABLE IF EXISTS dbo.menu_items;
DROP TABLE IF EXISTS dbo.customers;
DROP TABLE IF EXISTS dbo.restaurants;
GO

CREATE TABLE dbo.restaurants (
    restaurant_id  VARCHAR(10)    NOT NULL PRIMARY KEY,
    name           NVARCHAR(100)  NOT NULL,
    city           NVARCHAR(50)   NOT NULL,
    country        NVARCHAR(50)   NOT NULL,
    address        NVARCHAR(200)  NULL,
    opening_date   DATE           NULL,
    phone          VARCHAR(25)    NULL
);

CREATE TABLE dbo.customers (
    customer_id    VARCHAR(20)    NOT NULL PRIMARY KEY,
    name           NVARCHAR(100)  NOT NULL,
    email          VARCHAR(150)   NULL,
    phone          VARCHAR(25)    NULL,
    city           NVARCHAR(50)   NULL,
    join_date      DATE           NULL
);

CREATE TABLE dbo.menu_items (
    restaurant_id  VARCHAR(10)    NOT NULL,
    item_id        VARCHAR(20)    NOT NULL,
    name           NVARCHAR(100)  NOT NULL,
    category       NVARCHAR(50)   NULL,
    price          DECIMAL(10,2)  NOT NULL,
    ingredients    NVARCHAR(400)  NULL,
    is_vegetarian  BIT            NOT NULL,
    spice_level    TINYINT        NULL,
    CONSTRAINT pk_menu_items PRIMARY KEY (restaurant_id, item_id)
);

-- Column order matches the live stream (timestamp renamed to order_timestamp),
-- so Milestone 4 can append history into 01_bronze.orders.
CREATE TABLE dbo.historical_orders (
    order_id         VARCHAR(30)    NOT NULL PRIMARY KEY,
    order_timestamp  DATETIME2(0)   NOT NULL,
    restaurant_id    VARCHAR(10)    NOT NULL,
    customer_id      VARCHAR(20)    NOT NULL,
    order_type       VARCHAR(20)    NOT NULL,
    items            NVARCHAR(MAX)  NOT NULL,   -- JSON array of dishes
    total_amount     DECIMAL(10,2)  NOT NULL,   -- (10,2) keeps the cents
    payment_method   VARCHAR(20)    NOT NULL,
    order_status     VARCHAR(20)    NOT NULL
);

CREATE TABLE dbo.reviews (
    review_id         VARCHAR(20)     NOT NULL PRIMARY KEY,
    order_id          VARCHAR(30)     NOT NULL,
    customer_id       VARCHAR(20)     NOT NULL,
    restaurant_id     VARCHAR(10)     NOT NULL,
    review_text       NVARCHAR(1000)  NULL,
    rating            TINYINT         NOT NULL,
    review_timestamp  DATETIME2(0)    NOT NULL
);
GO