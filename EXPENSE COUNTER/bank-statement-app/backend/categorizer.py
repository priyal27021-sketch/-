import re
from typing import Dict

# Category definitions with keyword patterns for Canadian banks/merchants
CATEGORY_RULES = {
    "Salary/Income": {
        "keywords": [
            "salary", "payroll", "wages", "direct deposit", "pay",
            "employer", "paycheque", "compensation", "stipend", "pension",
            "cpp", "canada pension", "ei benefit", "employment insurance"
        ],
        "type": "deposit"
    },
    "Other Income": {
        "keywords": [
            "interest", "dividend", "cashback", "reward", "refund",
            "freelance", "bonus", "commission", "rental income",
            "etransfer", "e-transfer", "interac", "gst credit",
            "hst credit", "tax refund", "cra", "canada revenue"
        ],
        "type": "deposit"
    },
    "Rent/Housing": {
        "keywords": [
            "rent", "housing", "mortgage", "property", "landlord",
            "condo fee", "strata", "maintenance fee", "home",
            "apartment", "lease"
        ],
        "type": "withdrawal"
    },
    "Utilities": {
        "keywords": [
            "hydro", "electricity", "water", "gas", "internet",
            "rogers", "bell", "telus", "shaw", "fido", "koodo",
            "freedom mobile", "virgin mobile", "chatr",
            "enbridge", "toronto hydro", "bc hydro", "hydro one",
            "fortis", "epcor", "saskpower", "manitoba hydro",
            "nova scotia power", "nb power", "wifi", "cable",
            "phone bill", "mobile", "cell phone"
        ],
        "type": "withdrawal"
    },
    "Food/Groceries": {
        "keywords": [
            "loblaws", "sobeys", "metro", "walmart", "costco",
            "no frills", "freshco", "food basics", "superstore",
            "safeway", "save-on", "whole foods", "farm boy",
            "t&t", "grocery", "food", "restaurant", "tim hortons",
            "starbucks", "mcdonalds", "subway", "a&w",
            "swiss chalet", "pizz", "cafe", "doordash", "uber eats",
            "skip the dishes", "instacart", "cornershop",
            "bakery", "deli", "butcher", "dairy"
        ],
        "type": "withdrawal"
    },
    "Transport": {
        "keywords": [
            "uber", "lyft", "gas station", "petro-canada",
            "shell", "esso", "canadian tire gas", "pioneer",
            "presto", "compass card", "ttc", "translink",
            "oc transpo", "stm", "go transit", "via rail",
            "parking", "impark", "green p", "autoroute",
            "407 etr", "car wash", "taxi", "cab"
        ],
        "type": "withdrawal"
    },
    "Entertainment": {
        "keywords": [
            "netflix", "spotify", "disney", "amazon prime",
            "apple music", "youtube", "cinema", "cineplex",
            "landmark", "tickets", "ticketmaster", "concert",
            "game", "steam", "playstation", "xbox", "nintendo",
            "crave", "subscription", "club"
        ],
        "type": "withdrawal"
    },
    "Healthcare": {
        "keywords": [
            "pharmacy", "shoppers drug mart", "rexall",
            "london drugs", "jean coutu", "pharmaprix",
            "medical", "doctor", "clinic", "hospital",
            "dental", "dentist", "optometrist", "eye care",
            "therapy", "physiotherapy", "chiropractic",
            "prescription", "health"
        ],
        "type": "withdrawal"
    },
    "Insurance": {
        "keywords": [
            "insurance", "manulife", "sun life", "great-west",
            "canada life", "desjardins", "intact", "aviva",
            "co-operators", "wawanesa", "td insurance",
            "rbc insurance", "premium", "policy",
            "auto insurance", "home insurance", "life insurance"
        ],
        "type": "withdrawal"
    },
    "Shopping": {
        "keywords": [
            "amazon", "walmart", "canadian tire", "hudson bay",
            "best buy", "ikea", "winners", "marshalls",
            "homesense", "dollarama", "giant tiger", "staples",
            "sport chek", "mark's", "old navy", "gap",
            "indigo", "apple store", "the source", "costco",
            "shopping", "mall"
        ],
        "type": "withdrawal"
    },
    "Investments": {
        "keywords": [
            "rrsp", "tfsa", "resp", "mutual fund", "etf",
            "wealthsimple", "questrade", "td direct investing",
            "rbc direct", "bmo investorline", "scotia itrade",
            "gic", "stock", "investment", "contribution",
            "registered", "non-reg"
        ],
        "type": "withdrawal"
    },
    "Loan/EMI": {
        "keywords": [
            "loan", "mortgage payment", "car payment",
            "student loan", "nslsc", "osap", "line of credit",
            "loc payment", "credit card payment", "installment",
            "financing", "repayment"
        ],
        "type": "withdrawal"
    },
    "Transfers": {
        "keywords": [
            "transfer", "e-transfer", "etransfer", "interac",
            "self transfer", "between accounts", "tfr",
            "xfer", "sent", "received"
        ],
        "type": "both"
    },
}


def categorize_transaction(description: str, withdrawal: float = 0, deposit: float = 0) -> str:
    """
    Categorize a transaction based on its description using keyword matching.
    Returns the category name.
    """
    if not description:
        return "Other"

    desc_lower = description.lower().strip()

    # Score each category
    best_category = "Other"
    best_score = 0

    for category, rules in CATEGORY_RULES.items():
        # Check type compatibility
        txn_type = rules.get("type", "both")
        if txn_type == "deposit" and deposit <= 0:
            continue
        if txn_type == "withdrawal" and withdrawal <= 0:
            continue

        score = 0
        for keyword in rules["keywords"]:
            if keyword in desc_lower:
                # Longer keyword matches are more specific/reliable
                score += len(keyword)

        if score > best_score:
            best_score = score
            best_category = category

    # Default categorization for deposits/withdrawals with no keyword match
    if best_category == "Other":
        if deposit > 0 and withdrawal == 0:
            best_category = "Other Income"
        elif withdrawal > 0 and deposit == 0:
            best_category = "Other"

    return best_category


def categorize_transactions(transactions: list) -> list:
    """Categorize a list of transactions."""
    for txn in transactions:
        txn["category"] = categorize_transaction(
            txn.get("description", ""),
            txn.get("withdrawal", 0),
            txn.get("deposit", 0)
        )
    return transactions
