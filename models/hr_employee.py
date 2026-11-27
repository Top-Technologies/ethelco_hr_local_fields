# -*- coding: utf-8 -*-
import logging
import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

# Field-level privacy: HR Officer OR Payroll Officer (payroll implies HR in
# standard hr_payroll, but both are listed explicitly per Ethelco policy).
ETHELCO_STATUTORY_GROUPS = 'hr.group_hr_user,hr_payroll.group_hr_payroll_user'

# Char fields normalized (trim / empty -> False) on create & write.
# Extend this tuple when adding further statutory Char fields.
ETHELCO_STATUTORY_CHAR_FIELDS = (
    'ethelco_tin',
    'ethelco_pension_id',
    'ethelco_national_id',
    'ethelco_kebele_id',
)

TIN_RE = re.compile(r'^\d{10}$')


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # ------------------------------------------------------------------
    # Statutory / local IDs (Private Info — not on hr.employee.public)
    # Open points / easy extensions: add further Char/Boolean/Date fields
    # below and append Char names to ETHELCO_STATUTORY_CHAR_FIELDS.
    # ------------------------------------------------------------------
    ethelco_tin = fields.Char(
        string='TIN',
        size=10,
        help='Ethiopian Tax Identification Number (exactly 10 digits).',
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
        copy=False,
        index=True,
    )
    ethelco_pension_applicable = fields.Boolean(
        string='Pension Applicable',
        default=True,
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
    )
    ethelco_pension_id = fields.Char(
        string='Pension ID',
        help='Employee pension / social security registration number.',
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
        copy=False,
        index=True,
    )
    ethelco_national_id = fields.Char(
        string='National ID (Fayda/FAN)',
        help='Ethiopian Fayda / FAN national identification number.',
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
        copy=False,
    )
    ethelco_kebele_id = fields.Char(
        string='Kebele ID',
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
        copy=False,
    )
    ethelco_tax_exempt = fields.Boolean(
        string='Tax Exempt',
        default=False,
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
    )
    ethelco_pension_start_date = fields.Date(
        string='Pension Start Date',
        tracking=True,
        groups=ETHELCO_STATUTORY_GROUPS,
    )

    # DB-level uniqueness (NULLs allowed multiple times in PostgreSQL).
    # Friendly duplicate messages that name the other employee are raised
    # by the Python constraints below (with active_test=False).
    _sql_constraints = [
        (
            'ethelco_tin_uniq',
            'UNIQUE(ethelco_tin)',
            'The TIN must be unique across all employees.',
        ),
        (
            'ethelco_pension_id_uniq',
            'UNIQUE(ethelco_pension_id)',
            'The Pension ID must be unique across all employees.',
        ),
    ]

    # ------------------------------------------------------------------
    # Normalization
    # ------------------------------------------------------------------
    @api.model
    def _ethelco_normalize_statutory_vals(self, vals):
        """Trim spaces; blank Char values become False. TIN drops all spaces."""
        vals = dict(vals)
        for fname in ETHELCO_STATUTORY_CHAR_FIELDS:
            if fname not in vals:
                continue
            value = vals[fname]
            if value is False or value is None:
                vals[fname] = False
                continue
            if not isinstance(value, str):
                value = str(value)
            if fname == 'ethelco_tin':
                value = re.sub(r'\s+', '', value)
            else:
                value = value.strip()
            vals[fname] = value or False
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [self._ethelco_normalize_statutory_vals(vals) for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        vals = self._ethelco_normalize_statutory_vals(vals)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    @api.constrains('ethelco_tin')
    def _check_ethelco_tin_format(self):
        for employee in self:
            tin = employee.ethelco_tin
            if not tin:
                continue
            if not TIN_RE.match(tin):
                raise ValidationError(_(
                    "TIN must be exactly 10 digits (no letters or symbols). "
                    "Got '%(tin)s' for employee %(name)s.",
                    tin=tin,
                    name=employee.name,
                ))

    @api.constrains('ethelco_tin')
    def _check_ethelco_tin_unique(self):
        Employee = self.env['hr.employee'].with_context(active_test=False)
        for employee in self:
            tin = employee.ethelco_tin
            if not tin:
                continue
            duplicate = Employee.search([
                ('ethelco_tin', '=', tin),
                ('id', '!=', employee.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(_(
                    "TIN %(tin)s is already assigned to employee %(name)s "
                    "(including archived employees).",
                    tin=tin,
                    name=duplicate.display_name,
                ))

    @api.constrains('ethelco_pension_id')
    def _check_ethelco_pension_id_unique(self):
        Employee = self.env['hr.employee'].with_context(active_test=False)
        for employee in self:
            pension_id = employee.ethelco_pension_id
            if not pension_id:
                continue
            duplicate = Employee.search([
                ('ethelco_pension_id', '=', pension_id),
                ('id', '!=', employee.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(_(
                    "Pension ID %(pension_id)s is already assigned to employee "
                    "%(name)s (including archived employees).",
                    pension_id=pension_id,
                    name=duplicate.display_name,
                ))

    @api.constrains('ethelco_pension_applicable', 'ethelco_pension_id')
    def _check_ethelco_pension_required(self):
        for employee in self:
            if employee.ethelco_pension_applicable and not employee.ethelco_pension_id:
                raise ValidationError(_(
                    "Pension ID is required when Pension Applicable is enabled "
                    "for employee %(name)s.",
                    name=employee.name,
                ))

    # ------------------------------------------------------------------
    # Incomplete statutory data helpers
    # ------------------------------------------------------------------
    @api.model
    def _ethelco_incomplete_statutory_domain(self):
        """Domain for employees missing TIN or required pension ID."""
        return [
            '|',
            ('ethelco_tin', '=', False),
            '&',
            ('ethelco_pension_applicable', '=', True),
            ('ethelco_pension_id', '=', False),
        ]

    @api.model
    def action_ethelco_incomplete_statutory_data(self):
        """Server action / menu: employees with incomplete statutory data."""
        domain = self._ethelco_incomplete_statutory_domain()
        # Also include invalid TIN lengths that somehow exist (e.g. pre-constraint).
        incomplete = self.with_context(active_test=True).search(domain)
        invalid_tin = self.search([
            ('ethelco_tin', '!=', False),
            ('id', 'not in', incomplete.ids),
        ]).filtered(lambda e: e.ethelco_tin and not TIN_RE.match(e.ethelco_tin))
        employees = incomplete | invalid_tin
        list_view = self.env.ref(
            'ethelco_hr_local_fields.view_employee_list_ethelco_statutory',
            raise_if_not_found=False,
        )
        views = [(list_view.id, 'list'), (False, 'form')] if list_view else [(False, 'list'), (False, 'form')]
        return {
            'type': 'ir.actions.act_window',
            'name': _('Employees with Incomplete Statutory Data'),
            'res_model': 'hr.employee',
            'view_mode': 'list,form',
            'views': views,
            'domain': [('id', 'in', employees.ids)],
            'context': {
                'create': False,
            },
            'help': _(
                'No employees with missing or invalid TIN / pension data were found.'
            ),
        }

    # ------------------------------------------------------------------
    # Migration helper (used by post-migrate and scripts/)
    # ------------------------------------------------------------------
    @api.model
    def _ethelco_migrate_from_identification_ssnid(self):
        """
        Map identification_id / ssnid into the new statutory fields where valid.

        Rules
        -----
        * identification_id that is exactly 10 digits → ethelco_tin
        * other non-empty identification_id → ethelco_national_id (Fayda/FAN)
        * non-empty ssnid → ethelco_pension_id
        * never overwrite an already filled target field
        * do NOT apply any ten-zero placeholder special-case
        """
        employees = self.with_context(active_test=False).search([])
        migrated = 0
        rejected = []
        for employee in employees:
            updates = {}
            identification = (employee.identification_id or '').strip()
            ssnid = (employee.ssnid or '').strip()

            if identification:
                tin_candidate = re.sub(r'\s+', '', identification)
                if TIN_RE.match(tin_candidate):
                    if not employee.ethelco_tin:
                        # Uniqueness check before write
                        clash = self.with_context(active_test=False).search([
                            ('ethelco_tin', '=', tin_candidate),
                            ('id', '!=', employee.id),
                        ], limit=1)
                        if clash:
                            rejected.append(
                                'employee %s (id=%s): TIN %s already on %s'
                                % (employee.name, employee.id, tin_candidate, clash.display_name)
                            )
                        else:
                            updates['ethelco_tin'] = tin_candidate
                    # If identification looks like TIN but tin already set, leave national alone.
                else:
                    if not employee.ethelco_national_id:
                        updates['ethelco_national_id'] = identification
                    else:
                        rejected.append(
                            'employee %s (id=%s): identification_id %r not a 10-digit TIN '
                            'and national ID already set'
                            % (employee.name, employee.id, identification)
                        )

            if ssnid and not employee.ethelco_pension_id:
                clash = self.with_context(active_test=False).search([
                    ('ethelco_pension_id', '=', ssnid),
                    ('id', '!=', employee.id),
                ], limit=1)
                if clash:
                    rejected.append(
                        'employee %s (id=%s): pension ID %s already on %s'
                        % (employee.name, employee.id, ssnid, clash.display_name)
                    )
                else:
                    updates['ethelco_pension_id'] = ssnid

            if updates:
                try:
                    employee.write(updates)
                    migrated += 1
                except ValidationError as err:
                    rejected.append(
                        'employee %s (id=%s): write rejected — %s'
                        % (employee.name, employee.id, err.args[0] if err.args else err)
                    )

        for line in rejected:
            _logger.warning('ethelco_hr_local_fields migration reject: %s', line)
        _logger.info(
            'ethelco_hr_local_fields migration: %s employees updated, %s rejects',
            migrated,
            len(rejected),
        )
        return {'migrated': migrated, 'rejects': rejected}
