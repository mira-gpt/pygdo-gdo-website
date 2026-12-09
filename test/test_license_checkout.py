import json
import os
from datetime import datetime, timezone
from unittest import skipUnless
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses
from gdo.gdo_website.LicenseAfterPayment import LicenseAfterPayment
from gdo.gdo_website.module_gdo_website import module_gdo_website
from gdotest.TestUtil import GDOTestCase


class LicenseCheckoutTest(GDOTestCase):
    def test_license_validation_accepts_lifetime_and_positive_days_only(self):
        module = Mock()
        module.gdo_val.return_value = 'pygdo.core'
        action = {'action': 'new_license', 'module': 'pygdo.core'}
        with patch.object(GDO_ITMB_Module, 'table') as table:
            table.return_value.get_by_vals.return_value = module
            for duration in (None, 30):
                self.assertEqual(action | {'duration': duration},
                                 LicenseAfterPayment.prepare(action | {'duration': duration}, 1))
            for duration in (False, '30', 0, -1):
                with self.assertRaises(ValueError):
                    LicenseAfterPayment.prepare(action | {'duration': duration}, 1)
            with self.assertRaisesRegex(ValueError, 'quantity one'):
                LicenseAfterPayment.prepare(action | {'duration': None}, 2)

    @skipUnless(os.environ.get('SHOP_MYSQL_TEMP_TEST') == '1', 'requires isolated MySQL test config')
    async def test_verified_digital_checkout_grants_original_license_exactly_once(self):
        from gdo.base.ModuleLoader import ModuleLoader
        from gdo.billing.GDO_Invoice import GDO_Invoice
        from gdo.payment.GDO_Order import GDO_Order
        from gdo.shop.CartService import CartService
        from gdo.shop.CheckoutService import CheckoutService
        from gdo.shop.GDO_ShopCart import GDO_ShopCart
        from gdo.shop.GDO_ShopCartItem import GDO_ShopCartItem
        from gdo.shop.GDO_ShopCheckout import GDO_ShopCheckout
        from gdo.shop.GDO_ShopOrderItem import GDO_ShopOrderItem
        from gdo.shop.GDO_ShopPaymentException import GDO_ShopPaymentException
        from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
        from gdo.shop.GDO_ShopReservation import GDO_ShopReservation
        from gdo.shop.QuoteService import QuoteService
        from gdo.shop.module_shop import module_shop

        Application.init_test(os.getcwd())
        db = Application.db()
        if not db or Application.config('db.name') != 'pygdo_test':
            self.skipTest('isolated pygdo_test database unavailable')
        # The test runner can reuse its thread-local DB object across tests.
        # Start a fresh session so pre-existing temporary tables cannot leak in.
        db.get_link().close()
        db.reconnect()
        self.addCleanup(db.reconnect)
        self.addCleanup(db.get_link().close)
        create = db.query
        models = (GDO_ITMB_Module, GDO_ITMB_UserLicenses, GDO_ShopProduct, GDO_ShopCart,
                  GDO_ShopCartItem, GDO_ShopCheckout, GDO_ShopOrderItem, GDO_ShopPaymentException,
                  GDO_ShopReservation, GDO_Order, GDO_Invoice)
        with patch.object(db, 'query', side_effect=lambda sql: create(
                sql.replace('CREATE TABLE IF NOT EXISTS ', 'CREATE TEMPORARY TABLE ', 1))):
            for model in models:
                db.create_table(model.table())
        db.query('ALTER TABLE gdo_itmb_userlicenses ADD UNIQUE(ulic_order_item_id)')
        for mod_id, fqmn in (('pygdo', 'pygdo.core'), ('pygdo-extra', 'pygdo.extra')):
            GDO_ITMB_Module.blank({'mod_id': mod_id, 'mod_fqmn': fqmn, 'mod_family': 'pygdo',
                                   'mod_code_lang': 'py'}).insert()
        action = {'action': 'new_license', 'module': 'pygdo.core', 'duration': None}
        product = GDO_ShopProduct.blank({'product_slug': 'core-license', 'product_name': 'Core',
                                        'product_price': '10', 'product_published': '1', 'product_catalogue': '1',
                                        'product_needs_shipping': '0', 'product_tax_category': 'standard',
                                        'prod_after_paid': json.dumps(action)}).insert()
        CartService.change(12345, 'core-license', 1)
        payer = Mock()
        payer.get_id.return_value = '12345'
        payer.get_lang_iso.return_value = 'en'
        shop = module_shop()
        details = {'billing_country': 'DE', 'customer_type': 'private',
                   'billing_name': 'Test Buyer', 'billing_address': 'Test address'}
        now = datetime.now(timezone.utc)
        rules = [{'id': '1', 'rate': '19', 'effective_from': '2020-01-01', 'product_category': 'standard'}]
        order_value = GDO_Order.gdo_value
        with (patch.object(ModuleLoader.instance(), 'enabled', return_value=[shop, module_gdo_website()]),
              patch.object(module_shop, 'instance', return_value=shop),
              patch.object(shop, 'get_config_val', side_effect={'shop_seller_registration': 'DE123'}.get),
              patch('gdo.billing.InvoiceService.InvoiceService.issuer',
                    return_value={'name': 'Test Seller', 'address': 'Test address'}),
              patch('gdo.shop.CheckoutService.TaxApi.stored_rules', return_value=rules),
              patch.object(GDO_Order, 'gdo_value', lambda order, key:
                           payer if key == 'order_user' else order_value(order, key))):
            cart = GDO_ShopCart.blank({'cart_owner': '12345'})
            quote = CheckoutService.calculate(cart, payer, details, now)
            order = CheckoutService.accept(payer, None, details, QuoteService.fingerprint(quote, None),
                                           'license-checkout-01', now)
            self.assertFalse(order.get_item().gdo_needs_shipping(order))
            self.assertEqual(0, int(db.select('SELECT COUNT(*) FROM gdo_shopreservation', False).fetch_val()))
            self.assertEqual(0, int(db.select('SELECT COUNT(*) FROM gdo_itmb_userlicenses', False).fetch_val()))
            product.save_val('prod_after_paid', json.dumps(action | {'module': 'pygdo.extra', 'duration': 30}))
            self.assertTrue(await order.complete('license-capture-01', 'test'))
            self.assertFalse(await order.complete('license-capture-01', 'test'))
            quote = CheckoutService.calculate(cart, payer, details, now)
            failed = CheckoutService.accept(payer, None, details, QuoteService.fingerprint(quote, None),
                                            'license-checkout-02', now)
            grant = LicenseAfterPayment.execute_paid

            def fail_after_grant(*args):
                grant(*args)
                raise ValueError('Cannot complete license fulfilment')

            with patch.object(LicenseAfterPayment, 'execute_paid', side_effect=fail_after_grant):
                self.assertFalse(await failed.complete('license-capture-02', 'test'))
            self.assertEqual('needs_review', failed.gdo_val('order_status'))
            self.assertEqual('license-capture-02', db.select('SELECT spe_capture FROM gdo_shoppaymentexception',
                                                            False).fetch_val())
        self.assertEqual('paid', order.gdo_val('order_status'))
        rows = db.select('SELECT ulic_owner, ulic_itmb_module_id, ulic_valid_until, ulic_order_item_id '
                         'FROM gdo_itmb_userlicenses', False)
        item_id = db.select(f'SELECT order_item_id FROM gdo_shoporderitem WHERE order_item_order={int(order.get_id())}',
                            False).fetch_val()
        self.assertEqual(['12345', 'pygdo', None, item_id], rows.fetch_row())
        self.assertIsNone(rows.fetch_row())
