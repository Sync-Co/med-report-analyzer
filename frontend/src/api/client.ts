import axios from 'axios'
import type { AnalysisResult } from '../types'

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL ?? '/' })

export async function analyzeReport(file: File): Promise<AnalysisResult> {
  const form = new FormData()
  form.append('file', file)

  const { data } = await api.post<AnalysisResult>('/api/analyze', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}
