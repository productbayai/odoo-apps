{
    "name": "Productbay AI PIM",
    "version": "19.0.1.1.0",
    "summary": "AI turns supplier data into structured Odoo products. It extracts and structures product data from PDF catalogs, order confirmations, invoices, price lists and Excel files, fills in missing attributes, descriptions and images, and publishes products and variants to Odoo automatically. AI PIM (product information management) with data import and enrichment. Needs a Productbay account (separate, paid).",
    "description": """
Connects Odoo with Productbay, the AI-powered PIM (product information
management) for retailers, wholesalers and brands.

In Productbay

* AI extracts product data from PDF catalogs, order confirmations, invoices,
  price lists and Excel files and sorts it into your structure
* AI fills in missing attributes, descriptions and images
* Finished products are published to Odoo, shops and marketplaces automatically

In Odoo

* Products arrive with variants, attributes, category, prices, barcode and images
* See what was synced, when it was synced and what is still missing
* Protect synced fields against local edits

External service: Productbay (https://productbay.ai) is a separate, paid
service and an account there is needed to send products to Odoo. The module
itself sends no data out of Odoo. Productbay connects to the Odoo external API
with the user you choose, and only after you switch the connection on.
Privacy policy: https://productbay.ai/en/privacy
""",
    "category": "Sales/Sales",
    "author": "Productbay OG",
    "website": "https://productbay.ai",
    "support": "ben@productbay.ai",
    "license": "LGPL-3",
    "depends": ["base_setup", "product"],
    "data": [
        "security/ir.model.access.csv",
        "views/pim_sync_log_views.xml",
        "views/product_template_views.xml",
        "views/res_config_settings_views.xml",
        "views/menus.xml",
    ],
    "images": ["static/description/productbay_screenshot.png"],
    "application": True,
    "installable": True,
}
