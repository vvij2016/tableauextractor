import { useCallback, useState } from 'react'
import { Upload, FileText, AlertCircle } from 'lucide-react'
import { uploadFile, fetchMetadata } from '../../api/tableauApi'
import { useMetadataStore } from '../../store/metadataStore'
import styles from './FileUpload.module.css'

export function FileUpload() {
  const [dragging, setDragging] = useState(false)
  const { loading, error, setLoading, setError, setMetadata, reset } = useMetadataStore()

  const processFile = useCallback(async (file: File) => {
    if (!file.name.match(/\.(twb|twbx)$/i)) {
      setError('Only .twb and .twbx files are supported')
      return
    }
    reset()
    setLoading(true)
    try {
      const { file_id, filename } = await uploadFile(file)
      const metadata = await fetchMetadata(file_id)
      setMetadata(file_id, filename, metadata)
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Upload failed'
      setError(msg)
    }
  }, [reset, setLoading, setError, setMetadata])

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) processFile(file)
  }, [processFile])

  const onInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) processFile(file)
    e.target.value = ''
  }

  return (
    <div className={styles.wrapper}>
      <label
        className={`${styles.dropzone} ${dragging ? styles.dragging : ''} ${loading ? styles.disabled : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <input
          type="file"
          accept=".twb,.twbx"
          className={styles.hiddenInput}
          onChange={onInputChange}
          disabled={loading}
        />
        {loading ? (
          <div className={styles.loadingState}>
            <div className={styles.spinner} />
            <span>Parsing workbook...</span>
          </div>
        ) : (
          <div className={styles.idleState}>
            <Upload size={40} className={styles.icon} />
            <p className={styles.primaryText}>Drop your Tableau file here</p>
            <p className={styles.secondaryText}>or click to browse</p>
            <div className={styles.filetypes}>
              <FileText size={14} />
              <span>.twb &amp; .twbx supported</span>
            </div>
          </div>
        )}
      </label>
      {error && (
        <div className={styles.error}>
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}
    </div>
  )
}
