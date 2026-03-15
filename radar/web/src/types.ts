// ── Company ──────────────────────────────────────────────────────────────────

export interface Company {
  enterprise_number: string
  name: string
  legal_form: string | null
  legal_form_code: string | null
  street: string | null
  house_number: string | null
  postal_code: string | null
  city: string | null
  region: string | null
  status: string
  start_date: string | null
  nace_main: string | null
  nace_main_description: string | null
  employee_class: string | null
  phone: string | null
  email: string | null
  website: string | null
  // Pipeline status (from company detail endpoint)
  deal?: Deal | null
  // Financial fields (present when from screener endpoint)
  fiscal_year?: number | null
  revenue?: number | null
  ebitda?: number | null
  net_income?: number | null
  total_assets?: number | null
  total_equity?: number | null
  total_debt?: number | null
  fin_employees?: number | null
  ebitda_margin?: number | null
}

export interface CompanyListResponse {
  companies: Company[]
  total: number
  page: number
  per_page: number
  total_pages: number
}

// ── Filters ─────────────────────────────────────────────────────────────────

export interface FilterOption {
  value: string
  label: string
  count: number
}

export interface FilterOptions {
  regions: FilterOption[]
  nace_codes: FilterOption[]
  legal_forms: FilterOption[]
  cities: { value: string; count: number }[]
}

export interface Stats {
  total_companies: number
  active_companies: number
  by_region: Record<string, number>
  by_legal_form: Record<string, number>
}

export interface CompanyFilters {
  region: string
  nace: string
  legal_form: string
  status: string
}

export interface FinancialFilters {
  revenue_min: string
  revenue_max: string
  ebitda_min: string
  ebitda_max: string
  assets_min: string
  assets_max: string
  margin_min: string
  margin_max: string
}

export interface SortState {
  field: string
  order: 'asc' | 'desc'
}

// ── Financials ──────────────────────────────────────────────────────────────

export interface FinancialRecord {
  fiscal_year: number
  revenue: number | null
  cost_of_goods_sold: number | null
  gross_profit: number | null
  ebitda: number | null
  ebit: number | null
  net_income: number | null
  total_assets: number | null
  total_equity: number | null
  total_debt: number | null
  cash: number | null
  current_assets: number | null
  current_liabilities: number | null
  employees: number | null
  filing_date: string | null
  source: string | null
}

// ── Pipeline / CRM ──────────────────────────────────────────────────────────

export interface Deal {
  id: number
  enterprise_number: string
  stage: string
  priority: string
  assigned_to: string | null
  deal_value: number | null
  created_at?: string
  updated_at?: string
  // Joined company fields (from pipeline endpoint)
  name?: string
  nace_main?: string | null
  nace_main_description?: string | null
  region?: string | null
  city?: string | null
  legal_form_code?: string | null
  employee_class?: string | null
}

export interface DealNote {
  id: number
  deal_id: number
  content: string
  author: string
  created_at: string
}

export interface Contact {
  id: number
  enterprise_number: string
  name: string
  role: string | null
  email: string | null
  phone: string | null
  notes: string | null
  created_at: string
}

export const PIPELINE_STAGES = [
  { id: 'prospect', label: 'Prospect', color: 'slate' },
  { id: 'contacted', label: 'Contacted', color: 'blue' },
  { id: 'nda', label: 'NDA', color: 'purple' },
  { id: 'mandate', label: 'Mandate', color: 'amber' },
  { id: 'due_diligence', label: 'Due Diligence', color: 'cyan' },
  { id: 'closed_won', label: 'Closed Won', color: 'emerald' },
  { id: 'closed_lost', label: 'Closed Lost', color: 'red' },
] as const
