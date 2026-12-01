import { useState } from 'react'
import { Download, Database, CheckCircle, XCircle } from 'lucide-react'
import { downloadExcel, writeToPostgres } from '../../api/tableauApi'
import styles from './ExportBar.module.css'

interface Props {
  fileId: string
  filename: string
}

type PgStatus = 'idle' | 'loading' | 'success' | 'error'

export function ExportBar({ fileId, filename }: Props) {
  const [excelLoading, setExcelLoading] = useState(false)
  const [pgStatus, setPgStatus] = useState<PgStatus>('idle')
  const [pgMessage, setPgMessage] = useState('')
  const [showPgForm, setShowPgForm] = useState(false)
  const [pgConnStr, setPgConnStr] = useState('')

  const handleExcel = async () => {
    setExcelLoading(true)
    try {
      await downloadExcel(fileId, filename)
    } finally {
      setExcelLoading(false)
    }
  }

  const handlePostgres = async () => {
    setPgStatus('loading')
    try {
      const result = await writeToPostgres(fileId, pgConnStr || undefined)
      const total = Object.values(result.row_counts).reduce((a, b) => a + b, 0)
      setPgMessage(`Written ${total} rows across ${result.tables_written.length} tables`)
      setPgStatus('success')
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Write failed'
      setPgMessage(msg)
      setPgStatus('error')
    }
  }

  return (
    <div className={styles.bar}>
      <div className={styles.left}>
        <span className={styles.label}>Export</span>
      </div>
      <div className={styles.actions}>
        <button
          className={styles.btnExcel}
          onClick={handleExcel}
          disabled={excelLoading}
        >
          <Download size={16} />
          {excelLoading ? 'Generating...' : 'Export to Excel'}
        </button>

        <button
          className={styles.btnPg}
          onClick={() => setShowPgForm(!showPgForm)}
        >
          <Database size={16} />
          Write to PostgreSQL
        </button>
      </div>

      {showPgForm && (
        <div className={styles.pgForm}>
          <input
            type="text"
            placeholder="postgresql://user:pass@host:5432/db  (leave blank to use default)"
            value={pgConnStr}
            onChange={(e) => setPgConnStr(e.target.value)}
            className={styles.pgInput}
          />
          <button
            className={styles.btnPgSubmit}
            onClick={handlePostgres}
            disabled={pgStatus === 'loading'}
          >
            {pgStatus === 'loading' ? 'Writing...' : 'Write'}
          </button>

          {pgStatus === 'success' && (
            <div className={styles.successMsg}>
              <CheckCircle size={16} /> {pgMessage}
            </div>
          )}
          {pgStatus === 'error' && (
            <div className={styles.errorMsg}>
              <XCircle size={16} /> {pgMessage}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
