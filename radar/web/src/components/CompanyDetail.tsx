import type { Company } from '../types'

interface Props {
  company: Company | null
  isLoading: boolean
  onClose: () => void
}

function Field({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <div>
      <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-600 mb-0.5">
        {label}
      </dt>
      <dd className="text-sm text-slate-300">{value || '—'}</dd>
    </div>
  )
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    active: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    inactive: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    closed: 'bg-red-500/20 text-red-400 border-red-500/30',
  }
  return (
    <span className={`inline-block px-2 py-0.5 rounded border text-xs font-semibold uppercase ${styles[status] ?? styles.closed}`}>
      {status}
    </span>
  )
}

export default function CompanyDetail({ company, isLoading, onClose }: Props) {
  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/50 z-40"
        onClick={onClose}
      />

      {/* Panel */}
      <div className="fixed top-0 right-0 h-full w-full max-w-lg bg-[#0c0c14] border-l border-slate-800 z-50 overflow-y-auto shadow-2xl">
        {/* Header */}
        <div className="sticky top-0 bg-[#0c0c14]/95 backdrop-blur-sm border-b border-slate-800 px-6 py-4 flex items-start justify-between gap-4">
          <div className="min-w-0">
            {isLoading ? (
              <div className="h-5 bg-slate-800 rounded animate-pulse w-48 mb-2" />
            ) : (
              <>
                <h2 className="text-lg font-bold text-slate-100 truncate">
                  {company?.name}
                </h2>
                <p className="text-xs text-slate-500 font-mono mt-0.5">
                  {company?.enterprise_number}
                </p>
              </>
            )}
          </div>
          <button
            onClick={onClose}
            className="text-slate-600 hover:text-slate-300 text-xl leading-none p-1 transition-colors shrink-0"
            aria-label="Close detail panel"
          >
            &times;
          </button>
        </div>

        {isLoading ? (
          <div className="p-6 space-y-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="space-y-1">
                <div className="h-2 bg-slate-800 rounded animate-pulse w-20" />
                <div className="h-4 bg-slate-800 rounded animate-pulse w-40" />
              </div>
            ))}
          </div>
        ) : company ? (
          <div className="p-6 space-y-6">
            {/* Status */}
            <div>
              <StatusBadge status={company.status} />
            </div>

            {/* General info */}
            <section>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">
                General
              </h3>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="Legal form" value={company.legal_form} />
                <Field label="Legal code" value={company.legal_form_code} />
                <Field label="Start date" value={company.start_date} />
                <Field label="Employees" value={company.employee_class} />
              </dl>
            </section>

            {/* Activity */}
            <section>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">
                Activity
              </h3>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="NACE code" value={company.nace_main} />
                <Field label="Description" value={company.nace_main_description} />
              </dl>
            </section>

            {/* Address */}
            <section>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">
                Address
              </h3>
              <dl className="grid grid-cols-2 gap-4">
                <Field
                  label="Street"
                  value={[company.street, company.house_number].filter(Boolean).join(' ') || null}
                />
                <Field
                  label="City"
                  value={[company.postal_code, company.city].filter(Boolean).join(' ') || null}
                />
                <Field label="Region" value={company.region} />
              </dl>
            </section>

            {/* Contact */}
            <section>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">
                Contact
              </h3>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="Phone" value={company.phone} />
                <Field label="Email" value={company.email} />
                <div className="col-span-2">
                  <Field label="Website" value={company.website} />
                </div>
              </dl>
            </section>

            {/* External links */}
            <section>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">
                External
              </h3>
              <div className="flex flex-wrap gap-2">
                <a
                  href={`https://consult.cbso.nbb.be/consult-enterprise/${company.enterprise_number.replace(/\./g, '')}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded border border-slate-700 text-xs text-slate-300 hover:border-amber-500/50 hover:text-amber-400 transition-colors"
                >
                  View Annual Accounts (NBB)
                  <span className="text-slate-600">&nearr;</span>
                </a>
                <a
                  href={`https://kbopub.economie.fgov.be/kbopub/toonondernemingps.html?ondernemingsnummer=${company.enterprise_number.replace(/\./g, '')}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded border border-slate-700 text-xs text-slate-300 hover:border-amber-500/50 hover:text-amber-400 transition-colors"
                >
                  View on CBE / KBO
                  <span className="text-slate-600">&nearr;</span>
                </a>
              </div>
            </section>
          </div>
        ) : null}
      </div>
    </>
  )
}
