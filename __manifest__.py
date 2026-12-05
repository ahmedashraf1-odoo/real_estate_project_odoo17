{
    'name': "Real Estate",
    'author': "Ahmed Ashraf",
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',
    'category': "",
    'depends': ['base','mail','crm'
                ],
    'data': [
        'security/ir.model.access.csv',
        'views/base_menu.xml',
        'views/property_view.xml',
        'views/tenant_view.xml',
        # 'reports/property_report.xml'


    ],
    'assets': {
        'web.assets_backend': ['real_estate_project/static/src/css/property.css'
                               ]
    },
    'application': True,
}