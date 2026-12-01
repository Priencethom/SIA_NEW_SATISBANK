# -----------------------------------------------------------
# bank_data.py  -  all Pangasinan banks for the Bank Profile page
# -----------------------------------------------------------
# Put this file next to app.py, then in app.py:
#     from bank_data import BANKS
#
# Source: your project files pangasinan_bank_services.csv and
# pangasinan_bank_interest_rates.csv (accessed 2026-10-29).
#
#  - services      : up to 6 from "services_offered" (empty = none published online)
#  - savings_rate  : peso savings rates found in the interest-rate CSV (gross p.a.)
#  - loan_rate / card_rate : "N/A" - none of the banks publish personal loan or
#                            credit card rates in your CSV
#  - ratings, charts : PLACEHOLDER numbers (same for every bank) until your
#                      survey results are in. Put real results in SURVEY_RESULTS.
# -----------------------------------------------------------

# Placeholder survey numbers used by every bank for now
PLACEHOLDER_RATINGS = {
    "satisfaction": 8.7,
    "service_quality": 8.8,
    "safety": 9.3,
    # "Services Ratings" bar chart (0-60); blank label = no text under that bar
    "service_ratings": [
        {"label": "",             "value": 57},
        {"label": "Credit Cards", "value": 58},
        {"label": "",             "value": 56},
        {"label": "Savings",      "value": 56},
        {"label": "",             "value": 54},
        {"label": "Fees",         "value": 55},
        {"label": "",             "value": 56},
        {"label": "Rates",        "value": 53},
        {"label": "",             "value": 53},
        {"label": "Loans",        "value": 54},
    ],
    # Pentagon chart (0-10)
    "breakdown": {
        "security": 8.0,
        "transparency": 8.6,
        "fee_honesty": 8.1,
        "data_privacy": 8.4,
        "stability": 8.7,
    },
}

# When survey results are ready, add them per bank code, e.g.:
# SURVEY_RESULTS = {
#     "bdo-unibank": {"satisfaction": 8.1, "service_quality": 7.9, "safety": 9.0},
# }
SURVEY_RESULTS = {}


def _bank(code, name, short_name, full_name, description, services, savings_rate="N/A"):
    """Build one bank entry. Logo file = static/images/banks/<code>.png"""
    bank = {
        "code": code,
        "name": name,                # shown on the card in the list
        "short_name": short_name,    # big title on the profile
        "full_name": full_name,      # blue pill next to the title
        "logo": f"images/banks/{code}.png",
        "description": description,
        "services": services[:6],
        "savings_rate": savings_rate,
        "loan_rate": "N/A",
        "card_rate": "N/A",
    }
    bank.update(PLACEHOLDER_RATINGS)
    bank.update(SURVEY_RESULTS.get(code, {}))
    return bank


_BANK_LIST = [
    # ---------------- Universal / Commercial ----------------
    _bank("asia-united-bank", "Asia United Bank", "AUB", "Asia United Bank Corporation",
          "Universal/commercial bank offering deposits, loans, credit cards, remittance and online banking.",
          ["Savings", "Time Deposits", "Home & Auto Loans", "Credit Cards", "Remittance", "Online Banking"],
          "0.10%"),
    _bank("bdo-unibank", "BDO Unibank", "BDO", "BDO Unibank, Inc.",
          "Universal/commercial bank offering deposits, lending, credit cards, remittances, trust and insurance.",
          ["Savings", "Checking", "Time Deposits", "Credit Cards", "Remittances", "Trust & Investments"],
          "0.0625–0.1875%"),
    _bank("bpi", "BPI", "BPI", "Bank of the Philippine Islands",
          "Universal/commercial bank offering deposits, insurance, investments, mortgage lending and online banking.",
          ["Savings", "Checking", "Time Deposits", "Insurance", "Mortgage Loans", "Online Banking"],
          "0.0625–0.125%"),
    _bank("china-banking-corp", "China Banking Corp.", "Chinabank", "China Banking Corporation",
          "Universal/commercial bank offering deposits, investments, credit cards and consumer loans.",
          ["Savings", "Time Deposits", "Credit Cards", "Home & Auto Loans", "Remittance", "Trust"]),
    _bank("eastwest-bank", "EastWest Bank", "EastWest", "East West Banking Corporation",
          "Universal/commercial bank offering deposits, credit cards, personal loans and digital banking.",
          ["Savings", "Checking", "Time Deposits", "Credit Cards", "Personal Loans", "Digital Banking"],
          "0.10–0.25%"),
    _bank("maybank-philippines", "Maybank Philippines", "Maybank", "Maybank Philippines, Inc.",
          "Universal/commercial bank and the only foreign-owned bank in the list (Malaysia).",
          ["Savings", "Personal Loans", "Credit Cards", "Online Banking", "Remittances", "Islamic Banking"],
          "0.00–3.25%"),
    _bank("metrobank", "Metrobank", "Metrobank", "Metropolitan Bank & Trust Company",
          "Universal/commercial bank offering deposits, credit cards, home, car and personal loans.",
          ["Savings", "Checking", "Time Deposits", "Credit Cards", "Home & Car Loans", "Personal Loans"],
          "0.0625%"),
    _bank("philippine-national-bank", "Philippine National Bank", "PNB", "Philippine National Bank",
          "Universal/commercial bank offering deposits, loans, remittance, trust and insurance.",
          ["Savings", "Checking", "Time Deposits", "Loans", "Remittance", "Internet Banking"],
          "0.10%"),
    _bank("philtrust-bank", "Philtrust Bank", "Philtrust", "Philippine Trust Company",
          "Universal/commercial bank. No interest rates are published on its website.",
          ["Savings & Deposits", "Loans", "Corporate Loans", "Trust", "Safety Deposit Box", "Online Banking"]),
    _bank("rcbc", "RCBC", "RCBC", "Rizal Commercial Banking Corporation",
          "Universal/commercial bank offering deposits, credit cards, microfinance and digital banking.",
          ["Savings", "Checking", "Time Deposits", "Credit Cards", "Microfinance", "Digital Banking"],
          "0.125%"),
    _bank("security-bank", "Security Bank", "Security Bank", "Security Bank Corporation",
          "Universal/commercial bank offering retail, commercial and corporate banking.",
          ["Savings", "Checking", "Time Deposits", "Credit Cards", "Financing & Leasing", "Asset Management"]),
    _bank("unionbank", "UnionBank", "UnionBank", "Union Bank of the Philippines",
          "Universal/commercial bank. Savings rate is from a third-party source (Moneymax).",
          ["Savings", "Consumer Banking", "Credit Cards", "Mutual Funds", "Insurance", "Digital Banking"],
          "0.10%"),

    # ---------------- Government ----------------
    _bank("land-bank-of-the-philippines", "Land Bank of the Philippines", "LANDBANK",
          "Land Bank of the Philippines",
          "Government bank focused on agricultural, agrarian reform and enterprise lending.",
          ["Savings", "Checking", "Time Deposits", "Agricultural Loans", "Home Financing", "Enterprise Loans"],
          "0.05–4.00%"),

    # ---------------- Thrift / Savings ----------------
    _bank("bdo-network-bank", "BDO Network Bank", "BDO Network Bank", "BDO Network Bank, Inc.",
          "Thrift bank. Converted from rural bank to thrift bank effective May 5, 2025.",
          ["Savings", "Checking", "Time Deposits", "Home & Auto Loans", "Business Loans", "Online Banking"]),
    _bank("china-bank-savings", "China Bank Savings", "China Bank Savings", "China Bank Savings, Inc.",
          "Thrift/savings bank offering deposits, personal, home, auto and salary loans.",
          ["Savings", "Checking", "Time Deposits", "Personal Loans", "Home & Auto Loans", "Remittance"],
          "0.125%"),
    _bank("city-savings-bank", "City Savings Bank", "CitySavings", "City Savings Bank, Inc.",
          "Thrift bank and subsidiary of UnionBank, known for teachers' salary loans.",
          ["Teachers' Salary Loan", "Pensionado Loan", "Motorcycle Loan", "Savings", "Checking", "Digital Banking"]),
    _bank("family-savings-bank", "Family Savings Bank", "Family Savings Bank", "Family Savings Bank",
          "Not verified: no bank with this name in the PDIC directories. May be the former BPI Family Savings Bank, merged into BPI in 2022.",
          []),
    _bank("malayan-bank", "Malayan Bank", "Malayan Bank", "Malayan Savings Bank Inc.",
          "Thrift/savings bank. No interest rates are published online.",
          ["Deposits & Investments", "Business Loans", "Personal Loans", "Jewelry Loans"]),
    _bank("philippine-business-bank", "Philippine Business Bank", "PBB",
          "Philippine Business Bank, Inc. A Savings Bank",
          "Savings bank offering deposits, loans, investments, online banking and remittance.",
          ["Savings", "Current Accounts", "Time Deposits", "Loans", "Online Banking", "Remittance"]),
    _bank("producers-bank", "Producers Bank", "Producers Bank", "Producers Savings Bank Corporation",
          "Thrift/savings bank offering deposits, loans, transfers, remittances and insurance.",
          ["Deposits", "Loans", "ATM", "InstaPay / PESONet", "Remittances", "Insurance"]),
    _bank("psbank", "PSBank", "PSBank", "Philippine Savings Bank",
          "Thrift/savings bank offering deposits, auto, home and commercial loans.",
          ["Savings", "Checking", "Time Deposits", "Auto Loans", "Home Loans", "Commercial Loans"]),
    _bank("queen-city-development-bank", "Queen City Development Bank", "Queenbank",
          "Queen City Development Bank, Inc.",
          "Thrift/savings bank. No interest rates are published online.",
          ["Peso & Dollar Deposits", "Checking", "ATM Services", "Loans"]),

    # ---------------- Rural / Cooperative ----------------
    _bank("asenso-rural-bank-of-bautista", "ASENSO Rural Bank of Bautista", "ASENSO Rural Bank",
          "Asenso Rural Bank of Bautista, Inc.",
          "Rural bank. No official website or product list found online.", []),
    _bank("bank-of-pangasinan", "Bank of Pangasinan", "Bank of Pangasinan", "Bank of Pangasinan",
          "Not verified: no bank with this exact name in the PDIC directory. Could be Pangasinan Bank.",
          []),
    _bank("bayanihan-bank", "Bayanihan Bank", "Bayanihan Bank", "Bayanihan Bank, Inc.",
          "Rural bank. Absorbed Rural Bank of Pozorrubio in 2023; head office Atimonan, Quezon.",
          ["PESONet Transfers"]),
    _bank("bolinao-bank", "Bolinao Bank", "Bolinao Bank", "Rural Bank of Bolinao (Pang.), Inc.",
          "Rural bank. Probably the same bank as Rural Bank of Bolinao (Dagupan branch).", []),
    _bank("bolinao-rural-bank", "Bolinao Rural Bank", "Bolinao Rural Bank",
          "Rural Bank of Bolinao (Pang.), Inc.",
          "Rural bank. Head office Santiago St., Bolinao.", []),
    _bank("camiling-rural-bank", "Camiling Rural Bank", "Camiling Rural Bank", "Camiling Rural Bank, Inc.",
          "Rural bank. Head office Camiling, Tarlac.", []),
    _bank("csfirst-bank", "CSFirst Bank", "CSFirst Bank", "CSFirst Bank, Inc. - A Rural Bank",
          "Rural bank. Head office Bayambang, Pangasinan.", []),
    _bank("ficobank", "FICOBank", "FICOBank", "First Isabela Cooperative Bank",
          "Cooperative bank based in Cauayan, Isabela.",
          ["Savings", "Time Deposits", "Agricultural Loans", "Micro Loans", "Remittance", "Microinsurance"]),
    _bank("gm-bank", "GM Bank", "GM Bank", "GM Bank of Luzon, Inc. (A Rural Bank)",
          "Rural bank serving communities with limited access to credit. Head office Cabanatuan, Nueva Ecija.",
          []),
    _bank("ilocos-consolidated-cooperative-bank", "Ilocos Consolidated Cooperative Bank", "ICCB",
          "Ilocos Consolidated Cooperative Bank",
          "Cooperative bank. Head office Candon City, Ilocos Sur.", []),
    _bank("pangasinan-bank", "Pangasinan Bank", "Pangasinan Bank", "Pangasinan Bank (A Rural Bank), Inc.",
          "Rural bank. Head office Mangaldan, Pangasinan.", []),
    _bank("pr-bank", "PR Bank", "PR Bank", "PR Bank",
          "Not verified: no bank with this name in the PDIC rural or thrift directories.", []),
    _bank("rural-bank-of-anda", "Rural Bank of Anda", "Rural Bank of Anda",
          "Rural Bank of Anda (Pangasinan), Inc.",
          "Rural bank. Head office Anda, Pangasinan.", []),
    _bank("rural-bank-of-angeles", "Rural Bank of Angeles", "Rural Bank of Angeles",
          "Rural Bank of Angeles, Inc.",
          "Rural bank and subsidiary of Asia United Bank. Head office Angeles City.",
          ["PESONet Transfers"]),
    _bank("rural-bank-of-balungao", "Rural Bank of Balungao", "Rural Bank of Balungao",
          "Rural Bank of Balungao (Pangasinan), Inc.",
          "Rural bank. Head office Balungao, Pangasinan.", []),
    _bank("rural-bank-of-bayambang", "Rural Bank of Bayambang", "Rural Bank of Bayambang",
          "Rural Bank of Bayambang (Pangasinan), Inc.",
          "Rural bank. Head office Bayambang, Pangasinan.", []),
    _bank("rural-bank-of-central-pangasinan", "Rural Bank of Central Pangasinan",
          "RB Central Pangasinan", "Rural Bank of Central Pangasinan, Inc.",
          "Rural bank. Head office Calasiao, Pangasinan.", []),
    _bank("rural-bank-of-mangaldan", "Rural Bank of Mangaldan", "Rural Bank of Mangaldan",
          "Rural Bank of Mangaldan, Inc.",
          "Rural bank. Head office Mangaldan, Pangasinan.",
          ["Savings", "Time Deposits", "Demand Deposits", "Agricultural Loans", "Commercial Loans", "Microfinance"]),
    _bank("rural-bank-of-pangasinan", "Rural Bank of Pangasinan", "Rural Bank of Pangasinan",
          "Rural Bank of Pangasinan",
          "Not verified: no bank with this exact name in the PDIC directory. May refer to Pangasinan Bank.",
          []),
    _bank("rural-bank-of-rosario", "Rural Bank of Rosario", "Rural Bank of Rosario",
          "Rural Bank of Rosario (La Union), Inc.",
          "Rural bank. Head office Rosario, La Union.", []),
    _bank("rural-bank-of-san-fabian", "Rural Bank of San Fabian", "Rural Bank of San Fabian",
          "Rural Bank of San Fabian",
          "Not verified: no bank with this name in the PDIC rural bank directory.", []),
    _bank("summit-bank", "Summit Bank", "Summit Bank", "Summit Bank (Rural Bank of Tublay, Inc.)",
          "Rural bank. Head office Tublay, Benguet.", []),
]

# code -> bank, in the same order as the list above
BANKS = {bank["code"]: bank for bank in _BANK_LIST}