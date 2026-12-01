import type { DatasourceInfo } from '../../types/metadata'

interface Props {
  datasources: DatasourceInfo[]
}

export function DatasourcesTab({ datasources }: Props) {
  if (!datasources.length) return <div className="empty-state">No datasources found</div>

  return (
    <table className="meta-table">
      <thead>
        <tr>
          <th>Caption</th>
          <th>Internal Name</th>
          <th>Connection Type</th>
          <th>File / Server</th>
          <th>Source Tables</th>
        </tr>
      </thead>
      <tbody>
        {datasources.map((ds) => (
          <tr key={ds.name}>
            <td><strong>{ds.caption}</strong></td>
            <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', color: '#777' }}>{ds.name}</td>
            <td>{ds.connection?.connection_type || '—'}</td>
            <td>{ds.connection?.connection_file || ds.connection?.connection_server || '—'}</td>
            <td>
              {ds.source_tables.length > 0
                ? ds.source_tables.map((t) => <span key={t} className="chip">{t}</span>)
                : '—'}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
