import type { WorksheetInfo } from '../../types/metadata'

interface Props {
  worksheets: WorksheetInfo[]
}

export function FiltersTab({ worksheets }: Props) {
  const allFilters = worksheets.flatMap((ws) =>
    ws.filters.map((f) => ({ ...f, worksheet_name: ws.name }))
  )

  if (!allFilters.length) return <div className="empty-state">No filters found</div>

  return (
    <table className="meta-table">
      <thead>
        <tr>
          <th>Worksheet</th>
          <th>Filter Class</th>
          <th>Column / Field</th>
          <th>Datasource</th>
        </tr>
      </thead>
      <tbody>
        {allFilters.map((f, i) => (
          <tr key={i}>
            <td>{f.worksheet_name}</td>
            <td>{f.filter_class || '—'}</td>
            <td>{f.column_reference || '—'}</td>
            <td>{f.datasource_name || '—'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
