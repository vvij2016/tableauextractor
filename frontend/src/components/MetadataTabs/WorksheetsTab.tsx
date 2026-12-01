import type { WorksheetInfo } from '../../types/metadata'

interface Props {
  worksheets: WorksheetInfo[]
}

export function WorksheetsTab({ worksheets }: Props) {
  if (!worksheets.length) return <div className="empty-state">No worksheets found</div>

  return (
    <table className="meta-table">
      <thead>
        <tr>
          <th>Worksheet</th>
          <th>Mark Type</th>
          <th>Datasources</th>
          <th>Fields Used</th>
          <th>Filters</th>
          <th>Rows Shelf</th>
          <th>Cols Shelf</th>
        </tr>
      </thead>
      <tbody>
        {worksheets.map((ws) => (
          <tr key={ws.name}>
            <td><strong>{ws.name}</strong></td>
            <td>{ws.mark_type || '—'}</td>
            <td>
              {ws.datasources_used.map((ds) => <span key={ds} className="chip">{ds}</span>)}
            </td>
            <td style={{ color: '#555' }}>{ws.fields_used.length} fields</td>
            <td>{ws.filters.length}</td>
            <td style={{ fontFamily: 'monospace', fontSize: '0.78rem', color: '#666', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {ws.rows_shelf || '—'}
            </td>
            <td style={{ fontFamily: 'monospace', fontSize: '0.78rem', color: '#666', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {ws.cols_shelf || '—'}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
