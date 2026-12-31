from datetime import timedelta

from odoo import api, fields, models

KEEP_DAYS = 90


class PimSyncLog(models.Model):
    _name = "pim.sync.log"
    _description = "Product Sync History"
    _order = "id desc"
    _rec_name = "product_tmpl_id"

    product_tmpl_id = fields.Many2one("product.template", string="Product", required=True, ondelete="cascade", index=True)
    product_id = fields.Many2one("product.product", string="Variant", ondelete="set null")
    user_id = fields.Many2one("res.users", string="Synced by", required=True, ondelete="restrict")
    operation = fields.Selection([("create", "Created"), ("write", "Updated")], required=True)
    changed_fields = fields.Char(string="Fields")

    @api.autovacuum
    def _gc_old_entries(self):
        limit = fields.Datetime.now() - timedelta(days=KEEP_DAYS)
        self.sudo().search([("create_date", "<", limit)], limit=10000).unlink()
