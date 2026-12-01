# Tableau Extractor

A full-stack tool to extract metadata from Tableau workbook files (`.twb` / `.twbx`) and replicate dashboards in Power BI.

Upload a Tableau workbook to explore its datasources, fields, calculated fields, worksheets, dashboards, and filters — then export everything to a Power BI-ready Excel file or write directly to PostgreSQL.

---

## Features

- Parse `.twb` and `.twbx` Tableau workbook files
- Extract: datasources, connections, fields (dimensions & measures), calculated fields, parameters, worksheets, dashboards, filters
- Interactive data tables with search and filtering
- Export metadata to Excel (10 sheets, named tables — ready for Power BI)
- Write metadata to PostgreSQL
- Replicate Tableau dashboard structure in Power BI using the exported Excel file

---

## Project Structure

```
tableauextractor/
├── backend/                        # Python FastAPI backend
│   ├── app/
│   │   ├── main.py                 # FastAPI app entry point
│   │   ├── config.py               # Settings (upload dir, DB URL, CORS)
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── upload.py       # POST /api/upload
│   │   │       ├── metadata.py     # GET  /api/metadata/{file_id}
│   │   │       └── export.py       # GET  /api/export/excel/{file_id}
│   │   │                           # POST /api/export/postgres/{file_id}
│   │   ├── parser/
│   │   │   └── twb_parser.py       # TWB/TWBX XML parser (lxml)
│   │   ├── models/
│   │   │   └── schemas.py          # Pydantic response models
│   │   ├── services/
│   │   │   ├── excel_exporter.py   # openpyxl multi-sheet Excel export
│   │   │   └── pg_writer.py        # SQLAlchemy PostgreSQL writer
│   │   └── utils/
│   │       └── file_handler.py     # File upload save/lookup helpers
│   ├── uploads/                    # Uploaded workbooks (runtime, git-ignored)
│   ├── exports/                    # Generated Excel files (runtime, git-ignored)
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                       # React + Vite + TypeScript frontend
│   └── src/
│       ├── api/
│       │   └── tableauApi.ts       # Axios API client
│       ├── components/
│       │   ├── FileUpload/         # Drag-and-drop file uploader
│       │   ├── SummaryCards/       # Metadata count cards
│       │   ├── MetadataTabs/       # Tabbed metadata tables
│       │   │   ├── DatasourcesTab.tsx
│       │   │   ├── FieldsTab.tsx   # Search + role/datasource filters
│       │   │   ├── WorksheetsTab.tsx
│       │   │   ├── DashboardsTab.tsx
│       │   │   ├── FiltersTab.tsx
│       │   │   └── ParametersTab.tsx
│       │   └── ExportBar/          # Excel download + PostgreSQL write
│       ├── store/
│       │   └── metadataStore.ts    # Zustand global state
│       └── types/
│           └── metadata.ts         # TypeScript interfaces
│
├── start_backend.sh                # Backend startup script
├── start_frontend.sh               # Frontend startup script
├── Superstore.twbx                 # Sample Tableau workbook for testing
└── .gitignore
```

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Node.js | 18+ |
| npm | 9+ |
| PostgreSQL | 14+ (optional, for PG export) |

---

## Getting Started

### 1. Clone the repository

```bash
git clone git@github.com:vvij2016/tableauextractor.git
cd tableauextractor
```

### 2. Start the Backend

```bash
./start_backend.sh
```

This will:
- Create a Python virtual environment (`.venv`) if it doesn't exist
- Install all dependencies from `requirements.txt`
- Start the FastAPI server on **http://localhost:8000**

> API docs available at **http://localhost:8000/docs**

**Manual setup (alternative):**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload --port 8000
```

**Environment variables** (optional — copy and edit):
```bash
cp backend/.env.example backend/.env
```

### 3. Start the Frontend

Open a new terminal:

```bash
./start_frontend.sh
```

This will install npm dependencies and start the Vite dev server on **http://localhost:5173**

**Manual setup (alternative):**
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

---

## Usage

1. Open **http://localhost:5173** in your browser
2. Drag and drop a `.twb` or `.twbx` file onto the upload area
3. Explore the extracted metadata across 6 tabs:
   - **Datasources** — connection type, file/server, source tables
   - **Fields** — all fields with role, data type, formula (searchable + filterable)
   - **Worksheets** — mark type, shelves, filters per sheet
   - **Dashboards** — dashboard names and their member worksheets
   - **Filters** — all worksheet-level filters
   - **Parameters** — Tableau parameters with values and domains
4. Click **Export to Excel** to download a Power BI-ready `.xlsx` file
5. Click **Write to PostgreSQL** to persist metadata to a database

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload` | Upload a `.twb` or `.twbx` file |
| `GET` | `/api/metadata/{file_id}` | Get extracted metadata as JSON |
| `GET` | `/api/export/excel/{file_id}` | Download metadata as Excel |
| `POST` | `/api/export/postgres/{file_id}` | Write metadata to PostgreSQL |
| `GET` | `/health` | Health check |

---

## Power BI Integration

After exporting to Excel:

1. Open **Power BI Desktop**
2. Click **Get Data → Excel Workbook**
3. Select the exported `.xlsx` file
4. All 10 named tables will be available:

| Sheet | Contents |
|-------|----------|
| `tbl_Summary` | Workbook-level summary |
| `tbl_Datasources` | Data source connections |
| `tbl_Fields` | All fields (dimensions + measures) |
| `tbl_CalcFields` | Calculated fields with formulas |
| `tbl_Parameters` | Tableau parameters |
| `tbl_Worksheets` | Worksheets and shelf expressions |
| `tbl_WsFields` | Worksheet ↔ field mapping |
| `tbl_WsFilters` | Per-worksheet filters |
| `tbl_Dashboards` | Dashboards and worksheet counts |
| `tbl_DbWorksheets` | Dashboard ↔ worksheet mapping |

5. Use `datasource_name` as the join key to build relationships between tables
6. Recreate charts using `mark_type`, `rows_shelf`, and `cols_shelf` from `tbl_Worksheets`

---

## PostgreSQL Schema

When writing to PostgreSQL, the following tables are created automatically:

- `twb_datasources`
- `twb_fields`
- `twb_worksheets`
- `twb_worksheet_fields`
- `twb_dashboards`
- `twb_dashboard_worksheets`

Each table includes a `file_id` column so multiple workbooks can coexist in the same database.

---

## Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — REST API framework
- [lxml](https://lxml.de/) — XML parsing
- [openpyxl](https://openpyxl.readthedocs.io/) — Excel generation
- [SQLAlchemy](https://www.sqlalchemy.org/) — PostgreSQL ORM

**Frontend**
- [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/)
- [Vite](https://vite.dev/) — build tool
- [Zustand](https://zustand-demo.pmnd.rs/) — state management
- [Axios](https://axios-http.com/) — HTTP client
- [Lucide React](https://lucide.dev/) — icons
