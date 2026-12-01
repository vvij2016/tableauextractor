import { useState } from 'react'
import type { WorkbookMetadata } from '../../types/metadata'
import { DatasourcesTab } from './DatasourcesTab'
import { FieldsTab } from './FieldsTab'
import { WorksheetsTab } from './WorksheetsTab'
import { DashboardsTab } from './DashboardsTab'
import { FiltersTab } from './FiltersTab'
import { ParametersTab } from './ParametersTab'
import styles from './MetadataTabs.module.css'

const TABS = ['Datasources', 'Fields', 'Worksheets', 'Dashboards', 'Filters', 'Parameters'] as const
type Tab = typeof TABS[number]

interface Props {
  metadata: WorkbookMetadata
}

export function MetadataTabs({ metadata }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>('Fields')

  const counts: Record<Tab, number> = {
    Datasources: metadata.datasources.length,
    Fields: metadata.fields.length,
    Worksheets: metadata.worksheets.length,
    Dashboards: metadata.dashboards.length,
    Filters: metadata.worksheets.reduce((acc, ws) => acc + ws.filters.length, 0),
    Parameters: metadata.parameters.length,
  }

  return (
    <div className={styles.container}>
      <div className={styles.tabList} role="tablist">
        {TABS.map((tab) => (
          <button
            key={tab}
            role="tab"
            aria-selected={activeTab === tab}
            className={`${styles.tab} ${activeTab === tab ? styles.activeTab : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab}
            <span className={styles.badge}>{counts[tab]}</span>
          </button>
        ))}
      </div>
      <div className={styles.tabContent}>
        {activeTab === 'Datasources' && <DatasourcesTab datasources={metadata.datasources} />}
        {activeTab === 'Fields' && <FieldsTab fields={metadata.fields} />}
        {activeTab === 'Worksheets' && <WorksheetsTab worksheets={metadata.worksheets} />}
        {activeTab === 'Dashboards' && <DashboardsTab dashboards={metadata.dashboards} />}
        {activeTab === 'Filters' && <FiltersTab worksheets={metadata.worksheets} />}
        {activeTab === 'Parameters' && <ParametersTab parameters={metadata.parameters} />}
      </div>
    </div>
  )
}
