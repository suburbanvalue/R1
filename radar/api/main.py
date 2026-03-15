"""
Project Radar — FastAPI backend

Company screening and CRM API for Belgian M&A advisory.
Backed by SQLite, designed to work with CBE Open Data and NBB CBSO.

Run:
    pip install -r requirements.txt
    python seed.py
    uvicorn main:app --port 8001 --reload
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel

from database import get_db, init_db

app = FastAPI(title="Project Radar API", version="0.2.0")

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

PIPELINE_STAGES = [
    "prospect", "contacted", "nda", "mandate",
    "due_diligence", "closed_won", "closed_lost",
]


# ── Pydantic request models ─────────────────────────────────────────────────

class CreateDeal(BaseModel):
    enterprise_number: str
    stage: str = "prospect"
    priority: str = "medium"
    deal_value: Optional[float] = None
    assigned_to: Optional[str] = None

class UpdateDeal(BaseModel):
    stage: Optional[str] = None
    priority: Optional[str] = None
    deal_value: Optional[float] = None
    assigned_to: Optional[str] = None

class CreateNote(BaseModel):
    content: str
    author: str = "user"

class CreateContact(BaseModel):
    name: str
    role: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None


@app.on_event("startup")
def startup():
    init_db()


# ── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/radar/health")
def health():
    return {"status": "ok"}


# ── Companies (Phase 1) ─────────────────────────────────────────────────────

def _build_company_where(q: str, region: str, nace: str, legal_form: str,
                         status: str, city: str) -> tuple[str, list]:
    conditions: list[str] = []
    params: list = []

    if q:
        clean_q = q.strip()
        if re.match(r"^[\d.]+$", clean_q):
            conditions.append("c.enterprise_number LIKE ?")
            params.append(f"%{clean_q.replace('.', '')}%")
        else:
            conditions.append("c.name LIKE ?")
            params.append(f"%{clean_q}%")

    if region:
        conditions.append("c.region = ?")
        params.append(region)
    if nace:
        conditions.append("c.nace_main LIKE ?")
        params.append(f"{nace}%")
    if legal_form:
        conditions.append("c.legal_form_code = ?")
        params.append(legal_form)
    if status:
        conditions.append("c.status = ?")
        params.append(status)
    if city:
        conditions.append("c.city = ?")
        params.append(city)

    where = " AND ".join(conditions) if conditions else "1=1"
    return where, params


@app.get("/api/radar/companies")
def list_companies(
    q: str = "", region: str = "", nace: str = "", legal_form: str = "",
    status: str = "", city: str = "", sort: str = "name", order: str = "asc",
    page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=200),
):
    with get_db() as conn:
        where, params = _build_company_where(q, region, nace, legal_form, status, city)

        # Use "c." prefix for the table alias
        where_c = where.replace("c.", "")
        total = conn.execute(
            f"SELECT COUNT(*) FROM companies WHERE {where_c}", params
        ).fetchone()[0]

        allowed_sorts = {
            "name", "city", "region", "nace_main",
            "legal_form_code", "start_date", "enterprise_number",
        }
        if sort not in allowed_sorts:
            sort = "name"
        order_dir = "DESC" if order.lower() == "desc" else "ASC"

        offset = (page - 1) * per_page
        rows = conn.execute(
            f"""SELECT * FROM companies
                WHERE {where_c}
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
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM companies WHERE enterprise_number = ?",
            (enterprise_number,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Company not found")

        company = dict(row)

        # Include pipeline status if exists
        deal = conn.execute(
            "SELECT id, stage, priority, deal_value, assigned_to FROM pipeline_deals WHERE enterprise_number = ?",
            (enterprise_number,),
        ).fetchone()
        company["deal"] = dict(deal) if deal else None

        return company


# ── Filters ──────────────────────────────────────────────────────────────────

@app.get("/api/radar/filters")
def get_filters():
    with get_db() as conn:
        regions = conn.execute("""
            SELECT region as value, region as label, COUNT(*) as count
            FROM companies WHERE region IS NOT NULL AND region != ''
            GROUP BY region ORDER BY count DESC
        """).fetchall()

        nace_groups = conn.execute("""
            SELECT SUBSTR(nace_main, 1, 2) as code, COUNT(*) as count
            FROM companies WHERE nace_main IS NOT NULL
            GROUP BY SUBSTR(nace_main, 1, 2) ORDER BY count DESC
        """).fetchall()
        nace_codes = [
            {"value": r["code"],
             "label": f"{r['code']} — {NACE_SECTORS.get(r['code'], 'Other')}",
             "count": r["count"]}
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
            GROUP BY city ORDER BY count DESC LIMIT 30
        """).fetchall()

        return {
            "regions": [dict(r) for r in regions],
            "nace_codes": nace_codes,
            "legal_forms": [dict(r) for r in legal_forms],
            "cities": [dict(r) for r in cities],
        }


@app.get("/api/radar/stats")
def get_stats():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
        active = conn.execute("SELECT COUNT(*) FROM companies WHERE status = 'active'").fetchone()[0]
        by_region = dict(conn.execute(
            "SELECT region, COUNT(*) FROM companies WHERE region IS NOT NULL GROUP BY region"
        ).fetchall())
        by_legal = dict(conn.execute(
            "SELECT legal_form_code, COUNT(*) FROM companies WHERE legal_form_code IS NOT NULL GROUP BY legal_form_code"
        ).fetchall())
        return {
            "total_companies": total,
            "active_companies": active,
            "by_region": by_region,
            "by_legal_form": by_legal,
        }


# ── Phase 2: Financial data ─────────────────────────────────────────────────

@app.get("/api/radar/companies/{enterprise_number}/financials")
def get_financials(enterprise_number: str):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT fiscal_year, revenue, cost_of_goods_sold, gross_profit,
                      ebitda, ebit, net_income, total_assets, total_equity,
                      total_debt, cash, current_assets, current_liabilities,
                      employees, filing_date, source
               FROM financial_data
               WHERE enterprise_number = ?
               ORDER BY fiscal_year DESC""",
            (enterprise_number,),
        ).fetchall()
        return {"financials": [dict(r) for r in rows]}


# ── Phase 3: Screener with financial filters ─────────────────────────────────

@app.get("/api/radar/screener")
def screener(
    # Company filters
    q: str = "", region: str = "", nace: str = "", legal_form: str = "",
    status: str = "active", city: str = "",
    # Financial filters (0 = no filter)
    revenue_min: float = 0, revenue_max: float = 0,
    ebitda_min: float = 0, ebitda_max: float = 0,
    assets_min: float = 0, assets_max: float = 0,
    margin_min: float = 0, margin_max: float = 0,
    employees_min: int = 0, employees_max: int = 0,
    # Pagination & sort
    sort: str = "name", order: str = "asc",
    page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=200),
):
    """Screen companies with both company and financial criteria."""
    with get_db() as conn:
        where, params = _build_company_where(q, region, nace, legal_form, status, city)

        # Financial conditions
        fin_conditions: list[str] = []
        fin_params: list = []

        if revenue_min > 0:
            fin_conditions.append("f.revenue >= ?")
            fin_params.append(revenue_min)
        if revenue_max > 0:
            fin_conditions.append("f.revenue <= ?")
            fin_params.append(revenue_max)
        if ebitda_min > 0:
            fin_conditions.append("f.ebitda >= ?")
            fin_params.append(ebitda_min)
        if ebitda_max > 0:
            fin_conditions.append("f.ebitda <= ?")
            fin_params.append(ebitda_max)
        if assets_min > 0:
            fin_conditions.append("f.total_assets >= ?")
            fin_params.append(assets_min)
        if assets_max > 0:
            fin_conditions.append("f.total_assets <= ?")
            fin_params.append(assets_max)
        if margin_min > 0:
            fin_conditions.append("(f.ebitda / NULLIF(f.revenue, 0) * 100) >= ?")
            fin_params.append(margin_min)
        if margin_max > 0:
            fin_conditions.append("(f.ebitda / NULLIF(f.revenue, 0) * 100) <= ?")
            fin_params.append(margin_max)
        if employees_min > 0:
            fin_conditions.append("f.employees >= ?")
            fin_params.append(employees_min)
        if employees_max > 0:
            fin_conditions.append("f.employees <= ?")
            fin_params.append(employees_max)

        fin_where = " AND ".join(fin_conditions) if fin_conditions else "1=1"
        all_params = params + fin_params

        # Build query with latest financial year
        base_query = f"""
            FROM companies c
            LEFT JOIN financial_data f ON c.enterprise_number = f.enterprise_number
              AND f.fiscal_year = (
                SELECT MAX(f2.fiscal_year) FROM financial_data f2
                WHERE f2.enterprise_number = c.enterprise_number
              )
            WHERE {where} AND {fin_where}
        """

        total = conn.execute(f"SELECT COUNT(*) {base_query}", all_params).fetchone()[0]

        # Sort — allow financial columns
        allowed_sorts = {
            "name", "city", "region", "nace_main", "legal_form_code",
            "start_date", "enterprise_number",
            "revenue", "ebitda", "total_assets", "total_equity", "ebitda_margin",
        }
        if sort not in allowed_sorts:
            sort = "name"

        # Map sort to qualified column
        sort_col = sort
        if sort in ("revenue", "ebitda", "total_assets", "total_equity"):
            sort_col = f"f.{sort}"
        elif sort == "ebitda_margin":
            sort_col = "(f.ebitda / NULLIF(f.revenue, 0))"
        elif sort not in ("name",):
            sort_col = f"c.{sort}"
        else:
            sort_col = f"c.{sort}"

        order_dir = "DESC" if order.lower() == "desc" else "ASC"
        offset = (page - 1) * per_page

        rows = conn.execute(
            f"""SELECT c.*,
                       f.fiscal_year, f.revenue, f.ebitda, f.net_income,
                       f.total_assets, f.total_equity, f.total_debt,
                       f.employees as fin_employees,
                       CASE WHEN f.revenue > 0
                            THEN ROUND(f.ebitda / f.revenue * 100, 1)
                            ELSE NULL END as ebitda_margin
                {base_query}
                ORDER BY {sort_col} {order_dir} NULLS LAST
                LIMIT ? OFFSET ?""",
            all_params + [per_page, offset],
        ).fetchall()

        return {
            "companies": [dict(r) for r in rows],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": max(1, (total + per_page - 1) // per_page),
        }


# ── Phase 4: Pipeline CRM ───────────────────────────────────────────────────

@app.get("/api/radar/pipeline")
def list_pipeline():
    """Get all pipeline deals with company info, grouped by stage."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT p.*, c.name, c.nace_main, c.nace_main_description,
                   c.region, c.city, c.legal_form_code, c.employee_class
            FROM pipeline_deals p
            JOIN companies c ON p.enterprise_number = c.enterprise_number
            ORDER BY p.updated_at DESC
        """).fetchall()

        deals = [dict(r) for r in rows]

        # Group by stage
        by_stage: dict[str, list] = {s: [] for s in PIPELINE_STAGES}
        for d in deals:
            stage = d["stage"]
            if stage in by_stage:
                by_stage[stage].append(d)

        return {"deals": deals, "by_stage": by_stage}


@app.get("/api/radar/pipeline/stats")
def pipeline_stats():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT stage, COUNT(*) as count,
                   COALESCE(SUM(deal_value), 0) as total_value
            FROM pipeline_deals GROUP BY stage
        """).fetchall()
        return {"stages": [dict(r) for r in rows]}


@app.post("/api/radar/pipeline")
def create_deal(deal: CreateDeal):
    with get_db() as conn:
        # Verify company exists
        company = conn.execute(
            "SELECT enterprise_number FROM companies WHERE enterprise_number = ?",
            (deal.enterprise_number,),
        ).fetchone()
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        # Check not already in pipeline
        existing = conn.execute(
            "SELECT id FROM pipeline_deals WHERE enterprise_number = ?",
            (deal.enterprise_number,),
        ).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="Company already in pipeline")

        if deal.stage not in PIPELINE_STAGES:
            raise HTTPException(status_code=400, detail=f"Invalid stage. Must be one of: {PIPELINE_STAGES}")

        conn.execute(
            """INSERT INTO pipeline_deals (enterprise_number, stage, priority, deal_value, assigned_to)
               VALUES (?, ?, ?, ?, ?)""",
            (deal.enterprise_number, deal.stage, deal.priority, deal.deal_value, deal.assigned_to),
        )
        row = conn.execute(
            "SELECT * FROM pipeline_deals WHERE enterprise_number = ?",
            (deal.enterprise_number,),
        ).fetchone()
        return dict(row)


@app.put("/api/radar/pipeline/{deal_id}")
def update_deal(deal_id: int, update: UpdateDeal):
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM pipeline_deals WHERE id = ?", (deal_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Deal not found")

        updates: list[str] = []
        params: list = []

        if update.stage is not None:
            if update.stage not in PIPELINE_STAGES:
                raise HTTPException(status_code=400, detail=f"Invalid stage")
            updates.append("stage = ?")
            params.append(update.stage)
        if update.priority is not None:
            updates.append("priority = ?")
            params.append(update.priority)
        if update.deal_value is not None:
            updates.append("deal_value = ?")
            params.append(update.deal_value)
        if update.assigned_to is not None:
            updates.append("assigned_to = ?")
            params.append(update.assigned_to)

        if updates:
            updates.append("updated_at = ?")
            params.append(datetime.utcnow().isoformat())
            params.append(deal_id)
            conn.execute(
                f"UPDATE pipeline_deals SET {', '.join(updates)} WHERE id = ?",
                params,
            )

        row = conn.execute("SELECT * FROM pipeline_deals WHERE id = ?", (deal_id,)).fetchone()
        return dict(row)


@app.delete("/api/radar/pipeline/{deal_id}")
def delete_deal(deal_id: int):
    with get_db() as conn:
        existing = conn.execute("SELECT id FROM pipeline_deals WHERE id = ?", (deal_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Deal not found")
        conn.execute("DELETE FROM pipeline_deals WHERE id = ?", (deal_id,))
        return {"deleted": True}


# ── Notes ────────────────────────────────────────────────────────────────────

@app.get("/api/radar/pipeline/{deal_id}/notes")
def get_notes(deal_id: int):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM deal_notes WHERE deal_id = ? ORDER BY created_at DESC",
            (deal_id,),
        ).fetchall()
        return {"notes": [dict(r) for r in rows]}


@app.post("/api/radar/pipeline/{deal_id}/notes")
def add_note(deal_id: int, note: CreateNote):
    with get_db() as conn:
        existing = conn.execute("SELECT id FROM pipeline_deals WHERE id = ?", (deal_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Deal not found")

        conn.execute(
            "INSERT INTO deal_notes (deal_id, content, author) VALUES (?, ?, ?)",
            (deal_id, note.content, note.author),
        )
        row = conn.execute(
            "SELECT * FROM deal_notes WHERE deal_id = ? ORDER BY id DESC LIMIT 1",
            (deal_id,),
        ).fetchone()
        return dict(row)


# ── Contacts ─────────────────────────────────────────────────────────────────

@app.get("/api/radar/companies/{enterprise_number}/contacts")
def get_contacts(enterprise_number: str):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM contacts WHERE enterprise_number = ? ORDER BY created_at DESC",
            (enterprise_number,),
        ).fetchall()
        return {"contacts": [dict(r) for r in rows]}


@app.post("/api/radar/companies/{enterprise_number}/contacts")
def add_contact(enterprise_number: str, contact: CreateContact):
    with get_db() as conn:
        company = conn.execute(
            "SELECT enterprise_number FROM companies WHERE enterprise_number = ?",
            (enterprise_number,),
        ).fetchone()
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        conn.execute(
            "INSERT INTO contacts (enterprise_number, name, role, email, phone, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (enterprise_number, contact.name, contact.role, contact.email, contact.phone, contact.notes),
        )
        row = conn.execute(
            "SELECT * FROM contacts WHERE enterprise_number = ? ORDER BY id DESC LIMIT 1",
            (enterprise_number,),
        ).fetchone()
        return dict(row)


@app.delete("/api/radar/contacts/{contact_id}")
def delete_contact(contact_id: int):
    with get_db() as conn:
        existing = conn.execute("SELECT id FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Contact not found")
        conn.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
        return {"deleted": True}


# ── Serve built React app in production ──────────────────────────────────────
_dist = Path(__file__).parent.parent / "web" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="static")
