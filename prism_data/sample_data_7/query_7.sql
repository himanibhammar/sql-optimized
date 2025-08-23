-- Title: Sales Performance and Order Status Analysis by Region and Platform
-- Purpose: Analyze sales performance and order status distribution across regions and platforms for Q1 2025.

-- Note: The price columns (product_price, sales_price, sale_amount) are now numerical,
-- and currency_symbol is a separate column in the sales_data table.
-- Calculations are performed on numerical values, and currency is concatenated for display.

-- 1. Total Sales Amount and Quantity Sold per Region and Platform
SELECT
    sd.country_code,
    ci.country_name,
    sd.platform,
    -- Concatenate currency symbol for display
    CONCAT(sd.currency_symbol, FORMAT('%,.2f', SUM(sd.sale_amount))) AS total_sales_amount,
    SUM(sd.quantity) AS total_quantity_sold,
    COUNT(DISTINCT sd.order_id) AS total_orders
FROM
    `bigdata-user.sample.sales_data` sd -- **IMPORTANT: Replace with your actual BigQuery table path**
JOIN
    `bigdata-user.sample.country_info` ci ON sd.country_code = ci.country_code
WHERE
    PARSE_DATE('%Y-%m-%d', sd.order_date) BETWEEN '2025-01-01' AND '2025-03-31'
GROUP BY
    sd.country_code, ci.country_name, sd.platform, sd.currency_symbol -- Include currency_symbol in GROUP BY
ORDER BY
    sd.country_code, sd.platform;

-- 2. Distribution of Order Status by Region and Platform
SELECT
    sd.country_code,
    ci.country_name,
    sd.platform,
    sd.order_status,
    COUNT(DISTINCT sd.order_id) AS orders_count,
    ROUND(COUNT(DISTINCT sd.order_id) * 100.0 / SUM(COUNT(DISTINCT sd.order_id)) OVER (PARTITION BY sd.country_code, sd.platform), 2) AS percentage_of_total
FROM
    `bigdata-user.sample.sales_data` sd -- **IMPORTANT: Replace with your actual BigQuery table path**
JOIN
    `bigdata-user.sample.country_info` ci ON sd.country_code = ci.country_code
WHERE
    PARSE_DATE('%Y-%m-%d', sd.order_date) BETWEEN '2025-01-01' AND '2025-03-31'
GROUP BY
    sd.country_code, ci.country_name, sd.platform, sd.order_status
ORDER BY
    sd.country_code, sd.platform, orders_count DESC;

-- 3. Top 5 Best-Selling Products/SKUs Overall
WITH ProductSales AS (
    SELECT
        product_category,
        product_name,
        sku_id,
        currency_symbol, -- Include currency_symbol
        SUM(sale_amount) AS total_product_sales,
        SUM(quantity) AS total_product_quantity
    FROM
        `bigdata-user.sample.sales_data` -- **IMPORTANT: Replace with your actual BigQuery table path**
    WHERE
        PARSE_DATE('%Y-%m-%d', order_date) BETWEEN '2025-01-01' AND '2025-03-31'
    GROUP BY
        product_category, product_name, sku_id, currency_symbol -- Include currency_symbol in GROUP BY
)
SELECT
    product_category,
    product_name,
    sku_id,
    -- Concatenate currency symbol for display
    CONCAT(currency_symbol, FORMAT('%,.2f', total_product_sales)) AS total_product_sales,
    total_product_quantity
FROM
    ProductSales
ORDER BY
    total_product_sales DESC
LIMIT 5;

-- 4. Average Sales Price and Product Price
-- Note: Average prices will be mixed across currencies. For a more precise average per currency,
-- you would need to group by currency_symbol.
SELECT
    CONCAT(currency_symbol, FORMAT('%,.2f', AVG(sales_price))) AS average_sales_price,
    CONCAT(currency_symbol, FORMAT('%,.2f', AVG(product_price))) AS average_product_price
FROM
    `bigdata-user.sample.sales_data` -- **IMPORTANT: Replace with your actual BigQuery table path**
WHERE
    PARSE_DATE('%Y-%m-%d', order_date) BETWEEN '2025-01-01' AND '2025-03-31'
GROUP BY
    currency_symbol -- Group by currency to get average per currency
ORDER BY
    currency_symbol;


-- 5. Impact of Coupons on Sales
WITH CouponOrders AS (
    SELECT
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT CASE WHEN coupon_code IS NOT NULL THEN order_id END) AS orders_with_coupon,
        SUM(CASE WHEN coupon_code IS NOT NULL THEN (product_price - sales_price) * quantity ELSE 0 END) AS total_discount_amount,
        currency_symbol -- Include currency_symbol
    FROM
        `bigdata-user.sample.sales_data` -- **IMPORTANT: Replace with your actual BigQuery table path**
    WHERE
        PARSE_DATE('%Y-%m-%d', order_date) BETWEEN '2025-01-01' AND '2025-03-31'
    GROUP BY
        currency_symbol -- Group by currency to get coupon impact per currency
)
SELECT
    total_orders,
    orders_with_coupon,
    ROUND(orders_with_coupon * 100.0 / total_orders, 2) AS percentage_orders_with_coupon,
    CONCAT(currency_symbol, FORMAT('%,.2f', total_discount_amount / orders_with_coupon)) AS average_discount_per_coupon_order
FROM
    CouponOrders
ORDER BY
    currency_symbol;
