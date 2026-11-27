#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Manual migration helper.

Run inside an Odoo shell::

    ./odoo-bin shell -d DATABASE
    >>> env['hr.employee']._ethelco_migrate_from_identification_ssnid()

Or::

    from odoo.addons.ethelco_hr_local_fields.scripts.migrate_statutory_ids import run
    run(env)
"""


def run(env):
    """Execute identification_id/ssnid → Ethelco statutory field mapping."""
    return env['hr.employee']._ethelco_migrate_from_identification_ssnid()
