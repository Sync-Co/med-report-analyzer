import { useState } from 'react'
import { User, AlertTriangle, BookOpen, Table2, RotateCcw } from 'lucide-react'
import type { AnalysisResult } from '../types'
import { CriticalGaps } from './CriticalGaps'
import { Recommendations } from './Recommendations'
import { ParameterTable } from './ParameterTable'

interface Props {
  result: AnalysisResult
  onReset: () => void
}

type Tab = 'gaps' | 'recommendations' | 'all'

export function AnalysisResults({ result, onReset }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>('gaps')

  const { patient_info: p, critical_gaps, recommendations, summary, parameters } = result

  const criticalCount = critical_gaps.filter(g => g.severity === 'critical').length
  const warningCount  = critical_gaps.filter(g => g.severity === 'warning').length

  return (
    <div className="w-full max-w-4xl mx-auto space-y-6">
      {/* Header bar */}
      <div className="bg-white rounded-2xl border border-gray-200 p-5 shadow-sm">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          {/* Patient info */}
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
              <User className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <p className="font-bold text-gray-900 text-lg">{p.name || 'Unknown Patient'}</p>
              <p className="text-sm text-gray-500">
                {[p.age && `Age ${p.age}`, p.gender !== 'unknown' && p.gender, p.report_date]
                  .filter(Boolean).join(' · ')}
              </p>
              {p.lab_name && (
                <p className="text-xs text-gray-400 mt-0.5">{p.lab_name}</p>
              )}
            </div>
          </div>

          {/* Stats */}
          <div className="flex gap-3 flex-wrap">
            <div className="text-center px-4 py-2 bg-gray-50 rounded-xl">
              <p className="text-2xl font-bold text-gray-900">{parameters.length}</p>
              <p className="text-xs text-gray-500">Parameters</p>
            </div>
            {criticalCount > 0 && (
              <div className="text-center px-4 py-2 bg-red-50 rounded-xl">
                <p className="text-2xl font-bold text-red-700">{criticalCount}</p>
                <p className="text-xs text-red-500">Critical</p>
              </div>
            )}
            {warningCount > 0 && (
              <div className="text-center px-4 py-2 bg-amber-50 rounded-xl">
                <p className="text-2xl font-bold text-amber-700">{warningCount}</p>
                <p className="text-xs text-amber-500">Warnings</p>
              </div>
            )}
          </div>
        </div>

        {/* Summary */}
        {summary && (
          <div className="mt-4 p-4 bg-blue-50 border border-blue-100 rounded-xl">
            <p className="text-sm text-blue-800 leading-relaxed">{summary}</p>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
        <div className="flex border-b border-gray-200">
          {([
            { id: 'gaps',            label: 'Critical Gaps',     Icon: AlertTriangle, count: critical_gaps.length },
            { id: 'recommendations', label: 'Recommendations',   Icon: BookOpen,      count: recommendations.length },
            { id: 'all',             label: 'All Parameters',    Icon: Table2,        count: parameters.length },
          ] as const).map(({ id, label, Icon, count }) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`
                flex items-center gap-2 px-5 py-4 text-sm font-medium border-b-2 transition-colors
                ${activeTab === id
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'}
              `}
            >
              <Icon className="w-4 h-4" />
              <span className="hidden sm:inline">{label}</span>
              <span className="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded-full">
                {count}
              </span>
            </button>
          ))}
        </div>

        <div className="p-6">
          {activeTab === 'gaps'            && <CriticalGaps gaps={critical_gaps} />}
          {activeTab === 'recommendations' && <Recommendations recommendations={recommendations} />}
          {activeTab === 'all'             && <ParameterTable parameters={parameters} />}
        </div>
      </div>

      {/* Reset */}
      <div className="text-center">
        <button
          onClick={onReset}
          className="inline-flex items-center gap-2 px-5 py-2.5 text-sm font-medium text-gray-600
                     bg-white border border-gray-300 rounded-xl hover:bg-gray-50 transition-colors"
        >
          <RotateCcw className="w-4 h-4" />
          Analyze another report
        </button>
      </div>

      {/* Disclaimer */}
      <p className="text-xs text-center text-gray-400 pb-4">
        This analysis is for informational purposes only and does not constitute medical advice.
        Always consult a qualified healthcare professional before making any health decisions.
      </p>
    </div>
  )
}
