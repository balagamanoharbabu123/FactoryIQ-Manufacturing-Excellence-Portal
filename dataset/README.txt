FactoryIQ sample dataset

Open Manufacturing_Production.csv first. Each row represents one production record. This file joins work orders, lines, projects, customers and facilities without duplicating units. Percentages are on a 0 to 100 scale and may exceed 100 for achievement. Rework is tracked separately. Good units equal actual minus defective.

All records are fictional. The tables folder contains the 38 source table exports. The four empty tables have headers for future entries. Authentication hashes and token counters are excluded. Join a reference column to the id column of the corresponding table. For example, production_records.work_order links to work_orders.id and work_orders.project links to projects.id.

These CSV files are snapshots of backend/demo/factoryiq.sqlite3. Python initializes the running portal separately in backend/data with dates relative to first startup. No import is required. Changes to these CSVs do not update the app. Use the CSV button in the app for current records.

Table row counts

audit_logs  0
audits  15
capa_records  8
certifications  15
comments  15
customers  2
defects  20
document_approvals  15
document_versions  15
documents  15
engineering_changes  0
facilities  5
forecasts  15
inspections  50
inventory_items  30
inventory_transactions  0
knowledge_articles  15
milestones  30
ncr_records  10
notifications  1
production_lines  5
production_records  100
project_members  15
projects  15
purchase_order_items  20
purchase_orders  20
repair_cases  10
rma_requests  10
roles  12
shipments  20
spare_part_orders  0
spare_parts  15
stage_gates  15
suppliers  10
users  13
warranties  10
warranty_claims  10
work_orders  25
