import os
import json
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from pdf_parser import extract_transactions_from_pdf
from categorizer import categorize_transactions
from financial_model import generate_financial_model
from database import get_db

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "data", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_statement(file: UploadFile = File(...)):
    """Upload a bank statement PDF, parse and process it."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Extract transactions and metadata from PDF
    try:
        result = extract_transactions_from_pdf(file_path)
        transactions = result["transactions"]
        meta = {
            "period_start": result.get("period_start"),
            "period_end": result.get("period_end"),
            "opening_balance": result.get("opening_balance", 0),
            "closing_balance": result.get("closing_balance", 0)
        }
    except ValueError as e:
        os.remove(file_path)
        raise HTTPException(status_code=422, detail=str(e))

    if not transactions:
        os.remove(file_path)
        raise HTTPException(
            status_code=422,
            detail="No transactions could be extracted from this PDF. Please check the file format."
        )

    # Categorize transactions
    transactions = categorize_transactions(transactions)

    # Group transactions by month/year (from transaction data)
    month_groups = {}
    for txn in transactions:
        key = (txn["month"], txn["year"])
        if key not in month_groups:
            month_groups[key] = []
        month_groups[key].append(txn)

    # Store in database
    conn = get_db()
    cursor = conn.cursor()

    # Check for duplicates (same month/year or same period)
    for (month, year), _ in month_groups.items():
        cursor.execute(
            "SELECT id FROM statements WHERE month = ? AND year = ?",
            (month, year)
        )
        if cursor.fetchone():
            conn.close()
            os.remove(file_path)
            raise HTTPException(
                status_code=409,
                detail=f"A statement for {month}/{year} has already been uploaded."
            )

    processed_months = []
    total_txns = 0

    for (month, year), txns in month_groups.items():
        # Insert statement record with metadata
        cursor.execute(
            """INSERT INTO statements 
               (filename, month, year, period_start, period_end, opening_balance, closing_balance, total_transactions) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (file.filename, month, year, meta["period_start"], meta["period_end"], 
             meta["opening_balance"], meta["closing_balance"], len(txns))
        )
        stmt_id = cursor.lastrowid

        # Insert transactions
        for txn in txns:
            cursor.execute(
                """INSERT INTO transactions (statement_id, date, description, withdrawal, deposit, balance, category, month, year)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (stmt_id, txn["date"], txn["description"], txn["withdrawal"], txn["deposit"],
                 txn.get("balance", 0), txn["category"], month, year)
            )

        total_txns += len(txns)
        processed_months.append(f"{year}-{month}")

    conn.commit()
    conn.close()

    # Generate financial models for each month
    models_generated = []
    for (month, year), _ in month_groups.items():
        model = generate_financial_model(month, year)
        if model:
            models_generated.append(f"{year}-{month}")

    return {
        "success": True,
        "filename": file.filename,
        "total_transactions": total_txns,
        "months_processed": processed_months,
        "models_generated": models_generated,
        "metadata": meta,
        "message": f"Successfully processed {total_txns} transactions across {len(processed_months)} month(s)"
    }

