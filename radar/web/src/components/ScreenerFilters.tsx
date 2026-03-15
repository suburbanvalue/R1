import type { FinancialFilters } from '../types'

interface Props {
  filters: FinancialFilters
  onChange: (filters: FinancialFilters) => void
  onClear: () => void
}

function RangeInput({ label, unit, minVal, maxVal, onMinChange, onMaxChange }: {
  label: string; unit: string
  minVal: string; maxVal: string
  onMinChange: (v: string) => void; onMaxChange: (v: string) => void
}) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500 w-20 shrink-0">
        {label}
      </span>
      <input
        type="number"
        placeholder={`Min ${unit}`}
        value={minVal}
        onChange={e => onMinChange(e.target.value)}
        className="w-28 bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700 focus:outline-none focus:border-cyan-500/50 tabular-nums"
      />
      <span className="text-slate-700 text-xs">—</span>
      <input
        type="number"
        placeholder={`Max ${unit}`}
        value={maxVal}
        onChange={e => onMaxChange(e.target.value)}
        className="w-28 bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700 focus:outline-none focus:border-cyan-500/50 tabular-nums"
      />
    </div>
  )
}

export default function ScreenerFilters({ filters, onChange, onClear }: Props) {
  function update(key: keyof FinancialFilters, value: string) {
    onChange({ ...filters, [key]: value })
  }

  return (
    <div className="bg-[#111118] border border-cyan-500/20 rounded-lg px-4 py-3">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-[10px] font-bold uppercase tracking-[0.2em] text-cyan-400">
          Financial Screening
        </h3>
        <button
          onClick={onClear}
          className="text-[10px] text-slate-600 hover:text-slate-400 uppercase tracking-wider"
        >
          Clear all
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
        <RangeInput
          label="Revenue" unit="EUR"
          minVal={filters.revenue_min} maxVal={filters.revenue_max}
          onMinChange={v => update('revenue_min', v)}
          onMaxChange={v => update('revenue_max', v)}
        />
        <RangeInput
          label="EBITDA" unit="EUR"
          minVal={filters.ebitda_min} maxVal={filters.ebitda_max}
          onMinChange={v => update('ebitda_min', v)}
          onMaxChange={v => update('ebitda_max', v)}
        />
        <RangeInput
          label="Assets" unit="EUR"
          minVal={filters.assets_min} maxVal={filters.assets_max}
          onMinChange={v => update('assets_min', v)}
          onMaxChange={v => update('assets_max', v)}
        />
        <RangeInput
          label="Margin" unit="%"
          minVal={filters.margin_min} maxVal={filters.margin_max}
          onMinChange={v => update('margin_min', v)}
          onMaxChange={v => update('margin_max', v)}
        />
      </div>
    </div>
  )
}
