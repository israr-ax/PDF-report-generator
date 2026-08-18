"""
Turns a report dict into a PDF. We don't draw a PDF - we write an HTML page
and ask a headless browser to "print" it.
"""
from datetime import datetime
from playwright.sync_api import sync_playwright


def _build_html(data: dict) -> str:
    today = datetime.now().strftime("%B %d, %Y")

    top_products_rows = "".join(
        f"<tr><td>{p['product']}</td><td>{p['order_count']}</td><td>${p['revenue']:.2f}</td></tr>"
        for p in data["top_products"]
    )

    all_orders_rows = "".join(
        f"<tr><td>{o['id']}</td><td>{o['customer']}</td><td>{o['product']}</td>"
        f"<td>${o['amount']:.2f}</td><td>{o['created_at']}</td></tr>"
        for o in data["all_orders"]
    )

    return f"""
    <html>
    <head>
    <style>
        body {{ font-family: -apple-system, Helvetica, Arial, sans-serif; color: #1a1a1a; }}
        h1 {{ margin-bottom: 4px; }}
        .meta {{ color: #666; font-size: 12px; margin-bottom: 24px; }}
        .totals {{ display: flex; gap: 24px; margin-bottom: 32px; }}
        .stat {{ border: 1px solid #ddd; border-radius: 6px; padding: 12px 16px; }}
        .stat .label {{ font-size: 11px; color: #666; text-transform: uppercase; }}
        .stat .value {{ font-size: 22px; font-weight: bold; }}
        h2 {{ font-size: 15px; margin-top: 28px; margin-bottom: 8px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
        thead {{ display: table-header-group; }}
        th {{ background: #1E3A5F; color: white; text-align: left; padding: 6px 8px; }}
        td {{ padding: 5px 8px; border-bottom: 1px solid #eee; }}
        tr {{ break-inside: avoid; }}
        tbody tr:nth-child(even) {{ background: #f7f7f7; }}
    </style>
    </head>
    <body>
        <h1>Sales Report</h1>
        <div class="meta">Generated {today}</div>

        <div class="totals">
            <div class="stat">
                <div class="label">Total orders</div>
                <div class="value">{data['total_orders']}</div>
            </div>
            <div class="stat">
                <div class="label">Total revenue</div>
                <div class="value">${data['total_revenue']:.2f}</div>
            </div>
        </div>

        <h2>Top 5 products by revenue</h2>
        <table>
            <thead><tr><th>Product</th><th>Orders</th><th>Revenue</th></tr></thead>
            <tbody>{top_products_rows}</tbody>
        </table>

        <h2>All orders ({len(data['all_orders'])})</h2>
        <table>
            <thead><tr><th>ID</th><th>Customer</th><th>Product</th><th>Amount</th><th>Date</th></tr></thead>
            <tbody>{all_orders_rows}</tbody>
        </table>
    </body>
    </html>
    """


def render_pdf(data: dict, output_path: str):
    html = _build_html(data)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html)
        page.pdf(path=output_path, format="A4", print_background=True,
                 margin={"top": "0.6in", "bottom": "0.6in", "left": "0.6in", "right": "0.6in"})
        browser.close()
