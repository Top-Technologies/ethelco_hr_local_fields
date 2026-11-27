# -*- coding: utf-8 -*-
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Map identification_id / ssnid into Ethelco statutory fields after install/upgrade."""
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    result = env['hr.employee']._ethelco_migrate_from_identification_ssnid()
    _logger.info(
        'ethelco_hr_local_fields post-migrate: migrated=%s rejects=%s',
        result.get('migrated'),
        len(result.get('rejects') or []),
    )
