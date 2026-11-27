USE flipkart_analytics;
GO

-- =========================================================
-- Q1: Total products, average retail price, average discount %, 
--     and average rating by Category (flipkart_other_products)
-- =========================================================
SELECT 
    category,
    COUNT(*) AS total_products,
    ROUND(AVG(retail_price), 2) AS avg_retail_price,
    ROUND(AVG(discount_price), 2) AS avg_discount_price,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct,
    ROUND(AVG(rating), 2) AS avg_rating
FROM flipkart_other_products
GROUP BY category
ORDER BY total_products DESC;


-- =========================================================
-- Q2: Top 10 Sub-Categories with the highest average discount %
-- =========================================================
SELECT TOP 10
    category,
    sub_category,
    COUNT(*) AS total_products,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY category, sub_category
ORDER BY avg_discount_pct DESC;


-- =========================================================
-- Q3: Top 10 Brands by product count and average rating
-- =========================================================
SELECT TOP 10
    brand,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(discount_price), 2) AS avg_selling_price
FROM flipkart_other_products
GROUP BY brand
ORDER BY total_products DESC;


-- =========================================================
-- Q4: Top 10 Most Expensive Products (by retail price)
-- =========================================================
SELECT TOP 10
    product_id,
    product_name,
    category,
    brand,
    retail_price,
    discount_price,
    discount_percentage
FROM flipkart_other_products
ORDER BY retail_price DESC;


-- =========================================================
-- Q5: Products with the biggest price drop (discount_amount)
-- =========================================================
SELECT TOP 10
    product_id,
    product_name,
    category,
    retail_price,
    discount_price,
    discount_amount,
    discount_percentage
FROM flipkart_other_products
ORDER BY discount_amount DESC;