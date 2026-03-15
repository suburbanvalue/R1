"""
Generate sample Belgian company data for development.

Run:  python seed.py
"""

import random
import sqlite3
from database import DB_PATH, init_db

random.seed(42)

# ── Belgian family names ─────────────────────────────────────────────────────
SURNAMES = [
    "Janssens", "Peeters", "Maes", "Jacobs", "Willems", "Claes", "Mertens",
    "Wouters", "Goossens", "De Smedt", "Hermans", "Van den Berg", "De Cock",
    "Thomas", "Dubois", "Lambert", "Dumont", "Lejeune", "Laurent", "Simon",
    "Leclercq", "Renard", "Gerard", "Picard", "Fontaine", "Lemaire", "De Vos",
    "Van Damme", "Hendrickx", "Martens", "Aerts", "Coppens", "Michiels",
    "Vandenberghe", "Delvaux", "Pirard", "Declerck", "Verhoeven", "Vermeersch",
]

INDUSTRY_WORDS = [
    "Engineering", "Solutions", "Technologies", "Consulting", "Industries",
    "Services", "Systems", "Partners", "Group", "International", "Logistics",
    "Construction", "Digital", "Pharma", "Trading", "Works", "Holdings",
    "Capital", "Investments", "Manufacturing", "Packaging", "Automation",
    "Software", "Materials", "Components", "Precision", "Advanced",
]

MODERN_PREFIXES = [
    "Nexus", "Vertex", "Apex", "Nova", "Pulse", "Helix", "Quantum",
    "Synergy", "Zenith", "Prism", "Flux", "Orbit", "Vantage", "Axion",
    "Mosaic", "Catalyst", "Elevate", "Forge", "Summit", "Pinnacle",
]

LEGAL_FORMS = [
    ("NV", "Naamloze vennootschap / Société anonyme"),
    ("BV", "Besloten vennootschap / Société à responsabilité limitée"),
    ("CV", "Coöperatieve vennootschap / Société coopérative"),
    ("VOF", "Vennootschap onder firma / Société en nom collectif"),
    ("CommV", "Commanditaire vennootschap / Société en commandite"),
]
LEGAL_FORM_WEIGHTS = [35, 45, 10, 5, 5]

NACE_CODES = [
    ("10.110", "Processing and preserving of meat"),
    ("10.710", "Manufacture of bread and pastry"),
    ("20.120", "Manufacture of dyes and pigments"),
    ("20.590", "Manufacture of other chemical products"),
    ("22.210", "Manufacture of plastic plates and sheets"),
    ("25.110", "Manufacture of metal structures"),
    ("25.620", "Machining"),
    ("25.990", "Manufacture of other fabricated metal products"),
    ("28.110", "Manufacture of engines and turbines"),
    ("28.290", "Manufacture of other general-purpose machinery"),
    ("29.100", "Manufacture of motor vehicles"),
    ("33.120", "Repair of machinery"),
    ("41.201", "General construction of residential buildings"),
    ("41.202", "General construction of non-residential buildings"),
    ("43.210", "Electrical installation"),
    ("43.220", "Plumbing, heat and air-conditioning installation"),
    ("46.710", "Wholesale of solid, liquid and gaseous fuels"),
    ("46.720", "Wholesale of metals and metal ores"),
    ("46.510", "Wholesale of computers and software"),
    ("46.900", "Non-specialised wholesale trade"),
    ("47.110", "Retail sale in non-specialised stores"),
    ("49.410", "Freight transport by road"),
    ("52.290", "Other transportation support activities"),
    ("62.010", "Computer programming activities"),
    ("62.020", "Computer consultancy activities"),
    ("62.090", "Other IT service activities"),
    ("63.110", "Data processing and hosting"),
    ("64.200", "Activities of holding companies"),
    ("64.910", "Financial leasing"),
    ("69.101", "Activities of law practices"),
    ("69.201", "Accounting and auditing activities"),
    ("70.100", "Activities of head offices"),
    ("70.220", "Business and management consultancy"),
    ("71.121", "Engineering activities"),
    ("71.129", "Other technical engineering activities"),
    ("71.200", "Technical testing and analysis"),
    ("72.190", "Other R&D on natural sciences and engineering"),
    ("73.110", "Advertising agencies"),
    ("74.100", "Specialised design activities"),
    ("77.110", "Renting and leasing of cars"),
    ("78.200", "Temporary employment agency activities"),
    ("82.110", "Combined office administrative service activities"),
    ("86.101", "General hospital activities"),
    ("86.210", "General medical practice activities"),
]

REGIONS = {
    "Brussels": [
        ("Brussels", "1000"), ("Ixelles", "1050"), ("Saint-Gilles", "1060"),
        ("Schaerbeek", "1030"), ("Uccle", "1180"), ("Etterbeek", "1040"),
        ("Woluwe-Saint-Lambert", "1200"), ("Anderlecht", "1070"),
        ("Forest", "1190"), ("Molenbeek-Saint-Jean", "1080"),
    ],
    "Flanders": [
        ("Antwerp", "2000"), ("Ghent", "9000"), ("Bruges", "8000"),
        ("Leuven", "3000"), ("Mechelen", "2800"), ("Hasselt", "3500"),
        ("Kortrijk", "8500"), ("Aalst", "9300"), ("Turnhout", "2300"),
        ("Sint-Niklaas", "9100"), ("Roeselare", "8800"), ("Genk", "3600"),
        ("Ostend", "8400"), ("Dendermonde", "9200"), ("Vilvoorde", "1800"),
        ("Zaventem", "1930"), ("Waregem", "8790"), ("Diest", "3290"),
    ],
    "Wallonia": [
        ("Liege", "4000"), ("Namur", "5000"), ("Charleroi", "6000"),
        ("Mons", "7000"), ("La Louviere", "7100"), ("Tournai", "7500"),
        ("Verviers", "4800"), ("Wavre", "1300"), ("Nivelles", "1400"),
        ("Arlon", "6700"), ("Eupen", "4700"), ("Marche-en-Famenne", "6900"),
    ],
}
REGION_WEIGHTS = {"Brussels": 20, "Flanders": 50, "Wallonia": 30}

STREETS = [
    "Rue de la Loi", "Avenue Louise", "Koningsstraat", "Meir",
    "Veldstraat", "Bondgenotenlaan", "Grote Markt", "Steenweg",
    "Industrielaan", "Ambachtenlaan", "Nijverheidsstraat", "Technologiepark",
    "Bedrijvenpark", "Wetenschapsstraat", "Parc Scientifique",
    "Rue du Commerce", "Avenue des Arts", "Chaussée de Waterloo",
    "Boulevard du Souverain", "Rue Royale", "Tervuursesteenweg",
    "Antwerpsesteenweg", "Brusselsesteenweg", "Leuvensesteenweg",
    "Guldensporenstraat", "Zoning Industriel", "Rue de l'Industrie",
]

EMPLOYEE_CLASSES = [
    "0", "1-4", "5-9", "10-19", "20-49", "50-99",
    "100-199", "200-499", "500-999", "1000+",
]
EMPLOYEE_WEIGHTS = [5, 15, 20, 20, 15, 10, 7, 5, 2, 1]

# ── Revenue ranges by employee class (EUR) ──────────────────────────────────
REVENUE_RANGES = {
    "0":       (50_000, 200_000),
    "1-4":     (200_000, 1_000_000),
    "5-9":     (500_000, 3_000_000),
    "10-19":   (1_000_000, 10_000_000),
    "20-49":   (5_000_000, 30_000_000),
    "50-99":   (15_000_000, 80_000_000),
    "100-199": (50_000_000, 200_000_000),
    "200-499": (100_000_000, 500_000_000),
    "500-999": (200_000_000, 1_000_000_000),
    "1000+":   (500_000_000, 5_000_000_000),
}

# ── EBITDA margin ranges by NACE 2-digit sector ─────────────────────────────
MARGIN_RANGES = {
    "62": (0.15, 0.30), "63": (0.15, 0.30),        # IT
    "10": (0.08, 0.15), "20": (0.10, 0.18),         # Food, Chemicals
    "22": (0.08, 0.16), "25": (0.08, 0.15),         # Plastics, Metals
    "28": (0.10, 0.18), "29": (0.08, 0.14),         # Machinery, Motor
    "33": (0.10, 0.18),                              # Repair
    "41": (0.05, 0.12), "43": (0.06, 0.14),         # Construction
    "46": (0.03, 0.08), "47": (0.03, 0.07),         # Trade
    "49": (0.06, 0.12), "52": (0.08, 0.15),         # Transport
    "64": (0.20, 0.40),                              # Financial
    "69": (0.18, 0.30), "70": (0.15, 0.28),         # Legal, Consulting
    "71": (0.12, 0.22), "72": (0.10, 0.20),         # Engineering, R&D
    "73": (0.12, 0.25), "74": (0.12, 0.22),         # Advertising, Design
    "77": (0.15, 0.30), "78": (0.05, 0.12),         # Rental, Employment
    "82": (0.08, 0.15),                              # Office support
    "86": (0.10, 0.22),                              # Healthcare
}

# ── Pipeline stages ──────────────────────────────────────────────────────────
PIPELINE_STAGES = ["prospect", "contacted", "nda", "mandate", "due_diligence", "closed_won", "closed_lost"]
CONTACT_FIRST_NAMES = ["Marc", "Sophie", "Jan", "Marie", "Peter", "Anne", "Luc", "Isabelle", "Tom", "Nathalie"]
CONTACT_ROLES = ["CEO", "CFO", "Managing Director", "Owner", "General Manager", "Finance Director"]


def _gen_enterprise_number() -> str:
    n = random.randint(100_000_000, 999_999_999)
    s = f"0{n}"
    return f"{s[0:4]}.{s[4:7]}.{s[7:10]}"


def _gen_company_name(legal_code: str) -> str:
    pattern = random.choice(["surname_industry", "modern", "surname_partners", "city_industry"])
    if pattern == "surname_industry":
        name = f"{random.choice(SURNAMES)} {random.choice(INDUSTRY_WORDS)}"
    elif pattern == "modern":
        name = f"{random.choice(MODERN_PREFIXES)} {random.choice(INDUSTRY_WORDS)}"
    elif pattern == "surname_partners":
        s1, s2 = random.sample(SURNAMES, 2)
        name = f"{s1} & {s2}"
    else:
        region = random.choice(list(REGIONS.keys()))
        city = random.choice(REGIONS[region])[0]
        name = f"{city} {random.choice(INDUSTRY_WORDS)}"
    return f"{name} {legal_code}"


def _gen_start_date() -> str:
    year = random.randint(1960, 2024)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return f"{year}-{month:02d}-{day:02d}"


def _gen_phone() -> str:
    area = random.choice(["2", "3", "4", "9", "10", "11", "13", "14", "15", "16"])
    number = random.randint(100_0000, 999_9999)
    return f"+32 {area} {str(number)[:3]} {str(number)[3:]}"


def _gen_email(name: str) -> str:
    clean = name.lower().split()[0].replace("&", "").replace("'", "")
    domain = random.choice(["be", "com", "eu"])
    return f"info@{clean}.{domain}"


def _gen_website(name: str) -> str:
    clean = name.lower().split()[0].replace("&", "").replace("'", "")
    domain = random.choice(["be", "com", "eu"])
    return f"https://www.{clean}.{domain}"


def generate_companies(n: int = 500) -> list[dict]:
    companies = []
    used_numbers: set[str] = set()

    for _ in range(n):
        while True:
            ent_num = _gen_enterprise_number()
            if ent_num not in used_numbers:
                used_numbers.add(ent_num)
                break

        lf_code, lf_name = random.choices(LEGAL_FORMS, weights=LEGAL_FORM_WEIGHTS)[0]
        name = _gen_company_name(lf_code)

        region = random.choices(
            list(REGION_WEIGHTS.keys()),
            weights=list(REGION_WEIGHTS.values()),
        )[0]
        city, postal = random.choice(REGIONS[region])
        nace_code, nace_desc = random.choice(NACE_CODES)
        status = random.choices(["active", "inactive", "closed"], weights=[90, 7, 3])[0]
        emp_class = random.choices(EMPLOYEE_CLASSES, weights=EMPLOYEE_WEIGHTS)[0]

        companies.append({
            "enterprise_number": ent_num,
            "name": name,
            "legal_form": lf_name,
            "legal_form_code": lf_code,
            "street": random.choice(STREETS),
            "house_number": str(random.randint(1, 250)),
            "postal_code": postal,
            "city": city,
            "region": region,
            "status": status,
            "start_date": _gen_start_date(),
            "nace_main": nace_code,
            "nace_main_description": nace_desc,
            "employee_class": emp_class,
            "phone": _gen_phone(),
            "email": _gen_email(name),
            "website": _gen_website(name),
        })

    return companies


def generate_financials(companies: list[dict]) -> list[dict]:
    """Generate 3-5 years of financial data per active company."""
    financials = []

    for c in companies:
        if c["status"] != "active":
            continue

        emp_class = c["employee_class"]
        nace_2 = c["nace_main"][:2]
        rev_min, rev_max = REVENUE_RANGES.get(emp_class, (100_000, 1_000_000))
        margin_lo, margin_hi = MARGIN_RANGES.get(nace_2, (0.08, 0.15))

        # Base year revenue
        base_revenue = random.uniform(rev_min, rev_max)
        # Growth pattern: steady, growing, declining
        pattern = random.choices(["steady", "growing", "declining"], weights=[40, 40, 20])[0]
        years = random.randint(3, 5)

        for i, year in enumerate(range(2025 - years, 2025)):
            if pattern == "growing":
                growth = random.uniform(0.02, 0.15)
            elif pattern == "declining":
                growth = random.uniform(-0.12, 0.02)
            else:
                growth = random.uniform(-0.03, 0.06)

            if i == 0:
                revenue = base_revenue
            else:
                revenue = financials[-1]["revenue"] * (1 + growth)

            margin = random.uniform(margin_lo, margin_hi)
            ebitda = revenue * margin
            depreciation = revenue * random.uniform(0.02, 0.06)
            ebit = ebitda - depreciation
            interest = revenue * random.uniform(0.005, 0.02)
            tax_rate = random.uniform(0.20, 0.30)
            net_income = (ebit - interest) * (1 - tax_rate)

            asset_turnover = random.uniform(0.5, 2.0)
            total_assets = revenue / asset_turnover
            equity_ratio = random.uniform(0.25, 0.65)
            total_equity = total_assets * equity_ratio
            total_debt = total_assets - total_equity
            cash = total_assets * random.uniform(0.03, 0.15)
            current_ratio = random.uniform(1.0, 2.5)
            current_liabilities = total_assets * random.uniform(0.15, 0.35)
            current_assets = current_liabilities * current_ratio

            # Employee count from class
            emp_map = {
                "0": 0, "1-4": random.randint(1, 4), "5-9": random.randint(5, 9),
                "10-19": random.randint(10, 19), "20-49": random.randint(20, 49),
                "50-99": random.randint(50, 99), "100-199": random.randint(100, 199),
                "200-499": random.randint(200, 499), "500-999": random.randint(500, 999),
                "1000+": random.randint(1000, 5000),
            }
            employees = emp_map.get(emp_class, 10)

            financials.append({
                "enterprise_number": c["enterprise_number"],
                "fiscal_year": year,
                "revenue": round(revenue, 2),
                "cost_of_goods_sold": round(revenue * random.uniform(0.40, 0.70), 2),
                "gross_profit": round(revenue * random.uniform(0.30, 0.60), 2),
                "ebitda": round(ebitda, 2),
                "ebit": round(ebit, 2),
                "net_income": round(net_income, 2),
                "total_assets": round(total_assets, 2),
                "total_equity": round(total_equity, 2),
                "total_debt": round(total_debt, 2),
                "cash": round(cash, 2),
                "current_assets": round(current_assets, 2),
                "current_liabilities": round(current_liabilities, 2),
                "employees": employees,
                "filing_date": f"{year + 1}-{random.randint(3, 8):02d}-{random.randint(1, 28):02d}",
                "source": "seed",
            })

    return financials


def generate_pipeline(companies: list[dict], n: int = 35) -> tuple[list[dict], list[dict], list[dict]]:
    """Generate sample pipeline deals, notes, and contacts."""
    active = [c for c in companies if c["status"] == "active"]
    sample = random.sample(active, min(n, len(active)))

    deals = []
    notes = []
    contacts = []
    note_id = 0

    stage_weights = [30, 25, 15, 12, 8, 7, 3]

    for i, c in enumerate(sample):
        stage = random.choices(PIPELINE_STAGES, weights=stage_weights)[0]
        priority = random.choices(["low", "medium", "high"], weights=[20, 50, 30])[0]

        rev_min, rev_max = REVENUE_RANGES.get(c["employee_class"], (100_000, 1_000_000))
        deal_value = round(random.uniform(rev_min * 3, rev_max * 8), -3)

        deals.append({
            "id": i + 1,
            "enterprise_number": c["enterprise_number"],
            "stage": stage,
            "priority": priority,
            "assigned_to": random.choice(["Alice", "Bob", "Charlie", None]),
            "deal_value": deal_value,
        })

        # Add 1-3 notes per deal
        for _ in range(random.randint(1, 3)):
            note_id += 1
            note_templates = [
                "Initial screening completed. Financials look solid.",
                "Met with management team. Strong growth trajectory.",
                "Sector analysis indicates good acquisition fit.",
                "Reviewed annual accounts — margins above sector average.",
                "NDA sent to legal counsel for review.",
                "Due diligence checklist prepared.",
                "Competitor analysis completed.",
                "Follow-up call scheduled for next week.",
                "Valuation model draft completed.",
                "Information memorandum received.",
                "Site visit scheduled.",
                "Reference checks positive.",
            ]
            notes.append({
                "id": note_id,
                "deal_id": i + 1,
                "content": random.choice(note_templates),
                "author": random.choice(["Alice", "Bob", "Charlie"]),
            })

        # Add 1-2 contacts per company
        for _ in range(random.randint(1, 2)):
            fname = random.choice(CONTACT_FIRST_NAMES)
            lname = random.choice(SURNAMES)
            contacts.append({
                "enterprise_number": c["enterprise_number"],
                "name": f"{fname} {lname}",
                "role": random.choice(CONTACT_ROLES),
                "email": f"{fname.lower()}.{lname.lower()}@{c['name'].lower().split()[0]}.be",
                "phone": _gen_phone(),
            })

    return deals, notes, contacts


def main():
    # Delete old database and recreate
    import os
    if DB_PATH.exists():
        os.remove(str(DB_PATH))

    init_db()
    companies = generate_companies()
    financials = generate_financials(companies)
    deals, notes, contacts = generate_pipeline(companies)

    conn = sqlite3.connect(str(DB_PATH))

    # ── Insert companies ─────────────────────────────────────────────────
    company_cols = [
        "enterprise_number", "name", "legal_form", "legal_form_code",
        "street", "house_number", "postal_code", "city", "region",
        "status", "start_date", "nace_main", "nace_main_description",
        "employee_class", "phone", "email", "website",
    ]
    conn.executemany(
        f"INSERT OR REPLACE INTO companies ({', '.join(company_cols)}) VALUES ({', '.join(['?'] * len(company_cols))})",
        [tuple(c[col] for col in company_cols) for c in companies],
    )

    # ── Insert financials ────────────────────────────────────────────────
    fin_cols = [
        "enterprise_number", "fiscal_year", "revenue", "cost_of_goods_sold",
        "gross_profit", "ebitda", "ebit", "net_income", "total_assets",
        "total_equity", "total_debt", "cash", "current_assets",
        "current_liabilities", "employees", "filing_date", "source",
    ]
    conn.executemany(
        f"INSERT OR REPLACE INTO financial_data ({', '.join(fin_cols)}) VALUES ({', '.join(['?'] * len(fin_cols))})",
        [tuple(f[col] for col in fin_cols) for f in financials],
    )

    # ── Insert pipeline deals ────────────────────────────────────────────
    for d in deals:
        conn.execute(
            "INSERT INTO pipeline_deals (enterprise_number, stage, priority, assigned_to, deal_value) VALUES (?, ?, ?, ?, ?)",
            (d["enterprise_number"], d["stage"], d["priority"], d["assigned_to"], d["deal_value"]),
        )

    # ── Insert notes ─────────────────────────────────────────────────────
    for n in notes:
        conn.execute(
            "INSERT INTO deal_notes (deal_id, content, author) VALUES (?, ?, ?)",
            (n["deal_id"], n["content"], n["author"]),
        )

    # ── Insert contacts ──────────────────────────────────────────────────
    for ct in contacts:
        conn.execute(
            "INSERT INTO contacts (enterprise_number, name, role, email, phone) VALUES (?, ?, ?, ?, ?)",
            (ct["enterprise_number"], ct["name"], ct["role"], ct["email"], ct["phone"]),
        )

    conn.commit()
    conn.close()

    print(f"Seeded into {DB_PATH}:")
    print(f"  {len(companies)} companies")
    print(f"  {len(financials)} financial records")
    print(f"  {len(deals)} pipeline deals")
    print(f"  {len(notes)} deal notes")
    print(f"  {len(contacts)} contacts")

    by_region = {}
    for c in companies:
        by_region[c["region"]] = by_region.get(c["region"], 0) + 1
    print(f"  Regions: {by_region}")

    by_stage = {}
    for d in deals:
        by_stage[d["stage"]] = by_stage.get(d["stage"], 0) + 1
    print(f"  Pipeline: {by_stage}")


if __name__ == "__main__":
    main()
