export interface PatientInfo {
  name: string
  age: string
  gender: string
  report_date: string
  lab_name: string
}

export interface Parameter {
  name: string
  full_name: string
  value: string
  unit: string
  reference_range: string
  status: 'normal' | 'high' | 'low' | 'unknown'
}

export interface CriticalGap {
  parameter: string
  full_name: string
  value: string
  unit: string
  normal_range: string
  deviation_direction: 'HIGH' | 'LOW'
  severity: 'critical' | 'warning'
  percentage_deviation: number | null
  organ_system: string
  description: string
}

export interface Recommendation {
  gap_parameter: string
  category: 'diet' | 'lifestyle' | 'medication' | 'tests'
  recommendation: string
  priority: 'high' | 'medium' | 'low'
  timeframe: string
}

export interface AnalysisResult {
  status: 'success' | 'error'
  file_name: string
  patient_info: PatientInfo
  parameters: Parameter[]
  critical_gaps: CriticalGap[]
  recommendations: Recommendation[]
  summary: string
  error?: string
  processing_steps: string[]
}
