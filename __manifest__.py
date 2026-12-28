{
    'name': "Real Estate",
    'author': "Ahmed Ashraf",
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',
    'category': "",
    'depends': ['base','mail','crm','website','portal','base_automation','account'],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/website_menu_data.xml',
        'views/base_menu.xml',
        'views/property_view.xml',
        'views/portal_templates.xml',
        'views/tenant_view.xml',
        'views/crm_lead_custom.xml',
        'views/payment_portal_templates.xml',
        'views/maintenance_portal_templates.xml',
        'wizards/views/maintenance_request_wizard_view.xml',
        'wizards/views/maintenance_bulk_wizard.xml',
        'wizards/views/lease_bulk.xml',
        'wizards/views/payment_wizard_view.xml',
        'wizards/views/lease_report_wizard_view.xml',
        'data/mail_template_data.xml',
        'data/mail_template_maintenance.xml',
        'data/lease_automation.xml',
        'views/lease_view.xml',
        'data/lease_sequence.xml',
        'data/maintenance.request.sequence.xml',
        'data/payment_sequence.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'views/payment_view.xml',
        'views/payment_method_view.xml',
        'views/maintenance_request_view.xml',
        'views/contact_custom_view.xml',
        'reports/property_report.xml',
        'reports/tenant_report.xml',
        'reports/lease_report.xml',
        'reports/report_inherit.xml'


    ],
    'assets': {
        'web.assets_backend': ['real_estate_project/static/src/css/tree.css'
                               ]
    },
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    },
    'application': True,
}