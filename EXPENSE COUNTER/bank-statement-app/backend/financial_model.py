import json
import sqlite3
from typing import Dict, List, Optional
from database import get_db


def generate_financial_model(month: str, year: str) -> Dict:
    """
    Generate a 3-statement financial model for a given month/year.
    Uses the user's custom logic (not standard double-entry bookkeeping).
    """
    conn = get_db()
    cursor = conn.cursor()

    # Fetch statement metadata
    cursor.execute(
        "SELECT * FROM statements WHERE month = ? AND year = ?",
        (month, year)
    )
    stmt = cursor.fetchone()
    
    if not stmt:
        conn.close()
        return None

    stmt_meta = dict(stmt)

    # Fetch all transactions for this month
    cursor.execute(
        "SELECT * FROM transactions WHERE month = ? AND year = ?",
        (month, year)
    )
    rows = cursor.fetchall()
    transactions = [dict(row) for row in rows]

    # Core values
    total_income = round(sum(txn["deposit"] for txn in transactions if txn["deposit"] > 0), 2)
    total_expenses = round(sum(txn["withdrawal"] for txn in transactions if txn["withdrawal"] > 0), 2)
    opening_assets = round(stmt_meta.get("opening_balance", 0), 2)
    closing_assets = round(opening_assets + total_income - total_expenses, 2)
    net_position = round(total_income - total_expenses, 2)
    savings_rate = round((net_position / total_income * 100) if total_income > 0 else 0, 1)

    # === Income Statement ===
    # Revenue breakdown by category
    revenue = {}
    for txn in transactions:
        if txn["deposit"] > 0:
            cat = txn.get("category", "Other")
            revenue[cat] = round(revenue.get(cat, 0) + txn["deposit"], 2)

    # Expense breakdown by category
    expenses = {}
    for txn in transactions:
        if txn["withdrawal"] > 0:
            cat = txn.get("category", "Other")
            expenses[cat] = round(expenses.get(cat, 0) + txn["withdrawal"], 2)

    income_stmt = {
        "revenue": revenue,
        "total_revenue": total_income,
        "expenses": expenses,
        "total_expenses": total_expenses,
        "net_income": net_position,
        "savings_rate": savings_rate
    }

    # === Balance Sheet ===
    # User logic: No liabilities, equity = closing assets
    balance_sheet = {
        "assets": {
            "opening_assets": opening_assets,
            "closing_assets": closing_assets,
            "total_assets": closing_assets
        },
        "liabilities": {
            "total_liabilities": 0
        },
        "equity": {
            "net_worth": closing_assets
        }
    }

    # === Cash Flow Statement ===
    # User logic: Cash inflows = total income, outflows = total expenses
    # Net operating = net position, net cash flow = net position
    cash_flow_stmt = {
        "operating": {
            "cash_inflows": total_income,
            "cash_outflows": round(-total_expenses, 2),
            "net_operating": net_position
        },
        "investing": {
            "cash_inflows": 0,
            "cash_outflows": 0,
            "net_investing": 0
        },
        "financing": {
            "cash_inflows": 0,
            "cash_outflows": 0,
            "net_financing": 0
        },
        "net_cash_flow": net_position
    }

    # Store in database
    model_json = {
        "income_statement": income_stmt,
        "balance_sheet": balance_sheet,
        "cash_flow": cash_flow_stmt
    }

    cursor.execute(
        """INSERT OR REPLACE INTO financial_models (month, year, income_statement, balance_sheet, cash_flow)
           VALUES (?, ?, ?, ?, ?)""",
        (month, year, json.dumps(income_stmt), json.dumps(balance_sheet), json.dumps(cash_flow_stmt))
    )
    conn.commit()
    conn.close()

    return model_json
