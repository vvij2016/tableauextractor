import { useMetadataStore } from './store/metadataStore'
import { FileUpload } from './components/FileUpload/FileUpload'
import { SummaryCards } from './components/SummaryCards/SummaryCards'
import { MetadataTabs } from './components/MetadataTabs/MetadataTabs'
import { ExportBar } from './components/ExportBar/ExportBar'
import './App.css'

export default function App() {
  const { metadata, fileId, filename } = useMetadataStore()

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-t">T</span>
            <span>Tableau Extractor</span>
          </div>
          <span className="subtitle">TWB / TWBX Metadata Analyzer</span>
        </div>
      </header>

      <main className="app-main">
        {!metadata ? (
          <div className="upload-section">
            <h1 className="hero-title">Extract Tableau Workbook Metadata</h1>
            <p className="hero-sub">
              Upload a <code>.twb</code> or <code>.twbx</code> file to explore datasources,
              fields, worksheets, dashboards, and export to Excel or PostgreSQL.
            </p>
            <FileUpload />
          </div>
        ) : (
          <div className="results-section">
            <div className="results-top">
              <SummaryCards
                summary={metadata.summary}
                filename={filename!}
                workbookVersion={metadata.workbook_version}
                sourceBuild={metadata.source_build}
              />
            </div>

            <MetadataTabs metadata={metadata} />

            <ExportBar fileId={fileId!} filename={filename!} />

            <button
              className="upload-another"
              onClick={() => useMetadataStore.getState().reset()}
            >
              Upload another file
            </button>
          </div>
        )}
      </main>
    </div>
  )
}
