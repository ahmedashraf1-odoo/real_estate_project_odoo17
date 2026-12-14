{
    'name': "Real Estate",
    'author': "Ahmed Ashraf",
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',
    'category': "",
    'depends': ['base','mail','crm'
                ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/base_menu.xml',
        'views/property_view.xml',
        'views/tenant_view.xml',
        'views/crm_lead_custom.xml',
        'wizards/views/maintenance_request_wizard_view.xml',
        'views/lease_view.xml',
        'data/lease_sequence.xml',
        'views/payment_view.xml',
        'views/payment_method_view.xml',
        'views/maintenance_request_view.xml',
        'views/contact_custom_view.xml'
        # 'reports/property_report.xml'


    ],
    'assets': {
        'web.assets_backend': ['real_estate_project/static/src/css/tree.css'
                               ]
    },
    'application': True,
}