from pydantic import BaseModel
from typing import Optional


class ConnectionInfo(BaseModel):
    connection_type: Optional[str] = None
    connection_file: Optional[str] = None
    connection_server: Optional[str] = None
    connection_dbname: Optional[str] = None
    connection_schema: Optional[str] = None


class DatasourceInfo(BaseModel):
    name: str
    caption: str
    source_tables: list[str] = []
    connection: Optional[ConnectionInfo] = None


class FieldInfo(BaseModel):
    datasource_name: str
    field_name: str
    caption: str
    role: Optional[str] = None
    data_type: Optional[str] = None
    field_type: Optional[str] = None
    is_calculated: bool = False
    formula: Optional[str] = None
    default_format: Optional[str] = None
    source_table: Optional[str] = None
    aggregation: Optional[str] = None


class ParameterInfo(BaseModel):
    parameter_name: str
    caption: str
    data_type: Optional[str] = None
    current_value: Optional[str] = None
    domain_type: Optional[str] = None
    min_value: Optional[str] = None
    max_value: Optional[str] = None


class FilterInfo(BaseModel):
    worksheet_name: str
    filter_class: Optional[str] = None
    column_reference: Optional[str] = None
    datasource_name: Optional[str] = None


class WorksheetInfo(BaseModel):
    name: str
    datasources_used: list[str] = []
    fields_used: list[str] = []
    rows_shelf: Optional[str] = None
    cols_shelf: Optional[str] = None
    mark_type: Optional[str] = None
    filters: list[FilterInfo] = []


class DashboardInfo(BaseModel):
    name: str
    worksheets: list[str] = []
    worksheet_count: int = 0


class WorkbookSummary(BaseModel):
    total_datasources: int = 0
    total_fields: int = 0
    total_calculated_fields: int = 0
    total_parameters: int = 0
    total_worksheets: int = 0
    total_dashboards: int = 0


class WorkbookMetadata(BaseModel):
    file_id: str
    filename: str
    workbook_version: Optional[str] = None
    source_build: Optional[str] = None
    summary: WorkbookSummary
    datasources: list[DatasourceInfo] = []
    fields: list[FieldInfo] = []
    parameters: list[ParameterInfo] = []
    worksheets: list[WorksheetInfo] = []
    dashboards: list[DashboardInfo] = []


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    file_type: str


class ExportPostgresRequest(BaseModel):
    connection_string: Optional[str] = None


class ExportPostgresResponse(BaseModel):
    status: str
    tables_written: list[str] = []
    row_counts: dict[str, int] = {}
