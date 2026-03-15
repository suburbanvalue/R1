import type { Company, SortState } from '../types'

interface Props {
  companies: Company[]
  isLoading: boolean
  sort: SortState
  onSort: (field: string) => void
  selectedId: string | null
  onSelect: (id: string) => void
  showFinancials?: boolean
}

interface Column {
  key: string
  label: string
  sortable: boolean
  financial?: boolean
}

const BASE_COLUMNS: Column[] = [
  { key: 'enterprise_number', label: 'Enterprise #', sortable: true },
  { key: 'name', label: 'Company Name', sortable: true },
  { key: 'legal_form_code', label: 'Legal', sortable: true },
  { key: 'nace_main', label: 'NACE', sortable: true },
  { key: 'city', label: 'City', sortable: true },
  { key: 'region', label: 'Region', sortable: true },
]

const FIN_COLUMNS: Column[] = [
  { key: 'revenue', label: 'Revenue', sortable: true, financial: true },
  { key: 'ebitda', label: 'EBITDA', sortable: true, financial: true },
  { key: 'ebitda_margin', label: 'Margin', sortable: true, financial: true },
  { key: 'total_assets', label: 'Assets', sortable: true, financial: true },
]

const TAIL_COLUMNS: Column[] = [
  { key: 'start_date', label: 'Since', sortable: true },
]

function formatEur(v: number | null | undefined): string {
  if (v == null) return '—'
  if (Math.abs(v) >= 1_000_000_000) return `€${(v / 1_000_000_000).toFixed(1)}B`
  if (Math.abs(v) >= 1_000_000) return `€${(v / 1_000_000).toFixed(1)}M`
  if (Math.abs(v) >= 1_000) return `€${(v / 1_000).toFixed(0)}K`
  return `€${v.toFixed(0)}`
}

function StatusDot({ status }: { status: string }) {
  const color = status === 'active' ? 'bg-emerald-500' : status === 'inactive' ? 'bg-amber-500' : 'bg-red-500'
  return <span className={`inline-block w-1.5 h-1.5 rounded-full ${color}`} />
}

function RegionBadge({ region }: { region: string | null }) {
  if (!region) return <span className="text-slate-700">—</span>
  const colors: Record<string, string> = {
    Brussels: 'text-blue-400 bg-blue-400/10',
    Flanders: 'text-amber-400 bg-amber-400/10',
    Wallonia: 'text-purple-400 bg-purple-400/10',
  }
  const cls = colors[region] ?? 'text-slate-400 bg-slate-400/10'
  const abbr = region === 'Brussels' ? 'BXL' : region === 'Flanders' ? 'VL' : region === 'Wallonia' ? 'WAL' : region
  return (
    <span className={`px-1.5 py-0.5 rounded text-[10px] font-semibold uppercase tracking-wider ${cls}`}>
      {abbr}
    </span>
  )
}

function SortIcon({ field, sort }: { field: string; sort: SortState }) {
  if (sort.field !== field) return <span className="text-slate-700 ml-1">&#8597;</span>
  return <span className="text-amber-400 ml-1">{sort.order === 'asc' ? '&#9650;' : '&#9660;'}</span>
}

function SkeletonRow({ cols }: { cols: number }) {
  return (
    <tr>
      <td className="px-2 py-2.5" />
      {Array.from({ length: cols }).map((_, i) => (
        <td key={i} className="px-3 py-2.5">
          <div className="h-3 bg-slate-800 rounded animate-pulse w-16" />
        </td>
      ))}
    </tr>
  )
}

export default function CompanyTable({ companies, isLoading, sort, onSort, selectedId, onSelect, showFinancials }: Props) {
  const columns = [...BASE_COLUMNS, ...(showFinancials ? FIN_COLUMNS : []), ...TAIL_COLUMNS]

  function renderCell(company: Company, col: Column) {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const val = (company as any)[col.key]

    switch (col.key) {
      case 'enterprise_number':
        return <span className="text-xs text-slate-500 font-mono tabular-nums whitespace-nowrap">{val as string}</span>
      case 'name':
        return <span className="text-sm text-slate-200 whitespace-nowrap max-w-[280px] truncate block">{val as string}</span>
      case 'legal_form_code':
        return <span className="text-xs text-slate-400 whitespace-nowrap">{(val as string) ?? '—'}</span>
      case 'nace_main':
        return <span className="text-xs text-slate-500 font-mono whitespace-nowrap">{(val as string) ?? '—'}</span>
      case 'city':
        return <span className="text-xs text-slate-400 whitespace-nowrap">{(val as string) ?? '—'}</span>
      case 'region':
        return <RegionBadge region={val as string | null} />
      case 'revenue':
      case 'ebitda':
      case 'total_assets':
        return (
          <span className="text-xs text-slate-300 font-mono tabular-nums whitespace-nowrap text-right block">
            {formatEur(val as number | null)}
          </span>
        )
      case 'ebitda_margin':
        return (
          <span className={`text-xs font-mono tabular-nums whitespace-nowrap text-right block ${
            (val as number) >= 15 ? 'text-emerald-400' : (val as number) >= 8 ? 'text-slate-300' : 'text-red-400'
          }`}>
            {val != null ? `${(val as number).toFixed(1)}%` : '—'}
          </span>
        )
      case 'start_date':
        return (
          <span className="text-xs text-slate-600 tabular-nums whitespace-nowrap">
            {val ? (val as string).slice(0, 4) : '—'}
          </span>
        )
      default:
        return <span className="text-xs text-slate-500">{val != null ? String(val) : '—'}</span>
    }
  }

  return (
    <div className="bg-[#111118] rounded-lg border border-slate-800/60 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[900px]">
          <thead>
            <tr className="text-slate-600 text-xs border-b border-slate-800/60">
              <th className="w-6 px-2 py-2.5" />
              {columns.map(col => (
                <th
                  key={col.key}
                  className={`px-3 py-2.5 font-medium whitespace-nowrap ${
                    col.financial ? 'text-right' : 'text-left'
                  } ${col.sortable ? 'cursor-pointer hover:text-slate-400 select-none' : ''}`}
                  onClick={() => col.sortable && onSort(col.key)}
                >
                  {col.label}
                  {col.sortable && <SortIcon field={col.key} sort={sort} />}
                </th>
              ))}
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-800/30">
            {isLoading ? (
              Array.from({ length: 10 }).map((_, i) => <SkeletonRow key={i} cols={columns.length} />)
            ) : companies.length === 0 ? (
              <tr>
                <td colSpan={columns.length + 1} className="px-4 py-12 text-center text-slate-600">
                  No companies found matching your criteria
                </td>
              </tr>
            ) : (
              companies.map(company => (
                <tr
                  key={company.enterprise_number}
                  onClick={() => onSelect(company.enterprise_number)}
                  className={`group cursor-pointer transition-colors ${
                    selectedId === company.enterprise_number ? 'bg-amber-500/10' : 'hover:bg-slate-800/30'
                  }`}
                >
                  <td className="px-2 py-2.5 text-center">
                    <StatusDot status={company.status} />
                  </td>
                  {columns.map(col => (
                    <td key={col.key} className={`px-3 py-2.5 ${col.financial ? 'text-right' : ''}`}>
                      {renderCell(company, col)}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
