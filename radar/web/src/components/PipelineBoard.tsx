import type { Deal } from '../types'
import { PIPELINE_STAGES } from '../types'

interface Props {
  data: { deals: Deal[]; by_stage: Record<string, Deal[]> } | null
  isLoading: boolean
  onSelectCompany: (id: string) => void
  onUpdateDeal: (dealId: number, data: { stage?: string; priority?: string }) => void
}

function formatValue(v: number | null): string {
  if (!v) return '—'
  if (v >= 1_000_000_000) return `€${(v / 1_000_000_000).toFixed(1)}B`
  if (v >= 1_000_000) return `€${(v / 1_000_000).toFixed(1)}M`
  if (v >= 1_000) return `€${(v / 1_000).toFixed(0)}K`
  return `€${v.toFixed(0)}`
}

const STAGE_COLORS: Record<string, { bg: string; border: string; text: string; header: string }> = {
  prospect:       { bg: 'bg-slate-500/5',   border: 'border-slate-700',   text: 'text-slate-400',   header: 'text-slate-400' },
  contacted:      { bg: 'bg-blue-500/5',    border: 'border-blue-800',    text: 'text-blue-400',    header: 'text-blue-400' },
  nda:            { bg: 'bg-purple-500/5',  border: 'border-purple-800',  text: 'text-purple-400',  header: 'text-purple-400' },
  mandate:        { bg: 'bg-amber-500/5',   border: 'border-amber-800',   text: 'text-amber-400',   header: 'text-amber-400' },
  due_diligence:  { bg: 'bg-cyan-500/5',    border: 'border-cyan-800',    text: 'text-cyan-400',    header: 'text-cyan-400' },
  closed_won:     { bg: 'bg-emerald-500/5', border: 'border-emerald-800', text: 'text-emerald-400', header: 'text-emerald-400' },
  closed_lost:    { bg: 'bg-red-500/5',     border: 'border-red-800',     text: 'text-red-400',     header: 'text-red-400' },
}

const PRIORITY_STYLES: Record<string, string> = {
  high:   'bg-red-500/20 text-red-400',
  medium: 'bg-amber-500/20 text-amber-400',
  low:    'bg-slate-500/20 text-slate-400',
}

const REGION_BADGES: Record<string, string> = {
  Brussels: 'text-blue-400',
  Flanders: 'text-amber-400',
  Wallonia: 'text-purple-400',
}

function DealCard({ deal, onSelect, onUpdateStage }: {
  deal: Deal
  onSelect: () => void
  onUpdateStage: (stage: string) => void
}) {
  const colors = STAGE_COLORS[deal.stage] ?? STAGE_COLORS.prospect

  return (
    <div className={`${colors.bg} border ${colors.border} rounded-lg p-3 space-y-2`}>
      <div className="flex items-start justify-between gap-2">
        <button
          onClick={onSelect}
          className="text-sm text-slate-200 font-semibold text-left hover:text-amber-400 transition-colors leading-tight truncate"
        >
          {deal.name}
        </button>
        <span className={`shrink-0 px-1.5 py-0.5 rounded text-[9px] font-bold uppercase ${PRIORITY_STYLES[deal.priority] ?? PRIORITY_STYLES.medium}`}>
          {deal.priority}
        </span>
      </div>

      <div className="flex items-center gap-2 text-[10px]">
        {deal.nace_main && (
          <span className="text-slate-500 font-mono">{deal.nace_main}</span>
        )}
        {deal.region && (
          <span className={REGION_BADGES[deal.region] ?? 'text-slate-500'}>
            {deal.region === 'Brussels' ? 'BXL' : deal.region === 'Flanders' ? 'VL' : deal.region === 'Wallonia' ? 'WAL' : deal.region}
          </span>
        )}
        {deal.deal_value != null && (
          <span className="text-slate-400 font-semibold ml-auto">
            {formatValue(deal.deal_value)}
          </span>
        )}
      </div>

      <div className="flex items-center gap-2">
        <select
          value={deal.stage}
          onChange={e => onUpdateStage(e.target.value)}
          className="flex-1 bg-[#0c0c14] border border-slate-800 rounded px-1.5 py-1 text-[10px] text-slate-400 focus:outline-none focus:border-amber-500/50"
        >
          {PIPELINE_STAGES.map(s => (
            <option key={s.id} value={s.id}>{s.label}</option>
          ))}
        </select>
        {deal.assigned_to && (
          <span className="text-[10px] text-slate-600 truncate" title={deal.assigned_to}>
            {deal.assigned_to}
          </span>
        )}
      </div>
    </div>
  )
}

export default function PipelineBoard({ data, isLoading, onSelectCompany, onUpdateDeal }: Props) {
  if (isLoading) {
    return (
      <div className="flex gap-4 overflow-x-auto pb-4">
        {PIPELINE_STAGES.map(s => (
          <div key={s.id} className="min-w-[240px] flex-1">
            <div className="h-8 bg-slate-800 rounded animate-pulse mb-3" />
            <div className="space-y-2">
              {Array.from({ length: 2 }).map((_, i) => (
                <div key={i} className="h-24 bg-slate-800/50 rounded animate-pulse" />
              ))}
            </div>
          </div>
        ))}
      </div>
    )
  }

  const byStage = data?.by_stage ?? {}

  // Pipeline value summary
  const totalValue = data?.deals.reduce((sum, d) => sum + (d.deal_value ?? 0), 0) ?? 0
  const activeDeals = data?.deals.filter(d => !d.stage.startsWith('closed')).length ?? 0

  return (
    <div className="space-y-4">
      {/* Summary bar */}
      <div className="flex items-center gap-6 text-xs text-slate-500">
        <span><span className="text-slate-300 font-semibold">{data?.deals.length ?? 0}</span> deals</span>
        <span><span className="text-emerald-400 font-semibold">{activeDeals}</span> active</span>
        <span>Pipeline value: <span className="text-amber-400 font-semibold">{formatValue(totalValue)}</span></span>
      </div>

      {/* Kanban columns */}
      <div className="flex gap-3 overflow-x-auto pb-4">
        {PIPELINE_STAGES.map(stage => {
          const deals = byStage[stage.id] ?? []
          const colors = STAGE_COLORS[stage.id] ?? STAGE_COLORS.prospect
          const stageValue = deals.reduce((sum, d) => sum + (d.deal_value ?? 0), 0)

          return (
            <div key={stage.id} className="min-w-[220px] flex-1">
              {/* Column header */}
              <div className={`flex items-center justify-between px-2 py-2 mb-2 rounded border-b ${colors.border}`}>
                <div className="flex items-center gap-2">
                  <span className={`text-[10px] font-bold uppercase tracking-wider ${colors.header}`}>
                    {stage.label}
                  </span>
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${colors.bg} ${colors.text} font-semibold`}>
                    {deals.length}
                  </span>
                </div>
                {stageValue > 0 && (
                  <span className="text-[10px] text-slate-600">{formatValue(stageValue)}</span>
                )}
              </div>

              {/* Cards */}
              <div className="space-y-2">
                {deals.map(deal => (
                  <DealCard
                    key={deal.id}
                    deal={deal}
                    onSelect={() => onSelectCompany(deal.enterprise_number)}
                    onUpdateStage={stage => onUpdateDeal(deal.id, { stage })}
                  />
                ))}
                {deals.length === 0 && (
                  <div className="text-center text-slate-700 text-xs py-8 border border-dashed border-slate-800 rounded">
                    No deals
                  </div>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
