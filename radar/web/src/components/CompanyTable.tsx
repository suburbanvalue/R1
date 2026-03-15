import type { Company, SortState } from '../types'

interface Props {
  companies: Company[]
  isLoading: boolean
  sort: SortState
  onSort: (field: string) => void
  selectedId: string | null
  onSelect: (id: string) => void
}

const COLUMNS: { key: string; label: string; sortable: boolean }[] = [
  { key: 'enterprise_number', label: 'Enterprise #', sortable: true },
  { key: 'name', label: 'Company Name', sortable: true },
  { key: 'legal_form_code', label: 'Legal', sortable: true },
  { key: 'nace_main', label: 'NACE', sortable: true },
  { key: 'city', label: 'City', sortable: true },
  { key: 'region', label: 'Region', sortable: true },
  { key: 'employee_class', label: 'Employees', sortable: false },
  { key: 'start_date', label: 'Since', sortable: true },
]

function StatusDot({ status }: { status: string }) {
  const color = status === 'active'
    ? 'bg-emerald-500'
    : status === 'inactive'
      ? 'bg-amber-500'
      : 'bg-red-500'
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
  return (
    <span className={`px-1.5 py-0.5 rounded text-[10px] font-semibold uppercase tracking-wider ${cls}`}>
      {region === 'Brussels' ? 'BXL' : region === 'Flanders' ? 'VL' : region === 'Wallonia' ? 'WAL' : region}
    </span>
  )
}

function SortIcon({ field, sort }: { field: string; sort: SortState }) {
  if (sort.field !== field) return <span className="text-slate-700 ml-1">&#8597;</span>
  return <span className="text-amber-400 ml-1">{sort.order === 'asc' ? '&#9650;' : '&#9660;'}</span>
}

function SkeletonRow() {
  return (
    <tr>
      {COLUMNS.map(col => (
        <td key={col.key} className="px-3 py-2.5">
          <div className="h-3 bg-slate-800 rounded animate-pulse w-16" />
        </td>
      ))}
    </tr>
  )
}

export default function CompanyTable({ companies, isLoading, sort, onSort, selectedId, onSelect }: Props) {
  return (
    <div className="bg-[#111118] rounded-lg border border-slate-800/60 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[900px]">
          <thead>
            <tr className="text-slate-600 text-xs border-b border-slate-800/60">
              {/* Status column */}
              <th className="w-6 px-2 py-2.5" />
              {COLUMNS.map(col => (
                <th
                  key={col.key}
                  className={`px-3 py-2.5 text-left font-medium whitespace-nowrap ${
                    col.sortable ? 'cursor-pointer hover:text-slate-400 select-none' : ''
                  }`}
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
              Array.from({ length: 10 }).map((_, i) => <SkeletonRow key={i} />)
            ) : companies.length === 0 ? (
              <tr>
                <td colSpan={COLUMNS.length + 1} className="px-4 py-12 text-center text-slate-600">
                  No companies found matching your criteria
                </td>
              </tr>
            ) : (
              companies.map(company => (
                <tr
                  key={company.enterprise_number}
                  onClick={() => onSelect(company.enterprise_number)}
                  className={`group cursor-pointer transition-colors ${
                    selectedId === company.enterprise_number
                      ? 'bg-amber-500/10'
                      : 'hover:bg-slate-800/30'
                  }`}
                >
                  <td className="px-2 py-2.5 text-center">
                    <StatusDot status={company.status} />
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-500 font-mono tabular-nums whitespace-nowrap">
                    {company.enterprise_number}
                  </td>
                  <td className="px-3 py-2.5 text-sm text-slate-200 whitespace-nowrap max-w-[300px] truncate">
                    {company.name}
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-400 whitespace-nowrap">
                    {company.legal_form_code ?? '—'}
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-500 font-mono whitespace-nowrap">
                    {company.nace_main ?? '—'}
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-400 whitespace-nowrap">
                    {company.city ?? '—'}
                  </td>
                  <td className="px-3 py-2.5">
                    <RegionBadge region={company.region} />
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-500 whitespace-nowrap">
                    {company.employee_class ?? '—'}
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-600 tabular-nums whitespace-nowrap">
                    {company.start_date ? company.start_date.slice(0, 4) : '—'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
