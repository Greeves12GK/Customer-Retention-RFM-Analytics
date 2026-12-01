# Customer Retention & RFM Analytics Pipeline

![Dashboard Preview](rfm_dashboard_preview.png)

## Overview
This is an end-to-end Python, MySQL, and Power BI project built on 776,577 cleaned retail transactions across 5,852 unique customers ($17.37M in total revenue). The goal was to segment customers using Recency, Frequency, and Monetary (RFM) scoring, track 12-month cohort retention, and build an actionable win-back list for high-value churn risks.

The numbers tell a clear story about revenue concentration and churn. Champions make up about 22% of the customer base (1,297 customers) but generate $11.86M—which is 68.26% of total revenue. On the flip side, $1.59M in historical revenue is sitting at risk across the Can't Lose Them (223 customers, $982K) and At Risk (601 customers, $607K) segments, with most of those buyers inactive for nearly a year. Meanwhile, cohort tracking shows that retention drops sharply from 100% in Month 0 to 21% in Month 1 before leveling off between 15% and 22% through Month 12.

## The Problem
Sending the same discount to every customer wastes marketing budget. You end up cutting margins on loyal buyers who would have paid full price, while missing the chance to re-engage high-spending customers before they leave for good. This pipeline gives the marketing team a clear view of:
1. Who their most valuable and most at-risk customers are.
2. Exactly when new customers tend to drop off after their first purchase.
3. Which specific high-value customers need immediate win-back outreach.

## Tools & Approach
- Python (Pandas, NumPy): Merged two multi-year retail datasets (online_retail_09_10.csv and online_retail_10_11.csv), removed missing customer IDs, cancellations, and duplicates, calculated quantile-based R, F, and M scores on a 1 to 5 scale, and exported clean customer and monthly transaction tables (rfm_analysis_pipeline.py).
- MySQL: Loaded the cleaned tables into a relational database and used CTEs, Window Functions (DENSE_RANK, OVER), and Self-Joins (rfm_cohort_pipeline.sql) to calculate revenue share by segment, rank top win-back targets, and model monthly cohort retention.
- Power BI: Connected the final outputs into a dark-mode dashboard (rfm_retention_dashboard.pbix) featuring core DAX measures, a 12-month retention curve, and a sorted table of high-value win-back targets.

## Key Findings & Marketing Playbook
- Champions (1,297 customers | $11.86M | Avg Recency: 20 days): Protect margins here. Skip the discounts and focus on VIP early access, loyalty perks, and referral programs.
- Can't Lose Them (223 customers | $982K | Avg Recency: 342 days): High-priority win-back list. Reach out directly with personalized offers to bring them back before they churn permanently.
- At Risk (601 customers | $607K | Avg Recency: 379 days): Set up automated re-engagement email flows showcasing new arrivals or tailored product recommendations.
- Month-1 Drop-Off (100% down to 21%): Since most customers never make a second purchase, launching a 14-day post-purchase onboarding email sequence is the fastest way to lift long-term retention.

## Files in This Repository
- rfm_analysis_pipeline.py - Python script for data cleaning, RFM scoring, and segmentation
- rfm_cohort_pipeline.sql - MySQL schema, revenue share queries, win-back rankings, and cohort model
- rfm_analytics_output.csv - Cleaned customer-level RFM dataset
- rfm_cohort_retention.csv - Exported monthly cohort retention table
- rfm_retention_dashboard.pbix - Interactive Power BI dashboard
- rfm_dashboard_preview.png - Dashboard preview image
