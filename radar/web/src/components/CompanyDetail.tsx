import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import type { Company, FinancialRecord, Contact } from '../types'
import { PIPELINE_STAGES } from '../types'
import { addContact, deleteContact } from '../api'

interface Props {
  company: Company | null
  isLoading: boolean
  financials: FinancialRecord[]
  contacts: Contact[]
  onClose: () => void
  onAddToPipeline: (ent: string, stage: string, priority: string, value: number | undefined) => void
  onRefreshContacts: () => void
}

function Field({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <div>
      <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-600 mb-0.5">{label}</dt>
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

function formatEur(v: number | null): string {
  if (v == null) return '—'
  if (Math.abs(v) >= 1_000_000_000) return `€${(v / 1_000_000_000).toFixed(1)}B`
  if (Math.abs(v) >= 1_000_000) return `€${(v / 1_000_000).toFixed(1)}M`
  if (Math.abs(v) >= 1_000) return `€${(v / 1_000).toFixed(0)}K`
  return `€${v.toFixed(0)}`
}

function SectionHeader({ children }: { children: React.ReactNode }) {
  return (
    <h3 className="text-xs font-bold uppercase tracking-wider text-amber-500/80 mb-3">{children}</h3>
  )
}

export default function CompanyDetail({
  company, isLoading, financials, contacts, onClose, onAddToPipeline, onRefreshContacts,
}: Props) {
  const queryClient = useQueryClient()
  const [showPipelineForm, setShowPipelineForm] = useState(false)
  const [pipelineStage, setPipelineStage] = useState('prospect')
  const [pipelinePriority, setPipelinePriority] = useState('medium')
  const [showContactForm, setShowContactForm] = useState(false)
  const [contactForm, setContactForm] = useState({ name: '', role: '', email: '', phone: '' })

  const addContactMut = useMutation({
    mutationFn: () => addContact(company!.enterprise_number, contactForm),
    onSuccess: () => {
      setContactForm({ name: '', role: '', email: '', phone: '' })
      setShowContactForm(false)
      onRefreshContacts()
    },
  })

  const deleteContactMut = useMutation({
    mutationFn: deleteContact,
    onSuccess: () => onRefreshContacts(),
  })

  return (
    <>
      <div className="fixed inset-0 bg-black/50 z-40" onClick={onClose} />

      <div className="fixed top-0 right-0 h-full w-full max-w-xl bg-[#0c0c14] border-l border-slate-800 z-50 overflow-y-auto shadow-2xl">
        {/* Header */}
        <div className="sticky top-0 bg-[#0c0c14]/95 backdrop-blur-sm border-b border-slate-800 px-6 py-4 flex items-start justify-between gap-4">
          <div className="min-w-0">
            {isLoading ? (
              <div className="h-5 bg-slate-800 rounded animate-pulse w-48 mb-2" />
            ) : (
              <>
                <h2 className="text-lg font-bold text-slate-100 truncate">{company?.name}</h2>
                <p className="text-xs text-slate-500 font-mono mt-0.5">{company?.enterprise_number}</p>
              </>
            )}
          </div>
          <button onClick={onClose} className="text-slate-600 hover:text-slate-300 text-xl leading-none p-1 transition-colors shrink-0" aria-label="Close">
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
            {/* Status + Pipeline */}
            <div className="flex items-center gap-3 flex-wrap">
              <StatusBadge status={company.status} />
              {company.deal ? (
                <span className="px-2 py-0.5 rounded border border-cyan-500/30 bg-cyan-500/10 text-cyan-400 text-xs font-semibold uppercase">
                  Pipeline: {PIPELINE_STAGES.find(s => s.id === company.deal!.stage)?.label ?? company.deal.stage}
                </span>
              ) : (
                <button
                  onClick={() => setShowPipelineForm(!showPipelineForm)}
                  className="px-2 py-0.5 rounded border border-slate-700 text-xs text-slate-400 hover:text-amber-400 hover:border-amber-500/50 transition-colors"
                >
                  + Add to Pipeline
                </button>
              )}
            </div>

            {/* Pipeline add form */}
            {showPipelineForm && !company.deal && (
              <div className="bg-[#111118] border border-amber-500/20 rounded p-3 space-y-2">
                <div className="flex gap-2">
                  <select value={pipelineStage} onChange={e => setPipelineStage(e.target.value)}
                    className="flex-1 bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300">
                    {PIPELINE_STAGES.map(s => <option key={s.id} value={s.id}>{s.label}</option>)}
                  </select>
                  <select value={pipelinePriority} onChange={e => setPipelinePriority(e.target.value)}
                    className="bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300">
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                  </select>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => {
                      onAddToPipeline(company.enterprise_number, pipelineStage, pipelinePriority, undefined)
                      setShowPipelineForm(false)
                      queryClient.invalidateQueries({ queryKey: ['pipeline'] })
                    }}
                    className="px-3 py-1.5 rounded bg-amber-500/20 border border-amber-500/30 text-amber-400 text-xs font-semibold hover:bg-amber-500/30 transition-colors"
                  >
                    Add Deal
                  </button>
                  <button onClick={() => setShowPipelineForm(false)}
                    className="px-3 py-1.5 text-xs text-slate-500 hover:text-slate-300">
                    Cancel
                  </button>
                </div>
              </div>
            )}

            {/* General */}
            <section>
              <SectionHeader>General</SectionHeader>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="Legal form" value={company.legal_form} />
                <Field label="Legal code" value={company.legal_form_code} />
                <Field label="Start date" value={company.start_date} />
                <Field label="Employees" value={company.employee_class} />
              </dl>
            </section>

            {/* Financial History */}
            {financials.length > 0 && (
              <section>
                <SectionHeader>Financial History</SectionHeader>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="text-slate-600 border-b border-slate-800/40">
                        <th className="text-left py-1.5 pr-3 font-medium">Year</th>
                        <th className="text-right py-1.5 px-2 font-medium">Revenue</th>
                        <th className="text-right py-1.5 px-2 font-medium">EBITDA</th>
                        <th className="text-right py-1.5 px-2 font-medium">Margin</th>
                        <th className="text-right py-1.5 px-2 font-medium">Assets</th>
                        <th className="text-right py-1.5 px-2 font-medium">Equity</th>
                        <th className="text-right py-1.5 pl-2 font-medium">FTE</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/20">
                      {financials.map((f, idx) => {
                        const margin = f.revenue && f.revenue > 0 ? (f.ebitda ?? 0) / f.revenue * 100 : null
                        const prevRev = financials[idx + 1]?.revenue
                        const growth = prevRev && prevRev > 0 && f.revenue ? ((f.revenue / prevRev - 1) * 100) : null

                        return (
                          <tr key={f.fiscal_year} className="text-slate-300">
                            <td className="py-1.5 pr-3 font-mono text-slate-400">
                              {f.fiscal_year}
                              {growth != null && (
                                <span className={`ml-1 text-[10px] ${growth >= 0 ? 'text-emerald-500' : 'text-red-400'}`}>
                                  {growth >= 0 ? '+' : ''}{growth.toFixed(0)}%
                                </span>
                              )}
                            </td>
                            <td className="text-right py-1.5 px-2 font-mono tabular-nums">{formatEur(f.revenue)}</td>
                            <td className="text-right py-1.5 px-2 font-mono tabular-nums">{formatEur(f.ebitda)}</td>
                            <td className={`text-right py-1.5 px-2 font-mono tabular-nums ${
                              margin != null && margin >= 15 ? 'text-emerald-400' : margin != null && margin < 8 ? 'text-red-400' : ''
                            }`}>
                              {margin != null ? `${margin.toFixed(1)}%` : '—'}
                            </td>
                            <td className="text-right py-1.5 px-2 font-mono tabular-nums">{formatEur(f.total_assets)}</td>
                            <td className="text-right py-1.5 px-2 font-mono tabular-nums">{formatEur(f.total_equity)}</td>
                            <td className="text-right py-1.5 pl-2 font-mono tabular-nums">{f.employees ?? '—'}</td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </section>
            )}

            {/* Activity */}
            <section>
              <SectionHeader>Activity</SectionHeader>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="NACE code" value={company.nace_main} />
                <Field label="Description" value={company.nace_main_description} />
              </dl>
            </section>

            {/* Address */}
            <section>
              <SectionHeader>Address</SectionHeader>
              <dl className="grid grid-cols-2 gap-4">
                <Field label="Street" value={[company.street, company.house_number].filter(Boolean).join(' ') || null} />
                <Field label="City" value={[company.postal_code, company.city].filter(Boolean).join(' ') || null} />
                <Field label="Region" value={company.region} />
              </dl>
            </section>

            {/* Contacts */}
            <section>
              <div className="flex items-center justify-between mb-3">
                <SectionHeader>Contacts</SectionHeader>
                <button
                  onClick={() => setShowContactForm(!showContactForm)}
                  className="text-[10px] text-slate-500 hover:text-amber-400 uppercase tracking-wider transition-colors"
                >
                  + Add
                </button>
              </div>

              {showContactForm && (
                <div className="bg-[#111118] border border-slate-800 rounded p-3 mb-3 space-y-2">
                  <div className="grid grid-cols-2 gap-2">
                    <input placeholder="Name *" value={contactForm.name}
                      onChange={e => setContactForm(p => ({ ...p, name: e.target.value }))}
                      className="bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700" />
                    <input placeholder="Role" value={contactForm.role}
                      onChange={e => setContactForm(p => ({ ...p, role: e.target.value }))}
                      className="bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700" />
                    <input placeholder="Email" value={contactForm.email}
                      onChange={e => setContactForm(p => ({ ...p, email: e.target.value }))}
                      className="bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700" />
                    <input placeholder="Phone" value={contactForm.phone}
                      onChange={e => setContactForm(p => ({ ...p, phone: e.target.value }))}
                      className="bg-[#0c0c14] border border-slate-800 rounded px-2 py-1.5 text-xs text-slate-300 placeholder-slate-700" />
                  </div>
                  <div className="flex gap-2">
                    <button onClick={() => contactForm.name && addContactMut.mutate()}
                      disabled={!contactForm.name}
                      className="px-3 py-1.5 rounded bg-amber-500/20 border border-amber-500/30 text-amber-400 text-xs font-semibold hover:bg-amber-500/30 disabled:opacity-40 transition-colors">
                      Save
                    </button>
                    <button onClick={() => setShowContactForm(false)}
                      className="px-3 py-1.5 text-xs text-slate-500 hover:text-slate-300">
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              {contacts.length > 0 ? (
                <div className="space-y-2">
                  {contacts.map(c => (
                    <div key={c.id} className="flex items-center justify-between bg-[#111118] border border-slate-800/60 rounded px-3 py-2">
                      <div>
                        <div className="text-sm text-slate-200">{c.name}</div>
                        <div className="text-[10px] text-slate-500 flex gap-3 mt-0.5">
                          {c.role && <span>{c.role}</span>}
                          {c.email && <span>{c.email}</span>}
                          {c.phone && <span>{c.phone}</span>}
                        </div>
                      </div>
                      <button
                        onClick={(e) => { e.stopPropagation(); deleteContactMut.mutate(c.id) }}
                        className="text-slate-700 hover:text-red-400 text-xs transition-colors"
                      >
                        &times;
                      </button>
                    </div>
                  ))}
                </div>
              ) : !showContactForm && (
                <p className="text-xs text-slate-700">No contacts yet</p>
              )}
            </section>

            {/* Contact info */}
            <section>
              <SectionHeader>Company Contact</SectionHeader>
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
              <SectionHeader>External</SectionHeader>
              <div className="flex flex-wrap gap-2">
                <a
                  href={`https://consult.cbso.nbb.be/consult-enterprise/${company.enterprise_number.replace(/\./g, '')}`}
                  target="_blank" rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded border border-slate-700 text-xs text-slate-300 hover:border-amber-500/50 hover:text-amber-400 transition-colors"
                >
                  Annual Accounts (NBB) <span className="text-slate-600">&nearr;</span>
                </a>
                <a
                  href={`https://kbopub.economie.fgov.be/kbopub/toonondernemingps.html?ondernemingsnummer=${company.enterprise_number.replace(/\./g, '')}`}
                  target="_blank" rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded border border-slate-700 text-xs text-slate-300 hover:border-amber-500/50 hover:text-amber-400 transition-colors"
                >
                  CBE / KBO <span className="text-slate-600">&nearr;</span>
                </a>
              </div>
            </section>
          </div>
        ) : null}
      </div>
    </>
  )
}
