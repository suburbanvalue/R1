"""
Project Radar — FastAPI backend

Company screening and CRM API for Belgian M&A advisory.
Backed by SQLite, designed to work with CBE Open Data and NBB CBSO.

Run:
    pip install -r requirements.txt
    python seed.py                          # populate sample data
    uvicorn main:app --port 8001 --reload
"""

from __future__ import annotations

import re

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from database import get_db, init_db

app = FastAPI(title="Project Radar API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── NACE sector labels (2-digit grouping) ────────────────────────────────────
NACE_SECTORS = {
    "10": "Food products",
    "20": "Chemicals",
    "22": "Rubber & plastic",
    "25": "Fabricated metals",
    "28": "Machinery & equipment",
    "29": "Motor vehicles",
    "33": "Repair & installation",
    "41": "Construction of buildings",
    "43": "Specialised construction",
    "46": "Wholesale trade",
    "47": "Retail trade",
    "49": "Land transport",
    "52": "Warehousing & transport support",
    "62": "Computer programming & consultancy",
    "63": "Information services",
    "64": "Financial services",
    "69": "Legal & accounting",
    "70": "Head offices & management consultancy",
    "71": "Architecture & engineering",
    "72": "Scientific R&D",
    "73": "Advertising & market research",
    "74": "Other professional activities",
    "77": "Rental & leasing",
    "78": "Employment activities",
    "82": "Office & business support",
    "86": "Human health activities",
}


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/radar/health")
def health():
    return {"status": "ok"}


@app.get("/api/radar/companies")
def list_companies(
    q: str = "",
    region: str = "",
    nace: str = "",
    legal_form: str = "",
    status: str = "",
    city: str = "",
    sort: str = "name",
    order: str = "asc",
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
):
    """Search and filter companies with pagination."""
    with get_db() as conn:
        conditions: list[str] = []
        params: list[str] = []

        if q:
            clean_q = q.strip()
            if re.match(r"^[\d.]+$", clean_q):
                conditions.append("enterprise_number LIKE ?")
                params.append(f"%{clean_q.replace('.', '')}%")
            else:
                conditions.append("name LIKE ?")
                params.append(f"%{clean_q}%")

        if region:
            conditions.append("region = ?")
            params.append(region)

        if nace:
            conditions.append("nace_main LIKE ?")
            params.append(f"{nace}%")

        if legal_form:
            conditions.append("legal_form_code = ?")
            params.append(legal_form)

        if status:
            conditions.append("status = ?")
            params.append(status)

        if city:
            conditions.append("city = ?")
            params.append(city)

        where = " AND ".join(conditions) if conditions else "1=1"

        # Count
        total = conn.execute(
            f"SELECT COUNT(*) FROM companies WHERE {where}", params
        ).fetchone()[0]

        # Validate sort
        allowed_sorts = {
            "name", "city", "region", "nace_main",
            "legal_form_code", "start_date", "enterprise_number",
        }
        if sort not in allowed_sorts:
            sort = "name"
        order_dir = "DESC" if order.lower() == "desc" else "ASC"

        # Fetch page
        offset = (page - 1) * per_page
        rows = conn.execute(
            f"""SELECT * FROM companies
                WHERE {where}
                ORDER BY {sort} {order_dir}
                LIMIT ? OFFSET ?""",
            params + [per_page, offset],
        ).fetchall()

        return {
            "companies": [dict(r) for r in rows],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": max(1, (total + per_page - 1) // per_page),
        }


@app.get("/api/radar/companies/{enterprise_number}")
def get_company(enterprise_number: str):
    """Get a single company by enterprise number."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM companies WHERE enterprise_number = ?",
            (enterprise_number,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Company not found")
        return dict(row)


@app.get("/api/radar/filters")
def get_filters():
    """Get available filter values with counts."""
    with get_db() as conn:
        regions = conn.execute("""
            SELECT region as value, region as label, COUNT(*) as count
            FROM companies WHERE region IS NOT NULL AND region != ''
            GROUP BY region ORDER BY count DESC
        """).fetchall()

        # Group NACE by 2-digit prefix
        nace_groups = conn.execute("""
            SELECT SUBSTR(nace_main, 1, 2) as code, COUNT(*) as count
            FROM companies WHERE nace_main IS NOT NULL
            GROUP BY SUBSTR(nace_main, 1, 2)
            ORDER BY count DESC
        """).fetchall()
        nace_codes = [
            {
                "value": r["code"],
                "label": f"{r['code']} — {NACE_SECTORS.get(r['code'], 'Other')}",
                "count": r["count"],
            }
            for r in nace_groups
        ]

        legal_forms = conn.execute("""
            SELECT legal_form_code as value, legal_form as label, COUNT(*) as count
            FROM companies WHERE legal_form_code IS NOT NULL
            GROUP BY legal_form_code ORDER BY count DESC
        """).fetchall()

        cities = conn.execute("""
            SELECT city as value, COUNT(*) as count
            FROM companies WHERE city IS NOT NULL AND city != ''
            GROUP BY city ORDER BY count DESC
            LIMIT 30
        """).fetchall()

        return {
            "regions": [dict(r) for r in regions],
            "nace_codes": nace_codes,
            "legal_forms": [dict(r) for r in legal_forms],
            "cities": [dict(r) for r in cities],
        }


@app.get("/api/radar/stats")
def get_stats():
    """Dashboard statistics."""
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
        active = conn.execute(
            "SELECT COUNT(*) FROM companies WHERE status = 'active'"
        ).fetchone()[0]

        by_region = dict(
            conn.execute("""
                SELECT region, COUNT(*) FROM companies
                WHERE region IS NOT NULL GROUP BY region
            """).fetchall()
        )

        by_legal = dict(
            conn.execute("""
                SELECT legal_form_code, COUNT(*) FROM companies
                WHERE legal_form_code IS NOT NULL GROUP BY legal_form_code
            """).fetchall()
        )

        return {
            "total_companies": total,
            "active_companies": active,
            "by_region": by_region,
            "by_legal_form": by_legal,
        }


# ── Serve built React app in production ──────────────────────────────────────
_dist = Path(__file__).parent.parent / "web" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="static")
