import zipfile
import io
from pathlib import Path
from typing import Optional
import re

try:
    from lxml import etree as ET
    LXML_AVAILABLE = True
except ImportError:
    import xml.etree.ElementTree as ET
    LXML_AVAILABLE = False

from app.models.schemas import (
    WorkbookMetadata, WorkbookSummary, DatasourceInfo, FieldInfo,
    ParameterInfo, FilterInfo, WorksheetInfo, DashboardInfo, ConnectionInfo
)


def clean_field_name(raw: str) -> str:
    if not raw:
        return raw
    if '].[' in raw:
        raw = raw.split('].[')[-1]
    return raw.strip('[]').strip()


def parse_twb_content(xml_bytes: bytes) -> ET.Element:
    if LXML_AVAILABLE:
        return ET.fromstring(xml_bytes)
    else:
        return ET.fromstring(xml_bytes.decode("utf-8", errors="replace"))


def extract_connection(datasource_el) -> Optional[ConnectionInfo]:
    nc = datasource_el.find(".//named-connection/connection")
    if nc is None:
        nc = datasource_el.find(".//connection")
    if nc is None:
        return None
    return ConnectionInfo(
        connection_type=nc.get("class"),
        connection_file=nc.get("filename"),
        connection_server=nc.get("server"),
        connection_dbname=nc.get("dbname"),
        connection_schema=nc.get("schema"),
    )


def extract_datasources(root) -> tuple[list[DatasourceInfo], list[FieldInfo], list[ParameterInfo]]:
    datasources = []
    fields = []
    parameters = []

    top_datasources = root.find("datasources")
    if top_datasources is None:
        return datasources, fields, parameters

    seen_names = set()
    for ds in top_datasources.findall("datasource"):
        ds_name = ds.get("name", "")
        ds_caption = ds.get("caption") or ds_name

        if ds_name in seen_names:
            continue
        seen_names.add(ds_name)

        # Build metadata-record lookup: local-name -> {source_table, aggregation}
        meta_lookup: dict[str, dict] = {}
        for mr in ds.findall(".//metadata-record[@class='column']"):
            local_name_el = mr.find("local-name")
            parent_name_el = mr.find("parent-name")
            agg_el = mr.find("aggregation")
            if local_name_el is not None and local_name_el.text:
                meta_lookup[local_name_el.text] = {
                    "source_table": (parent_name_el.text.strip("[]") if parent_name_el is not None and parent_name_el.text else None),
                    "aggregation": (agg_el.text if agg_el is not None else None),
                }

        # Collect source tables
        source_tables = sorted({v["source_table"] for v in meta_lookup.values() if v.get("source_table")})

        # Is this the Parameters datasource?
        is_params = ds_name == "Parameters" or ds_caption == "Parameters"

        if is_params:
            for col in ds.findall("column"):
                col_name = col.get("name", "")
                caption = col.get("caption") or clean_field_name(col_name)
                parameters.append(ParameterInfo(
                    parameter_name=clean_field_name(col_name),
                    caption=caption,
                    data_type=col.get("datatype"),
                    current_value=col.get("value"),
                    domain_type=col.get("param-domain-type"),
                    min_value=col.get("min"),
                    max_value=col.get("max"),
                ))
            continue

        conn = extract_connection(ds)
        datasources.append(DatasourceInfo(
            name=ds_name,
            caption=ds_caption,
            source_tables=source_tables,
            connection=conn,
        ))

        for col in ds.findall("column"):
            col_name = col.get("name", "")
            if not col_name or col_name.startswith("[:"):
                continue
            caption = col.get("caption") or clean_field_name(col_name)
            calc_el = col.find("calculation")
            is_calculated = calc_el is not None
            formula = calc_el.get("formula") if calc_el is not None else None

            meta = meta_lookup.get(col_name, {})

            fields.append(FieldInfo(
                datasource_name=ds_caption,
                field_name=clean_field_name(col_name),
                caption=caption,
                role=col.get("role"),
                data_type=col.get("datatype"),
                field_type=col.get("type"),
                is_calculated=is_calculated,
                formula=formula,
                default_format=col.get("default-format"),
                source_table=meta.get("source_table"),
                aggregation=meta.get("aggregation"),
            ))

    return datasources, fields, parameters


def extract_worksheets(root, datasource_caption_map: dict[str, str]) -> tuple[list[WorksheetInfo], list[FilterInfo]]:
    worksheets = []
    all_filters = []

    ws_container = root.find("worksheets")
    if ws_container is None:
        return worksheets, all_filters

    for ws in ws_container.findall("worksheet"):
        ws_name = ws.get("name", "")
        datasources_used = []
        fields_used = []
        filters: list[FilterInfo] = []

        # Fields and datasources used
        for dep in ws.findall(".//datasource-dependencies"):
            ds_ref = dep.get("datasource", "")
            ds_caption = datasource_caption_map.get(ds_ref, ds_ref)
            if ds_caption and ds_caption not in datasources_used:
                datasources_used.append(ds_caption)
            for col in dep.findall("column"):
                fn = clean_field_name(col.get("name", ""))
                if fn and fn not in fields_used:
                    fields_used.append(fn)
            for ci in dep.findall("column-instance"):
                fn = clean_field_name(ci.get("column", ""))
                if fn and fn not in fields_used:
                    fields_used.append(fn)

        # Rows/cols shelves
        rows_el = ws.find(".//rows")
        cols_el = ws.find(".//cols")
        rows_shelf = rows_el.text.strip() if rows_el is not None and rows_el.text else None
        cols_shelf = cols_el.text.strip() if cols_el is not None and cols_el.text else None

        # Mark type
        mark_el = ws.find(".//mark")
        mark_type = mark_el.get("class") if mark_el is not None else None

        # Filters
        for f in ws.findall(".//filter"):
            col_ref = f.get("column", "")
            # Try to get datasource from column ref like [ds].[field]
            ds_name = None
            if '].[' in col_ref:
                ds_ref_raw = col_ref.split('].')[0].strip('[').strip(']')
                ds_name = datasource_caption_map.get(ds_ref_raw, ds_ref_raw)
            fi = FilterInfo(
                worksheet_name=ws_name,
                filter_class=f.get("class"),
                column_reference=clean_field_name(col_ref),
                datasource_name=ds_name,
            )
            filters.append(fi)
            all_filters.append(fi)

        worksheets.append(WorksheetInfo(
            name=ws_name,
            datasources_used=datasources_used,
            fields_used=fields_used,
            rows_shelf=rows_shelf,
            cols_shelf=cols_shelf,
            mark_type=mark_type,
            filters=filters,
        ))

    return worksheets, all_filters


def extract_dashboards(root) -> list[DashboardInfo]:
    dashboards = []
    db_container = root.find("dashboards")
    if db_container is None:
        return dashboards

    for db in db_container.findall("dashboard"):
        db_name = db.get("name", "")
        ws_names = []
        for zone in db.findall(".//zone"):
            zn = zone.get("name", "").strip()
            if zn and zn not in ws_names:
                ws_names.append(zn)
        dashboards.append(DashboardInfo(
            name=db_name,
            worksheets=ws_names,
            worksheet_count=len(ws_names),
        ))

    return dashboards


def parse(filepath: str, file_id: str, filename: str) -> WorkbookMetadata:
    path = Path(filepath)
    suffix = path.suffix.lower()

    if suffix == ".twbx":
        with zipfile.ZipFile(filepath, "r") as zf:
            twb_members = [n for n in zf.namelist() if n.endswith(".twb")]
            if not twb_members:
                raise ValueError("No .twb file found inside .twbx archive")
            xml_bytes = zf.read(twb_members[0])
    elif suffix == ".twb":
        xml_bytes = path.read_bytes()
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    root = parse_twb_content(xml_bytes)

    workbook_version = root.get("version")
    source_build = root.get("source-build")

    datasources, fields, parameters = extract_datasources(root)

    # Build name -> caption map for datasource references
    ds_caption_map = {ds.name: ds.caption for ds in datasources}

    worksheets, all_filters = extract_worksheets(root, ds_caption_map)
    dashboards = extract_dashboards(root)

    summary = WorkbookSummary(
        total_datasources=len(datasources),
        total_fields=len(fields),
        total_calculated_fields=sum(1 for f in fields if f.is_calculated),
        total_parameters=len(parameters),
        total_worksheets=len(worksheets),
        total_dashboards=len(dashboards),
    )

    return WorkbookMetadata(
        file_id=file_id,
        filename=filename,
        workbook_version=workbook_version,
        source_build=source_build,
        summary=summary,
        datasources=datasources,
        fields=fields,
        parameters=parameters,
        worksheets=worksheets,
        dashboards=dashboards,
    )
