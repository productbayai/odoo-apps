{
    "name": "PIM Product Sync",
    "version": "19.0.1.0.0",
    "summary": "Receive products from the Productbay PIM, see what was synced and protect it",
    "description": """
Companion for product data that comes from the Productbay PIM.

* Marks every product the PIM writes and shows when it was last synced
* Keeps a history of each sync with the changed fields
* Shows which product information is still missing
* Can protect synced fields against local edits

External service: Productbay (https://productbay.ai) is a separate, paid
service and an account there is needed to send products to Odoo. The module
itself sends no data out of Odoo. Productbay connects to the Odoo external API
with the user you choose, and only after you switch the connection on.
Privacy policy: https://productbay.ai/en/privacy
""",
    "category": "Sales/Sales",
    "author": "Productbay OG",
    "website": "https://productbay.ai",
    "support": "support@productbay.ai",
    "license": "LGPL-3",
    "depends": ["base_setup", "product"],
    "data": [
        "security/ir.model.access.csv",
        "views/pim_sync_log_views.xml",
        "views/product_template_views.xml",
        "views/res_config_settings_views.xml",
        "views/menus.xml",
    ],
    "images": ["static/description/pim_screenshot.png"],
    "application": True,
    "installable": True,
}
