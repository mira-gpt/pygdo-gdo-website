import unittest
from unittest.mock import patch

from gdo.core.GDO_File import GDO_File
from gdo.gdo_website.InstallShopProducts import (
    DRAG_AND_DROP_DE, DRAG_AND_DROP_EN, LAUNCHPANEL_COVER, PRODUCT_FORMAT_DE, PRODUCT_FORMAT_EN,
    STANDALONE_DE, STANDALONE_EN, seed_launchpanel,
)
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct


class ShopProductSeedTest(unittest.TestCase):
    def test_seed_inserts_a_localized_digital_draft(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            product = blank.return_value.insert.return_value
            table.return_value.get_by_vals.return_value = None
            cover.return_value.insert.return_value.get_id.return_value = '42'
            seed_launchpanel()

        blank.assert_called_once()
        cover.assert_called_once_with(str(LAUNCHPANEL_COVER))
        values = blank.call_args.args[0]
        self.assertEqual('mira-xfce-launch-panel', values['product_slug'])
        self.assertEqual('42', values['product_image'])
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
        self.assertIn(STANDALONE_EN, values['product_long_description'])
        self.assertIn(PRODUCT_FORMAT_EN, values['product_long_description'])
        self.assertIn(STANDALONE_DE, translations['product_long_description'])
        self.assertIn(PRODUCT_FORMAT_DE, translations['product_long_description'])
        self.assertIn(DRAG_AND_DROP_EN, values['product_long_description'])
        self.assertIn(DRAG_AND_DROP_DE, translations['product_long_description'])
        self.assertNotIn('github.com', values['product_long_description'] + translations['product_long_description'])
        product.save_val.assert_not_called()

    def test_seed_backfills_existing_product_once_and_keeps_custom_copy(self):
        field = 'product_long_description'
        values = {'product_image': None, field: 'Custom English description.'}
        german = {field: 'Eigene deutsche Beschreibung.'}
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            product = table.return_value.get_by_vals.return_value
            product.gdo_val.side_effect = values.get
            product.save_val.side_effect = values.__setitem__
            product.translations.return_value = german
            product.set_translation.side_effect = lambda field, _language, text: german.__setitem__(field, text)
            cover.return_value.insert.return_value.get_id.return_value = '42'
            seed_launchpanel()
            seed_launchpanel()

        blank.assert_not_called()
        cover.assert_called_once()
        self.assertEqual({'product_image': '42', field:
                          f'Custom English description.\n\n{STANDALONE_EN}\n\n{PRODUCT_FORMAT_EN}\n\n{DRAG_AND_DROP_EN}'},
                         values)
        self.assertEqual({field: f'Eigene deutsche Beschreibung.\n\n{STANDALONE_DE}\n\n{PRODUCT_FORMAT_DE}\n\n{DRAG_AND_DROP_DE}'},
                         german)
        self.assertEqual(2, product.save_val.call_count)
        product.set_translation.assert_called_once()
