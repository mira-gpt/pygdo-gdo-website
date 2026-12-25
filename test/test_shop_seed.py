import os
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import AsyncMock, Mock, patch

from gdotest.TestUtil import GDOTestCase
from gdo.base.Application import Application
from gdo.gdo_website import InstallShop as seed
from gdo.shop.GDO_ShopCouponItem import GDO_ShopCouponItem
from gdo.shop.GDO_ShopCouponEffect import GDO_ShopCouponEffect
from gdo.shop.GDO_ShopCouponUse import GDO_ShopCouponUse
from gdo.shop.CouponService import CouponService


class ShopSeedTest(GDOTestCase):
    def test_file_must_be_private(self):
        with tempfile.NamedTemporaryFile() as file:
            file.write(b'[shop]\nsoftware_rate="12"\n')
            file.flush()
            self.assertEqual('12', seed.read_settings(file.name)['software_rate'])
            os.fchmod(file.fileno(), 0o644)
            with self.assertRaises(ValueError):
                seed.read_settings(file.name)
        self.assertIsNone(seed.read_settings(file.name))

    @unittest.skipUnless(os.environ.get('SHOP_MYSQL_TEMP_TEST') == '1', 'requires isolated MySQL')
    async def test_reinstall_keeps_rule_and_does_not_restore_spent_gift(self):
        Application.init_test(os.getcwd())
        db = Application.db()
        if not db or Application.config('db.name') != 'pygdo_test':
            self.skipTest('requires isolated pygdo_test')
        create = db.query
        with patch.object(db, 'query', side_effect=lambda sql, *args, **kw: create(
                sql.replace('CREATE TABLE IF NOT EXISTS ', 'CREATE TEMPORARY TABLE ', 1), *args, **kw)):
            for cls in (seed.GDO_TaxRule, seed.GDO_ShopProduct, seed.GDO_ShopCoupon,
                        GDO_ShopCouponItem, GDO_ShopCouponEffect, GDO_ShopCouponUse):
                db.create_table(cls.table())
                self.addCleanup(create, f'DROP TEMPORARY TABLE IF EXISTS {cls.table().gdo_table_name()}')
        self.enterContext(patch.object(seed.GDO_ShopProduct, 'translation_table_id', return_value=None))
        product = seed.GDO_ShopProduct.blank({
            'product_slug': '11dbg', 'product_name': '11dbg', 'product_price': '119',
            'product_published': '1', 'product_needs_shipping': '0', 'product_tax_category': 'software',
            'prod_after_paid': '{"action":"elevendbg_license"}'}).insert()
        settings = {'shop_seller_registration': 'TEST', 'billing_issuer_name': 'Shop',
                    'billing_issuer_address': 'Test address', 'software_rate': '12',
                    'effective_from': '2026-01-01', 'gift_code': 'TEST_GIFT'}
        config = {}
        module = Mock(get_config_val=Mock(side_effect=config.get),
                      save_config_val=AsyncMock(side_effect=config.__setitem__))
        self.enterContext(patch.object(seed.module_shop, 'instance', return_value=module))
        self.enterContext(patch.object(seed.module_billing, 'instance', return_value=module))
        self.enterContext(patch.object(seed, 'read_settings', return_value=settings))
        original = Application.config
        self.enterContext(patch.object(Application, 'config', side_effect=lambda key, *args:
                          'mogwai.mira-gpt.org' if key == 'core.domain' else original(key, *args)))
        await seed.seed_shop()
        now = datetime.now(timezone.utc)
        coupon = CouponService.prepare('TEST_GIFT', now)
        self.assertEqual([], coupon['effects'])
        self.assertEqual([(int(product.get_id()), 1, 0)], [
            (r['product_id'], r['quantity'], Decimal(r['unit_price'])) for r in coupon['rewards']])
        GDO_ShopCouponUse.blank({'cu_order': '1', 'cu_coupon': str(coupon['id']),
                                 'cu_expires': '2026-01-01 00:00:00', 'cu_state': 'consumed'}).insert()
        await seed.seed_shop()
        self.assertEqual(3, module.save_config_val.await_count)
        self.assertEqual(1, len(seed.TaxApi.stored_rules()))
        with self.assertRaisesRegex(ValueError, 'redemption limit'):
            CouponService.prepare('TEST_GIFT', now)
        settings['software_rate'] = '15'
        with self.assertRaisesRegex(ValueError, 'overlaps'):
            await seed.seed_shop()
        settings['billing_issuer_name'] = 'Other'
        with self.assertRaisesRegex(ValueError, 'differs'):
            await seed.seed_shop()
