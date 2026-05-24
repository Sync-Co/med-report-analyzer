import { useCallback, useState } from 'react'
import { Upload, FileText, AlertCircle } from 'lucide-react'

interface Props {
  onUpload: (file: File) => void
  isLoading: boolean
}

export function FileUpload({ onUpload, isLoading }: Props) {
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const validate = (file: File): string | null => {
    if (!file.name.toLowerCase().endsWith('.pdf'))
      return 'Only PDF files are accepted.'
    if (file.size > 20 * 1024 * 1024)
      return 'File must be under 20 MB.'
    return null
  }

  const handleFile = useCallback(
    (file: File) => {
      const err = validate(file)
      if (err) { setError(err); return }
      setError(null)
      onUpload(file)
    },
    [onUpload]
  )

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  const onInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) handleFile(file)
    e.target.value = ''
  }

  return (
    <div className="w-full max-w-2xl mx-auto">
      <label
        onDrop={onDrop}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        className={`
          flex flex-col items-center justify-center gap-4
          border-2 border-dashed rounded-2xl p-12 cursor-pointer
          transition-all duration-200
          ${dragOver
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-300 bg-white hover:border-blue-400 hover:bg-blue-50/40'}
          ${isLoading ? 'opacity-60 pointer-events-none' : ''}
        `}
      >
        <input
          type="file"
          accept=".pdf"
          className="hidden"
          onChange={onInputChange}
          disabled={isLoading}
        />

        <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center">
          <Upload className="w-8 h-8 text-blue-600" />
        </div>

        <div className="text-center">
          <p className="text-lg font-semibold text-gray-800">
            {isLoading ? 'Analyzing your report…' : 'Upload Medical Report'}
          </p>
          <p className="text-sm text-gray-500 mt-1">
            Drag &amp; drop a PDF here, or click to browse
          </p>
          <p className="text-xs text-gray-400 mt-1">PDF only · max 20 MB</p>
        </div>

        <div className="flex items-center gap-2 text-xs text-gray-400">
          <FileText className="w-4 h-4" />
          <span>Blood tests, CBC, liver panel, lipid profile, thyroid, and more</span>
        </div>
      </label>

      {error && (
        <div className="mt-3 flex items-center gap-2 text-red-600 text-sm bg-red-50 border border-red-200 rounded-lg px-4 py-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          {error}
        </div>
      )}
    </div>
  )
}
