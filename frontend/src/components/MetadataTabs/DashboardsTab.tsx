import type { DashboardInfo } from '../../types/metadata'

interface Props {
  dashboards: DashboardInfo[]
}

export function DashboardsTab({ dashboards }: Props) {
  if (!dashboards.length) return <div className="empty-state">No dashboards found</div>

  return (
    <table className="meta-table">
      <thead>
        <tr>
          <th>Dashboard</th>
          <th>Worksheet Count</th>
          <th>Worksheets</th>
        </tr>
      </thead>
      <tbody>
        {dashboards.map((db) => (
          <tr key={db.name}>
            <td><strong>{db.name}</strong></td>
            <td>{db.worksheet_count}</td>
            <td>
              {db.worksheets.map((ws) => (
                <span key={ws} className="chip">{ws}</span>
              ))}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
