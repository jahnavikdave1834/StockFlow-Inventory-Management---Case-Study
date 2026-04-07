from flask import jsonify
from sqlalchemy import text
from datetime import datetime, timedelta

RECENT_SALES_DAYS = 30  # configurable

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
@login_required
def low_stock_alerts(company_id):

    # Authorization: ensure the requesting user belongs to this company
    if current_user.company_id != company_id:
        return jsonify({"error": "Forbidden"}), 403

    # Verify company exists
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"error": "Company not found"}), 404

    cutoff_date = datetime.utcnow() - timedelta(days=RECENT_SALES_DAYS)

    # Single query:
    # 1. Join inventory → products → warehouses → suppliers
    # 2. Filter to products below their threshold
    # 3. Filter to products with at least one sale in the last 30 days
    # 4. Calculate avg daily sales → days until stockout
    query = text("""
        WITH recent_sales AS (
            -- Aggregate sales per product per warehouse over the lookback window
            SELECT
                soi.product_id,
                soi.warehouse_id,
                SUM(soi.quantity)                          AS total_sold,
                SUM(soi.quantity) / :days_window::FLOAT   AS avg_daily_sales
            FROM sales_order_items soi
            JOIN sales_orders so ON so.id = soi.order_id
            WHERE so.company_id = :company_id
              AND so.created_at >= :cutoff_date
            GROUP BY soi.product_id, soi.warehouse_id
        )
        SELECT
            p.id                AS product_id,
            p.name              AS product_name,
            p.sku,
            w.id                AS warehouse_id,
            w.name              AS warehouse_name,
            i.quantity          AS current_stock,
            p.low_stock_threshold AS threshold,
            rs.avg_daily_sales,
            s.id                AS supplier_id,
            s.name              AS supplier_name,
            s.contact_email     AS supplier_email
        FROM inventory i
        JOIN products   p  ON p.id  = i.product_id
        JOIN warehouses w  ON w.id  = i.warehouse_id
        -- Only products with recent sales activity
        JOIN recent_sales rs
            ON rs.product_id  = i.product_id
           AND rs.warehouse_id = i.warehouse_id
        -- Supplier is optional
        LEFT JOIN suppliers s ON s.id = p.supplier_id
        WHERE p.company_id        = :company_id
          AND w.company_id        = :company_id
          AND p.is_active         = TRUE
          AND w.is_active         = TRUE
          -- Core filter: below threshold
          AND i.quantity          < p.low_stock_threshold
        ORDER BY
            -- Surface the most urgent alerts first
            (i.quantity::FLOAT / NULLIF(rs.avg_daily_sales, 0)) ASC NULLS LAST
    """)

    try:
        rows = db.session.execute(query, {
            "company_id":   company_id,
            "cutoff_date":  cutoff_date,
            "days_window":  RECENT_SALES_DAYS
        }).mappings().all()
    except Exception as e:
        app.logger.error(f"Low-stock query failed for company {company_id}: {e}")
        return jsonify({"error": "Internal server error"}), 500

    alerts = []
    for row in rows:
        avg_daily = row['avg_daily_sales'] or 0

        # Days until stockout: avoid division by zero for slow/no-moving items
        if avg_daily > 0:
            days_until_stockout = int(row['current_stock'] / avg_daily)
        else:
            days_until_stockout = None  # can't predict — no velocity data

        alert = {
            "product_id":         row['product_id'],
            "product_name":       row['product_name'],
            "sku":                row['sku'],
            "warehouse_id":       row['warehouse_id'],
            "warehouse_name":     row['warehouse_name'],
            "current_stock":      row['current_stock'],
            "threshold":          row['threshold'],
            "days_until_stockout": days_until_stockout,
            "supplier": {
                "id":            row['supplier_id'],
                "name":          row['supplier_name'],
                "contact_email": row['supplier_email']
            } if row['supplier_id'] else None
        }
        alerts.append(alert)

    return jsonify({
        "alerts":       alerts,
        "total_alerts": len(alerts)
    }), 200