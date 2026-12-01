import type { ParameterInfo } from '../../types/metadata'

interface Props {
  parameters: ParameterInfo[]
}

export function ParametersTab({ parameters }: Props) {
  if (!parameters.length) return <div className="empty-state">No parameters found</div>

  return (
    <table className="meta-table">
      <thead>
        <tr>
          <th>Name</th>
          <th>Caption</th>
          <th>Data Type</th>
          <th>Current Value</th>
          <th>Domain Type</th>
          <th>Min</th>
          <th>Max</th>
        </tr>
      </thead>
      <tbody>
        {parameters.map((p, i) => (
          <tr key={i}>
            <td>{p.parameter_name}</td>
            <td>{p.caption !== p.parameter_name ? p.caption : '—'}</td>
            <td>{p.data_type || '—'}</td>
            <td>{p.current_value || '—'}</td>
            <td>{p.domain_type || '—'}</td>
            <td>{p.min_value || '—'}</td>
            <td>{p.max_value || '—'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
