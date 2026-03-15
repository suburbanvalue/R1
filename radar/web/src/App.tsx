import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { fetchCompanies, fetchCompany, fetchFilters, fetchStats } from './api'
import CompanyTable from './components/CompanyTable'
import CompanyDetail from './components/CompanyDetail'
import Pagination from './components/Pagination'
import type { CompanyFilters, SortState } from './types'

const PER_PAGE = 50

export default function App() {
  const [search, setSearch] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [filters, setFilters] = useState<CompanyFilters>({
    region: '', nace: '', legal_form: '', status: 'active',
  })
  const [page, setPage] = useState(1)
  const [sort, setSort] = useState<SortState>({ field: 'name', order: 'asc' })
  const [selectedId, setSelectedId] = useState<string | null>(null)

  // Debounce search input
  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300)
    return () => clearTimeout(t)
  }, [search])

  // Reset to page 1 when filters change
  useEffect(() => { setPage(1) }, [debouncedSearch, filters])

  // ── Queries ─────────────────────────────────────────────────────────────
  const companiesQ = useQuery({
    queryKey: ['companies', debouncedSearch, filters, page, sort],
    queryFn: () => fetchCompanies({
      q: debouncedSearch,
      region: filters.region,
      nace: filters.nace,
      legal_form: filters.legal_form,
      status: filters.status,
      sort: sort.field,
      order: sort.order,
      page,
      per_page: PER_PAGE,
    }),
  })

  const filtersQ = useQuery({
    queryKey: ['filters'],
    queryFn: fetchFilters,
    staleTime: 60_000,
  })

  const statsQ = useQuery({
    queryKey: ['stats'],
    queryFn: fetchStats,
    staleTime: 60_000,
  })

  const detailQ = useQuery({
    queryKey: ['company', selectedId],
    queryFn: () => fetchCompany(selectedId!),
    enabled: !!selectedId,
  })

  const data = companiesQ.data
  const filterOpts = filtersQ.data
  const stats = statsQ.data

  function handleSort(field: string) {
    setSort(prev =>
      prev.field === field
        ? { field, order: prev.order === 'asc' ? 'desc' : 'asc' }
        : { field, order: 'asc' }
    )
  }

  function updateFilter(key: keyof CompanyFilters, value: string) {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  return (
    <div className="min-h-screen bg-[#0c0c14] text-slate-300 font-mono">
      {/* ── Header ──────────────────────────────────────────────────────── */}
      <header className="sticky top-0 z-30 border-b border-slate-800 bg-[#0c0c14]/95 backdrop-blur-sm">
        <div className="max-w-[1800px] mx-auto px-4 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-amber-400 font-bold tracking-wider text-lg">
              PROJECT RADAR
            </span>
            <span className="text-slate-600 text-xs hidden sm:inline">
              Belgian M&A Company Screener
            </span>
          </div>
          {stats && (
            <div className="flex items-center gap-4 text-xs text-slate-500">
              <span>{stats.total_companies.toLocaleString()} companies</span>
              <span className="hidden sm:inline text-emerald-600">
                {stats.active_companies.toLocaleString()} active
              </span>
              {Object.entries(stats.by_region).map(([region, count]) => (
                <span key={region} className="hidden md:inline">
                  <span className={regionColorClass(region)}>{region}</span>
                  {' '}{(count as number).toLocaleString()}
                </span>
              ))}
            </div>
          )}
        </div>
      </header>

      <main className="max-w-[1800px] mx-auto px-4 py-4 space-y-4">
        {/* ── Search + Filters ──────────────────────────────────────────── */}
        <div className="flex flex-wrap gap-3 items-center">
          {/* Search */}
          <div className="relative flex-1 min-w-[200px] max-w-md">
            <input
              type="search"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search by name or enterprise number..."
              className="w-full bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-amber-500/50 transition-colors"
            />
            {debouncedSearch && (
              <button
                onClick={() => setSearch('')}
                className="absolute right-2 top-1/2 -translate-y-1/2 text-slate-600 hover:text-slate-400 text-xs"
              >
                Clear
              </button>
            )}
          </div>

          {/* Region filter */}
          <select
            value={filters.region}
            onChange={e => updateFilter('region', e.target.value)}
            className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50"
          >
            <option value="">All regions</option>
            {filterOpts?.regions.map(r => (
              <option key={r.value} value={r.value}>
                {r.label} ({r.count})
              </option>
            ))}
          </select>

          {/* NACE filter */}
          <select
            value={filters.nace}
            onChange={e => updateFilter('nace', e.target.value)}
            className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50"
          >
            <option value="">All sectors</option>
            {filterOpts?.nace_codes.map(n => (
              <option key={n.value} value={n.value}>
                {n.label} ({n.count})
              </option>
            ))}
          </select>

          {/* Legal form filter */}
          <select
            value={filters.legal_form}
            onChange={e => updateFilter('legal_form', e.target.value)}
            className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50"
          >
            <option value="">All legal forms</option>
            {filterOpts?.legal_forms.map(l => (
              <option key={l.value} value={l.value}>
                {l.value} ({l.count})
              </option>
            ))}
          </select>

          {/* Status filter */}
          <select
            value={filters.status}
            onChange={e => updateFilter('status', e.target.value)}
            className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50"
          >
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
            <option value="closed">Closed</option>
          </select>
        </div>

        {/* ── Results info ──────────────────────────────────────────────── */}
        <div className="flex items-center justify-between text-xs text-slate-600">
          <span>
            {data
              ? `${data.total.toLocaleString()} companies found`
              : companiesQ.isLoading
                ? 'Loading...'
                : 'No results'}
          </span>
          {companiesQ.isFetching && !companiesQ.isLoading && (
            <span className="text-slate-500">Updating...</span>
          )}
        </div>

        {/* ── Company table ─────────────────────────────────────────────── */}
        <CompanyTable
          companies={data?.companies ?? []}
          isLoading={companiesQ.isLoading}
          sort={sort}
          onSort={handleSort}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />

        {/* ── Pagination ────────────────────────────────────────────────── */}
        {data && data.total_pages > 1 && (
          <Pagination
            page={data.page}
            totalPages={data.total_pages}
            total={data.total}
            onPageChange={setPage}
          />
        )}
      </main>

      {/* ── Detail slide-over ───────────────────────────────────────────── */}
      {selectedId && (
        <CompanyDetail
          company={detailQ.data ?? null}
          isLoading={detailQ.isLoading}
          onClose={() => setSelectedId(null)}
        />
      )}
    </div>
  )
}

function regionColorClass(region: string): string {
  switch (region) {
    case 'Brussels': return 'text-blue-400'
    case 'Flanders': return 'text-amber-400'
    case 'Wallonia': return 'text-purple-400'
    default: return 'text-slate-400'
  }
}
