# FactoryIQ Manufacturing Excellence Portal Functional Requirements | Python launcher

Use this copy on a Windows machine without Node.js. The UI uses React 18, React Router, Axios, Recharts and Lucide. FastAPI serves the browser-ready JavaScript and the API at the same address. No npm, Vite, JavaScript compilation or extra terminal is needed. A working internet connection is required for the first Python package installation and for the browser to fetch libraries from https://esm.sh. This is a local demo with public sample credentials.

## Dataset

Open dataset/Manufacturing_Production.csv for the combined production data. See dataset/README.txt for the source tables and how the app handles data. No CSV import is needed.

## VS Code on Windows

1. Extract the complete ZIP to a new folder. Keep any existing project and its data separate. This version starts with its own sample records.
2. Open VS Code, choose File → Open Folder and select the FactoryIQ-React folder containing run.py.
3. Open Terminal → New Terminal and type the following command.

    py -3.12 run.py

If the Python launcher is missing, check python --version and run python run.py with Python 3.12. You can also double-click start.bat. The launcher creates a virtual environment, installs Python packages, prepares SQLite and opens the browser. Allow a minute or more on the first run.

4. Open http://127.0.0.1:8000/ and sign in with admin@factoryiq.test and FactoryIQ!2026. Keep the terminal open. Use Ctrl+C to stop. Restart with the same command. The default signing key changes on restart, so sign in again.
5. For local tests, run py -3.12 run.py --check. This uses a temporary copy of backend/demo. The active database and uploaded files are in backend/data. Back up this entire directory with the server stopped. Do not replace an existing active database with the sample.

## Troubleshooting

- If run.py is missing, use dir to locate the folder with run.py, backend and frontend.
- If setup fails while installing packages, check your connection to PyPI and read the first error above the exit message.
- If port 8000 is busy, stop any previous server. Only one terminal is needed.
- If the page stalls loading React, use current Chrome or Edge and check access to esm.sh. Opening index.html directly does not run the application.
- If the page loads but credentials fail, check that you are using the correct version and account. The launcher only seeds an empty database.
- To edit the UI, change the browser JavaScript in frontend and refresh. For Python changes restart the launcher. API documentation is available at http://127.0.0.1:8000/docs.

## Demo login

Password for every demo user is FactoryIQ!2026. Use the full address, e.g. admin@factoryiq.test. For the other accounts append @factoryiq.test to the names below.

| Login | Access |
|---|---|
| admin | Super Admin, including Administration → Users, Customers and Facilities |
| customer | Aster Mobility, eight projects in the original demo |
| helix | Helix Controls, seven projects |
| engineering | Engineering Manager |
| projects | Project Manager |
| production | Production Manager |
| operator | Production Operator, assigned work orders and production |
| quality / inspector | Quality Manager / Quality Engineer |
| supply | Supply Chain Manager |
| logistics | Logistics Manager |
| service / technician | Service Manager / Service Engineer |

Use separate browser profiles for concurrent roles. Sign-out and password changes revoke all tokens for the signed-in account. Customer accounts are scoped by organization. Internal staff have broad read access including reference data. Their writes are restricted by module. Roles are fixed, admins assign them and disable accounts instead of deleting them. To create a customer user, create its customer first and choose Customer and that organization in the user form. Internal accounts must have no customer selected.

## Try the main workflows

- **Build to shipment.** As admin, choose Projects → New record. Select a customer, site and manager. Add milestones, stage gates and an engineering change. In Production → Work Orders choose the same project and a line at the correct site. Create a production record with 100 planned, 90 actual, 9 defective, 3 rework and 10 WIP. That record should show 90% achievement and 90% yield. Add an inspection with 81 passed and 9 failed out of 90. Create a shipment in Logistics. Sign in as the customer to check visibility.
- **Quality.** In Quality → Defects create an issue against a work order. Add an NCR with containment details, then a CAPA with root cause and actions. Enter verification evidence and mark it Verified before closing the NCR. For photos, first upload a document and select it as evidence. Quality also includes certificates and audits.
- **Receive materials.** Select Supply chain → Purchase Orders. Create an order, add each purchase order item with received set to 0, then approve the PO. On each line enter the cumulative quantity received. Only the increase posts to stock. Complete the last line to complete the PO. Inventory → Inventory Transactions supports In, Out, Allocate, Consume, Transfer between bins of the same SKU, and Adjust to an absolute stock count. Allocate against a work order before consuming. Starting allocated units in the seed are opening balances. Forecasts accepts forecast-example.csv for internal supply staff. The CSV uses database IDs and ISO dates.
- **Returns.** As customer open After-sales → RMA Requests → New record. Select a project and enter product, reason and description. Open the saved row to attach a photo. The row ID is the RMA number. As service approve the return, assign an engineer and record tracking. Add a repair with Quoted status and Pending approval. As customer open that quote and approve it. Service records repair actions, final test and outbound tracking. Warranty claims must be dated inside the registered period. Dispatching a spare order deducts stock.
- **Documents.** Create document metadata, then open its row to upload a PDF, JPEG, PNG, TXT or CSV up to 8 MB. Reopen the row, write a comment and submit. An engineering, project or quality manager or admin can approve or reject with a comment. Customers see only approved latest files. Uploading another version resets approval. Open a project to download its approved ZIP. Comments use project and topic for discussions, with an optional document reference. All project comments and knowledge articles are customer visible. Keep private notes out of them.
- **Reports.** Dashboard → Widgets controls the KPI cards. Analytics shows the full set available to your role. Select filters, save a view locally or use the global search. A table heading sorts its column. CSV exports every matching row with IDs and is readable in Excel. Print / PDF uses the browser's Save as PDF option and prints the current table page. Open a row for details, linked records and internal history. Notifications → row → Mark read and open follows the link. Refresh manually or wait up to 60 seconds for polling.

## Code and data map

| Path | Responsibility |
|---|---|
| run.py, start.bat | setup, startup, stopping and optional verification |
| backend/app/catalog.py | field definitions, relations, option lists and role matrix |
| backend/app/database.py, models.py | SQLite DDL and one SQLAlchemy mapped class per table |
| backend/app/validation.py, rules.py | Pydantic schemas and business constraints |
| backend/app/main.py | JWT, REST endpoints, errors, imports and notifications |
| backend/app/services.py, files.py | authorization, workflows, history, versions, approvals and evidence bundles |
| backend/init_db.py, seed.py | schema and fictional sample records |
| frontend/main.js, Records.js | protected routes, layout, tables, forms and record actions |
| frontend/api.js, metrics.js, Charts.js | Axios, data calculations and Recharts |
| backend/check.py, test_domain.py, test_api.py, test_ui.py | repeatable checks |

The catalog creates 38 relational tables. Each @ field is a foreign key with an ORM relationship named field_ref. Customer → projects ← facility. Project → milestones, work orders, records, quality, materials, service and documents. Work order → production and inspections. Defect → NCR → CAPA. Supplier → PO → PO lines → inventory item → movements. RMA → repairs. Document → versions and approvals. Role → users → notifications. Historical audit entries use a resource name plus record ID so snapshots survive a deletion. Some identifiers such as carrier tracking, shipment order reference, engineer names and owner names are text. Use numeric IDs for linked fields.

## Screenshots
<img width="960" height="441" alt="Screenshot 2026-12-19 115729" src="https://github.com/user-attachments/assets/43a61c62-8b9f-4aca-990c-7390365aab74" />
<img width="960" height="443" alt="Screenshot 2026-12-19 115611" src="https://github.com/user-attachments/assets/04adba89-7f42-44a8-a77d-68e0a18bffc4" />
<img width="960" height="441" alt="Screenshot 2026-12-19 115626" src="https://github.com/user-attachments/assets/22133c6e-3a34-44a1-ac9e-2ece587a0f52" />
<img width="960" height="445" alt="Screenshot 2026-12-19 115655" src="https://github.com/user-attachments/assets/62f158fb-1907-4a48-9f7a-35cdf5fc27bb" />
<img width="960" height="441" alt="Screenshot 2026-12-19 115715" src="https://github.com/user-attachments/assets/fdee5e41-2938-4ba5-89d5-8ef83366fe7c" />


## API guide

POST /api/auth/login with JSON {"email":"admin@factoryiq.test","password":"FactoryIQ!2026"}. Copy the returned token into Authorize in Swagger. GET /api/auth/me lists allowed resources and their fields. Generic routes take the exact underscore table name from the catalog. GET /api/projects?page=1&limit=10&q=Orion&sort=name&desc=false is an example. POST /api/projects creates, GET /api/projects/1 reads, PUT /api/projects/1 replaces writable fields, DELETE /api/projects/1 deletes when unreferenced. For PUT, use only the fields listed in the catalog, excluding IDs and timestamps. The users endpoint also accepts password. Uploaded documents and financial or stock movement history have deletion restrictions. See /docs for special routes. GET /api/analytics/executive returns the role-scoped operational rows for browser calculations.

## Calculations and assumptions

Achievement uses total actual divided by total planned. Good is actual minus defective. Rework is a separate quantity. Yield and defect rates are weighted by units. WIP is summed across entered rows. Utilization assumes a line capacity per recorded shift. On-time rate counts delivered shipments with delivery on or before ETA divided by delivered shipments. Available is stock minus allocated. Stock is low at or below minimum. Shortage compares a forecast row with current available units. Values are in INR. The demo uses SQLite real values and is unsuitable for accounting. Monthly returns use creation date. Dates are ISO format and timestamps UTC. Filters apply to each dataset independently by its date, dispatch, milestone plan, start or creation date. Unlinked supplier and line data may disappear under project filters.


## Verification and limits

The login fix explicitly marks generated ID columns as non-null in the ORM. The SQLite file does not need to be replaced. All 16 automated tests passed with FastAPI 0.168.3 and SQLAlchemy 2.0.59, including first and repeat admin login, dashboard responses and customer permissions. The browser workflow and remote CDN downloads have not been verified here. See VERIFICATION.md for scope and a manual checklist.
