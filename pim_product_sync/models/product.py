from urllib.parse import urlencode

from odoo import _, api, fields, models
from odoo.exceptions import UserError

PRODUCTBAY_URL = "https://app.productbay.ai/products"
# Product information that belongs to the PIM once a product is synced.
PROTECTED_FIELDS = ("name", "default_code", "barcode", "description_sale", "image_1920", "weight", "volume")


class PimSyncMixin(models.AbstractModel):
    """Recognises writes of the sync user, on templates and on variants."""

    _name = "pim.sync.mixin"
    _description = "Product Sync Mixin"

    def _pim_settings(self):
        params = self.env["ir.config_parameter"].sudo()
        user_id = params.get_param("pim_product_sync.user_id")
        return {
            "user_id": int(user_id) if user_id and user_id.isdigit() else False,
            "enabled": params.get_param("pim_product_sync.enabled") == "True",
            "protect": params.get_param("pim_product_sync.protect") == "True",
        }

    def _pim_is_sync(self, settings):
        return settings["enabled"] and settings["user_id"] == self.env.uid and not self.env.context.get("pim_internal")

    def _pim_templates(self):
        return self if self._name == "product.template" else self.product_tmpl_id

    def _pim_record(self, operation, names):
        """Stamp the products and add one history line per record."""
        records = self.sudo().with_context(pim_internal=True)
        records._pim_templates().write({"pim_managed": True, "pim_last_sync": fields.Datetime.now()})
        on_variant = self._name == "product.product"
        labels = self.fields_get(names, ["string"])
        text = ", ".join(sorted({labels[name]["string"] for name in names if name in labels}))
        self.env["pim.sync.log"].sudo().create([{
            "product_tmpl_id": record._pim_templates().id,
            "product_id": record.id if on_variant else False,
            "user_id": self.env.uid,
            "operation": operation,
            "changed_fields": text,
        } for record in records])

    def _pim_check_protected(self, vals, settings):
        if not (settings["enabled"] and settings["protect"]) or self.env.su or self.env.context.get("pim_internal"):
            return
        names = [name for name in PROTECTED_FIELDS if name in vals]
        locked = names and self._pim_templates().filtered("pim_managed")
        if not locked:
            return
        labels = self.fields_get(names, ["string"])
        raise UserError(_(
            "%(fields)s of \"%(product)s\" comes from Productbay. Change it there, or switch the protection off in the Productbay settings.",
            fields=", ".join(labels[name]["string"] for name in names),
            product=locked[0].display_name,
        ))


class ProductTemplate(models.Model):
    _name = "product.template"
    _inherit = ["product.template", "pim.sync.mixin"]

    pim_managed = fields.Boolean(string="Synced from Productbay", readonly=True, copy=False, index=True)
    pim_last_sync = fields.Datetime(string="Last Product Sync", readonly=True, copy=False)
    pim_missing = fields.Char(string="Missing Information", compute="_compute_pim_missing")
    pim_log_ids = fields.One2many("pim.sync.log", "product_tmpl_id", string="Sync History")
    pim_log_count = fields.Integer(compute="_compute_pim_log_count")

    @api.depends("image_1920", "description_sale", "weight", "product_variant_ids.barcode", "product_variant_ids.default_code")
    def _compute_pim_missing(self):
        for product in self:
            variants = product.product_variant_ids
            checks = [
                (not product.image_1920, _("Image")),
                (not product.description_sale, _("Sales description")),
                (not all(variants.mapped("default_code")), _("Internal reference")),
                (not all(variants.mapped("barcode")), _("Barcode")),
                (product.type == "consu" and not product.weight and not any(variants.mapped("weight")), _("Weight")),
            ]
            product.pim_missing = ", ".join(label for missing, label in checks if missing) or False

    def _compute_pim_log_count(self):
        groups = self.env["pim.sync.log"]._read_group([("product_tmpl_id", "in", self.ids)], ["product_tmpl_id"], ["__count"])
        counts = {product.id: count for product, count in groups}
        for product in self:
            product.pim_log_count = counts.get(product.id, 0)

    @api.model_create_multi
    def create(self, vals_list):
        if not self._pim_is_sync(self._pim_settings()):
            return super().create(vals_list)
        # Odoo writes to the new record itself while creating it; that is one sync, not several.
        products = super(ProductTemplate, self.with_context(pim_internal=True)).create(vals_list).with_env(self.env)
        if products:
            for product, vals in zip(products, vals_list):
                product._pim_record("create", list(vals))
        return products

    def write(self, vals):
        settings = self._pim_settings()
        if self._pim_is_sync(settings):
            result = super(ProductTemplate, self.with_context(pim_internal=True)).write(vals)
            self._pim_record("write", list(vals))
            return result
        self._pim_check_protected(vals, settings)
        return super().write(vals)

    def action_pim_open(self):
        self.ensure_one()
        sku = self.default_code or self.product_variant_ids[:1].default_code
        query = {"filters[0][field]": "sku", "filters[0][operator]": "eq", "filters[0][value]": sku} if sku else {}
        return {
            "type": "ir.actions.act_url",
            "url": PRODUCTBAY_URL + ("?" + urlencode(query) if query else ""),
            "target": "new",
        }

    def action_pim_history(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id("pim_product_sync.pim_sync_log_action")
        action["domain"] = [("product_tmpl_id", "=", self.id)]
        return action


class ProductProduct(models.Model):
    _name = "product.product"
    _inherit = ["product.product", "pim.sync.mixin"]

    def write(self, vals):
        settings = self._pim_settings()
        if self._pim_is_sync(settings):
            result = super(ProductProduct, self.with_context(pim_internal=True)).write(vals)
            self._pim_record("write", list(vals))
            return result
        self._pim_check_protected(vals, settings)
        return super().write(vals)
