import type { ETFRow, ETFReturns, PerfCol } from '../types'
import { PERF_COLS } from '../types'

interface Props {
  title: string
  items: ETFRow[]
  returns: Record<string, ETFReturns | undefined>
  isLoading: boolean
}

function getReturnClass(val: number): string {
  if (val >= 2) return 'text-emerald-400 font-semibold'
  if (val >= 0) return 'text-emerald-500'
  if (val > -2) return 'text-red-400'
  return 'text-red-500 font-semibold'
}

function ReturnCell({ val }: { val: number | null | undefined }) {
  if (val == null) {
    return (
      <td className="px-2 py-2 text-right text-slate-700 text-xs tabular-nums font-mono whitespace-nowrap">
        —
      </td>
    )
  }
  const sign = val >= 0 ? '+' : ''
  return (
    <td
      className={`px-2 py-2 text-right text-xs tabular-nums font-mono whitespace-nowrap ${getReturnClass(val)}`}
    >
      {sign}{val.toFixed(1)}%
    </td>
  )
}

function SkeletonCell({ wide = false }: { wide?: boolean }) {
  return (
    <td className="px-2 py-2 text-right">
      <div
        className={`h-3 bg-slate-800 rounded animate-pulse ml-auto ${wide ? 'w-14' : 'w-10'}`}
      />
    </td>
  )
}

export default function SectionTable({ title, items, returns, isLoading }: Props) {
  return (
    <div className="bg-[#111118] rounded-lg border border-slate-800/60 overflow-hidden">
      {/* Section header */}
      <div className="px-4 py-2.5 border-b border-slate-800/60">
        <h2 className="text-slate-200 text-sm font-semibold tracking-wide">{title}</h2>
      </div>

      {/* Horizontally scrollable table */}
      <div className="overflow-x-auto">
        <table className="w-full min-w-[480px]">
          <thead>
            <tr className="text-slate-600 text-xs border-b border-slate-800/40">
              <th className="sticky left-0 bg-[#111118] z-10 px-3 py-2 text-left font-medium">
                Name
              </th>
              <th className="px-2 py-2 text-left font-medium font-mono">Ticker</th>
              <th className="px-2 py-2 text-right font-medium font-mono">Price</th>
              {PERF_COLS.map((col) => (
                <th key={col} className="px-2 py-2 text-right font-medium font-mono">
                  {col}
                </th>
              ))}
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-800/30">
            {items.map(({ name, ticker }) => {
              const r = returns[ticker]
              return (
                <tr
                  key={ticker}
                  className="group hover:bg-slate-800/20 transition-colors"
                >
                  {/* Sticky name column */}
                  <td className="sticky left-0 bg-[#111118] group-hover:bg-[#181825] z-10 px-3 py-2 text-sm text-slate-200 whitespace-nowrap transition-colors">
                    {name}
                  </td>

                  {/* Ticker */}
                  <td className="px-2 py-2 text-xs text-slate-500 font-mono whitespace-nowrap">
                    {ticker}
                  </td>

                  {/* Price */}
                  {isLoading ? (
                    <SkeletonCell wide />
                  ) : (
                    <td className="px-2 py-2 text-right text-xs font-mono text-slate-300 whitespace-nowrap">
                      {r?.price != null ? `$${r.price.toFixed(2)}` : '—'}
                    </td>
                  )}

                  {/* Performance columns */}
                  {isLoading
                    ? PERF_COLS.map((col) => <SkeletonCell key={col} />)
                    : PERF_COLS.map((col) => (
                        <ReturnCell
                          key={col}
                          val={r?.[col as PerfCol] as number | null | undefined}
                        />
                      ))}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
