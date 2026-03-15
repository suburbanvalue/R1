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
}

export interface CompanyListResponse {
  companies: Company[]
  total: number
  page: number
  per_page: number
  total_pages: number
}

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

export interface SortState {
  field: string
  order: 'asc' | 'desc'
}
