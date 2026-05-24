const STEPS = [
  { label: 'Extracting text from PDF…', delay: 0 },
  { label: 'Parsing medical parameters…', delay: 3000 },
  { label: 'Analyzing deviations from normal ranges…', delay: 8000 },
  { label: 'Generating personalized recommendations…', delay: 14000 },
]

export function LoadingState() {
  return (
    <div className="w-full max-w-2xl mx-auto text-center py-12">
      {/* Pulse ring */}
      <div className="relative w-20 h-20 mx-auto mb-8">
        <div className="absolute inset-0 rounded-full bg-blue-200 animate-ping opacity-60" />
        <div className="relative w-20 h-20 rounded-full bg-blue-100 flex items-center justify-center">
          <svg className="w-10 h-10 text-blue-600 animate-spin" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4l3-3-3-3v4a8 8 0 00-8 8h4z" />
          </svg>
        </div>
      </div>

      <h2 className="text-xl font-bold text-gray-800 mb-2">
        Analyzing your medical report
      </h2>
      <p className="text-gray-500 text-sm mb-8">
        Our AI agents are working through your report. This may take 20–40 seconds.
      </p>

      {/* Step list */}
      <div className="space-y-3 text-left max-w-sm mx-auto">
        {STEPS.map((step, i) => (
          <div key={i} className="flex items-center gap-3">
            <div className="w-2 h-2 rounded-full bg-blue-400 animate-pulse flex-shrink-0" />
            <span className="text-sm text-gray-600">{step.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
