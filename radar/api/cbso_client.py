"""
NBB CBSO API client for retrieving Belgian annual accounts.

Register for an API key at: https://developer.cbso.nbb.be
Set environment variable: CBSO_API_KEY=your_key_here

When no API key is configured, the app falls back to locally seeded data.
"""

import os
import uuid
from typing import Optional

import httpx

CBSO_BASE_URL = "https://ws.cbso.nbb.be"
CBSO_API_KEY = os.environ.get("CBSO_API_KEY", "")


def is_configured() -> bool:
    """Check if a real CBSO API key is configured."""
    return bool(CBSO_API_KEY)


def get_references(enterprise_number: str, tax_year: Optional[int] = None) -> dict:
    """
    Get filing references for a legal entity.

    Args:
        enterprise_number: Belgian enterprise number (digits only, no dots)
        tax_year: Optional fiscal year filter

    Returns:
        JSON response with filing references
    """
    if not CBSO_API_KEY:
        return {"error": "CBSO API key not configured", "references": []}

    clean_num = enterprise_number.replace(".", "")
    url = f"{CBSO_BASE_URL}/authentic/legalEntity/{clean_num}/references"

    params = {}
    if tax_year:
        params["taxYear"] = str(tax_year)

    headers = {
        "NBB-CBSO-Subscription-Key": CBSO_API_KEY,
        "X-Request-Id": str(uuid.uuid4()),
        "Accept": "application/json",
    }

    try:
        resp = httpx.get(url, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPError as e:
        return {"error": str(e), "references": []}


def get_filing_xbrl(reference: str) -> Optional[bytes]:
    """
    Retrieve the XBRL file for a specific filing reference.

    Args:
        reference: Filing reference string from get_references()

    Returns:
        XBRL file content as bytes, or None on failure
    """
    if not CBSO_API_KEY:
        return None

    url = f"{CBSO_BASE_URL}/authentic/filing/{reference}/xbrl"

    headers = {
        "NBB-CBSO-Subscription-Key": CBSO_API_KEY,
        "X-Request-Id": str(uuid.uuid4()),
        "Accept": "application/xml",
    }

    try:
        resp = httpx.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        return resp.content
    except httpx.HTTPError:
        return None


def get_filing_pdf(reference: str) -> Optional[bytes]:
    """
    Retrieve the PDF for a specific filing reference.

    Args:
        reference: Filing reference string from get_references()

    Returns:
        PDF file content as bytes, or None on failure
    """
    if not CBSO_API_KEY:
        return None

    url = f"{CBSO_BASE_URL}/authentic/filing/{reference}/pdf"

    headers = {
        "NBB-CBSO-Subscription-Key": CBSO_API_KEY,
        "X-Request-Id": str(uuid.uuid4()),
        "Accept": "application/pdf",
    }

    try:
        resp = httpx.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        return resp.content
    except httpx.HTTPError:
        return None
