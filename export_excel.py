import sqlite3
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.utils import get_column_letter

#run sql and get dataframes
conn = sqlite3.connect("sales.db")

monthly_revenue = pd.read_sql_query("""
    SELECT strftime('%Y-%m', o.order_date) AS month,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
    FROM orders o JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY month ORDER BY month
""", conn)

top_products = pd.read_sql_query("""
    SELECT p.name AS product, p.category,
           SUM(oi.quantity) AS units_sold,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
    FROM order_items oi JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.product_id ORDER BY revenue DESC LIMIT 10
""", conn)

category_revenue = pd.read_sql_query("""
    SELECT p.category,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
    FROM order_items oi JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category ORDER BY revenue DESC
""", conn)

customer_clv = pd.read_sql_query("""
    WITH cs AS (
        SELECT c.name, c.country, COUNT(DISTINCT o.order_id) AS orders,
               ROUND(SUM(oi.quantity * oi.unit_price), 2) AS lifetime_value
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY c.customer_id
    )
    SELECT *, CASE WHEN lifetime_value >= 1000 THEN 'High'
                   WHEN lifetime_value >= 400  THEN 'Mid' ELSE 'Low' END AS segment
    FROM cs ORDER BY lifetime_value DESC LIMIT 50
""", conn)

conn.close()

# write to excel
output = "Sales_Analysis_Report.xlsx"
with pd.ExcelWriter(output, engine="openpyxl") as writer:
    monthly_revenue.to_excel(writer, sheet_name="Monthly Revenue", index=False)
    top_products.to_excel(writer, sheet_name="Top Products",    index=False)
    category_revenue.to_excel(writer, sheet_name="By Category", index=False)
    customer_clv.to_excel(writer, sheet_name="Customer CLV",    index=False)

# adding style and charts
wb = load_workbook(output)

HEADER_FILL   = PatternFill("solid", fgColor="1F3864")
HEADER_FONT   = Font(color="FFFFFF", bold=True, size=11)
ACCENT_FILL   = PatternFill("solid", fgColor="E8F0FE")
thin          = Side(style="thin", color="CCCCCC")
border        = Border(left=thin, right=thin, top=thin, bottom=thin)

def style_sheet(ws):
    for cell in ws[1]:                       # header row
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.border = border
        cell.alignment = Alignment(horizontal="center")
    for row in ws.iter_rows(min_row=2):
        for i, cell in enumerate(row):
            cell.border = border
            if i % 2 == 0:
                cell.fill = ACCENT_FILL
    for col in ws.columns:                   # auto-width
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 40)

for name in wb.sheetnames:
    style_sheet(wb[name])

# bar chart - monthly revenue
ws = wb["Monthly Revenue"]
chart = BarChart()
chart.title = "Monthly Revenue"
chart.y_axis.title = "Revenue ($)"
chart.x_axis.title = "Month"
chart.style = 10
chart.width = 20; chart.height = 12
data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "D2")

# pie chart - category breakdown
ws2 = wb["By Category"]
pie = PieChart()
pie.title = "Revenue by Category"
pie.style = 10
pie.width = 16; pie.height = 12
data2 = Reference(ws2, min_col=2, min_row=1, max_row=ws2.max_row)
cats2 = Reference(ws2, min_col=1, min_row=2, max_row=ws2.max_row)
pie.add_data(data2, titles_from_data=True)
pie.set_categories(cats2)
ws2.add_chart(pie, "D2")

wb.save(output)
print(f" Report saved: {output}")