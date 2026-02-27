import { useState, useEffect } from 'react'

interface Props {
  updatedAt: number | null  // timestamp (ms)
  isLoading: boolean
  isInitialLoad: boolean
  error: Error | null
  onRefresh: () => void
  autoRefresh: boolean
  onToggleAutoRefresh: () => void
}

function useRelativeTime(ts: number | null): string {
  const [, setTick] = useState(0)

  useEffect(() => {
    const id = setInterval(() => setTick((t) => t + 1), 15_000)
    return () => clearInterval(id)
  }, [])

  if (!ts) return ''
  const secs = Math.floor((Date.now() - ts) / 1000)
  if (secs < 10) return 'just now'
  if (secs < 60) return `${secs}s ago`
  if (secs < 3600) return `${Math.floor(secs / 60)}m ago`
  return `${Math.floor(secs / 3600)}h ago`
}

export default function Header({
  updatedAt,
  isLoading,
  isInitialLoad,
  error,
  onRefresh,
  autoRefresh,
  onToggleAutoRefresh,
}: Props) {
  const relTime = useRelativeTime(updatedAt)

  return (
    <header className="sticky top-0 z-30 border-b border-slate-800 bg-[#0c0c14]/95 backdrop-blur-sm">
      <div className="max-w-[1800px] mx-auto px-4 py-3 flex items-center justify-between gap-4 flex-wrap">
        {/* Title */}
        <div className="flex items-center gap-3 min-w-0">
          <span className="text-cyan-400 font-mono font-bold tracking-wider text-base sm:text-lg whitespace-nowrap">
            MARKET DASHBOARD
          </span>
          {error && !isLoading && (
            <span className="text-red-400 text-xs truncate">
              · {error.message}
            </span>
          )}
        </div>

        {/* Controls */}
        <div className="flex items-center gap-3 text-xs shrink-0">
          {/* Status */}
          {isLoading ? (
            <span className="text-slate-500 flex items-center gap-1.5">
              <Spinner />
              {isInitialLoad ? 'Fetching data…' : 'Refreshing…'}
            </span>
          ) : updatedAt ? (
            <span className="text-slate-600 hidden sm:inline">
              Updated {relTime}
            </span>
          ) : null}

          {/* Refresh button */}
          <button
            onClick={onRefresh}
            disabled={isLoading}
            className="px-2.5 py-1 rounded border border-slate-700 text-slate-400 hover:text-slate-200 hover:border-slate-500 disabled:opacity-40 transition-colors"
            aria-label="Refresh data"
          >
            Refresh
          </button>

          {/* Auto-refresh toggle */}
          <label className="flex items-center gap-1.5 cursor-pointer select-none text-slate-500 hover:text-slate-400 transition-colors">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={onToggleAutoRefresh}
              className="accent-cyan-500 w-3.5 h-3.5"
            />
            <span>Auto</span>
          </label>
        </div>
      </div>
    </header>
  )
}

function Spinner() {
  return (
    <svg
      className="animate-spin h-3 w-3 text-slate-400"
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
      />
    </svg>
  )
}
