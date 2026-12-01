import { useState, useMemo } from 'react'
import type { FieldInfo } from '../../types/metadata'

interface Props {
  fields: FieldInfo[]
}

export function FieldsTab({ fields }: Props) {
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState('all')
  const [dsFilter, setDsFilter] = useState('all')
  const [calcFilter, setCalcFilter] = useState('all')

  const datasources = useMemo(() => Array.from(new Set(fields.map((f) => f.datasource_name))), [fields])

  const filtered = useMemo(() => fields.filter((f) => {
    if (search && !f.field_name.toLowerCase().includes(search.toLowerCase()) &&
        !f.caption.toLowerCase().includes(search.toLowerCase())) return false
    if (roleFilter !== 'all' && f.role !== roleFilter) return false
    if (dsFilter !== 'all' && f.datasource_name !== dsFilter) return false
    if (calcFilter === 'calc' && !f.is_calculated) return false
    if (calcFilter === 'raw' && f.is_calculated) return false
    return true
  }), [fields, search, roleFilter, dsFilter, calcFilter])

  return (
    <div>
      <div className="filter-row">
        <input
          type="search"
          className="search-bar"
          placeholder="Search fields..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select className="filter-select" value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)}>
          <option value="all">All Roles</option>
          <option value="dimension">Dimension</option>
          <option value="measure">Measure</option>
        </select>
        <select className="filter-select" value={dsFilter} onChange={(e) => setDsFilter(e.target.value)}>
          <option value="all">All Datasources</option>
          {datasources.map((ds) => <option key={ds} value={ds}>{ds}</option>)}
        </select>
        <select className="filter-select" value={calcFilter} onChange={(e) => setCalcFilter(e.target.value)}>
          <option value="all">All Types</option>
          <option value="calc">Calculated Only</option>
          <option value="raw">Raw Fields Only</option>
        </select>
        <span style={{ fontSize: '0.85rem', color: '#888' }}>{filtered.length} of {fields.length}</span>
      </div>

      {filtered.length === 0 ? (
        <div className="empty-state">No fields match the current filters</div>
      ) : (
        <table className="meta-table">
          <thead>
            <tr>
              <th>Field Name</th>
              <th>Caption</th>
              <th>Role</th>
              <th>Data Type</th>
              <th>Datasource</th>
              <th>Source Table</th>
              <th>Formula</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((f, i) => (
              <tr key={i}>
                <td>
                  <span style={{ fontWeight: 500 }}>{f.field_name}</span>
                  {f.is_calculated && <span className="badge-calc" style={{ marginLeft: 6 }}>calc</span>}
                </td>
                <td>{f.caption !== f.field_name ? f.caption : '—'}</td>
                <td>
                  {f.role === 'dimension'
                    ? <span className="badge-dim">dim</span>
                    : f.role === 'measure'
                    ? <span className="badge-meas">meas</span>
                    : f.role || '—'}
                </td>
                <td>{f.data_type || '—'}</td>
                <td>{f.datasource_name}</td>
                <td>{f.source_table || '—'}</td>
                <td>
                  {f.formula
                    ? <code className="formula-code">{f.formula}</code>
                    : '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
