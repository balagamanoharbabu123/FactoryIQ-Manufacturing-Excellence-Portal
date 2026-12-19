# FactoryIQ React verification

See README.md for test status. Run py -3.12 run.py --check before the walkthrough.

## Browser walkthrough after installation

1. Try a wrong password and check the error. Sign in as admin. Confirm 15 projects and that changing project filters affects the charts. Check phone-width navigation, scrollable tables, saved views and sign-out.
2. Create a temporary knowledge article, find it through search, edit it and delete it. Refresh to verify persistence.
3. Try the four workflows in README. Verify customer sees eight initial projects, helix sees seven, and a draft file disappears from the customer view. Try a rejected file extension. Check the downloaded ZIP and CSV.
4. Sign in as operator and verify assigned work orders. Check that a customer cannot open Administration by changing the hash. Confirm an expired session redirects to sign-in.
5. Test clean setup in a separate extracted folder and compare counts, then inspect /docs. Use the test runner on an unmodified demo copy.

## Scope limits

- The app covers six business areas as a local full-stack implementation. It does not implement every enterprise capability in the two photographed pages. There are no live ERP, MES, PLM, QMS, carrier or WMS integrations, machine streams, outbound emails or predictive models. Data comes from forms, local files, forecast CSV and fictional seed records. Polling is once per minute. Alerts run on changes and selected conditions at login. Historical alerts can remain after resolution.
- Project scheduling uses planned and actual dates, dependencies and a manual critical flag. No interactive Gantt, automatic critical path calculation, detailed requirements trace matrix or automatic production scheduling. Stage gates, qualifications, ECO, audit, calibration, EOL and service logistics use structured records and notes. BOMs and drawings are documents. No CAD, Gerber, video viewer, interactive BOM, visual annotations, formal baseline management or automated shipping labels.
- Quality includes inspection counts and defect breakdowns. No statistical process control charts or Cp/Cpk. Supply uses recorded performance and simple forecast comparisons, without full MRP, multi-site optimization or supplier score computation. Internal staff import forecasts. Customer forecasts are not directly uploaded by customer users. Service has quote amounts and decisions, without generated commercial quotations.
- Topics group comments by project. @mentions are plain text, without mention-specific delivery. RMA evidence is linked in the description. Preserve attachment tags when editing. Inspection and NCR evidence use a document reference. Files have extension, signature or UTF-8 checks and size limits, without antivirus scanning. Some browsers download PDFs or CSV instead of previewing them.
- Reports use CSV and browser print-to-PDF. No native XLSX writer, export scheduler or shareable report URLs. Views and widget preferences are browser-local. Aggregations and table paging use a full role-scoped snapshot, suitable for demo-size data. The generic API separately supports server paging. Approval/version lists in the drawer read the first 500 project entries.
- Permissions are at the role and customer-organization level. Internal project membership is informational except operator work-order restrictions. Customer views include the same organization's records, including comments, approved documents and shared service details. There are no custom per-site grants or per-field redaction policies. Some status changes are manual. The sample supports logical workflows and representative validation rather than a fully enforced manufacturing state machine.
