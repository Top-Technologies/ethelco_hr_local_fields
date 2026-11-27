# -*- coding: utf-8 -*-
{
    'name': 'Ethelco HR Local Fields',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Employees',
    'summary': 'Ethiopian statutory IDs (TIN, pension, Fayda/FAN, kebele) on employees',
    'description': """
Ethelco HR Local Fields
=======================

Adds Ethiopia-specific statutory and local identification fields on
``hr.employee`` (Private Information), restricted to HR Officers and
Payroll users.

* TIN (10 digits), pension ID, Fayda/FAN, kebele ID
* Pension applicability / start date and tax-exempt flag
* Validation, uniqueness (including archived), chatter tracking
* Salary-rule context, payroll analysis and bank payment export columns
* Incomplete statutory data report and CSV import template
    """,
    'author': 'Top System Solutions Technologies',
    'website': 'https://www.topsystechnologies.com',
    'license': 'LGPL-3',
    'depends': [
        'hr',
        'hr_payroll',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/server_actions.xml',
        'views/hr_employee_views.xml',
        'views/hr_payslip_views.xml',
        'views/hr_payroll_report_views.xml',
        'views/menus.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'post_init_hook': 'post_init_hook',
}
