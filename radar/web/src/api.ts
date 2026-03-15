import type {
  CompanyListResponse, Company, FilterOptions, Stats,
  FinancialRecord, Deal, DealNote, Contact,
} from './types'

const BASE = '/api/radar'

// ── Helpers ─────────────────────────────────────────────────────────────────

function toParams(obj: Record<string, string | number | undefined>): string {
  const sp = new URLSearchParams()
  for (const [k, v] of Object.entries(obj)) {
    if (v !== undefined && v !== '' && v !== 0) sp.set(k, String(v))
  }
  return sp.toString()
}

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

// ── Companies ───────────────────────────────────────────────────────────────

interface ListParams {
  q?: string; region?: string; nace?: string; legal_form?: string
  status?: string; sort?: string; order?: string; page?: number; per_page?: number
}

export async function fetchCompanies(params: ListParams): Promise<CompanyListResponse> {
  return json(await fetch(`${BASE}/companies?${toParams(params as Record<string, string | number | undefined>)}`))
}

export async function fetchCompany(id: string): Promise<Company> {
  return json(await fetch(`${BASE}/companies/${encodeURIComponent(id)}`))
}

export async function fetchFilters(): Promise<FilterOptions> {
  return json(await fetch(`${BASE}/filters`))
}

export async function fetchStats(): Promise<Stats> {
  return json(await fetch(`${BASE}/stats`))
}

// ── Screener (Phase 3) ──────────────────────────────────────────────────────

interface ScreenerParams extends ListParams {
  revenue_min?: number; revenue_max?: number
  ebitda_min?: number; ebitda_max?: number
  assets_min?: number; assets_max?: number
  margin_min?: number; margin_max?: number
  employees_min?: number; employees_max?: number
}

export async function fetchScreener(params: ScreenerParams): Promise<CompanyListResponse> {
  return json(await fetch(`${BASE}/screener?${toParams(params as Record<string, string | number | undefined>)}`))
}

// ── Financials (Phase 2) ────────────────────────────────────────────────────

export async function fetchFinancials(id: string): Promise<{ financials: FinancialRecord[] }> {
  return json(await fetch(`${BASE}/companies/${encodeURIComponent(id)}/financials`))
}

// ── Pipeline (Phase 4) ──────────────────────────────────────────────────────

interface PipelineResponse {
  deals: Deal[]
  by_stage: Record<string, Deal[]>
}

export async function fetchPipeline(): Promise<PipelineResponse> {
  return json(await fetch(`${BASE}/pipeline`))
}

export async function fetchPipelineStats(): Promise<{ stages: { stage: string; count: number; total_value: number }[] }> {
  return json(await fetch(`${BASE}/pipeline/stats`))
}

export async function createDeal(data: {
  enterprise_number: string; stage?: string; priority?: string
  deal_value?: number; assigned_to?: string
}): Promise<Deal> {
  return json(await fetch(`${BASE}/pipeline`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }))
}

export async function updateDeal(dealId: number, data: {
  stage?: string; priority?: string; deal_value?: number; assigned_to?: string
}): Promise<Deal> {
  return json(await fetch(`${BASE}/pipeline/${dealId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }))
}

export async function deleteDeal(dealId: number): Promise<void> {
  const res = await fetch(`${BASE}/pipeline/${dealId}`, { method: 'DELETE' })
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
}

// ── Notes ───────────────────────────────────────────────────────────────────

export async function fetchNotes(dealId: number): Promise<{ notes: DealNote[] }> {
  return json(await fetch(`${BASE}/pipeline/${dealId}/notes`))
}

export async function addNote(dealId: number, content: string, author: string = 'user'): Promise<DealNote> {
  return json(await fetch(`${BASE}/pipeline/${dealId}/notes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content, author }),
  }))
}

// ── Contacts ────────────────────────────────────────────────────────────────

export async function fetchContacts(enterpriseNumber: string): Promise<{ contacts: Contact[] }> {
  return json(await fetch(`${BASE}/companies/${encodeURIComponent(enterpriseNumber)}/contacts`))
}

export async function addContact(enterpriseNumber: string, data: {
  name: string; role?: string; email?: string; phone?: string; notes?: string
}): Promise<Contact> {
  return json(await fetch(`${BASE}/companies/${encodeURIComponent(enterpriseNumber)}/contacts`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }))
}

export async function deleteContact(contactId: number): Promise<void> {
  const res = await fetch(`${BASE}/contacts/${contactId}`, { method: 'DELETE' })
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
}
