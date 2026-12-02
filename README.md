# Group03: University Library Analytics Data Warehouse

A working data warehouse that merges the library's three legacy systems (book lending, digital resources, study room bookings) into one star schema, with ETL, OLAP queries, dashboards, security, and backup.

Built with Python, pandas, and SQLite. SQLite is included with Python, so no database server is needed. Section 10 explains the MySQL route.

---

## 1. Folder map

| Folder / file | Brief section | What it is |
|---|---|---|
| `generate_source_data.py` | Section 4 | Creates the three messy source files plus a student master file |
| `09_Source_Data/` | 09_Source_Data | Output of the generator (the source data) |
| `01_Design/01_Design_Document.md` | Design document | Architecture, schema choice, justification |
| `03_Database_Files/01–05*.sql` | Database files | DDL in run order: database, staging, dimensions, facts, indexes |
| `04_ETL_Files/etl_pipeline.py` | ETL files | Extract, stage, transform, load, validate |
| `04_ETL_Files/transformation_rules.md` | ETL files | Cleansing rules, one row per data issue |
| `04_ETL_Files/data_quality_report.csv` | ETL files | Before/after quality metrics (convert to PDF for submission) |
| `04_ETL_Files/error_log_sample.txt` | ETL files | Rejected and flagged records with reasons |
| `05_Analytics_Package/business_queries.sql` | Analytics | 17 named queries covering Levels 1–3 |
| `05_Analytics_Package/run_analytics.py` | Analytics | Runs the queries, saves Excel output, writes audit trail, computes correlation |
| `06_Dashboards/build_dashboards.py` | Dashboards | Builds 3 interactive HTML dashboards |
| `07_Security_Documentation/secure_views.sql` | Security | Masked views and department-head views |
| `07_Security_Documentation/rbac_policy.sql` | Security | RBAC roles and grants for MySQL (policy document) |
| `07_Security_Documentation/backup_restore.py` | Backup | Online backup, integrity verification, restore drill |
| `08_User_Guide/08_User_Guide.md` | User guide | Instructions for non-technical staff |
| `warehouse/library_dw.sqlite` | (generated) | The warehouse itself |

---

## 2. Step-by-step: how to run the project

### Step 1: Check your Python version
Open a terminal (Command Prompt, PowerShell, or Terminal on Mac/Linux) and run:
```
python --version
```
You need Python 3.10 or newer. On Mac/Linux, use `python3` if `python` is not found.

### Step 2: Go to the project folder
```
cd Group03_LibraryDW
```

### Step 3: Create a virtual environment (keeps packages separate)
Windows:
```
python -m venv .venv
.venv\Scripts\activate
```
Mac/Linux:
```
python3 -m venv .venv
source .venv/bin/activate
```
Your prompt should now start with `(.venv)`.

### Step 4: Install the required packages
```
pip install -r requirements.txt
```
This installs pandas, openpyxl (for Excel files), and plotly (for charts).

### Step 5: Generate the source data
```
python generate_source_data.py
```
Expected output:
```
book_transactions.csv : 2030 rows
digital_usage.xlsx    : 1500 rows
room_bookings.csv     : 1020 rows
student_master.csv    : 300 rows
```
The files appear in `09_Source_Data/`. The generator uses a fixed random seed, so you get the same data every time.

### Step 6: Run the ETL pipeline (builds the warehouse)
```
python 04_ETL_Files/etl_pipeline.py
```
This step does the following: extracts the four source files, stores raw copies in staging, cleans and standardises them, creates the star schema, and loads it. It finishes with validation checks.

Expected final output:
```
Validation summary:
  fact_rows_in_warehouse       4500
  duplicate_source_records     0
  negative_loan_days           0
  orphan_date_keys             0
  digital_downloads_total      172584
  loans_not_yet_returned       364
```
Also check `04_ETL_Files/error_log_sample.txt`. It should list 6 rejected records, each with a reason.

To rebuild from scratch, use `python 04_ETL_Files/etl_pipeline.py --full`. Running without `--full` is safe to repeat: it adds only new records and never creates duplicates.

### Step 7: Run the business queries
```
python 05_Analytics_Package/run_analytics.py your_name
```
This runs all 17 queries, prints the results, and saves them to `05_Analytics_Package/query_results.xlsx` (one sheet per query). It also writes an audit entry for each query and prints the bonus correlation.

### Step 8: Build the dashboards
```
python 06_Dashboards/build_dashboards.py
```
Then double-click these files to open them in your browser:
- `06_Dashboards/executive_dashboard.html`
- `06_Dashboards/department_dashboard.html`
- `06_Dashboards/operational_dashboard.html`

Each file is self-contained and works offline. Hover over charts for values, and use the toolbar in each chart to zoom or download it as a PNG.

### Step 9: Test backup and recovery
```
python 07_Security_Documentation/backup_restore.py backup
```
This creates a timestamped copy in `backups/` and verifies it. To test a restore, use the file name the backup step printed:
```
python 07_Security_Documentation/backup_restore.py restore backups/library_dw_full_YYYYMMDD_HHMMSS.sqlite
```
The restore is a drill: it checks the copy and does not overwrite the live warehouse.

### Step 10 (optional): Look inside the warehouse
Install **DB Browser for SQLite** (free, from sqlitebrowser.org), open `warehouse/library_dw.sqlite`, and browse the tables or run queries from `business_queries.sql`.

---

## 3. Put the project on GitHub (required by the brief)

Create an empty repository named `Group03` on GitHub, then run:
```
git init
git add .
git commit -m "Group03 Library Data Warehouse"
git branch -M main
git remote add origin https://github.com/<your-username>/Group03.git
git push -u origin main
```
Copy the repository link into eLearning. Note: `.venv/` and `warehouse/` are generated files. Add them to a `.gitignore` if you do not want them uploaded.

---

## 4. Refresh schedule (automation)

Run these in order, daily or weekly:
```
python generate_source_data.py        # only when the real extracts are not yet available
python 04_ETL_Files/etl_pipeline.py
python 06_Dashboards/build_dashboards.py
```
- **Linux/Mac (cron):** `0 1 * * * cd /path/Group03_LibraryDW && .venv/bin/python 04_ETL_Files/etl_pipeline.py`
- **Windows (Task Scheduler):** create a daily task that runs `.venv\Scripts\python.exe 04_ETL_Files\etl_pipeline.py` in the project folder.

In production, replace `generate_source_data.py` with exports from the real systems. The ETL reads the same file names and columns.

---

## 5. Security summary

| Requirement | How it is met |
|---|---|
| RBAC (Admin / Analyst / Dept head) | Roles and grants in `rbac_policy.sql` (MySQL); analyst and dept-head views in `secure_views.sql` |
| Data masking for StudentID | Raw IDs are never stored. `patron_code` is a SHA-256 pseudonym, and the display ID is `STU-****-001` |
| Encryption at rest and in transit | Documented in `rbac_policy.sql`: TLS (`require_secure_transport`) and InnoDB tablespace encryption |
| Audit logs | `audit_log` table, written by `run_analytics.py` for every query run |
| Backup, recovery | `backup_restore.py` (online backup, verification, restore drill). Strategy is in the design document |

Honest limitation: SQLite has no user accounts, so RBAC is enforced by MySQL in production, not by the demo. The views and policy file show the intended design.

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found | Use `python3` (Mac/Linux) or reinstall Python with "Add to PATH" ticked (Windows) |
| `ModuleNotFoundError: pandas` / `openpyxl` / `plotly` | Activate the virtual environment, then run `pip install -r requirements.txt` |
| `Warehouse not found` | Run Step 6 (ETL) before Steps 7–9 |
| `Source file not found` | Run Step 5 (generator) first |
| Excel error opening `digital_usage.xlsx` | Make sure the file is not open in Excel while the ETL runs |
| Dashboards show no data | Re-run the ETL, then the dashboard builder |
| Want a clean start | Delete the `warehouse/` folder, then run Step 6 again (or use `--full`) |

---

## 7. Design choices (short version; full justification in 01_Design/01_Design_Document.md)

- **Star schema** with one fact table at the grain of one source event. Queries join the fact to dimensions directly, so they are simple and fast.
- **Conformed dimensions** (date, department, patron, room, time slot) are shared across all three sources, so cross-service questions work.
- **ETL, not ELT:** the data is small and the rules are strict, so cleaning happens before loading.
- **Incremental loading** with a unique key per source record makes reruns safe.

---

## 8. Known limitations (state these in the presentation)

1. Digital downloads have no student ID, so they cannot be linked to individuals. This limits correlation analysis to loans versus room bookings.
2. The source has no journal titles, so "top journals" is reported at resource-type level (Journal, Article, E-book).
3. Walk-in room bookings (no StudentID) are reported under department `Unknown`, as the brief specifies.
4. The data is synthetic, generated to match the brief's messiness. Trends in it are random, so interpret the business findings as a demonstration of the method, not as real library insight.

---

## 9. Reference: what each command produces

| Command | Creates or updates |
|---|---|
| `generate_source_data.py` | `09_Source_Data/*` |
| `etl_pipeline.py` | `warehouse/library_dw.sqlite`, `04_ETL_Files/error_log_sample.txt`, `04_ETL_Files/data_quality_report.csv` |
| `run_analytics.py` | `05_Analytics_Package/query_results.xlsx`, rows in `audit_log` |
| `build_dashboards.py` | 3 HTML files in `06_Dashboards/` |
| `backup_restore.py backup` | `backups/library_dw_full_<timestamp>.sqlite` |

---

## 10. Moving to MySQL (production-grade option)

The SQL is portable, with small changes:
1. `INTEGER PRIMARY KEY AUTOINCREMENT` becomes `INT AUTO_INCREMENT PRIMARY KEY`.
2. MySQL has no `CREATE INDEX IF NOT EXISTS`, so drop that clause (run the index script once). `INSERT OR IGNORE` becomes `INSERT IGNORE`.
3. Replace the `sqlite3` connection in `etl_pipeline.py` with SQLAlchemy: `create_engine("mysql+pymysql://user:pass@host/library_dw")`, then use `df.to_sql(..., con=engine)`.
4. Run `rbac_policy.sql` as the MySQL admin, then `secure_views.sql`.

---

## 11. Pre-submission checklist

- [ ] Steps 5–9 run without errors on a clean folder
- [ ] `error_log_sample.txt` shows rejected records with reasons
- [ ] `data_quality_report.csv` is converted to PDF
- [ ] Design document is exported to PDF (15 pages)
- [ ] User guide is exported to PDF (10 pages)
- [ ] Presentation slides include screenshots of the three dashboards
- [ ] Team contribution report completed
- [ ] Repository uploaded to GitHub and the link submitted on eLearning
