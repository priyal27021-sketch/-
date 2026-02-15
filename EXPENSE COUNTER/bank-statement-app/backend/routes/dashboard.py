import json
from fastapi import APIRouter, Query
from database import get_db
from typing import Optional

router = APIRouter()


@router.get("/months")
async def get_available_months():
    """Get list of months that have data."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT month, year FROM transactions ORDER BY year DESC, month DESC"
    )
    rows = cursor.fetchall()
    conn.close()

    months = [{"month": row["month"], "year": row["year"], "label": f"{row['year']}-{row['month']}"} for row in rows]
    return {"months": months}


@router.get("/dashboard")
async def get_dashboard_data(month: Optional[str] = Query(None), year: Optional[str] = Query(None)):
    """Get dashboard KPIs and chart data for a specific month or latest available."""
    conn = get_db()
    cursor = conn.cursor()

    # If no month specified, get the latest
    if not month or not year:
        cursor.execute("SELECT month, year FROM transactions ORDER BY year DESC, month DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            conn.close()
            return {"error": "No data available", "kpis": {}, "category_breakdown": [], "transactions": []}
        month, year = row["month"], row["year"]

    # KPIs - Fetch from both transactions and statements
    cursor.execute(
        "SELECT COALESCE(SUM(deposit), 0) as total_income, COALESCE(SUM(withdrawal), 0) as total_expenses FROM transactions WHERE month = ? AND year = ?",
        (month, year)
    )
    txn_kpis = cursor.fetchone()
    
    cursor.execute(
        "SELECT opening_balance, closing_balance FROM statements WHERE month = ? AND year = ?",
        (month, year)
    )
    stmt_row = cursor.fetchone()
    
    total_income = round(txn_kpis["total_income"], 2)
    total_expenses = round(txn_kpis["total_expenses"], 2)
    opening_assets = round(stmt_row["opening_balance"], 2) if stmt_row else 0
    # Closing assets = opening assets + income - expenses (actual closing bank balance)
    closing_assets = round(opening_assets + total_income - total_expenses, 2)
    # Net position = income - expenses (net change for the period)
    net_income = round(total_income - total_expenses, 2)
    savings_rate = round((net_income / total_income * 100) if total_income > 0 else 0, 1)

    # Category breakdown for expenses
    cursor.execute(
        """SELECT category, SUM(withdrawal) as total
           FROM transactions WHERE month = ? AND year = ? AND withdrawal > 0
           GROUP BY category ORDER BY total DESC""",
        (month, year)
    )
    category_rows = cursor.fetchall()
    category_breakdown = [
        {"category": row["category"], "amount": round(row["total"], 2)}
        for row in category_rows
    ]

    # Income breakdown
    cursor.execute(
        """SELECT category, SUM(deposit) as total
           FROM transactions WHERE month = ? AND year = ? AND deposit > 0
           GROUP BY category ORDER BY total DESC""",
        (month, year)
    )
    income_rows = cursor.fetchall()
    income_breakdown = [
        {"category": row["category"], "amount": round(row["total"], 2)}
        for row in income_rows
    ]

    # Recent transactions (top 20)
    cursor.execute(
        """SELECT date, description, withdrawal, deposit, balance, category
           FROM transactions WHERE month = ? AND year = ?
           ORDER BY date DESC LIMIT 20""",
        (month, year)
    )
    txn_rows = cursor.fetchall()
    recent_transactions = [dict(row) for row in txn_rows]

    # Transaction count
    cursor.execute(
        "SELECT COUNT(*) as count FROM transactions WHERE month = ? AND year = ?",
        (month, year)
    )
    txn_count = cursor.fetchone()["count"]

    conn.close()

    return {
        "month": month,
        "year": year,
        "kpis": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_income": net_income,
            "savings_rate": savings_rate,
            "transaction_count": txn_count,
            "opening_assets": opening_assets,
            "closing_assets": closing_assets
        },
        "category_breakdown": category_breakdown,
        "income_breakdown": income_breakdown,
        "recent_transactions": recent_transactions
    }


@router.get("/dashboard/summary")
async def get_dashboard_summary():
    """Get month-over-month summary for trend charts."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT month, year,
                  COALESCE(SUM(deposit), 0) as total_income,
                  COALESCE(SUM(withdrawal), 0) as total_expenses,
                  COUNT(*) as txn_count
           FROM transactions
           GROUP BY year, month
           ORDER BY year ASC, month ASC"""
    )
    rows = cursor.fetchall()
    conn.close()

    summary = []
    for row in rows:
        income = round(row["total_income"], 2)
        expenses = round(row["total_expenses"], 2)
        net = round(income - expenses, 2)
        summary.append({
            "month": row["month"],
            "year": row["year"],
            "label": f"{row['year']}-{row['month']}",
            "total_income": income,
            "total_expenses": expenses,
            "net_income": net,
            "transaction_count": row["txn_count"]
        })

    return {"summary": summary}


@router.get("/transactions")
async def get_transactions(
    month: Optional[str] = Query(None),
    year: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500)
):
    """Get filtered transactions."""
    conn = get_db()
    cursor = conn.cursor()

    query = "SELECT date, description, withdrawal, deposit, balance, category, month, year FROM transactions WHERE 1=1"
    params = []

    if month:
        query += " AND month = ?"
        params.append(month)
    if year:
        query += " AND year = ?"
        params.append(year)
    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY date DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    transactions = [dict(row) for row in rows]
    return {"transactions": transactions, "count": len(transactions)}
