from pathlib import Path
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime

from app.models.schemas import WorkbookMetadata


HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def _write_sheet(wb: Workbook, sheet_name: str, table_name: str, headers: list[str], rows: list[list]) -> None:
    ws = wb.create_sheet(sheet_name)
    ws.append(headers)

    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row in rows:
        ws.append([str(v) if v is not None else "" for v in row])

    if rows:
        last_col_letter = ws.cell(row=1, column=len(headers)).column_letter
        last_row = len(rows) + 1
        ref = f"A1:{last_col_letter}{last_row}"
        tbl = Table(displayName=table_name, ref=ref)
        tbl.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium9", showFirstColumn=False,
            showLastColumn=False, showRowStripes=True, showColumnStripes=False
        )
        ws.add_table(tbl)

    ws.freeze_panes = "A2"
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)


def export_to_excel(metadata: WorkbookMetadata, output_dir: str) -> str:
    wb = Workbook()
    wb.remove(wb.active)

    # Sheet 1: Workbook Summary
    _write_sheet(wb, "Workbook_Summary", "tbl_Summary",
        ["workbook_name", "workbook_version", "source_build", "total_datasources",
         "total_fields", "total_calculated_fields", "total_parameters",
         "total_worksheets", "total_dashboards", "extracted_at"],
        [[
            metadata.filename,
            metadata.workbook_version or "",
            metadata.source_build or "",
            metadata.summary.total_datasources,
            metadata.summary.total_fields,
            metadata.summary.total_calculated_fields,
            metadata.summary.total_parameters,
            metadata.summary.total_worksheets,
            metadata.summary.total_dashboards,
            datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        ]]
    )

    # Sheet 2: Datasources
    ds_rows = []
    for ds in metadata.datasources:
        conn = ds.connection
        ds_rows.append([
            ds.name, ds.caption,
            conn.connection_type if conn else "",
            conn.connection_file if conn else "",
            conn.connection_server if conn else "",
            conn.connection_dbname if conn else "",
            ", ".join(ds.source_tables),
        ])
    _write_sheet(wb, "Datasources", "tbl_Datasources",
        ["datasource_name", "datasource_caption", "connection_type",
         "connection_file", "connection_server", "connection_dbname", "source_tables"],
        ds_rows
    )

    # Sheet 3: All Fields
    field_rows = [[
        f.datasource_name, f.field_name, f.caption,
        f.role or "", f.data_type or "", f.field_type or "",
        "TRUE" if f.is_calculated else "FALSE",
        f.formula or "", f.default_format or "",
        f.source_table or "", f.aggregation or "",
    ] for f in metadata.fields]
    _write_sheet(wb, "Fields", "tbl_Fields",
        ["datasource_name", "field_name", "caption", "role", "data_type",
         "field_type", "is_calculated", "formula", "default_format",
         "source_table", "aggregation"],
        field_rows
    )

    # Sheet 4: Calculated Fields only
    calc_rows = [[
        f.datasource_name, f.field_name, f.caption,
        f.role or "", f.data_type or "", f.formula or "",
    ] for f in metadata.fields if f.is_calculated]
    _write_sheet(wb, "Calculated_Fields", "tbl_CalcFields",
        ["datasource_name", "field_name", "caption", "role", "data_type", "formula"],
        calc_rows
    )

    # Sheet 5: Parameters
    param_rows = [[
        p.parameter_name, p.caption, p.data_type or "",
        p.current_value or "", p.domain_type or "",
        p.min_value or "", p.max_value or "",
    ] for p in metadata.parameters]
    _write_sheet(wb, "Parameters", "tbl_Parameters",
        ["parameter_name", "caption", "data_type", "current_value",
         "domain_type", "min_value", "max_value"],
        param_rows
    )

    # Sheet 6: Worksheets
    ws_rows = [[
        w.name, w.mark_type or "",
        w.rows_shelf or "", w.cols_shelf or "",
        ", ".join(w.datasources_used),
        len(w.filters),
    ] for w in metadata.worksheets]
    _write_sheet(wb, "Worksheets", "tbl_Worksheets",
        ["worksheet_name", "mark_type", "rows_shelf", "cols_shelf",
         "datasources_used", "filter_count"],
        ws_rows
    )

    # Sheet 7: Worksheet_Fields (junction)
    wf_rows = []
    for w in metadata.worksheets:
        for fn in w.fields_used:
            field_obj = next((f for f in metadata.fields if f.field_name == fn), None)
            wf_rows.append([
                w.name,
                field_obj.datasource_name if field_obj else "",
                fn,
                field_obj.caption if field_obj else fn,
                field_obj.role if field_obj else "",
            ])
    _write_sheet(wb, "Worksheet_Fields", "tbl_WsFields",
        ["worksheet_name", "datasource_name", "field_name", "field_caption", "role"],
        wf_rows
    )

    # Sheet 8: Worksheet_Filters
    filter_rows = []
    for w in metadata.worksheets:
        for fi in w.filters:
            filter_rows.append([
                w.name, fi.filter_class or "",
                fi.column_reference or "", fi.datasource_name or "",
            ])
    _write_sheet(wb, "Worksheet_Filters", "tbl_WsFilters",
        ["worksheet_name", "filter_class", "column_reference", "datasource_name"],
        filter_rows
    )

    # Sheet 9: Dashboards
    db_rows = [[
        d.name, d.worksheet_count, ", ".join(d.worksheets)
    ] for d in metadata.dashboards]
    _write_sheet(wb, "Dashboards", "tbl_Dashboards",
        ["dashboard_name", "worksheet_count", "worksheets_list"],
        db_rows
    )

    # Sheet 10: Dashboard_Worksheets (junction)
    dw_rows = []
    for d in metadata.dashboards:
        for ws_name in d.worksheets:
            dw_rows.append([d.name, ws_name])
    _write_sheet(wb, "Dashboard_Worksheets", "tbl_DbWorksheets",
        ["dashboard_name", "worksheet_name"],
        dw_rows
    )

    out_path = Path(output_dir) / f"{metadata.file_id}.xlsx"
    wb.save(str(out_path))
    return str(out_path)
