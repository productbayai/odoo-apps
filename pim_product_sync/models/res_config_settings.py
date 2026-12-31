from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pim_sync_enabled = fields.Boolean(string="Product Sync", config_parameter="pim_product_sync.enabled")
    pim_sync_user_id = fields.Many2one(
        "res.users", string="Sync User", config_parameter="pim_product_sync.user_id",
        domain=[("share", "=", False)],
    )
    pim_sync_protect = fields.Boolean(string="Protect Synced Fields", config_parameter="pim_product_sync.protect")
    pim_sync_url = fields.Char(string="Server URL", compute="_compute_pim_connection")
    pim_sync_database = fields.Char(string="Database", compute="_compute_pim_connection")
    pim_sync_login = fields.Char(string="Login", related="pim_sync_user_id.login")

    @api.depends("company_id")
    def _compute_pim_connection(self):
        for settings in self:
            settings.pim_sync_url = settings.get_base_url()
            settings.pim_sync_database = self.env.cr.dbname

    @api.constrains("pim_sync_enabled", "pim_sync_user_id")
    def _check_pim_sync_user(self):
        for settings in self:
            if settings.pim_sync_enabled and not settings.pim_sync_user_id:
                raise ValidationError(_("Choose the user Productbay signs in with before you switch the product sync on."))
