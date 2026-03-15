import type { CompanyListResponse, Company, FilterOptions, Stats } from './types'

const BASE = '/api/radar'

interface ListParams {
  q?: string
  region?: string
  nace?: string
  legal_form?: string
  status?: string
  sort?: string
  order?: string
  page?: number
  per_page?: number
}

export async function fetchCompanies(params: ListParams): Promise<CompanyListResponse> {
  const sp = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== '') sp.set(k, String(v))
  }
  const res = await fetch(`${BASE}/companies?${sp}`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function fetchCompany(id: string): Promise<Company> {
  const res = await fetch(`${BASE}/companies/${encodeURIComponent(id)}`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function fetchFilters(): Promise<FilterOptions> {
  const res = await fetch(`${BASE}/filters`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function fetchStats(): Promise<Stats> {
  const res = await fetch(`${BASE}/stats`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}
