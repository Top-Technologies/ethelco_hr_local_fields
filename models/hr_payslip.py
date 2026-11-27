# -*- coding: utf-8 -*-
from odoo import fields, models

from .hr_employee import ETHELCO_STATUTORY_GROUPS


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    # Related for payslip analysis / search / export (salary rules already
    # receive the full employee record via localdict['employee']).
    ethelco_tin = fields.Char(
        related='employee_id.ethelco_tin',
        string='TIN',
        store=True,
        readonly=True,
        groups=ETHELCO_STATUTORY_GROUPS,
    )
    ethelco_pension_id = fields.Char(
        related='employee_id.ethelco_pension_id',
        string='Pension ID',
        store=True,
        readonly=True,
        groups=ETHELCO_STATUTORY_GROUPS,
    )
