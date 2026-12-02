# Running the Library Warehouse on PostgreSQL

## 1. One-time setup (already done if you followed the earlier steps)
- PostgreSQL 17 is installed and running.
- Database `library_dw` exists (pgAdmin: `CREATE DATABASE library_dw;`).
- Packages are installed in your venv: `python -m pip install -r requirements.txt`

## 2. Set your password for each terminal window

Command Prompt (applies to this window only):
```bat
set LIBRARY_DW_PASSWORD=your_postgres_password
set PG_BIN=C:\Program Files\PostgreSQL\17\bin
```
PowerShell:
```powershell
$env:LIBRARY_DW_PASSWORD="your_postgres_password"
$env:PG_BIN="C:\Program Files\PostgreSQL\17\bin"
```
`PG_BIN` is only needed for backups. If you skip the password, the scripts ask for it.

## 3. Run the project
```bat
cd /d "D:\Btech\Data Mining and Data Warehousing\DatawarehouseLibraryDW"
python.venv\Scripts\activate.bat
python generate_source_data.py
python 04_ETL_Files\etl_pipeline.py
python 05_Analytics_Package\run_analytics.py yourname
python 06_Dashboards\build_dashboards.py
python 07_Security_Documentation\backup_restore.py backup
```

Interactive dashboard (keep this window open):
```bat
python -m streamlit run 06_Dashboards\dashboard_app.py
```

## 4. Check the data in pgAdmin
Open pgAdmin, expand Servers > PostgreSQL 17 > Databases > library_dw > Schemas > public > Tables.
Right-click `fact_library_usage` and choose **View/Edit Data > All Rows**. Or run in the Query Tool:
```sql
SELECT COUNT(*) FROM fact_library_usage;   -- expect 4500
SELECT * FROM v_usage_masked LIMIT 10;     -- masked view for analysts
```

## 5. Re-running
- `etl_pipeline.py` is incremental: rerunning adds no duplicates.
- `etl_pipeline.py --full` clears the fact table and reloads it.

## 6. Troubleshooting
| Error | Fix |
|---|---|
| `password authentication failed` | Re-enter `LIBRARY_DW_PASSWORD` (set it again in this window) |
| `database "library_dw" does not exist` | Create it in pgAdmin |
| `pg_dump` not found | Set `PG_BIN` to your PostgreSQL `bin` folder |
| `No module named sqlalchemy` | Activate the venv, then `python -m pip install -r requirements.txt` |
