# -*- coding: utf-8 -*-
from odoo import fields, models


class HrPayrollReport(models.Model):
    _inherit = 'hr.payroll.report'

    ethelco_tin = fields.Char(string='TIN', readonly=True)
    ethelco_pension_id = fields.Char(string='Pension ID', readonly=True)

    def _select(self, additional_rules):
        select_str = super()._select(additional_rules)
        select_str += ',\n                e.ethelco_tin as ethelco_tin'
        select_str += ',\n                e.ethelco_pension_id as ethelco_pension_id'
        return select_str

    def _group_by(self, additional_rules):
        group_by_str = super()._group_by(additional_rules)
        group_by_str += ',\n                e.ethelco_tin,\n                e.ethelco_pension_id'
        return group_by_str
