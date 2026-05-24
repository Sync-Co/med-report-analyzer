import { AlertTriangle, AlertCircle, TrendingUp, TrendingDown } from 'lucide-react'
import type { CriticalGap } from '../types'

interface Props {
  gaps: CriticalGap[]
}

const SEVERITY_CONFIG = {
  critical: {
    bg: 'bg-red-50',
    border: 'border-red-200',
    badge: 'bg-red-100 text-red-700',
    icon: AlertCircle,
    iconColor: 'text-red-500',
    label: 'Critical',
  },
  warning: {
    bg: 'bg-amber-50',
    border: 'border-amber-200',
    badge: 'bg-amber-100 text-amber-700',
    icon: AlertTriangle,
    iconColor: 'text-amber-500',
    label: 'Warning',
  },
}

export function CriticalGaps({ gaps }: Props) {
  if (gaps.length === 0) {
    return (
      <div className="bg-green-50 border border-green-200 rounded-xl p-6 text-center">
        <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
          <svg className="w-6 h-6 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        </div>
        <p className="font-semibold text-green-800">All parameters within normal range</p>
        <p className="text-green-600 text-sm mt-1">No critical gaps detected in this report.</p>
      </div>
    )
  }

  const critical = gaps.filter(g => g.severity === 'critical')
  const warnings = gaps.filter(g => g.severity === 'warning')

  return (
    <div className="space-y-4">
      {/* Summary chips */}
      <div className="flex gap-3 flex-wrap">
        {critical.length > 0 && (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-red-100 text-red-700 text-sm font-medium">
            <AlertCircle className="w-4 h-4" />
            {critical.length} Critical
          </span>
        )}
        {warnings.length > 0 && (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-100 text-amber-700 text-sm font-medium">
            <AlertTriangle className="w-4 h-4" />
            {warnings.length} Warning
          </span>
        )}
      </div>

      {/* Cards — critical first */}
      {[...critical, ...warnings].map((gap, i) => {
        const cfg = SEVERITY_CONFIG[gap.severity]
        const Icon = cfg.icon
        const DirectionIcon = gap.deviation_direction === 'HIGH' ? TrendingUp : TrendingDown
        const directionColor = gap.deviation_direction === 'HIGH' ? 'text-red-500' : 'text-blue-500'

        return (
          <div
            key={i}
            className={`${cfg.bg} ${cfg.border} border rounded-xl p-5 transition-shadow hover:shadow-md`}
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-start gap-3 flex-1">
                <Icon className={`w-5 h-5 mt-0.5 flex-shrink-0 ${cfg.iconColor}`} />
                <div className="flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2 mb-1">
                    <span className="font-bold text-gray-900 text-base">{gap.full_name}</span>
                    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${cfg.badge}`}>
                      {cfg.label}
                    </span>
                    <span className="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">
                      {gap.organ_system}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">{gap.description}</p>
                </div>
              </div>

              {/* Value box */}
              <div className="text-right flex-shrink-0">
                <div className="flex items-center gap-1 justify-end">
                  <DirectionIcon className={`w-4 h-4 ${directionColor}`} />
                  <span className="font-bold text-xl text-gray-900">{gap.value}</span>
                </div>
                <p className="text-xs text-gray-500 mt-0.5">Normal: {gap.normal_range}</p>
                {gap.percentage_deviation !== null && (
                  <p className={`text-xs font-medium mt-0.5 ${directionColor}`}>
                    {gap.deviation_direction === 'HIGH' ? '+' : '-'}
                    {gap.percentage_deviation.toFixed(0)}% from normal
                  </p>
                )}
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
