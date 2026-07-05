import { useAuthStore } from '@/store/useAuthStore'
import { useMe } from '@/features/auth/hooks/useAuth'
import { useQuery } from '@tanstack/react-query'
import { getCollections } from '@/features/chat/api/chatApi'
import Badge from '@/components/ui/Badge'
import { BookOpen, Database, Lightbulb } from 'lucide-react'

// Capabilities and sample prompts derived from actual mediassist_pdf source files.
const ROLE_INFO: Record<string, {
  capabilities: string[]
  prompts: { label: string; text: string }[]
}> = {
  doctor: {
    capabilities: [
      'Treatment protocols (treatment_protocols.pdf)',
      'Drug formulary & contraindications (drug_formulary.pdf)',
      'Diagnostic reference guidelines (diagnostic_reference.pdf)',
      'ICU nursing coordination (icu_nursing_procedures.pdf)',
      'General staff policies & HR (staff_handbook, leave_policy)',
    ],
    prompts: [
      { label: 'Treatment protocol', text: 'What is the treatment protocol for hypertension?' },
      { label: 'Drug formulary', text: 'What drugs are available in the formulary for cardiac patients, and are there any contraindications?' },
      { label: 'ICU coordination', text: 'What are the ICU nursing handover procedures for post-operative patients?' },
    ],
  },
  nurse: {
    capabilities: [
      'ICU nursing procedures (icu_nursing_procedures.pdf)',
      'Infection control protocols (infection_control.pdf)',
      'General staff policies & HR (staff_handbook, leave_policy)',
      'Code of conduct & FAQs (code_of_conduct, general_faqs)',
    ],
    prompts: [
      { label: 'Infection control', text: 'What are the infection control steps for central venous catheter care?' },
      { label: 'ICU procedures', text: 'What are the ICU nursing procedures for mechanically ventilated patients?' },
      { label: 'Leave policy', text: 'What is the leave policy for nursing staff working night shifts?' },
    ],
  },
  billing_executive: {
    capabilities: [
      'Billing codes & claim procedures (billing_codes.pdf)',
      'General staff policies & HR (staff_handbook, leave_policy)',
      'SQL analytics: claim counts, totals, revenue trends',
    ],
    prompts: [
      { label: 'Billing codes', text: 'What are the billing codes for outpatient specialist consultations?' },
      { label: 'Claim analytics', text: 'How many insurance claims were submitted and approved this month?' },
      { label: 'Claim process', text: 'What documents are required to resubmit a rejected insurance claim?' },
    ],
  },
  technician: {
    capabilities: [
      'Equipment manuals & maintenance (equipment_manual.pdf)',
      'General staff policies & HR (staff_handbook, leave_policy)',
      'SQL analytics: equipment counts, service status',
    ],
    prompts: [
      { label: 'Maintenance schedule', text: 'What is the recommended maintenance schedule for the MRI machine?' },
      { label: 'Equipment analytics', text: 'How many pieces of equipment are currently overdue for servicing?' },
      { label: 'Safety protocol', text: 'What are the safety protocols for handling and storing medical gas cylinders?' },
    ],
  },
  admin: {
    capabilities: [
      'All collections — full access',
      'Clinical, nursing, billing & equipment documents',
      'SQL analytics across all departments',
    ],
    prompts: [
      { label: 'Clinical + nursing', text: 'Summarise the ICU nursing procedures for sepsis patients and the treatment protocol.' },
      { label: 'Billing analytics', text: 'What is the total revenue generated from inpatient billing codes this quarter?' },
      { label: 'Cross-department', text: 'What equipment maintenance tasks are due, and what is the code of conduct for equipment handling?' },
    ],
  },
}

const COLLECTION_LABELS: Record<string, string> = {
  general: 'General Policies & HR',
  clinical: 'Clinical Protocols',
  nursing: 'Nursing Procedures',
  billing: 'Billing & Claims',
  equipment: 'Equipment Manuals',
}

export default function UserProfile() {
  const { user } = useAuthStore()
  const { data: me } = useMe()
  const profile = me ?? user

  const role = profile?.role ?? ''
  const { data: collectionsData } = useQuery({
    queryKey: ['collections', role],
    queryFn: () => getCollections(role),
    enabled: !!role,
    staleTime: 10 * 60 * 1000,
  })

  const initial = profile?.username?.[0]?.toUpperCase() ?? '?'
  const info = ROLE_INFO[role]

  return (
    <aside className="flex w-72 shrink-0 flex-col gap-0 border-r border-slate-200 bg-white overflow-y-auto">
      {/* Avatar + identity */}
      <div className="flex flex-col items-center gap-2 border-b border-slate-100 bg-sky-50 px-5 py-5">
        <div className="flex h-14 w-14 items-center justify-center rounded-full bg-sky-600 text-xl font-bold text-white shadow">
          {initial}
        </div>
        <div className="text-center">
          <p className="font-semibold text-slate-800">{profile?.username ?? '—'}</p>
          <div className="mt-1.5">
            <Badge label={role} />
          </div>
        </div>
      </div>

      {/* Accessible collections */}
      {collectionsData && collectionsData.collections.length > 0 && (
        <div className="border-b border-slate-100 px-5 py-4">
          <div className="mb-2.5 flex items-center gap-1.5">
            <Database className="h-3.5 w-3.5 text-slate-400" />
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
              My Knowledge Base
            </p>
          </div>
          <ul className="flex flex-col gap-1.5">
            {collectionsData.collections.map((col) => (
              <li key={col} className="flex items-center gap-2 text-xs text-slate-600">
                <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-sky-400" />
                {COLLECTION_LABELS[col] ?? col}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Role capabilities */}
      {info && (
        <div className="border-b border-slate-100 px-5 py-4">
          <div className="mb-2.5 flex items-center gap-1.5">
            <BookOpen className="h-3.5 w-3.5 text-slate-400" />
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
              What I can help with
            </p>
          </div>
          <ul className="flex flex-col gap-1.5">
            {info.capabilities.map((cap) => (
              <li key={cap} className="flex items-start gap-2 text-xs text-slate-600 leading-relaxed">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400" />
                {cap}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Sample prompts */}
      {info && (
        <div className="px-5 py-4">
          <div className="mb-2.5 flex items-center gap-1.5">
            <Lightbulb className="h-3.5 w-3.5 text-slate-400" />
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
              Try asking
            </p>
          </div>
          <ul className="flex flex-col gap-2">
            {info.prompts.map(({ label, text }) => (
              <li key={label} className="rounded-lg border border-slate-100 bg-slate-50 px-3 py-2">
                <p className="mb-0.5 text-[10px] font-semibold uppercase tracking-wide text-sky-500">
                  {label}
                </p>
                <p className="text-xs text-slate-600 leading-relaxed italic">"{text}"</p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </aside>
  )
}
