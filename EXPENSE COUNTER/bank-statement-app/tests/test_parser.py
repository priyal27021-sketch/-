import os
import sys

# Add backend to path
backend_path = os.path.join(os.getcwd(), 'backend')
if backend_path not in sys.path:
    sys.path.append(backend_path)

from pdf_parser import extract_transactions_from_pdf
from categorizer import categorize_transactions

pdf_path = os.path.join(backend_path, 'routes', 'data', 'uploads', 'Document.pdf')

print(f"Testing parser on: {pdf_path}")
try:
    result = extract_transactions_from_pdf(pdf_path)
    print("\n=== METADATA ===")
    print(f"Period Start: {result.get('period_start')}")
    print(f"Period End: {result.get('period_end')}")
    print(f"Opening Balance: {result.get('opening_balance')}")
    print(f"Closing Balance: {result.get('closing_balance')}")

    print("\n=== TRANSACTIONS ===")
    txns = result.get('transactions', [])
    print(f"Found {len(txns)} transactions")
    for txn in txns:
        print(f"{txn['date']} | W:{txn['withdrawal']:>10} | D:{txn['deposit']:>10} | B:{txn['balance']:>10} | {txn['description'][:60]}")

    categorized = categorize_transactions(txns)
    print("\n=== CATEGORIZATION TEST ===")
    for txn in categorized[:5]:
        print(f"Desc: {txn['description'][:30]} -> Cat: {txn['category']}")

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
