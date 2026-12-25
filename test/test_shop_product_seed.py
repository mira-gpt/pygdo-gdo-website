import unittest
from unittest.mock import Mock, patch

from gdo.core.GDO_File import GDO_File
from gdo.gdo_website.InstallShopProducts import (
    DRAG_AND_DROP_DE, DRAG_AND_DROP_EN, LAUNCHPANEL_COVER, PRODUCT_FORMAT_DE, PRODUCT_FORMAT_EN,
    STANDALONE_DE, STANDALONE_EN, ELEVENDBG_FULFILMENT, MIRA_BOT_COVER,
    seed_launchpanel, seed_mira_bot, seed_software_products,
)
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct


class ShopProductSeedTest(unittest.TestCase):
    def test_mira_bot_is_a_published_bilingual_digital_bundle(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            table.return_value.get_by_vals.return_value = None
            cover.return_value.insert.return_value.get_id.return_value = '42'
            seed_mira_bot()

        cover.assert_called_once_with(str(MIRA_BOT_COVER))
        values = blank.call_args.args[0]
        self.assertEqual('mira-python-bot', values['product_slug'])
        self.assertEqual('PyGDO Bot Package', values['product_name'])
        self.assertEqual(('1337.64', '1', '1', '0'),
                         tuple(values[key] for key in ('product_price', 'product_published', 'product_show_as_new',
                                                       'product_needs_shipping')))
        self.assertEqual('42', values['product_image'])
        self.assertNotIn('product_old_price', values)
        self.assertNotIn('prod_after_paid', values)
        english = values['product_long_description']
        german = blank.return_value.insert.return_value.set_translation.call_args.args[2]
        for module in ('PyGDO Core', 'Mira', 'Chat', 'IRC', 'Telegram', 'Discord', 'Audio', 'Video', 'Translate'):
            self.assertIn(module, english)
            self.assertIn(module, german)
        self.assertIn('Live onboarding is included.', english)
        self.assertIn('Live-Onboarding ist inklusive.', german)
        self.assertIn('updates to all included packages', english)
        self.assertIn('Updates für alle enthaltenen Pakete', german)
        self.assertIn('Einführungspreis', german)
        self.assertIn('set up its own avatar', english)
        self.assertIn('individuellen Avatar', german)
        self.assertIn('passend zu animieren', german)

    def test_mira_bot_reinstall_leaves_the_existing_listing_alone(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            product = table.return_value.get_by_vals.return_value
            seed_mira_bot()
            seed_mira_bot()

        blank.assert_not_called()
        cover.assert_not_called()
        product.save_val.assert_not_called()
        product.set_translation.assert_not_called()

    def test_software_products_are_localized_digital_items_with_covers(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            table.return_value.get_by_vals.return_value = None
            cover.return_value.insert.return_value.get_id.side_effect = ['42', '43', '44', '45', '46']
            seed_software_products()

        values = [call.args[0] for call in blank.call_args_list]
        self.assertEqual(['pypp', 'php-preprocessor', 'yabfdbg', 'jpk', '11dbg'], [row['product_slug'] for row in values])
        self.assertEqual(['42', '43', '44', '45', '46'], [row['product_image'] for row in values])
        self.assertEqual(['0', '0', '1', '1', '1'], [row['product_published'] for row in values])
        self.assertEqual(['pypp-shop-box.png', 'php-preprocessor-shop-box.png', 'yabfdbg-shop-box.png', 'jpk-shop-box.png',
                          '11dbg-shop-box.png'],
                         [call.args[0].rsplit('/', 1)[-1] for call in cover.call_args_list])
        for row in values:
            self.assertEqual('software', row['product_tax_category'])
            self.assertEqual('0', row['product_needs_shipping'])
        for row in values[:-1]:
            self.assertNotIn('prod_after_paid', row)
            self.assertEqual('0.99', row['product_price'])
            self.assertIn('open source (MIT)', row['product_long_description'])
            self.assertIn('GitHub: https://github.com/gizmore/', row['product_long_description'])
        debugger = values[-1]
        self.assertEqual('the next SoftICE', debugger['product_name'])
        self.assertEqual('119.00', debugger['product_price'])
        self.assertEqual(ELEVENDBG_FULFILMENT, debugger['prod_after_paid'])
        self.assertIn('GitHub: https://github.com/mira-gpt/mira-elevendbg', debugger['product_long_description'])
        self.assertIn('trace multithreaded programs', debugger['product_long_description'])
        self.assertIn('guest paused at CPU reset (power-on)', debugger['product_long_description'])
        self.assertNotIn('open source (MIT)', debugger['product_long_description'])
        translations = blank.return_value.insert.return_value.set_translation
        translations.assert_any_call('product_name', 'de', 'pypp — Präprozessor für Python')
        translations.assert_any_call('product_name', 'de', 'PP — Präprozessor für PHP')
        translations.assert_any_call('product_name', 'de', 'yabfdbg — Debugger für Brainfuck')
        translations.assert_any_call('product_name', 'de', 'JPK — Java Pocket Knife')
        translations.assert_any_call('product_name', 'de', 'the next SoftICE')
        _, _, german = translations.call_args.args
        self.assertIn('Trace von Multithread-Anwendungen', german)
        self.assertIn('QEMU-Gast mit Halt am CPU-Reset direkt beim Einschalten', german)

    def test_software_reinstall_preserves_existing_products_and_covers(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            product = Mock()
            product.gdo_val.return_value = '42'
            debugger = Mock()
            debugger.gdo_val.side_effect = {
                'product_image': 'existing-cover',
                'product_tax_category': 'custom',
                'product_name': '11dbg — x86-64 Debugger',
                'product_long_description': 'Old English description.',
            }.get
            debugger.translations.return_value = {}
            table.return_value.get_by_vals.side_effect = lambda key: debugger if key['product_slug'] == '11dbg' else product
            seed_software_products()
        blank.assert_not_called()
        cover.assert_not_called()
        product.save_val.assert_not_called()
        product.set_translation.assert_not_called()
        self.assertEqual({'product_name', 'product_long_description'},
                         {call.args[0] for call in debugger.save_val.call_args_list
                          if call.args[0] != 'prod_after_paid'})

    def test_existing_11dbg_copy_is_refreshed_in_both_languages_once(self):
        long_field = 'product_long_description'
        english = {'product_image': '42', 'product_price': '119.00',
                   'product_name': '11dbg — x86-64 Debugger', long_field: 'Old English copy.'}
        german = {'product_name': '11dbg — x86-64-Debugger', long_field: 'Alter deutscher Text.'}
        debugger = Mock()
        debugger.gdo_val.side_effect = english.get
        debugger.gdo_value.side_effect = lambda field: ({'action': 'elevendbg_license'}
                                                       if english.get(field) == ELEVENDBG_FULFILMENT else None)
        debugger.save_val.side_effect = english.__setitem__
        debugger.translations.return_value = german
        debugger.set_translation.side_effect = lambda field, _language, text: german.__setitem__(field, text)
        other = Mock()
        other.gdo_val.return_value = 'other-cover'
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover):
            table.return_value.get_by_vals.side_effect = lambda key: debugger if key['product_slug'] == '11dbg' else other
            seed_software_products()
            seed_software_products()
        self.assertEqual('the next SoftICE', english['product_name'])
        self.assertEqual('the next SoftICE', german['product_name'])
        self.assertIn('trace multithreaded programs', english[long_field])
        self.assertIn('CPU reset (power-on)', english[long_field])
        self.assertIn('Trace von Multithread-Anwendungen', german[long_field])
        self.assertIn('CPU-Reset direkt beim Einschalten', german[long_field])
        self.assertEqual('119.00', english['product_price'])
        self.assertEqual('software', english['product_tax_category'])
        self.assertEqual('42', english['product_image'])
        self.assertEqual(ELEVENDBG_FULFILMENT, english['prod_after_paid'])
        self.assertEqual(4, debugger.save_val.call_count)
        self.assertEqual(2, debugger.set_translation.call_count)
        blank.assert_not_called()
        cover.assert_not_called()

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
