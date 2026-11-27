USE flipkart_analytics;
GO

-- =========================================================
-- Q6: Seller Performance Summary (total products, avg rating,
--     and total reviews per seller)
-- =========================================================
SELECT 
    seller_name,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    SUM(review_count) AS total_reviews
FROM seller_performance
GROUP BY seller_name
ORDER BY total_products DESC;


-- =========================================================
-- Q7: Stock Status Distribution (count & percentage of total)
-- =========================================================
SELECT 
    stock_status,
    COUNT(*) AS product_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM seller_performance), 2) AS percentage_of_total
FROM seller_performance
GROUP BY stock_status
ORDER BY product_count DESC;


-- =========================================================
-- Q8: Rating Category Breakdown (Excellent, Good, Average)
-- =========================================================
SELECT 
    rating_category,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(discount_price), 2) AS avg_selling_price,
    SUM(num_reviews) AS total_reviews
FROM flipkart_other_products
GROUP BY rating_category
ORDER BY avg_rating DESC;


-- =========================================================
-- Q9: Sellers with the most 'Out of Stock' or 'Limited Stock' items
-- =========================================================
SELECT 
    seller_name,
    COUNT(*) AS low_or_no_stock_products
FROM seller_performance
WHERE stock_status IN ('Out of Stock', 'Limited Stock')
GROUP BY seller_name
ORDER BY low_or_no_stock_products DESC;


-- =========================================================
-- Q10: Top 10 Most Reviewed Products (Customer Engagement)
-- =========================================================
SELECT TOP 10
    product_id,
    product_name,
    category,
    brand,
    seller_name,
    rating,
    num_reviews,
    discount_price
FROM flipkart_other_products
ORDER BY num_reviews DESC;