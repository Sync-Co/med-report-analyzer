import { Utensils, Activity, Pill, FlaskConical } from 'lucide-react'
import type { Recommendation } from '../types'

interface Props {
  recommendations: Recommendation[]
}

const CATEGORY_CONFIG = {
  diet: {
    label: 'Diet',
    Icon: Utensils,
    bg: 'bg-emerald-50',
    border: 'border-emerald-200',
    iconBg: 'bg-emerald-100',
    iconColor: 'text-emerald-600',
    badge: 'bg-emerald-100 text-emerald-700',
  },
  lifestyle: {
    label: 'Lifestyle',
    Icon: Activity,
    bg: 'bg-sky-50',
    border: 'border-sky-200',
    iconBg: 'bg-sky-100',
    iconColor: 'text-sky-600',
    badge: 'bg-sky-100 text-sky-700',
  },
  medication: {
    label: 'Medication',
    Icon: Pill,
    bg: 'bg-violet-50',
    border: 'border-violet-200',
    iconBg: 'bg-violet-100',
    iconColor: 'text-violet-600',
    badge: 'bg-violet-100 text-violet-700',
  },
  tests: {
    label: 'Follow-up Tests',
    Icon: FlaskConical,
    bg: 'bg-orange-50',
    border: 'border-orange-200',
    iconBg: 'bg-orange-100',
    iconColor: 'text-orange-600',
    badge: 'bg-orange-100 text-orange-700',
  },
}

const PRIORITY_BADGE: Record<string, string> = {
  high:   'bg-red-100 text-red-700',
  medium: 'bg-yellow-100 text-yellow-700',
  low:    'bg-gray-100 text-gray-600',
}

export function Recommendations({ recommendations }: Props) {
  if (recommendations.length === 0) {
    return (
      <p className="text-gray-500 text-sm">No recommendations generated.</p>
    )
  }

  // Group by category for display
  const grouped = (['diet', 'lifestyle', 'medication', 'tests'] as const).map(cat => ({
    cat,
    items: recommendations.filter(r => r.category === cat),
  })).filter(g => g.items.length > 0)

  return (
    <div className="space-y-6">
      {grouped.map(({ cat, items }) => {
        const cfg = CATEGORY_CONFIG[cat]
        const { Icon } = cfg
        return (
          <div key={cat}>
            {/* Category header */}
            <div className="flex items-center gap-2 mb-3">
              <div className={`w-8 h-8 rounded-lg ${cfg.iconBg} flex items-center justify-center`}>
                <Icon className={`w-4 h-4 ${cfg.iconColor}`} />
              </div>
              <h3 className="font-semibold text-gray-800">{cfg.label}</h3>
              <span className={`text-xs px-2 py-0.5 rounded-full ${cfg.badge}`}>
                {items.length}
              </span>
            </div>

            <div className="space-y-3">
              {items.map((rec, i) => (
                <div
                  key={i}
                  className={`${cfg.bg} ${cfg.border} border rounded-xl p-4`}
                >
                  <div className="flex items-start justify-between gap-3 mb-1.5">
                    <span className="text-xs font-medium text-gray-500 uppercase tracking-wide">
                      {rec.gap_parameter}
                    </span>
                    <div className="flex items-center gap-1.5 flex-shrink-0">
                      <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${PRIORITY_BADGE[rec.priority] ?? PRIORITY_BADGE.low}`}>
                        {rec.priority} priority
                      </span>
                      <span className="text-xs text-gray-400">{rec.timeframe}</span>
                    </div>
                  </div>
                  <p className="text-sm text-gray-700 leading-relaxed">{rec.recommendation}</p>
                </div>
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}
