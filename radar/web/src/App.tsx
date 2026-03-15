import { useState, useEffect, useCallback } from 'react'
import { useQuery, useQueryClient, useMutation } from '@tanstack/react-query'
import {
  fetchScreener, fetchCompany, fetchFilters, fetchStats, fetchFinancials,
  fetchContacts, fetchPipeline, createDeal, updateDeal,
} from './api'
import CompanyTable from './components/CompanyTable'
import CompanyDetail from './components/CompanyDetail'
import Pagination from './components/Pagination'
import ScreenerFilters from './components/ScreenerFilters'
import PipelineBoard from './components/PipelineBoard'
import type { CompanyFilters, FinancialFilters, SortState } from './types'

const PER_PAGE = 50
type Tab = 'screener' | 'pipeline'

export default function App() {
  const queryClient = useQueryClient()
  const [tab, setTab] = useState<Tab>('screener')
  const [search, setSearch] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [filters, setFilters] = useState<CompanyFilters>({
    region: '', nace: '', legal_form: '', status: 'active',
  })
  const [finFilters, setFinFilters] = useState<FinancialFilters>({
    revenue_min: '', revenue_max: '', ebitda_min: '', ebitda_max: '',
    assets_min: '', assets_max: '', margin_min: '', margin_max: '',
  })
  const [showFinFilters, setShowFinFilters] = useState(false)
  const [page, setPage] = useState(1)
  const [sort, setSort] = useState<SortState>({ field: 'name', order: 'asc' })
  const [selectedId, setSelectedId] = useState<string | null>(null)

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300)
    return () => clearTimeout(t)
  }, [search])

  useEffect(() => { setPage(1) }, [debouncedSearch, filters, finFilters])

  // ── Screener query ────────────────────────────────────────────────────
  const screenerQ = useQuery({
    queryKey: ['screener', debouncedSearch, filters, finFilters, page, sort],
    queryFn: () => fetchScreener({
      q: debouncedSearch,
      region: filters.region,
      nace: filters.nace,
      legal_form: filters.legal_form,
      status: filters.status,
      sort: sort.field,
      order: sort.order,
      page,
      per_page: PER_PAGE,
      revenue_min: finFilters.revenue_min ? Number(finFilters.revenue_min) : undefined,
      revenue_max: finFilters.revenue_max ? Number(finFilters.revenue_max) : undefined,
      ebitda_min: finFilters.ebitda_min ? Number(finFilters.ebitda_min) : undefined,
      ebitda_max: finFilters.ebitda_max ? Number(finFilters.ebitda_max) : undefined,
      assets_min: finFilters.assets_min ? Number(finFilters.assets_min) : undefined,
      assets_max: finFilters.assets_max ? Number(finFilters.assets_max) : undefined,
      margin_min: finFilters.margin_min ? Number(finFilters.margin_min) : undefined,
      margin_max: finFilters.margin_max ? Number(finFilters.margin_max) : undefined,
    }),
    enabled: tab === 'screener',
  })

  const filtersQ = useQuery({ queryKey: ['filters'], queryFn: fetchFilters, staleTime: 60_000 })
  const statsQ = useQuery({ queryKey: ['stats'], queryFn: fetchStats, staleTime: 60_000 })
  const pipelineQ = useQuery({ queryKey: ['pipeline'], queryFn: fetchPipeline, enabled: tab === 'pipeline' })

  const detailQ = useQuery({
    queryKey: ['company', selectedId],
    queryFn: () => fetchCompany(selectedId!),
    enabled: !!selectedId,
  })
  const financialsQ = useQuery({
    queryKey: ['financials', selectedId],
    queryFn: () => fetchFinancials(selectedId!),
    enabled: !!selectedId,
  })
  const contactsQ = useQuery({
    queryKey: ['contacts', selectedId],
    queryFn: () => fetchContacts(selectedId!),
    enabled: !!selectedId,
  })

  // ── Pipeline mutations ────────────────────────────────────────────────
  const addDealMut = useMutation({
    mutationFn: createDeal,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pipeline'] })
      queryClient.invalidateQueries({ queryKey: ['company', selectedId] })
    },
  })

  const updateDealMut = useMutation({
    mutationFn: ({ dealId, data }: { dealId: number; data: { stage?: string; priority?: string } }) =>
      updateDeal(dealId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pipeline'] })
      queryClient.invalidateQueries({ queryKey: ['company', selectedId] })
    },
  })

  const data = screenerQ.data
  const stats = statsQ.data

  const handleSort = useCallback((field: string) => {
    setSort(prev =>
      prev.field === field
        ? { field, order: prev.order === 'asc' ? 'desc' : 'asc' }
        : { field, order: 'asc' }
    )
  }, [])

  function updateFilter(key: keyof CompanyFilters, value: string) {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  const hasFinFilters = Object.values(finFilters).some(v => v !== '')

  return (
    <div className="min-h-screen bg-[#0c0c14] text-slate-300 font-mono">
      {/* ── Header ──────────────────────────────────────────────────────── */}
      <header className="sticky top-0 z-30 border-b border-slate-800 bg-[#0c0c14]/95 backdrop-blur-sm">
        <div className="max-w-[1800px] mx-auto px-4 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <span className="text-amber-400 font-bold tracking-wider text-lg">
              PROJECT RADAR
            </span>

            {/* Tab navigation */}
            <nav className="flex gap-1">
              {(['screener', 'pipeline'] as Tab[]).map(t => (
                <button
                  key={t}
                  onClick={() => setTab(t)}
                  className={`px-3 py-1 rounded text-xs font-semibold uppercase tracking-wider transition-colors ${
                    tab === t
                      ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                      : 'text-slate-500 hover:text-slate-300 border border-transparent'
                  }`}
                >
                  {t}
                </button>
              ))}
            </nav>
          </div>

          {stats && (
            <div className="flex items-center gap-4 text-xs text-slate-500">
              <span>{stats.total_companies.toLocaleString()} companies</span>
              <span className="hidden sm:inline text-emerald-600">
                {stats.active_companies.toLocaleString()} active
              </span>
              {Object.entries(stats.by_region).map(([region, count]) => (
                <span key={region} className="hidden lg:inline">
                  <span className={regionColor(region)}>{region}</span>
                  {' '}{(count as number).toLocaleString()}
                </span>
              ))}
            </div>
          )}
        </div>
      </header>

      {/* ── Screener Tab ────────────────────────────────────────────────── */}
      {tab === 'screener' && (
        <main className="max-w-[1800px] mx-auto px-4 py-4 space-y-4">
          {/* Search + Company Filters */}
          <div className="flex flex-wrap gap-3 items-center">
            <div className="relative flex-1 min-w-[200px] max-w-md">
              <input
                type="search"
                value={search}
                onChange={e => setSearch(e.target.value)}
                placeholder="Search by name or enterprise number..."
                className="w-full bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-amber-500/50 transition-colors"
              />
              {debouncedSearch && (
                <button onClick={() => setSearch('')}
                  className="absolute right-2 top-1/2 -translate-y-1/2 text-slate-600 hover:text-slate-400 text-xs">
                  Clear
                </button>
              )}
            </div>

            <select value={filters.region} onChange={e => updateFilter('region', e.target.value)}
              className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50">
              <option value="">All regions</option>
              {filtersQ.data?.regions.map(r => (
                <option key={r.value} value={r.value}>{r.label} ({r.count})</option>
              ))}
            </select>

            <select value={filters.nace} onChange={e => updateFilter('nace', e.target.value)}
              className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50">
              <option value="">All sectors</option>
              {filtersQ.data?.nace_codes.map(n => (
                <option key={n.value} value={n.value}>{n.label} ({n.count})</option>
              ))}
            </select>

            <select value={filters.legal_form} onChange={e => updateFilter('legal_form', e.target.value)}
              className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50">
              <option value="">All legal forms</option>
              {filtersQ.data?.legal_forms.map(l => (
                <option key={l.value} value={l.value}>{l.value} ({l.count})</option>
              ))}
            </select>

            <select value={filters.status} onChange={e => updateFilter('status', e.target.value)}
              className="bg-[#111118] border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-amber-500/50">
              <option value="">All statuses</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="closed">Closed</option>
            </select>

            <button
              onClick={() => setShowFinFilters(!showFinFilters)}
              className={`px-3 py-2 rounded border text-xs font-semibold uppercase tracking-wider transition-colors ${
                showFinFilters || hasFinFilters
                  ? 'border-cyan-500/40 text-cyan-400 bg-cyan-500/10'
                  : 'border-slate-800 text-slate-500 hover:text-slate-300 hover:border-slate-600'
              }`}
            >
              Financials {hasFinFilters ? '(active)' : ''}
            </button>
          </div>

          {/* Financial screener filters */}
          {showFinFilters && (
            <ScreenerFilters
              filters={finFilters}
              onChange={setFinFilters}
              onClear={() => setFinFilters({
                revenue_min: '', revenue_max: '', ebitda_min: '', ebitda_max: '',
                assets_min: '', assets_max: '', margin_min: '', margin_max: '',
              })}
            />
          )}

          {/* Results info */}
          <div className="flex items-center justify-between text-xs text-slate-600">
            <span>
              {data
                ? `${data.total.toLocaleString()} companies found`
                : screenerQ.isLoading ? 'Loading...' : 'No results'}
            </span>
            {screenerQ.isFetching && !screenerQ.isLoading && (
              <span className="text-slate-500">Updating...</span>
            )}
          </div>

          <CompanyTable
            companies={data?.companies ?? []}
            isLoading={screenerQ.isLoading}
            sort={sort}
            onSort={handleSort}
            selectedId={selectedId}
            onSelect={setSelectedId}
            showFinancials={true}
          />

          {data && data.total_pages > 1 && (
            <Pagination
              page={data.page}
              totalPages={data.total_pages}
              total={data.total}
              onPageChange={setPage}
            />
          )}
        </main>
      )}

      {/* ── Pipeline Tab ────────────────────────────────────────────────── */}
      {tab === 'pipeline' && (
        <main className="max-w-[1800px] mx-auto px-4 py-4">
          <PipelineBoard
            data={pipelineQ.data ?? null}
            isLoading={pipelineQ.isLoading}
            onSelectCompany={setSelectedId}
            onUpdateDeal={(dealId, data) => updateDealMut.mutate({ dealId, data })}
          />
        </main>
      )}

      {/* ── Detail slide-over ───────────────────────────────────────────── */}
      {selectedId && (
        <CompanyDetail
          company={detailQ.data ?? null}
          isLoading={detailQ.isLoading}
          financials={financialsQ.data?.financials ?? []}
          contacts={contactsQ.data?.contacts ?? []}
          onClose={() => setSelectedId(null)}
          onAddToPipeline={(ent, stage, priority, value) =>
            addDealMut.mutate({ enterprise_number: ent, stage, priority, deal_value: value })
          }
          onRefreshContacts={() => queryClient.invalidateQueries({ queryKey: ['contacts', selectedId] })}
        />
      )}
    </div>
  )
}

function regionColor(region: string): string {
  switch (region) {
    case 'Brussels': return 'text-blue-400'
    case 'Flanders': return 'text-amber-400'
    case 'Wallonia': return 'text-purple-400'
    default: return 'text-slate-400'
  }
}
