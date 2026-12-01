CREATE DATABASE IF NOT EXISTS rfm_analytics;
USE rfm_analytics;

DROP TABLE IF EXISTS rfm_customers;
CREATE TABLE rfm_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    recency INT,
    frequency INT,
    monetary DECIMAL(12, 2),
    r_score INT,
    f_score INT,
    m_score INT,
    rfm_score VARCHAR(10),
    customer_segment VARCHAR(50)
);

DROP TABLE IF EXISTS monthly_transactions;
CREATE TABLE monthly_transactions (
    customer_id VARCHAR(20),
    order_month DATE,
    monthly_orders INT,
    monthly_revenue DECIMAL(12, 2)
);

-- 1. Segment Revenue Share & Customer Distribution (Window Functions)
SELECT 
    customer_segment,
    COUNT(customer_id) AS customer_count,
    ROUND(COUNT(customer_id) * 100.0 / SUM(COUNT(customer_id)) OVER(), 2) AS customer_pct,
    ROUND(SUM(monetary), 2) AS total_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER(), 2) AS revenue_pct,
    ROUND(AVG(recency), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 1) AS avg_orders
FROM rfm_customers
GROUP BY customer_segment
ORDER BY total_revenue DESC;

-- 2. Top 20 High-Value Win-Back Targets ('Cant Lose Them' & 'At Risk')
SELECT 
    DENSE_RANK() OVER (ORDER BY monetary DESC) AS priority_rank,
    customer_id,
    customer_segment,
    recency AS days_since_last_order,
    frequency AS total_orders,
    monetary AS lifetime_spend
FROM rfm_customers
WHERE customer_segment IN ('Cant Lose Them', 'At Risk')
LIMIT 20;

-- 3. Monthly Cohort Retention Model (CTEs + Self-Join)
WITH customer_cohort AS (
    SELECT 
        customer_id,
        MIN(order_month) AS cohort_month
    FROM monthly_transactions
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT 
        c.cohort_month,
        TIMESTAMPDIFF(MONTH, c.cohort_month, t.order_month) AS month_number,
        COUNT(DISTINCT t.customer_id) AS active_customers
    FROM customer_cohort c
    JOIN monthly_transactions t 
        ON c.customer_id = t.customer_id
    GROUP BY c.cohort_month, month_number
),
cohort_size AS (
    SELECT 
        cohort_month,
        active_customers AS initial_customers
    FROM cohort_activity
    WHERE month_number = 0
)
SELECT 
    a.cohort_month,
    s.initial_customers,
    a.month_number,
    a.active_customers,
    ROUND(a.active_customers * 100.0 / s.initial_customers, 2) AS retention_rate_pct
FROM cohort_activity a
JOIN cohort_size s 
    ON a.cohort_month = s.cohort_month
ORDER BY a.cohort_month, a.month_number;