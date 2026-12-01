export interface ConnectionInfo {
  connection_type: string | null
  connection_file: string | null
  connection_server: string | null
  connection_dbname: string | null
  connection_schema: string | null
}

export interface DatasourceInfo {
  name: string
  caption: string
  source_tables: string[]
  connection: ConnectionInfo | null
}

export interface FieldInfo {
  datasource_name: string
  field_name: string
  caption: string
  role: string | null
  data_type: string | null
  field_type: string | null
  is_calculated: boolean
  formula: string | null
  default_format: string | null
  source_table: string | null
  aggregation: string | null
}

export interface ParameterInfo {
  parameter_name: string
  caption: string
  data_type: string | null
  current_value: string | null
  domain_type: string | null
  min_value: string | null
  max_value: string | null
}

export interface FilterInfo {
  worksheet_name: string
  filter_class: string | null
  column_reference: string | null
  datasource_name: string | null
}

export interface WorksheetInfo {
  name: string
  datasources_used: string[]
  fields_used: string[]
  rows_shelf: string | null
  cols_shelf: string | null
  mark_type: string | null
  filters: FilterInfo[]
}

export interface DashboardInfo {
  name: string
  worksheets: string[]
  worksheet_count: number
}

export interface WorkbookSummary {
  total_datasources: number
  total_fields: number
  total_calculated_fields: number
  total_parameters: number
  total_worksheets: number
  total_dashboards: number
}

export interface WorkbookMetadata {
  file_id: string
  filename: string
  workbook_version: string | null
  source_build: string | null
  summary: WorkbookSummary
  datasources: DatasourceInfo[]
  fields: FieldInfo[]
  parameters: ParameterInfo[]
  worksheets: WorksheetInfo[]
  dashboards: DashboardInfo[]
}

export interface UploadResponse {
  file_id: string
  filename: string
  file_type: string
}
