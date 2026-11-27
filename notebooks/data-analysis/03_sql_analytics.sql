USE flipkart_analytics;
GO

-- =========================================================
-- Q11: Price Tier Segmentation (Budget, Mid-Range, Premium, Luxury)
-- =========================================================
SELECT 
    CASE 
        WHEN discount_price < 1000 THEN 'Budget (< 1K)'
        WHEN discount_price BETWEEN 1000 AND 10000 THEN 'Mid-Range (1K-10K)'
        WHEN discount_price BETWEEN 10001 AND 50000 THEN 'Premium (10K-50K)'
        ELSE 'Luxury (> 50K)'
    END AS price_tier,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY 
    CASE 
        WHEN discount_price < 1000 THEN 'Budget (< 1K)'
        WHEN discount_price BETWEEN 1000 AND 10000 THEN 'Mid-Range (1K-10K)'
        WHEN discount_price BETWEEN 10001 AND 50000 THEN 'Premium (10K-50K)'
        ELSE 'Luxury (> 50K)'
    END
ORDER BY total_products DESC;


-- =========================================================
-- Q12: High-Value Gems (Rating >= 4.5, Discount >= 50%, Reviews >= 5000)
-- =========================================================
SELECT TOP 15
    product_id,
    product_name,
    category,
    brand,
    discount_price,
    discount_percentage,
    rating,
    num_reviews
FROM flipkart_other_products
WHERE rating >= 4.5 
  AND discount_percentage >= 50 
  AND num_reviews >= 5000
ORDER BY num_reviews DESC;


-- =========================================================
-- Q13: Top 3 Highest-Rated Products per Category (CTE + Window Function)
-- =========================================================
WITH RankedProducts AS (
    SELECT 
        category,
        product_name,
        brand,
        rating,
        num_reviews,
        discount_price,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY rating DESC, num_reviews DESC) AS rank_in_category
    FROM flipkart_other_products
)
SELECT 
    category,
    rank_in_category,
    product_name,
    brand,
    rating,
    num_reviews,
    discount_price
FROM RankedProducts
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;


-- =========================================================
-- Q14: Combined Brand Performance Across Both Product Catalogs (UNION ALL)
-- =========================================================
WITH AllCatalogs AS (
    SELECT brand, discount_price, discount_percentage, rating FROM category_catalog
    UNION ALL
    SELECT brand, discount_price, discount_percentage, rating FROM flipkart_other_products
)
SELECT TOP 10
    brand,
    COUNT(*) AS total_products,
    ROUND(AVG(discount_price), 2) AS avg_selling_price,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct,
    ROUND(AVG(rating), 2) AS avg_rating
FROM AllCatalogs
GROUP BY brand
ORDER BY total_products DESC;


-- =========================================================
-- Q15: Platform-Wide Summary Across All 3 Tables (100,000 Products)
-- =========================================================
SELECT 
    'category_catalog' AS data_source,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    SUM(CAST(review_count AS BIGINT)) AS total_reviews
FROM category_catalog
UNION ALL
SELECT 
    'seller_performance',
    COUNT(*),
    ROUND(AVG(rating), 2),
    SUM(CAST(review_count AS BIGINT))
FROM seller_performance
UNION ALL
SELECT 
    'flipkart_other_products',
    COUNT(*),
    ROUND(AVG(rating), 2),
    SUM(CAST(num_reviews AS BIGINT))
FROM flipkart_other_products;