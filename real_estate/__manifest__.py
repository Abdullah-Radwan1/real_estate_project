# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','crm','mail','website','portal','base_automation','account'],

    # always loaded

        'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'data/website_menu_data.xml',
        'data/mail_template_data.xml',
        'data/maintenance_template.xml',

        'data/lease_automation.xml',

        'views/wizards/maintenance_wizzard.xml',
        'views/wizards/payment_wizard.xml',
        'views/wizards/bulk_view.xml',
'reports/templates/property_template.xml',
'reports/property_report.xml',
'reports/tenant_report.xml',
'reports/templates/lease_template.xml',
'reports/lease_report.xml',
'reports/templates/tenant_template.xml',
'reports/invoice_report_add_customer.xml',

        'views/views.xml',
        'views/templates.xml',
        'views/property.xml',
        'views/tenant.xml',
        'views/crm_custom.xml',
        'views/lease.xml',
        'views/templates/property_templates.xml',
        'views/templates/tenant_template.xml',
        'views/portal_views/portal_payment_template.xml',
        'views/portal_views/portal_leases_template.xml',
        'views/portal_views/portal_maintenance_template.xml',


        'views/payments.xml',
        'views/payment_methods.xml',
        'views/maintenance.xml',
        'views/contacts.xml',
        'views/menu.xml',
    ],

    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
        
    ],
        'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 
    'application': True
}

