import pdfplumber
import re
from datetime import datetime
from typing import List, Dict, Optional


def extract_transactions_from_pdf(pdf_path: str) -> Dict:
    """
    Extract transactions and metadata from a bank statement PDF.
    Returns: {
        "transactions": [...],
        "period_start": "YYYY-MM-DD",
        "period_end": "YYYY-MM-DD",
        "opening_balance": 0.0,
        "closing_balance": 0.0
    }
    """
    transactions = []
    metadata = {
        "period_start": None,
        "period_end": None,
        "opening_balance": 0.0,
        "closing_balance": 0.0
    }

    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = ""
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text() or ""
                full_text += page_text + "\n"
                print(f"[PDF Parser] Page {page_num} text length: {len(page_text)}")
                
                # Try table extraction first
                tables = page.extract_tables()
                table_txns = []
                if tables:
                    print(f"[PDF Parser] Page {page_num}: Found {len(tables)} table(s)")
                    for ti, table in enumerate(tables):
                        parsed = _parse_table(table)
                        print(f"[PDF Parser]   Table {ti}: {len(table)} rows -> {len(parsed)} transactions")
                        table_txns.extend(parsed)
                
                # If table extraction got meaningful results, use them
                if len(table_txns) >= 2:
                    transactions.extend(table_txns)
                elif page_text:
                    # Fallback to text-based extraction
                    print(f"[PDF Parser] Page {page_num}: Table extraction insufficient ({len(table_txns)} txns), falling back to text parsing")
                    parsed = _parse_text(page_text)
                    print(f"[PDF Parser] Page {page_num}: Text parsing found {len(parsed)} transactions")
                    transactions.extend(parsed)
            
            # Extract metadata from full text
            metadata.update(_extract_metadata(full_text))
            print(f"[PDF Parser] Metadata: period={metadata.get('period_start')} to {metadata.get('period_end')}, "
                  f"opening={metadata.get('opening_balance')}, closing={metadata.get('closing_balance')}")
            
            # If period found, help normalization
            if metadata["period_start"]:
                dt = datetime.strptime(metadata["period_start"], "%Y-%m-%d")
                metadata["month"] = f"{dt.month:02d}"
                metadata["year"] = str(dt.year)

    except Exception as e:
        print(f"Error parsing PDF: {e}")
        import traceback
        traceback.print_exc()
        raise ValueError(f"Could not parse PDF: {str(e)}")

    # Clean and normalize transactions
    transactions = _normalize_transactions(transactions)
    print(f"[PDF Parser] Final: {len(transactions)} transactions after normalization")
    
    # If we didn't get balances from text, try from transactions
    if metadata["opening_balance"] == 0 and transactions:
        metadata["opening_balance"] = transactions[0].get("balance", 0)
    if metadata["closing_balance"] == 0 and transactions:
        metadata["closing_balance"] = transactions[-1].get("balance", 0)

    return {
        "transactions": transactions,
        **metadata
    }


def _extract_metadata(text: str) -> Dict:
    """Extract statement period and balances from text using regex."""
    meta = {"period_start": None, "period_end": None, "opening_balance": 0.0, "closing_balance": 0.0}
    
    # 1. Extract Period
    # Look for "Statement Period: Jan 1, 2026 to Jan 31, 2026" or similar
    period_patterns = [
        r"period[:\s]+(\d{1,2}\s+\w+\s+\d{2,4})[:\s\w]+(\d{1,2}\s+\w+\s+\d{2,4})",
        r"(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})[ \t]*to[ \t]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
        r"Opening balance on\s+(\w+\s+\d{1,2},\s+\d{4})",
        r"Closing balance on\s+(\w+\s+\d{1,2},\s+\d{4})"
    ]
    
    for pattern in period_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            if isinstance(matches[0], tuple):
                meta["period_start"] = _parse_date(matches[0][0])
                meta["period_end"] = _parse_date(matches[0][1])
            else:
                # If we found separate start/end lines (like Opening balance on... / Closing balance on...)
                if "Opening" in pattern:
                    meta["period_start"] = _parse_date(matches[0])
                if "Closing" in pattern:
                    meta["period_end"] = _parse_date(matches[0])
            # Don't break if we are looking for separate lines
            if "Opening" not in pattern and "Closing" not in pattern:
                break
            
    # 2. Extract Balances
    # Look for "Opening Balance: 1,234.56" and "Closing Balance: 2,345.67"
    opening_patterns = [
        r"opening balance[:\s]+([\d,]+\.\d{2})", 
        r"balance b/f[:\s]+([\d,]+\.\d{2})",
        r"Opening balance on[^$]+\$([\d,]+\.\d{2})"
    ]
    closing_patterns = [
        r"closing balance[:\s]+([\d,]+\.\d{2})", 
        r"balance c/f[:\s]+([\d,]+\.\d{2})",
        r"Closing balance on[^$]+[=$]+([\d,]+\.\d{2})"
    ]
    
    for pattern in opening_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            meta["opening_balance"] = _parse_amount(match.group(1))
            break
            
    for pattern in closing_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            meta["closing_balance"] = _parse_amount(match.group(1))
            break
            
    return meta


def _parse_table(table: List[List[str]]) -> List[Dict]:
    """Parse a table extracted from PDF into transaction dicts."""
    transactions = []
    if not table or len(table) < 2:
        return transactions

    # Try to identify header row
    header = table[0]
    if header is None:
        return transactions

    # Normalize headers
    header = [str(h).strip().lower() if h else "" for h in header]

    # Map column indices
    col_map = _identify_columns(header)
    if not col_map.get("date"):
        # Try second row as header
        if len(table) > 1:
            header = [str(h).strip().lower() if h else "" for h in table[1]]
            col_map = _identify_columns(header)
            table = table[1:]  # Skip the real header

    if not col_map.get("date"):
        return transactions

    for row in table[1:]:
        if not row or all(cell is None or str(cell).strip() == "" for cell in row):
            continue

        try:
            txn = {}
            date_val = _safe_get(row, col_map.get("date"))
            if not date_val or not _is_date_like(str(date_val)):
                continue

            txn["date"] = _parse_date(str(date_val).strip())
            txn["description"] = str(_safe_get(row, col_map.get("description", col_map.get("narration"))) or "").strip()
            txn["withdrawal"] = _parse_amount(_safe_get(row, col_map.get("debit", col_map.get("withdrawal"))))
            txn["deposit"] = _parse_amount(_safe_get(row, col_map.get("credit", col_map.get("deposit"))))
            txn["balance"] = _parse_amount(_safe_get(row, col_map.get("balance")))

            if txn["withdrawal"] > 0 or txn["deposit"] > 0:
                transactions.append(txn)
        except Exception:
            continue

    return transactions


def _parse_text(text: str) -> List[Dict]:
    """Parse text-based bank statement content into transactions."""
    transactions = []
    
    # Pre-process: split dense lines by date patterns (Case-insensitive months)
    months = r"(?i:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    date_split = re.compile(rf"(?={months}\s+\d{{1,2}}(?:\s|[A-Z]))")
    
    raw_lines = text.split("\n")
    lines = []
    for rl in raw_lines:
        rl = rl.strip()
        if not rl:
            continue
        if len(rl) > 100:
            parts = date_split.split(rl)
            for p in parts:
                p = p.strip()
                if p: lines.append(p)
        else:
            lines.append(rl)

    # Date pattern to detect transaction lines
    date_pattern = re.compile(
        rf"^({months}\s+\d{{1,2}}|\d{{1,2}}[-/]\d{{1,2}}[-/]\d{{2,4}}|\d{{1,2}}\s+\w{{3}}\s+\d{{2,4}})",
        re.IGNORECASE
    )
    amount_pattern = re.compile(r"[\d,]+\.\d{2}")

    last_date = None
    # Initialize last_balance from opening balance if we can find it in the caller context?
    # Actually, we'll try to find it in the text first.
    last_balance = None
    
    # Quick scan for opening balance line to initialize last_balance
    for line in lines:
        if "Opening balance" in line:
            amts = amount_pattern.findall(line)
            if amts:
                last_balance = _parse_amount(amts[0])
                print(f"[PDF Parser] Initialized last_balance from 'Opening balance': {last_balance}")
                break

    for line in lines:
        line = line.strip()
        if not line or any(skip in line for skip in [
            "Opening balance", "Closing balance", "Account summary",
            "Transaction details", "Page ", "CIBC", "www.",
            "Contact", "TTY", "hearing impaired"
        ]):
            continue

        date_match = date_pattern.match(line)
        if date_match:
            parsed_date = _parse_date(date_match.group(1).strip())
            if parsed_date:
                last_date = parsed_date
            desc_start = date_match.end()
        else:
            desc_start = 0

        if not last_date:
            continue

        amounts = amount_pattern.findall(line)
        if not amounts:
            continue

        rest = line[desc_start:]
        first_amt_match = amount_pattern.search(rest)
        if first_amt_match:
            description = rest[:first_amt_match.start()].strip()
        else:
            description = rest.strip()
        
        description = re.sub(r"\s+", " ", description).strip(" -|$")
        if not description or description.lower() in ["opening balance", "closing balance"]:
            continue

        try:
            withdrawal = 0
            deposit = 0
            balance = 0

            if len(amounts) >= 3:
                withdrawal = _parse_amount(amounts[-3])
                deposit = _parse_amount(amounts[-2])
                balance = _parse_amount(amounts[-1])
            elif len(amounts) == 2:
                amt = _parse_amount(amounts[0])
                balance = _parse_amount(amounts[1])
                
                if last_balance is not None:
                    # Robust check: if balance decreased, it's a withdrawal
                    if balance < last_balance:
                        withdrawal, deposit = amt, 0
                    elif balance > last_balance:
                        withdrawal, deposit = 0, amt
                    else:
                        # Balance didn't change (e.g. 0 amount or metadata)
                        # Fallback to keyword check
                        if any(kw in line.upper() for kw in ["DR", "DEBIT", "WITHDRAWAL"]):
                            withdrawal, deposit = amt, 0
                        else:
                            withdrawal, deposit = 0, amt
                else:
                    if any(kw in line.upper() for kw in ["DR", "DEBIT", "WITHDRAWAL"]):
                        withdrawal, deposit = amt, 0
                    else:
                        withdrawal, deposit = 0, amt
            elif len(amounts) == 1:
                amt = _parse_amount(amounts[0])
                if any(kw in line.upper() for kw in ["DR", "DEBIT", "WITHDRAWAL"]):
                    withdrawal, deposit = amt, 0
                else:
                    withdrawal, deposit = 0, amt

            if withdrawal > 0 or deposit > 0:
                transactions.append({
                    "date": last_date,
                    "description": description[:200] or "Transaction",
                    "withdrawal": withdrawal,
                    "deposit": deposit,
                    "balance": balance
                })
                if balance > 0:
                    last_balance = balance
                    
        except Exception:
            continue

    return transactions



def _identify_columns(header: List[str]) -> Dict[str, int]:
    """Identify column indices from header row."""
    col_map = {}
    keywords = {
        "date": ["date", "txn date", "transaction date", "value date", "posting date"],
        "description": ["description", "narration", "particulars", "details", "remarks", "transaction details"],
        "debit": ["debit", "withdrawal", "dr", "debit amount", "withdrawals"],
        "credit": ["credit", "deposit", "cr", "credit amount", "deposits"],
        "balance": ["balance", "closing balance", "running balance", "available balance"],
    }

    for i, h in enumerate(header):
        h_clean = h.strip().lower()
        for key, patterns in keywords.items():
            if any(p in h_clean for p in patterns):
                if key not in col_map:
                    col_map[key] = i
                break

    return col_map


def _safe_get(lst: list, idx: Optional[int]) -> Optional[str]:
    """Safely get element from list by index."""
    if idx is None or idx >= len(lst):
        return None
    return lst[idx]


def _parse_amount(value) -> float:
    """Parse a monetary amount string to float."""
    if value is None:
        return 0.0
    s = str(value).strip()
    if not s or s == "-" or s.lower() == "nil":
        return 0.0
    # Remove currency symbols, commas, spaces
    s = re.sub(r"[₹$,\s]", "", s)
    # Handle parentheses for negative
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    try:
        return abs(float(s))
    except ValueError:
        return 0.0


def _parse_date(date_str: str) -> str:
    """Parse various date formats into ISO YYYY-MM-DD."""
    if not date_str:
        return ""
    
    date_str = date_str.strip().lower()
    
    # French month mapping
    fr_months = {
        'janv': 'jan', 'janvier': 'jan',
        'fév': 'feb', 'fev': 'feb', 'févr': 'feb', 'fevr': 'feb', 'février': 'feb', 'fevrier': 'feb',
        'mars': 'mar',
        'avr': 'apr', 'avril': 'apr',
        'mai': 'may',
        'juin': 'jun',
        'juil': 'jul', 'juill': 'jul', 'juillet': 'jul',
        'août': 'aug', 'aout': 'aug',
        'sept': 'sep', 'septembre': 'sep',
        'oct': 'oct', 'octobre': 'oct',
        'nov': 'nov', 'novembre': 'nov',
        'déc': 'dec', 'dec': 'dec', 'décembre': 'dec', 'decembre': 'dec'
    }
    
    # Sort by length descending to match longest possible strings first
    for fr in sorted(fr_months.keys(), key=len, reverse=True):
        if fr in date_str:
            date_str = date_str.replace(fr, fr_months[fr])


    formats = [
        "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y",
        "%d %b %Y", "%d %b %y", "%d %B %Y", "%b %d %Y", "%B %d %Y",
        "%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y",
        "%d-%b-%Y", "%d-%b-%y", "%b %d, %Y", "%B %d, %Y",
        "%b %d", "%B %d"
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            # If no year in format, default to current year but allow it to be 2026 if context suggests
            if "%Y" not in fmt and "%y" not in fmt:
                # We assume 2026 for this context if current year is 2026
                dt = dt.replace(year=datetime.now().year)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
            
    # As a last resort, try just MM/DD/YY if slashes present
    # This is risky but some banks use it. 
    # Prioritizing DD/MM/YYYY above helps.
            
    return date_str


def _is_date_like(s: str) -> bool:
    """Check if a string looks like a date."""
    s = s.strip()
    if not s:
        return False
    return bool(re.match(
        r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,2}\s+\w{3,9}\s+\d{2,4}|\d{4}-\d{2}-\d{2}",
        s
    ))


def _normalize_transactions(transactions: List[Dict]) -> List[Dict]:
    """Clean and normalize extracted transactions."""
    cleaned = []
    for txn in transactions:
        # Skip rows with no meaningful data
        if not txn.get("date"):
            continue
        if txn.get("withdrawal", 0) == 0 and txn.get("deposit", 0) == 0:
            continue

        # Parse month and year from date
        try:
            dt = datetime.strptime(txn["date"], "%Y-%m-%d")
            txn["month"] = f"{dt.month:02d}"
            txn["year"] = str(dt.year)
        except ValueError:
            txn["month"] = "01"
            txn["year"] = "2025"

        # Clean description
        desc = txn.get("description", "")
        desc = re.sub(r"\s+", " ", desc).strip()
        txn["description"] = desc if desc else "Unknown Transaction"

        cleaned.append(txn)

    return cleaned
