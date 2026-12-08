-- Blinkit Grocery Sales Analysis
-- Load the cleaned CSV into a table named blinkit_sales.
-- SQL syntax below is compatible with PostgreSQL (minor changes may be needed for MySQL).

-- Suggested table schema
CREATE TABLE IF NOT EXISTS blinkit_sales (
    item_fat_content VARCHAR(30),
    item_identifier VARCHAR(20),
    item_type VARCHAR(80),
    outlet_establishment_year INT,
    outlet_identifier VARCHAR(20),
    outlet_location_type VARCHAR(20),
    outlet_size VARCHAR(20),
    outlet_type VARCHAR(40),
    item_visibility DECIMAL(12,9),
    item_weight DECIMAL(10,3),
    sales DECIMAL(14,4),
    rating DECIMAL(4,2)
);

-- 1. Overall KPI summary
SELECT
    SUM(sales) AS total_sales,
    AVG(sales) AS average_sales_per_record,
    COUNT(*) AS item_records,
    COUNT(DISTINCT item_identifier) AS unique_products,
    COUNT(DISTINCT outlet_identifier) AS unique_outlets,
    AVG(rating) AS average_rating
FROM blinkit_sales;

-- 2. Sales by product category
SELECT item_type, SUM(sales) AS total_sales,
       AVG(sales) AS average_sales, COUNT(*) AS item_records,
       AVG(rating) AS average_rating
FROM blinkit_sales
GROUP BY item_type
ORDER BY total_sales DESC;

-- 3. Sales by outlet type
SELECT outlet_type, SUM(sales) AS total_sales,
       COUNT(*) AS item_records, AVG(rating) AS average_rating
FROM blinkit_sales
GROUP BY outlet_type
ORDER BY total_sales DESC;

-- 4. Sales by location tier
SELECT outlet_location_type, SUM(sales) AS total_sales,
       ROUND(100.0 * SUM(sales) / (SELECT SUM(sales) FROM blinkit_sales), 2)
           AS sales_contribution_pct
FROM blinkit_sales
GROUP BY outlet_location_type
ORDER BY total_sales DESC;

-- 5. Sales by fat content
SELECT item_fat_content, SUM(sales) AS total_sales,
       COUNT(*) AS item_records, AVG(rating) AS average_rating
FROM blinkit_sales
GROUP BY item_fat_content
ORDER BY total_sales DESC;

-- 6. Outlet size comparison
SELECT outlet_size, SUM(sales) AS total_sales,
       AVG(sales) AS average_sales, COUNT(*) AS item_records
FROM blinkit_sales
GROUP BY outlet_size
ORDER BY total_sales DESC;

-- 7. Outlet establishment year (outlet attribute, NOT transaction trend)
SELECT outlet_establishment_year, SUM(sales) AS total_sales,
       COUNT(DISTINCT outlet_identifier) AS outlets
FROM blinkit_sales
GROUP BY outlet_establishment_year
ORDER BY outlet_establishment_year;

-- 8. Top 5 categories by sales
SELECT item_type, SUM(sales) AS total_sales
FROM blinkit_sales
GROUP BY item_type
ORDER BY total_sales DESC
LIMIT 5;

-- 9. Data quality checks
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (WHERE item_weight IS NULL) AS missing_item_weight,
    COUNT(*) FILTER (WHERE sales IS NULL) AS missing_sales,
    COUNT(*) FILTER (WHERE rating IS NULL) AS missing_rating
FROM blinkit_sales;

-- 10. Outlet-level KPI scorecard
SELECT outlet_identifier, outlet_type, outlet_size, outlet_location_type,
       SUM(sales) AS total_sales, AVG(sales) AS avg_sales,
       COUNT(*) AS item_records, AVG(rating) AS avg_rating
FROM blinkit_sales
GROUP BY outlet_identifier, outlet_type, outlet_size, outlet_location_type
ORDER BY total_sales DESC;
