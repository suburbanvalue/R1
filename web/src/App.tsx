import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import Header from './components/Header'
import SectionTable from './components/SectionTable'
import { GROUPS } from './universe'
import type { MarketDataResponse } from './types'

const REFRESH_MS = 5 * 60 * 1000 // 5 minutes

async function fetchReturns(): Promise<MarketDataResponse> {
  const res = await fetch('/api/returns')
  if (!res.ok) throw new Error(`HTTP ${res.status} — ${res.statusText}`)
  return res.json() as Promise<MarketDataResponse>
}

export default function App() {
  const [activeGroup, setActiveGroup] = useState(GROUPS[0].label)
  const [autoRefresh, setAutoRefresh] = useState(true)

  const { data, isLoading, isFetching, error, refetch, dataUpdatedAt } = useQuery({
    queryKey: ['returns'],
    queryFn: fetchReturns,
    staleTime: REFRESH_MS,
    refetchInterval: autoRefresh ? REFRESH_MS : false,
  })

  const loading = isLoading || isFetching
  const isInitialLoad = isLoading && !data

  return (
    <div className="min-h-screen bg-[#0c0c14] text-slate-300">
      <Header
        updatedAt={dataUpdatedAt || null}
        isLoading={loading}
        isInitialLoad={isInitialLoad}
        error={error as Error | null}
        onRefresh={() => refetch()}
        autoRefresh={autoRefresh}
        onToggleAutoRefresh={() => setAutoRefresh((v) => !v)}
      />

      {/* ── Mobile group tab bar ────────────────────────────────────────── */}
      <nav
        className="md:hidden flex border-b border-slate-800 bg-[#0c0c14]/95 sticky top-[53px] z-20 backdrop-blur-sm"
        aria-label="Market groups"
      >
        {GROUPS.map(({ label }) => (
          <button
            key={label}
            onClick={() => setActiveGroup(label)}
            className={`flex-1 py-3 text-[11px] font-bold tracking-[0.15em] uppercase transition-colors ${
              label === activeGroup
                ? 'text-cyan-400 border-b-2 border-cyan-400'
                : 'text-slate-600 hover:text-slate-400'
            }`}
          >
            {label}
          </button>
        ))}
      </nav>

      {/* ── Initial load message ────────────────────────────────────────── */}
      {isInitialLoad && (
        <div className="flex flex-col items-center justify-center gap-3 py-24 text-slate-600">
          <svg className="animate-spin h-6 w-6 text-slate-500" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          <p className="text-sm">Fetching market data — this takes a few seconds…</p>
        </div>
      )}

      {/* ── Error state ─────────────────────────────────────────────────── */}
      {error && !data && (
        <div className="flex flex-col items-center justify-center gap-4 py-24 text-slate-500">
          <p className="text-sm text-red-400">Failed to load data: {(error as Error).message}</p>
          <button
            onClick={() => refetch()}
            className="px-4 py-2 rounded border border-slate-700 text-slate-400 hover:text-slate-200 hover:border-slate-500 text-sm transition-colors"
          >
            Try again
          </button>
        </div>
      )}

      {/* ── Main content ─────────────────────────────────────────────────── */}
      {(data || isLoading) && !isInitialLoad && (
        <main className="max-w-[1800px] mx-auto px-3 sm:px-4 py-6 space-y-10">
          {GROUPS.map(({ label, sections }) => (
            <section
              key={label}
              // On mobile: only show the active tab group
              // On desktop (md+): always show all groups
              className={label !== activeGroup ? 'hidden md:block' : undefined}
            >
              {/* Group divider label */}
              <div className="flex items-center gap-3 mb-4">
                <div className="h-px flex-1 bg-slate-800" />
                <span className="text-amber-500/80 text-[11px] font-bold tracking-[0.25em] uppercase select-none">
                  {label}
                </span>
                <div className="h-px flex-1 bg-slate-800" />
              </div>

              {/* Three section tables side-by-side on xl, stacked below */}
              <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
                {sections.map((section) => (
                  <SectionTable
                    key={section.title}
                    title={section.title}
                    items={section.items}
                    returns={data?.returns ?? {}}
                    isLoading={isLoading}
                  />
                ))}
              </div>
            </section>
          ))}
        </main>
      )}

      {/* ── Footer ──────────────────────────────────────────────────────── */}
      <footer className="text-center text-slate-700 text-xs py-8 pb-safe">
        Yahoo Finance via yfinance · prices may be delayed 15 min
      </footer>
    </div>
  )
}
