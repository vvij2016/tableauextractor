import { Database, Hash, Calculator, Layers, LayoutDashboard, Settings } from 'lucide-react'
import type { WorkbookSummary } from '../../types/metadata'
import styles from './SummaryCards.module.css'

interface Props {
  summary: WorkbookSummary
  filename: string
  workbookVersion: string | null
  sourceBuild: string | null
}

export function SummaryCards({ summary, filename, workbookVersion, sourceBuild }: Props) {
  const cards = [
    { label: 'Datasources', value: summary.total_datasources, icon: Database, color: '#1a6bbf' },
    { label: 'Fields', value: summary.total_fields, icon: Hash, color: '#0d8f6f' },
    { label: 'Calculated Fields', value: summary.total_calculated_fields, icon: Calculator, color: '#8b5cf6' },
    { label: 'Parameters', value: summary.total_parameters, icon: Settings, color: '#d97706' },
    { label: 'Worksheets', value: summary.total_worksheets, icon: Layers, color: '#dc2626' },
    { label: 'Dashboards', value: summary.total_dashboards, icon: LayoutDashboard, color: '#059669' },
  ]

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2 className={styles.filename}>{filename}</h2>
        <div className={styles.meta}>
          {workbookVersion && <span>Version {workbookVersion}</span>}
          {sourceBuild && <span>Build {sourceBuild}</span>}
        </div>
      </div>
      <div className={styles.grid}>
        {cards.map((card) => {
          const Icon = card.icon
          return (
            <div key={card.label} className={styles.card} style={{ borderTopColor: card.color }}>
              <div className={styles.cardIcon} style={{ color: card.color }}>
                <Icon size={24} />
              </div>
              <div className={styles.cardValue} style={{ color: card.color }}>
                {card.value}
              </div>
              <div className={styles.cardLabel}>{card.label}</div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
