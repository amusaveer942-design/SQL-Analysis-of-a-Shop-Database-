# SQL Analysis of a Shop Database

Workora Data Science internship, Task 2. This project answers business questions about a made-up online shop by loading four related tables into SQLite and querying them with SQL.

The shop sells home and everyday products in eight Indian cities. Orders run from January 2025 to June 2026. All data is made up and describes no real person or business.

## Files

| File | What it is |
|---|---|
| `sql-analysis-completed.ipynb` | The completed notebook with queries, results, charts and written sentences |
| `sql_analysis_completed.py` | The same code as a plain Python script |
| `ds_shop_database_v1.zip` | The shop database (customers, products, orders, order_items as CSV files) |

## The database

| Table | Rows | One row is |
|---|---|---|
| `customers` | 600 | a customer, with city, signup date and signup channel |
| `products` | 60 | a product, with category and list price |
| `orders` | 2,242 | an order, with customer, date and status |
| `order_items` | 3,698 | one line of an order: product, quantity and the price paid |

The tables are linked by keys: `customer_id` links orders to customers, `order_id` links order lines to orders, and `product_id` links order lines to products.

## Which orders count as revenue?

**Delivered orders only.** A cancelled order was never sent and a returned order came back, so neither brought money in. Counting all three statuses would make revenue look about 12% bigger than it was. Revenue for a line is `quantity * unit_price`, because `unit_price` is the price actually paid.

## Questions answered

1. **Monthly revenue:** which months earn the most.
2. **Top 10 products:** the products that bring in the most revenue.
3. **Cancelled orders by city:** the share of each city's orders that were cancelled.
4. **Customer ranking (window function):** customers ranked by spending within each city with `RANK() OVER (PARTITION BY city ...)`.
5. **Running total (window function):** cumulative revenue by month with `SUM(revenue) OVER (ORDER BY month)`.
6. **Days between orders:** the gap between a customer's orders with `LAG()` and `julianday()`.

Each query is shown with its result and one sentence on what it means for the shop.

## Key results

| Question | Result |
|---|---|
| Total delivered revenue | Rs 2,668,980 |
| Best month | November 2025: Rs 203,724 (37% above the average month) |
| Weakest month | March 2025: Rs 73,945 |
| Top product | Non-stick frying pan: Rs 297,352 |
| Top 10 products' share of revenue | 52.6% |
| Highest cancelled share | Guwahati: 15.5% (Kochi is lowest at 4.0%) |
| Top spender per city | Between Rs 20,038 (Kochi) and Rs 29,917 (Indore) |
| Average gap between orders | 34.2 days (all orders), from 356 customers who ordered more than once |

## Main takeaways

- Stock and delivery staff should be planned for November and December, the strongest months.
- A small group of products earns most of the money, so they must not run out of stock.
- Guwahati and Lucknow need a closer look at why orders are cancelled. The data shows where cancellations happen, not why.
- The best customer in each city is a good candidate for a loyalty offer.
- A reminder about three to four weeks after an order would reach most customers before they usually come back.

## How to run

**Google Colab (easiest):**
1. Go to https://colab.research.google.com and choose **File, then Upload notebook**, and pick `sql-analysis-completed.ipynb`.
2. Open the Files panel (folder icon on the left) and drag in `ds_shop_database_v1.zip`.
3. Click **Runtime, then Run all**.

**On your own computer:**

```bash
pip install pandas matplotlib
python sql_analysis_completed.py
```

Keep `ds_shop_database_v1.zip` in the same folder as the script. For the notebook, also run `pip install notebook`, then `jupyter notebook`.

## Tools

Python, SQLite, pandas, Matplotlib.

## Notes

The practice material was created by Workora. The people, companies and events in it are made up.
