import pandas as pd
import datetime as dt

# 1. Load and combine both datasets
print("Loading datasets...")
df1 = pd.read_csv(r'C:\rfm_project\online_retail_09_10.csv', encoding='utf-8-sig')
df2 = pd.read_csv(r'C:\rfm_project\online_retail_10_11.csv', encoding='utf-8-sig')
df = pd.concat([df1, df2], ignore_index=True)

print(f"Raw combined rows: {len(df):,}")

# Standardize column names and remove any hidden characters
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('ï»¿', '')
print("Detected columns:", list(df.columns))

rename_map = {
    'invoiceno': 'invoice',
    'invoice_no': 'invoice',
    'unitprice': 'price',
    'unit_price': 'price',
    'customerid': 'customer_id',
    'invoice_date': 'invoicedate'
}
df.rename(columns=rename_map, inplace=True)

# Remove cancellations (invoices starting with 'C') and invalid quantities/prices
df = df[~df['invoice'].astype(str).str.startswith('C')]
df = df[(df['quantity'] > 0) & (df['price'] > 0)]
df = df.drop_duplicates()

# Parse dates and calculate Total Sales
df['invoicedate'] = pd.to_datetime(df['invoicedate'])
df['total_sales'] = (df['quantity'] * df['price']).round(2)

print(f"Cleaned rows: {len(df):,}")
print(f"Unique customers: {df['customer_id'].nunique():,}")

# 3. Export lightweight Monthly Transactions for MySQL Cohort Retention
df['order_month'] = df['invoicedate'].dt.to_period('M').astype(str) + '-01'
monthly_tx = df.groupby(['customer_id', 'order_month'], as_index=False).agg(
    monthly_orders=('invoice', 'nunique'),
    monthly_revenue=('total_sales', 'sum')
)
monthly_tx['monthly_revenue'] = monthly_tx['monthly_revenue'].round(2)
monthly_tx.to_csv(r'C:\rfm_project\rfm_monthly_transactions.csv', index=False)

# 4. Calculate RFM Metrics
print("Calculating RFM metrics...")
snapshot_date = df['invoicedate'].max() + dt.timedelta(days=1)

rfm = df.groupby('customer_id').agg(
    recency=('invoicedate', lambda x: (snapshot_date - x.max()).days),
    frequency=('invoice', 'nunique'),
    monetary=('total_sales', 'sum')
).reset_index()

rfm['monetary'] = rfm['monetary'].round(2)

# 5. RFM Scoring (1 to 5 scale)
rfm['r_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm['m_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm['rfm_score'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)

# 6. Assign Customer Segments
def assign_segment(row):
    r, f, m = row['r_score'], row['f_score'], row['m_score']
    if r >= 4 and f >= 4 and m >= 4:
        return 'Champions'
    elif r >= 3 and f >= 4:
        return 'Loyal Customers'
    elif r >= 4 and f >= 2:
        return 'Potential Loyalists'
    elif r == 5 and f == 1:
        return 'Recent Customers'
    elif r <= 2 and f >= 4 and m >= 4:
        return 'Cant Lose Them'
    elif r <= 2 and f >= 3:
        return 'At Risk'
    elif r == 3 and f <= 3:
        return 'Needs Attention'
    else:
        return 'Hibernating / Lost'

rfm['customer_segment'] = rfm.apply(assign_segment, axis=1)

# 7. Export Customer-Level RFM Output
rfm.to_csv(r'C:\rfm_project\rfm_analytics_output.csv', index=False)

# 8. Print Verification Summary
print("\n--- SEGMENT SUMMARY ---")
summary = rfm.groupby('customer_segment').agg(
    customers=('customer_id', 'count'),
    total_revenue=('monetary', 'sum'),
    avg_recency=('recency', 'mean')
).sort_values(by='total_revenue', ascending=False)
print(summary)
print("\nDone! Exported 'rfm_analytics_output.csv' and 'rfm_monthly_transactions.csv' to C:\\rfm_project\\")
