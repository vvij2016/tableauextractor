from sqlalchemy import create_engine, text
from app.models.schemas import WorkbookMetadata

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS twb_datasources (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    datasource_name TEXT,
    caption TEXT,
    connection_type TEXT,
    connection_file TEXT,
    connection_server TEXT,
    source_tables TEXT
);
CREATE TABLE IF NOT EXISTS twb_fields (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    datasource_name TEXT,
    field_name TEXT,
    caption TEXT,
    role TEXT,
    data_type TEXT,
    field_type TEXT,
    is_calculated BOOLEAN,
    formula TEXT,
    source_table TEXT,
    aggregation TEXT
);
CREATE TABLE IF NOT EXISTS twb_worksheets (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    worksheet_name TEXT,
    mark_type TEXT,
    rows_shelf TEXT,
    cols_shelf TEXT,
    filter_count INTEGER
);
CREATE TABLE IF NOT EXISTS twb_worksheet_fields (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    worksheet_name TEXT,
    datasource_name TEXT,
    field_name TEXT
);
CREATE TABLE IF NOT EXISTS twb_dashboards (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    dashboard_name TEXT,
    worksheet_count INTEGER
);
CREATE TABLE IF NOT EXISTS twb_dashboard_worksheets (
    id SERIAL PRIMARY KEY,
    file_id TEXT NOT NULL,
    dashboard_name TEXT,
    worksheet_name TEXT
);
"""


def write_to_postgres(metadata: WorkbookMetadata, connection_string: str) -> dict[str, int]:
    engine = create_engine(connection_string)
    row_counts: dict[str, int] = {}

    with engine.begin() as conn:
        for stmt in CREATE_TABLES_SQL.strip().split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))

        fid = metadata.file_id

        ds_data = [
            {"file_id": fid, "datasource_name": ds.name, "caption": ds.caption,
             "connection_type": ds.connection.connection_type if ds.connection else None,
             "connection_file": ds.connection.connection_file if ds.connection else None,
             "connection_server": ds.connection.connection_server if ds.connection else None,
             "source_tables": ", ".join(ds.source_tables)}
            for ds in metadata.datasources
        ]
        if ds_data:
            conn.execute(text(
                "INSERT INTO twb_datasources (file_id,datasource_name,caption,connection_type,connection_file,connection_server,source_tables) "
                "VALUES (:file_id,:datasource_name,:caption,:connection_type,:connection_file,:connection_server,:source_tables)"
            ), ds_data)
        row_counts["twb_datasources"] = len(ds_data)

        field_data = [
            {"file_id": fid, "datasource_name": f.datasource_name, "field_name": f.field_name,
             "caption": f.caption, "role": f.role, "data_type": f.data_type, "field_type": f.field_type,
             "is_calculated": f.is_calculated, "formula": f.formula,
             "source_table": f.source_table, "aggregation": f.aggregation}
            for f in metadata.fields
        ]
        if field_data:
            conn.execute(text(
                "INSERT INTO twb_fields (file_id,datasource_name,field_name,caption,role,data_type,field_type,is_calculated,formula,source_table,aggregation) "
                "VALUES (:file_id,:datasource_name,:field_name,:caption,:role,:data_type,:field_type,:is_calculated,:formula,:source_table,:aggregation)"
            ), field_data)
        row_counts["twb_fields"] = len(field_data)

        ws_data = [
            {"file_id": fid, "worksheet_name": w.name, "mark_type": w.mark_type,
             "rows_shelf": w.rows_shelf, "cols_shelf": w.cols_shelf, "filter_count": len(w.filters)}
            for w in metadata.worksheets
        ]
        if ws_data:
            conn.execute(text(
                "INSERT INTO twb_worksheets (file_id,worksheet_name,mark_type,rows_shelf,cols_shelf,filter_count) "
                "VALUES (:file_id,:worksheet_name,:mark_type,:rows_shelf,:cols_shelf,:filter_count)"
            ), ws_data)
        row_counts["twb_worksheets"] = len(ws_data)

        wsf_data = [
            {"file_id": fid, "worksheet_name": w.name, "datasource_name": ds, "field_name": fn}
            for w in metadata.worksheets
            for ds in w.datasources_used
            for fn in w.fields_used
        ]
        if wsf_data:
            conn.execute(text(
                "INSERT INTO twb_worksheet_fields (file_id,worksheet_name,datasource_name,field_name) "
                "VALUES (:file_id,:worksheet_name,:datasource_name,:field_name)"
            ), wsf_data)
        row_counts["twb_worksheet_fields"] = len(wsf_data)

        db_data = [
            {"file_id": fid, "dashboard_name": d.name, "worksheet_count": d.worksheet_count}
            for d in metadata.dashboards
        ]
        if db_data:
            conn.execute(text(
                "INSERT INTO twb_dashboards (file_id,dashboard_name,worksheet_count) "
                "VALUES (:file_id,:dashboard_name,:worksheet_count)"
            ), db_data)
        row_counts["twb_dashboards"] = len(db_data)

        dbw_data = [
            {"file_id": fid, "dashboard_name": d.name, "worksheet_name": ws_name}
            for d in metadata.dashboards
            for ws_name in d.worksheets
        ]
        if dbw_data:
            conn.execute(text(
                "INSERT INTO twb_dashboard_worksheets (file_id,dashboard_name,worksheet_name) "
                "VALUES (:file_id,:dashboard_name,:worksheet_name)"
            ), dbw_data)
        row_counts["twb_dashboard_worksheets"] = len(dbw_data)

    return row_counts
