"""
Import CBE Open Data CSVs into the Radar database.

Download the CBE Open Data from:
  https://economie.fgov.be/en/themes/enterprises/crossroads-bank-enterprises/services-everyone/cbe-open-data

Expected CSV files in the data directory:
  - enterprise.csv
  - denomination.csv
  - address.csv
  - activity.csv

Run:
    python importer.py /path/to/cbe-data-folder
"""

import csv
import sqlite3
import sys
from pathlib import Path
from database import DB_PATH, init_db


def _region_from_postal(postal: str) -> str:
    """Determine Belgian region from postal code."""
    try:
        code = int(postal)
    except (ValueError, TypeError):
        return "Unknown"

    if 1000 <= code <= 1299:
        return "Brussels"
    elif (1500 <= code <= 3999) or (8000 <= code <= 9999):
        return "Flanders"
    elif (1300 <= code <= 1499) or (4000 <= code <= 7999):
        return "Wallonia"
    return "Unknown"


def import_cbe_data(data_dir: str, limit: int = 0):
    """
    Import CBE Open Data CSVs into the radar database.

    Args:
        data_dir: Path to folder containing the CBE CSV files
        limit: Max enterprises to import (0 = all)
    """
    data_path = Path(data_dir)
    init_db()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")

    # ── Step 1: Load enterprise base data ────────────────────────────────
    enterprise_file = data_path / "enterprise.csv"
    if not enterprise_file.exists():
        print(f"Error: {enterprise_file} not found")
        sys.exit(1)

    print("Loading enterprises...")
    enterprises = {}
    with open(enterprise_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if limit and i >= limit:
                break
            ent_num = row.get("EnterpriseNumber", "").strip()
            if not ent_num:
                continue

            # Map JuridicalForm codes to readable names
            jf = row.get("JuridicalForm", "").strip()
            legal_map = {
                "014": ("NV", "Naamloze vennootschap / Societe anonyme"),
                "015": ("BV", "Besloten vennootschap / Societe a responsabilite limitee"),
                "016": ("CV", "Cooperatieve vennootschap / Societe cooperative"),
                "017": ("VOF", "Vennootschap onder firma / Societe en nom collectif"),
                "018": ("CommV", "Commanditaire vennootschap / Societe en commandite"),
            }
            lf_code, lf_name = legal_map.get(jf, (jf, jf))

            status_map = {"AC": "active", "ST": "inactive", "CL": "closed"}
            status = status_map.get(row.get("Status", "").strip(), "unknown")

            enterprises[ent_num] = {
                "enterprise_number": ent_num,
                "name": "",
                "legal_form": lf_name,
                "legal_form_code": lf_code,
                "street": None,
                "house_number": None,
                "postal_code": None,
                "city": None,
                "region": None,
                "status": status,
                "start_date": row.get("StartDate", "").strip() or None,
                "nace_main": None,
                "nace_main_description": None,
            }

    print(f"  Loaded {len(enterprises)} enterprises")

    # ── Step 2: Load denominations (company names) ───────────────────────
    denom_file = data_path / "denomination.csv"
    if denom_file.exists():
        print("Loading denominations...")
        count = 0
        with open(denom_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row.get("EntityNumber", "").strip()
                if ent_num not in enterprises:
                    continue
                # Prefer type "001" (official name), accept others as fallback
                dtype = row.get("TypeOfDenomination", "").strip()
                name = row.get("Denomination", "").strip()
                if name and (not enterprises[ent_num]["name"] or dtype == "001"):
                    enterprises[ent_num]["name"] = name
                    count += 1
        print(f"  Loaded {count} denominations")

    # ── Step 3: Load addresses ───────────────────────────────────────────
    addr_file = data_path / "address.csv"
    if addr_file.exists():
        print("Loading addresses...")
        count = 0
        with open(addr_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row.get("EntityNumber", "").strip()
                if ent_num not in enterprises:
                    continue
                # Prefer "REGO" (registered office) address
                addr_type = row.get("TypeOfAddress", "").strip()
                if enterprises[ent_num]["city"] and addr_type != "REGO":
                    continue

                postal = row.get("Zipcode", "").strip()
                city = (row.get("MunicipalityFR", "") or row.get("MunicipalityNL", "")).strip()
                street = (row.get("StreetFR", "") or row.get("StreetNL", "")).strip()

                enterprises[ent_num].update({
                    "street": street or None,
                    "house_number": row.get("HouseNumber", "").strip() or None,
                    "postal_code": postal or None,
                    "city": city or None,
                    "region": _region_from_postal(postal) if postal else None,
                })
                count += 1
        print(f"  Loaded {count} addresses")

    # ── Step 4: Load NACE activities ─────────────────────────────────────
    activity_file = data_path / "activity.csv"
    if activity_file.exists():
        print("Loading activities...")
        count = 0
        with open(activity_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row.get("EntityNumber", "").strip()
                if ent_num not in enterprises:
                    continue
                nace = row.get("NaceCode", "").strip()
                classification = row.get("Classification", "").strip()
                # Take primary activity (or first one found)
                if nace and (not enterprises[ent_num]["nace_main"] or classification == "MAIN"):
                    enterprises[ent_num]["nace_main"] = nace
                    count += 1
        print(f"  Loaded {count} NACE codes")

    # ── Step 5: Insert into database ─────────────────────────────────────
    print("Writing to database...")
    # Filter out enterprises without names
    valid = [e for e in enterprises.values() if e["name"]]

    cols = [
        "enterprise_number", "name", "legal_form", "legal_form_code",
        "street", "house_number", "postal_code", "city", "region",
        "status", "start_date", "nace_main", "nace_main_description",
    ]
    placeholders = ", ".join(["?"] * len(cols))
    col_names = ", ".join(cols)

    conn.executemany(
        f"INSERT OR REPLACE INTO companies ({col_names}) VALUES ({placeholders})",
        [tuple(e.get(c) for c in cols) for e in valid],
    )
    conn.commit()
    conn.close()

    print(f"Imported {len(valid)} companies into {DB_PATH}")
    print(f"  (Skipped {len(enterprises) - len(valid)} enterprises without names)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python importer.py /path/to/cbe-data-folder [--limit N]")
        print()
        print("Download CBE Open Data from:")
        print("  https://economie.fgov.be/en/themes/enterprises/crossroads-bank-enterprises/services-everyone/cbe-open-data")
        sys.exit(1)

    data_dir = sys.argv[1]
    lim = 0
    if "--limit" in sys.argv:
        idx = sys.argv.index("--limit")
        lim = int(sys.argv[idx + 1])

    import_cbe_data(data_dir, limit=lim)
