# -*- coding: utf-8 -*-
import base64
import csv
from io import StringIO

from odoo import fields, models, _
from odoo.tools.misc import format_date


class HrPayrollPaymentReportWizard(models.TransientModel):
    _inherit = 'hr.payroll.payment.report.wizard'

    def _create_csv_binary(self):
        """Extend standard bank payment CSV with TIN and Pension ID columns."""
        output = StringIO()
        report_data = csv.writer(output)
        report_data.writerow([
            _('Report Date'),
            _('Payslip Period'),
            _('Employee name'),
            _('Employee address'),
            _('Bank account'),
            _('TIN'),
            _('Pension ID'),
            _('Amount to pay'),
        ])
        rows = []
        for slip in self.payslip_ids:
            employee = slip.employee_id
            private_address = ' '.join((
                employee.private_street or '',
                employee.private_street2 or '',
                employee.private_zip or '',
                employee.private_city or '',
                employee.country_id.name or '',
            ))
            rows.append((
                format_date(self.env, fields.Date.today()),
                format_date(self.env, slip.date_from) + ' - ' + format_date(self.env, slip.date_to),
                employee.legal_name,
                private_address,
                employee.bank_account_id.acc_number,
                employee.ethelco_tin or '',
                employee.ethelco_pension_id or '',
                str(slip.net_wage) + slip.currency_id.symbol,
            ))
        report_data.writerows(rows)
        return base64.encodebytes(output.getvalue().encode())
