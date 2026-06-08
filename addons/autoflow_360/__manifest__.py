{
    'name': 'AutoFlow 360',
    'version': '19.0.2.0.0',
    'summary': 'Smart Automotive Workshop Management System',
    'description': """
AutoFlow 360 — Smart Automotive Service Command Center
=======================================================
Complete workshop lifecycle management:
- Vehicle Health Cards
- Digital Inspection
- Customer Approval Portal
- Spare Parts Management
- Technician Assignment
- Service Intelligence Score
- Delay Prediction Alerts
- Invoicing & Feedback
    """,
    'author': 'AutoFlow 360',
    'category': 'Services/Field Service',
    'depends': [
        'base', 'mail', 'web', 'portal', 'website', 'crm',
        'sale', 'sale_management', 'stock', 'account',
        'project', 'hr', 'product',
    ],
    'data': [
        'security/af_security.xml',
        'security/ir.model.access.csv',
        'data/af_sequence_data.xml',
        'data/af_stage_data.xml',
        'data/af_mail_template_data.xml',
        'views/af_vehicle_views.xml',
        'views/af_technician_views.xml',
        'views/af_inspection_views.xml',
        'views/af_parts_request_views.xml',
        'views/af_service_order_views.xml',
        'views/af_feedback_views.xml',
        'views/af_dashboard_views.xml',
        'views/af_menus.xml',
        'views/crm_lead_inherit_views.xml',
        'views/sale_order_inherit_views.xml',
        'views/res_partner_inherit_views.xml',
        'wizards/af_customer_approval_wizard_views.xml',
        'wizards/af_create_service_from_crm_views.xml',
        'wizards/af_send_approval_wizard_views.xml',
        'wizards/af_parts_shortage_wizard_views.xml',
        'website_templates/booking_page.xml',
        'website_templates/booking_confirm.xml',
        'website_templates/portal_service_list.xml',
        'website_templates/portal_service_detail.xml',
        'report/af_service_order_report.xml',
        'report/af_service_order_report_template.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'autoflow_360/static/src/css/autoflow.css',
            'autoflow_360/static/src/js/autoflow_dashboard.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
