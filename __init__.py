# -*- coding: utf-8 -*-
import logging

from . import models

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    """On first install, map identification_id / ssnid into the new fields."""
    result = env['hr.employee']._ethelco_migrate_from_identification_ssnid()
    _logger.info(
        'ethelco_hr_local_fields post_init: migrated=%s rejects=%s',
        result.get('migrated'),
        len(result.get('rejects') or []),
    )
