app_name = "entre_facturacao"
app_title = "Entre Facturacao"
app_publisher = "Dércio Bobo"
app_description = "Custom pages, reports, and fields for ERPNext Sales Invoice"
app_email = "derciobob@gmail.com"
app_license = "MIT"
required_apps = ["frappe", "erpnext"]

# app_include_css = "/assets/entre_facturacao/css/entre_facturacao.css"
app_include_js = [
    "/assets/entre_facturacao/js/features.js",
    "/assets/entre_facturacao/js/quick_payment_entry.js",
    "/assets/entre_facturacao/js/auto_repeat_issue_now.js",
    "/assets/entre_facturacao/js/extrato_print_title.js",
]

doctype_js = {
    "Sales Invoice": "public/js/sales_invoice.js",
    "Auto Repeat": "public/js/auto_repeat.js",
    "Quotation": "public/js/quotation.js",
}

# Facturas criadas a partir da cotação aparecem nas Ligações da Cotação.
override_doctype_dashboards = {
    "Quotation": "entre_facturacao.quotation.get_dashboard_data",
}

doc_events = {
    "Sales Invoice": {
        "on_recurring": "entre_facturacao.billing_period.on_recurring",
    },
    "Auto Repeat": {
        "validate": [
            "entre_facturacao.billing_period.validate_auto_repeat",
            "entre_facturacao.auto_repeat.preserve_next_schedule_date",
        ],
    },
}

# Custom fields that link to this app's own doctypes (see setup.py).
after_install = "entre_facturacao.setup.after_migrate"
after_migrate = "entre_facturacao.setup.after_migrate"

extend_bootinfo = "entre_facturacao.boot.boot_session"

jinja = {
    "methods": [
        "entre_facturacao.utils.get_user_signature",
        "entre_facturacao.utils.get_user_signature_details",
    ],
}

permission_query_conditions = {
    "User Signature": "entre_facturacao.entre_facturacao.doctype.user_signature.user_signature.get_permission_query_conditions",
}

has_permission = {
    "User Signature": "entre_facturacao.entre_facturacao.doctype.user_signature.user_signature.has_permission",
}

fixtures = [
    {
        "doctype": "Custom Field",
        "filters": [
            ["dt", "in", ["Sales Invoice", "Auto Repeat"]],
            [
                "fieldname",
                "in",
                [
                    "custom_signature_section",
                    "custom_print_signature",
                    "invoice_title",
                    "billing_period_start",
                    "billing_period_end",
                    "billing_section",
                    "billing_mode",
                    "payment_days",
                    "billing_column_break",
                    "title_template",
                    "billing_descriptions_section",
                    "billing_variables_help",
                    "billing_descriptions",
                    "billing_preview_section",
                    "billing_preview",
                ],
            ],
        ],
    },
]

# doc_events = {}

scheduler_events = {
    "hourly": [
        "entre_facturacao.entre_facturacao.doctype.agenda_de_factura.agenda_de_factura.issue_due",
    ],
}
