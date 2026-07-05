import { clsx } from 'clsx'

const roleColors: Record<string, string> = {
  doctor: 'bg-blue-100 text-blue-700',
  nurse: 'bg-green-100 text-green-700',
  billing_executive: 'bg-amber-100 text-amber-700',
  technician: 'bg-purple-100 text-purple-700',
  admin: 'bg-red-100 text-red-700',
  rag: 'bg-sky-100 text-sky-700',
  sql: 'bg-orange-100 text-orange-700',
}

interface BadgeProps {
  label: string
  className?: string
}

export default function Badge({ label, className }: BadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
        roleColors[label] ?? 'bg-slate-100 text-slate-600',
        className,
      )}
    >
      {label.replace('_', ' ')}
    </span>
  )
}
