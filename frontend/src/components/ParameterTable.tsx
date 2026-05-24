import type { Parameter } from '../types'

interface Props {
  parameters: Parameter[]
}

const STATUS_STYLE: Record<string, string> = {
  high:    'bg-red-100 text-red-700',
  low:     'bg-blue-100 text-blue-700',
  normal:  'bg-green-100 text-green-700',
  unknown: 'bg-gray-100 text-gray-500',
}

export function ParameterTable({ parameters }: Props) {
  if (parameters.length === 0) {
    return <p className="text-gray-400 text-sm">No parameters extracted.</p>
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-200">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-gray-50 border-b border-gray-200">
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Test</th>
            <th className="text-right px-4 py-3 font-semibold text-gray-600">Value</th>
            <th className="text-right px-4 py-3 font-semibold text-gray-600 hidden sm:table-cell">Unit</th>
            <th className="text-right px-4 py-3 font-semibold text-gray-600 hidden md:table-cell">Reference</th>
            <th className="text-center px-4 py-3 font-semibold text-gray-600">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {parameters.map((p, i) => (
            <tr key={i} className="hover:bg-gray-50 transition-colors">
              <td className="px-4 py-3">
                <span className="font-medium text-gray-900">{p.full_name || p.name}</span>
                {p.full_name && p.name !== p.full_name && (
                  <span className="block text-xs text-gray-400">{p.name}</span>
                )}
              </td>
              <td className="px-4 py-3 text-right font-mono font-semibold text-gray-800">
                {p.value}
              </td>
              <td className="px-4 py-3 text-right text-gray-500 hidden sm:table-cell">{p.unit}</td>
              <td className="px-4 py-3 text-right text-gray-400 hidden md:table-cell">
                {p.reference_range || '—'}
              </td>
              <td className="px-4 py-3 text-center">
                <span className={`inline-block text-xs font-medium px-2 py-0.5 rounded-full capitalize ${STATUS_STYLE[p.status] ?? STATUS_STYLE.unknown}`}>
                  {p.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
