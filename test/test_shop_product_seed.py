import unittest
from unittest.mock import patch

from gdo.gdo_website.InstallShopProducts import seed_launchpanel
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct


class ShopProductSeedTest(unittest.TestCase):
    def test_seed_inserts_a_localized_digital_draft_once(self):
        with patch.object(GDO_ShopProduct, 'table') as table, patch.object(GDO_ShopProduct, 'blank') as blank:
            product = blank.return_value.insert.return_value
            table.return_value.get_by_vals.side_effect = [None, product]
            seed_launchpanel()
            seed_launchpanel()

        blank.assert_called_once()
        values = blank.call_args.args[0]
        self.assertEqual('mira-xfce-launch-panel', values['product_slug'])
        self.assertEqual(('3.49', '0', '0'), (values['product_price'], values['product_published'],
                                               values['product_needs_shipping']))
        self.assertNotIn('prod_after_paid', values)
        self.assertIn('4.18.4 under X11', values['product_long_description'])
        self.assertIn('Pin filtering was tested with three workspaces', values['product_long_description'])
        self.assertIn('other multi-workspace setups have not been verified.', values['product_long_description'])
        self.assertIn('4.18.1–4.18.3', values['product_long_description'])
        self.assertIn('up to 4.20.8 inclusive; newer versions are excluded', values['product_long_description'])
        translations = {field: text for field, language, text in
                        (call.args for call in product.set_translation.call_args_list) if language == 'de'}
        self.assertEqual('Mira LaunchPanel für Xfce', translations['product_name'])
        self.assertIn('Startsymbole (Pins)', translations['product_description'])
        self.assertIn('andere Mehr-Arbeitsflächen-Setups sind nicht geprüft.', translations['product_long_description'])
        self.assertIn('bis einschließlich Xfce Panel 4.20.8, nicht für neuere Versionen',
                      translations['product_long_description'])
        self.assertIn('erstatten wir Ihnen den Kaufpreis', translations['product_long_description'])
        self.assertNotIn('github.com', values['product_long_description'] + translations['product_long_description'])
        self.assertEqual(2, table.return_value.get_by_vals.call_count)
        product.save_vals.assert_not_called()
