# Ethelco HR Local Fields

Odoo **18.0 Enterprise** module that adds Ethiopia-specific statutory
identifiers on `hr.employee` for Ethelco payroll and compliance.

## Placement note (this build)

Private identity fields (`identification_id`, `ssnid`, passport, private
address, …) live on **`hr.employee`** in this codebase. There is **no**
`hr.version` model here, so all new Ethelco fields are defined on
`hr.employee` (and related onto payslips / payroll analysis). They are
**not** added to `hr.employee.public`, the employee directory, or kanban.

## Fields (HR Officer + Payroll groups)

| Field | Type | Notes |
| --- | --- | --- |
| `ethelco_tin` | Char(10) | Exactly 10 digits; spaces stripped |
| `ethelco_pension_applicable` | Boolean | Default `True` |
| `ethelco_pension_id` | Char | Required when pension applicable |
| `ethelco_national_id` | Char | Fayda / FAN |
| `ethelco_kebele_id` | Char | |
| `ethelco_tax_exempt` | Boolean | |
| `ethelco_pension_start_date` | Date | |

All fields are `tracking=True` and restricted with
`groups="hr.group_hr_user,hr_payroll.group_hr_payroll_user"`.

To extend: add fields on `hr.employee` and append new Char names to
`ETHELCO_STATUTORY_CHAR_FIELDS` in `models/hr_employee.py`.

## Validation

- TIN: exactly 10 digits after stripping spaces (clear `ValidationError`).
- TIN and Pension ID unique across **all** employees including archived
  (`active_test=False`); error names the existing employee.
- Pension ID required when `ethelco_pension_applicable` is True.
- No customer ten-zero placeholder special-case.
- Char values normalized on create/write (trim; blanks → `False`).

DB uniqueness uses `_sql_constraints` (`UNIQUE`).

## UI

- Form group **Statutory / Local IDs** on the Private Information tab.
- Search filters: Missing TIN, Missing pension ID, Pension applicable.
- Menu **Employees → Reporting → Incomplete Statutory Data**.
- Uses Odoo 18 modifiers (`invisible` / `required`, no `attrs`).

## Payroll

- Salary rules already receive `employee` in Python context → use
  `employee.ethelco_tin`, `employee.ethelco_pension_id`, etc.
- Payslip list/search and Payroll Analysis expose TIN + Pension ID.
- Bank payment CSV export adds TIN and Pension ID columns.

## Import & migration

- CSV template: `data/import_template_employees_statutory.csv`
- On install (`post_init_hook`) and on upgrade
  (`migrations/18.0.1.0.0/post-migrate.py`):
  - 10-digit `identification_id` → `ethelco_tin`
  - other `identification_id` → `ethelco_national_id`
  - `ssnid` → `ethelco_pension_id`
  - skips clashes / already-filled targets; rejects go to the server log
- Manual re-run: `env['hr.employee']._ethelco_migrate_from_identification_ssnid()`

## Dependencies

`hr`, `hr_payroll`
