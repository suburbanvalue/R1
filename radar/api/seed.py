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

# ── Industry keywords ────────────────────────────────────────────────────────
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

# ── Legal forms ──────────────────────────────────────────────────────────────
LEGAL_FORMS = [
    ("NV", "Naamloze vennootschap / Société anonyme"),
    ("BV", "Besloten vennootschap / Société à responsabilité limitée"),
    ("CV", "Coöperatieve vennootschap / Société coopérative"),
    ("VOF", "Vennootschap onder firma / Société en nom collectif"),
    ("CommV", "Commanditaire vennootschap / Société en commandite"),
]
LEGAL_FORM_WEIGHTS = [35, 45, 10, 5, 5]

# ── NACE codes ───────────────────────────────────────────────────────────────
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

# ── Cities by region ─────────────────────────────────────────────────────────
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

# ── Streets ──────────────────────────────────────────────────────────────────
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


def _gen_enterprise_number() -> str:
    """Generate a realistic Belgian enterprise number: 0XXX.XXX.XXX"""
    n = random.randint(100_000_000, 999_999_999)
    s = f"0{n}"
    return f"{s[0:4]}.{s[4:7]}.{s[7:10]}"


def _gen_company_name(legal_code: str) -> str:
    """Generate a realistic Belgian company name."""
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
    """Random start date between 1960 and 2024."""
    year = random.randint(1960, 2024)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return f"{year}-{month:02d}-{day:02d}"


def _gen_phone(postal: str) -> str:
    """Generate a Belgian phone number."""
    area = random.choice(["2", "3", "4", "9", "10", "11", "13", "14", "15", "16"])
    number = random.randint(100_0000, 999_9999)
    return f"+32 {area} {str(number)[:3]} {str(number)[3:]}"


def _gen_email(name: str) -> str:
    """Generate a plausible email from company name."""
    clean = name.lower().split()[0].replace("&", "").replace("'", "")
    domain = random.choice(["be", "com", "eu"])
    return f"info@{clean}.{domain}"


def _gen_website(name: str) -> str:
    clean = name.lower().split()[0].replace("&", "").replace("'", "")
    domain = random.choice(["be", "com", "eu"])
    return f"https://www.{clean}.{domain}"


def generate_companies(n: int = 500) -> list[dict]:
    companies = []
    used_numbers = set()

    for _ in range(n):
        # Enterprise number (unique)
        while True:
            ent_num = _gen_enterprise_number()
            if ent_num not in used_numbers:
                used_numbers.add(ent_num)
                break

        # Legal form
        lf_code, lf_name = random.choices(LEGAL_FORMS, weights=LEGAL_FORM_WEIGHTS)[0]

        # Name
        name = _gen_company_name(lf_code)

        # Region + city
        region = random.choices(
            list(REGION_WEIGHTS.keys()),
            weights=list(REGION_WEIGHTS.values()),
        )[0]
        city, postal = random.choice(REGIONS[region])

        # NACE
        nace_code, nace_desc = random.choice(NACE_CODES)

        # Status (90% active)
        status = random.choices(["active", "inactive", "closed"], weights=[90, 7, 3])[0]

        # Employee class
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
            "phone": _gen_phone(postal),
            "email": _gen_email(name),
            "website": _gen_website(name),
        })

    return companies


def main():
    init_db()
    companies = generate_companies()

    conn = sqlite3.connect(str(DB_PATH))

    cols = [
        "enterprise_number", "name", "legal_form", "legal_form_code",
        "street", "house_number", "postal_code", "city", "region",
        "status", "start_date", "nace_main", "nace_main_description",
        "employee_class", "phone", "email", "website",
    ]
    placeholders = ", ".join(["?"] * len(cols))
    col_names = ", ".join(cols)

    conn.executemany(
        f"INSERT OR REPLACE INTO companies ({col_names}) VALUES ({placeholders})",
        [tuple(c[col] for col in cols) for c in companies],
    )
    conn.commit()
    conn.close()

    print(f"Seeded {len(companies)} companies into {DB_PATH}")

    # Print summary
    by_region = {}
    by_status = {}
    for c in companies:
        by_region[c["region"]] = by_region.get(c["region"], 0) + 1
        by_status[c["status"]] = by_status.get(c["status"], 0) + 1

    print(f"  Regions: {by_region}")
    print(f"  Status:  {by_status}")


if __name__ == "__main__":
    main()
