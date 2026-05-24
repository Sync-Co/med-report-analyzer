import { useState } from 'react'
import { Activity } from 'lucide-react'
import { FileUpload } from './components/FileUpload'
import { LoadingState } from './components/LoadingState'
import { AnalysisResults } from './components/AnalysisResults'
import { analyzeReport } from './api/client'
import type { AnalysisResult } from './types'

type AppState = 'idle' | 'loading' | 'result' | 'error'

export default function App() {
  const [appState, setAppState] = useState<AppState>('idle')
  const [result, setResult]     = useState<AnalysisResult | null>(null)
  const [error, setError]       = useState<string | null>(null)

  const handleUpload = async (file: File) => {
    setAppState('loading')
    setError(null)
    try {
      const data = await analyzeReport(file)
      setResult(data)
      setAppState('result')
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'An unexpected error occurred. Please try again.'
      setError(msg)
      setAppState('error')
    }
  }

  const handleReset = () => {
    setAppState('idle')
    setResult(null)
    setError(null)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/30 to-white">
      {/* Nav */}
      <header className="bg-white/80 backdrop-blur border-b border-gray-100 sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center gap-2">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <Activity className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-gray-900 text-lg">MedAnalyzer</span>
          <span className="text-xs text-gray-400 ml-1 hidden sm:inline">
            AI-powered health report analysis
          </span>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-10">
        {/* Hero — shown only on idle/error */}
        {(appState === 'idle' || appState === 'error') && (
          <div className="text-center mb-10">
            <h1 className="text-3xl sm:text-4xl font-extrabold text-gray-900 mb-3">
              Understand Your Health Report
            </h1>
            <p className="text-gray-500 max-w-xl mx-auto">
              Upload any medical lab report PDF and our multi-agent AI will identify
              critical deviations and give you clear, actionable recommendations.
            </p>
          </div>
        )}

        {appState === 'idle' && (
          <FileUpload onUpload={handleUpload} isLoading={false} />
        )}

        {appState === 'loading' && <LoadingState />}

        {appState === 'error' && (
          <>
            <div className="max-w-2xl mx-auto mb-6 bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm">
              <strong>Error:</strong> {error}
            </div>
            <FileUpload onUpload={handleUpload} isLoading={false} />
          </>
        )}

        {appState === 'result' && result && (
          <AnalysisResults result={result} onReset={handleReset} />
        )}
      </main>
    </div>
  )
}
