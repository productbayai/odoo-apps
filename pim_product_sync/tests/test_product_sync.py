from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestProductSync(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        groups = "base.group_user,product.group_product_manager"
        cls.sync_user = new_test_user(cls.env, "pim_sync", groups=groups)
        cls.local_user = new_test_user(cls.env, "pim_local", groups=groups)

    def _configure(self, enabled=True, protect=False):
        self.env["res.config.settings"].create({
            "pim_sync_enabled": enabled, "pim_sync_user_id": self.sync_user.id, "pim_sync_protect": protect,
        }).execute()

    def _sync(self, model="product.template"):
        return self.env[model].with_user(self.sync_user)

    def test_sync_user_marks_product_and_writes_history(self):
        self._configure()
        product = self._sync().create({"name": "Synced", "default_code": "S-1"})
        self.assertTrue(product.pim_managed)
        self.assertTrue(product.pim_last_sync)
        self.assertEqual(product.pim_log_ids.mapped("operation"), ["create"])
        product.write({"weight": 2.0})
        product.invalidate_recordset(["pim_log_ids"])
        self.assertEqual(product.pim_log_ids[0].operation, "write")
        self.assertEqual(product.pim_log_ids[0].changed_fields, "Weight")
        self.assertEqual(product.pim_log_count, 2)

    def test_variant_write_marks_the_product(self):
        self._configure()
        product = self.env["product.template"].create({"name": "Local"})
        self.assertFalse(product.pim_managed)
        product.product_variant_id.with_user(self.sync_user).write({"barcode": "4006381333931"})
        self.assertTrue(product.pim_managed)
        self.assertEqual(product.pim_log_ids.product_id, product.product_variant_id)
        self.assertEqual(len(product.pim_log_ids), 1)

    def test_other_users_and_switched_off_sync_leave_no_mark(self):
        self._configure()
        local = self.env["product.template"].with_user(self.local_user).create({"name": "Local"})
        self.assertFalse(local.pim_managed)
        self._configure(enabled=False)
        product = self._sync().create({"name": "Off"})
        self.assertFalse(product.pim_managed)
        self.assertFalse(product.pim_log_ids)

    def test_protection(self):
        self._configure(protect=True)
        product = self._sync().create({"name": "Synced", "default_code": "S-1"})
        with self.assertRaises(UserError):
            product.with_user(self.local_user).write({"name": "Changed"})
        with self.assertRaises(UserError):
            product.product_variant_id.with_user(self.local_user).write({"barcode": "1"})
        product.with_user(self.local_user).write({"list_price": 5})
        product.write({"name": "From PIM"})
        self.assertEqual(product.name, "From PIM")
        self._configure(protect=False)
        product.with_user(self.local_user).write({"name": "Allowed"})
        self.assertEqual(product.name, "Allowed")

    def test_copy_is_not_synced(self):
        self._configure()
        product = self._sync().create({"name": "Synced"})
        self.assertFalse(product.with_user(self.local_user).copy().pim_managed)

    def test_missing_information(self):
        product = self.env["product.template"].create({"name": "Bare"})
        self.assertIn("Barcode", product.pim_missing)
        product.write({"barcode": "4006381333931", "default_code": "B-1", "weight": 1, "description_sale": "Text"})
        self.assertEqual(product.pim_missing, "Image")

    def test_sync_needs_a_user(self):
        with self.assertRaises(ValidationError):
            self.env["res.config.settings"].create({"pim_sync_enabled": True, "pim_sync_user_id": False})

    def test_open_in_productbay(self):
        product = self.env["product.template"].create({"name": "A", "default_code": "A&B 1"})
        self.assertIn("A%26B+1", product.action_pim_open()["url"])
