"""Workora Data Science, Task 2: SQL analysis of a shop database.

Run with:  python sql_analysis_completed.py
Needs: pandas, matplotlib  (pip install pandas matplotlib)
Put ds_shop_database_v1.zip in the same folder as this file.
"""


# # SQL analysis of a shop database
# 
# Workora Data Science, Task 2. Upload `ds_shop_database_v1.zip` to the Files panel, then run every cell
# from the top (**Runtime**, then **Run all**). The cells marked **TODO** are yours.
# 
# The shop, its customers and its orders are made up. No row describes a real person or business.

import sqlite3
import zipfile

import matplotlib.pyplot as plt
import pandas as pd

zipfile.ZipFile('ds_shop_database_v1.zip').extractall('.')
con = sqlite3.connect('shop.db')
tables = {}
for name in ['customers', 'products', 'orders', 'order_items']:
    tables[name] = pd.read_csv(f'shop-database/{name}.csv')
    tables[name].to_sql(name, con, index=False, if_exists='replace')
    print(f'{name:12} {len(tables[name]):5} rows')


def q(sql):
    """Run one SQL query on the shop database and return the result as a table."""
    return pd.read_sql_query(sql, con)


# ## Which orders count as revenue?
# 
# **My choice: delivered orders only.** A cancelled order was never sent to the customer, and a returned order came back, so neither brought money in. Counting all three statuses would make revenue look about 12% bigger than it really was (Rs 2,984,306 instead of Rs 2,668,980). Revenue for a line is always `quantity * unit_price`, because `unit_price` is the price actually paid (it is lower than `list_price` during the two sales).
# 
# ## Step 2: business questions
# 
# Monthly revenue, as a worked example:

monthly = q("""
SELECT substr(o.order_date, 1, 7) AS month,
       SUM(i.quantity * i.unit_price) AS revenue,
       COUNT(DISTINCT o.order_id) AS orders
FROM orders AS o
JOIN order_items AS i ON i.order_id = o.order_id
WHERE o.status = 'delivered'
GROUP BY month
ORDER BY month
""")
monthly

monthly.plot(x='month', y='revenue', kind='bar', legend=False, figsize=(11, 3.5))
plt.ylabel('Revenue (rupees)')
plt.title('Delivered revenue by month')
plt.show()


# **What this means for the shop:** November 2025 earned Rs 203,724, which is 37% above the average month (Rs 148,277), and December was also strong at Rs 194,622, while March 2025 was the weakest at Rs 73,945, half the average; the shop should stock up and plan delivery staff for November and December, and think about a promotion for the slow February to March period.

top10 = q("""
SELECT p.product_id,
       p.product_name,
       SUM(i.quantity * i.unit_price) AS revenue,
       SUM(i.quantity) AS units
FROM orders AS o
JOIN order_items AS i ON i.order_id = o.order_id
JOIN products AS p ON p.product_id = i.product_id
WHERE o.status = 'delivered'
GROUP BY p.product_id, p.product_name
ORDER BY revenue DESC
LIMIT 10
""")
print(top10)


# **What this means for the shop:** Just 10 of the 60 products bring in 52.6% of all delivered revenue, led by the Non-stick frying pan at Rs 297,352 (11% of the total), so these products must never run out of stock; the Fitness band earns Rs 229,908 from only 92 units, so each sale is worth much more than one Travel pouch sale (543 units for Rs 187,989).

cancelled = q("""
SELECT c.city,
       COUNT(*) AS orders,
       SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
       ROUND(100.0 * SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 1) AS cancelled_pct
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
GROUP BY c.city
ORDER BY cancelled_pct DESC
""")
print(cancelled)


# **What this means for the shop:** Guwahati cancels 15.5% of its orders, almost four times as many as Kochi (4.0%) and well above the shop-wide 8.3%, and Lucknow has the most cancelled orders (43, or 11.3%); the shop should find out why orders are cancelled in these two cities before spending more on marketing there (the data shows where cancellations happen, not why).
# 
# ## Step 3: window functions

ranked = q("""
WITH spend AS (
    SELECT c.city, o.customer_id, SUM(i.quantity * i.unit_price) AS spent
    FROM orders AS o
    JOIN order_items AS i ON i.order_id = o.order_id
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.status = 'delivered'
    GROUP BY c.city, o.customer_id
)
SELECT city, customer_id, spent,
       RANK() OVER (PARTITION BY city ORDER BY spent DESC) AS city_rank
FROM spend
ORDER BY city, city_rank
""")
print(ranked.head(12))

running = q("""
WITH monthly AS (
    SELECT substr(o.order_date, 1, 7) AS month,
           SUM(i.quantity * i.unit_price) AS revenue
    FROM orders AS o
    JOIN order_items AS i ON i.order_id = o.order_id
    WHERE o.status = 'delivered'
    GROUP BY month
)
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month) AS running_total
FROM monthly
ORDER BY month
""")
print(running)


# **Ranking:** The top spender in each city spent between Rs 20,038 (Kochi, C0034) and Rs 29,917 (Indore, C0462), roughly four to six times the average customer (Rs 4,699), so these eight customers are the obvious people for a loyalty offer or early access to sales.
# 
# **Running total:** Revenue passed Rs 1 million in September 2025 and ended at Rs 2,668,980 in June 2026, about Rs 148,000 a month, and the line rises steadily with no month going backwards, so the shop is growing at a steady pace.
# 
# ## Step 4: days between a customer's orders

gaps = q("""
WITH ordered AS (
    SELECT customer_id, order_date,
           LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_order
    FROM orders
)
SELECT customer_id, order_date, previous_order,
       julianday(order_date) - julianday(previous_order) AS gap_days
FROM ordered
ORDER BY customer_id, order_date
""")
print(gaps.head(10))

avg_gap = gaps['gap_days'].mean()    # the average of the gaps that exist (NaN is skipped)
print('Average gap (days):', round(avg_gap, 1))
print('Gaps:', gaps['gap_days'].notna().sum(), 'from', gaps.loc[gaps['gap_days'].notna(), 'customer_id'].nunique(), 'customers')


# **What this means for the shop:** I counted every order a customer placed (whatever its status), because the question is how often people come back; the 356 customers who ordered more than once left an average of 34.2 days between orders (1,643 gaps), and half of the gaps are 21 days or shorter, so a reminder or offer about three to four weeks after an order would reach most customers before they usually return.
# 
# ## Check your work
# 
# Run this cell last. It compares your results with the guide's answers.

KEY = {'rows': {'customers': 600, 'products': 60, 'orders': 2242, 'order_items': 3698}, 'top_id': 'P003', 'top_rev': 297352.0, 'guwahati': 15.5, 'rank1': ['C0034', 'C0093', 'C0117', 'C0138', 'C0150', 'C0379', 'C0462', 'C0597'], 'total': 2668980.0, 'gap_all': 34.2, 'gap_delivered': 36.7}


def line(name, status, note=''):
    print(f'{name:<10} : {status}' + (f' - {note}' if note else ''))


def started(df, col):
    return col in df.columns and len(df) and str(df[col].iloc[0]) != 'TODO'


rows = {n: len(t) for n, t in tables.items()}
line('Tables', 'OK' if rows == KEY['rows'] else 'CHECK', str(rows))

if not started(top10, 'revenue'):
    line('Top 10', 'NOT YET', 'columns product_id, product_name, revenue, units')
elif len(top10) == 10 and top10['product_id'].iloc[0] == KEY['top_id'] \
        and abs(top10['revenue'].iloc[0] - KEY['top_rev']) < 1:
    line('Top 10', 'OK', f"{top10['product_name'].iloc[0]}, Rs {top10['revenue'].iloc[0]:,.0f}")
else:
    line('Top 10', 'CHECK', 'ten rows, delivered orders only, revenue = quantity * unit_price')

if not started(cancelled, 'cancelled_pct'):
    line('Cancelled', 'NOT YET', 'columns city, orders, cancelled, cancelled_pct')
else:
    g = cancelled.set_index('city')['cancelled_pct'].get('Guwahati', float('nan'))
    g = g * 100 if g < 1 else g
    if abs(g - KEY['guwahati']) < 0.11:
        line('Cancelled', 'OK', f'Guwahati {g:.1f}%')
    else:
        line('Cancelled', 'CHECK', f"Guwahati should be {KEY['guwahati']}% of all its orders")

if not started(ranked, 'city_rank'):
    line('Rank', 'NOT YET', 'columns city, customer_id, spent, city_rank')
elif set(ranked.loc[ranked['city_rank'] == 1, 'customer_id']) == set(KEY['rank1']):
    line('Rank', 'OK', 'the top spender in every city matches')
else:
    line('Rank', 'CHECK', 'PARTITION BY city ORDER BY spent DESC, delivered orders only')

if not started(running, 'running_total'):
    line('Running', 'NOT YET', 'columns month, revenue, running_total')
elif abs(running['running_total'].iloc[-1] - KEY['total']) < 1 and running['running_total'].is_monotonic_increasing:
    line('Running', 'OK', f"ends at Rs {running['running_total'].iloc[-1]:,.0f}")
else:
    line('Running', 'CHECK', 'sort by month inside OVER (...) and count delivered orders only')

if avg_gap is None or not started(gaps, 'gap_days'):
    line('Gaps', 'NOT YET', 'fill gaps and avg_gap in Step 4')
elif abs(avg_gap - KEY['gap_all']) < 0.15:
    line('Gaps', 'OK', f'{avg_gap:.1f} days, counting every order')
elif abs(avg_gap - KEY['gap_delivered']) < 0.15:
    line('Gaps', 'OK', f'{avg_gap:.1f} days, counting delivered orders only')
else:
    line('Gaps', 'CHECK', f"expected {KEY['gap_all']} days (all orders) or {KEY['gap_delivered']} (delivered)")
