import json
from fastapi import APIRouter, Query, HTTPException
from database import get_db
from financial_model import generate_financial_model
from typing import Optional

router = APIRouter()


@router.get("/financial-model")
async def get_financial_model(month: Optional[str] = Query(None), year: Optional[str] = Query(None)):
    """Get the 3-statement financial model for a specific month."""
    conn = get_db()
    cursor = conn.cursor()

    # If no month specified, get the latest
    if not month or not year:
        cursor.execute("SELECT month, year FROM financial_models ORDER BY year DESC, month DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            conn.close()
            return {"error": "No financial model data available"}
        month, year = row["month"], row["year"]

    # Try to fetch existing model
    cursor.execute(
        "SELECT * FROM financial_models WHERE month = ? AND year = ?",
        (month, year)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        # Try to generate it
        model = generate_financial_model(month, year)
        if not model:
            return {"error": f"No data available for {year}-{month}"}
        return {
            "month": month,
            "year": year,
            **model
        }

    return {
        "month": month,
        "year": year,
        "income_statement": json.loads(row["income_statement"]),
        "balance_sheet": json.loads(row["balance_sheet"]),
        "cash_flow": json.loads(row["cash_flow"])
    }


@router.get("/financial-model/compare")
async def compare_financial_models(
    month1: str = Query(...), year1: str = Query(...),
    month2: str = Query(...), year2: str = Query(...)
):
    """Compare financial models between two months."""
    conn = get_db()
    cursor = conn.cursor()

    models = []
    for m, y in [(month1, year1), (month2, year2)]:
        cursor.execute(
            "SELECT * FROM financial_models WHERE month = ? AND year = ?", (m, y)
        )
        row = cursor.fetchone()
        if row:
            models.append({
                "month": m,
                "year": y,
                "income_statement": json.loads(row["income_statement"]),
                "balance_sheet": json.loads(row["balance_sheet"]),
                "cash_flow": json.loads(row["cash_flow"])
            })
        else:
            models.append({"month": m, "year": y, "error": "No data"})

    conn.close()

    return {"comparison": models}
