import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gdo.gdo_website.GDO_GDOMod import GDO_GDOMod
from gdo.gdo_website.InstallGDOMods import InstallGDOMods
from gdo.gdo_website.module_gdo_website import module_gdo_website


class GDOModTest(unittest.TestCase):
    def test_discovers_both_frameworks_and_skips_non_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            py = root / 'pygdo' / 'gdo' / 'quote'
            php = root / 'phpgdo' / 'GDO' / 'Quote'
            py.mkdir(parents=True)
            php.mkdir(parents=True)
            (py / 'module_quote.py').touch()
            (php / 'Module_Quote.php').touch()
            provider = root / 'phpgdo' / 'GDO' / 'phpgdo-mysql'
            provider.mkdir()
            (provider / 'Module_DBMS.php').touch()
            (root / 'pygdo' / 'gdo' / 'not_a_module').mkdir()
            self.assertEqual([('phpgdo', 'Quote'), ('phpgdo', 'phpgdo-mysql'), ('pygdo', 'quote')],
                             InstallGDOMods.discover(root / 'pygdo', root / 'phpgdo'))
            self.assertEqual([('pygdo', 'quote')],
                             InstallGDOMods.discover(root / 'pygdo', root / 'absent'))

    def test_seed_only_inserts_missing_rows(self):
        table = Mock()
        table.get_by_vals.side_effect = [object(), None]
        blank = Mock()
        with patch.object(GDO_GDOMod, 'table', return_value=table), \
             patch.object(GDO_GDOMod, 'blank', return_value=blank) as make:
            self.assertEqual(1, InstallGDOMods.seed([('pygdo', 'existing'), ('phpgdo', 'New')]))
        make.assert_called_once_with({'gdomod_framework': 'phpgdo', 'gdomod_name': 'New'})
        blank.insert.assert_called_once()

    def test_explicit_prices_update_in_place_and_clear_empty_cells(self):
        from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module

        module = Mock()
        module.gdo_val.side_effect = {'mod_family': 'pygdo', 'mod_fqmn': 'pygdo.video'}.get
        row = Mock()
        row.gdo_val.return_value = '1.99'
        with (patch.object(GDO_ITMB_Module, 'table') as inventory, patch.object(GDO_GDOMod, 'table') as prices):
            inventory.return_value.get_by_id.side_effect = [module, None]
            prices.return_value.get_by_vals.return_value = row
            self.assertEqual(1, InstallGDOMods.seed_prices(
                {'pygdo': [('pygdo-video', '2.50', '', None), ('unavailable', None, None, None)]}))
        prices.return_value.get_by_vals.assert_called_once_with({'gdomod_framework': 'pygdo', 'gdomod_name': 'video'})
        row.save_vals.assert_called_once_with({'gdomod_monthly_price': '2.50', 'gdomod_yearly_price': None,
                                              'gdomod_lifetime_price': None, 'gdomod_prices_placeholder': '0'})

    def test_bad_price_rejected_before_database_access(self):
        with patch.object(GDO_GDOMod, 'table') as prices:
            with self.assertRaises(ValueError):
                InstallGDOMods.seed_prices({'pygdo': [('pygdo-video', '3.001', '', None)]})
        prices.assert_not_called()

    def test_core_modules_are_not_priceable(self):
        from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
        from gdo.gdo_website.InstallGDOPrices import gdo_php_prices, py_prices

        for framework, rows in [('phpgdo', gdo_php_prices()), ('pygdo', py_prices())]:
            self.assertTrue(InstallGDOMods.is_core_module(framework, 'Form'))
            self.assertTrue(InstallGDOMods.is_core_module(framework, 'Date'))
            self.assertNotIn(f'{framework}-form', {row[0] for row in rows})
            self.assertNotIn(f'{framework}-date', {row[0] for row in rows})
        module = Mock()
        module.gdo_val.side_effect = {'mod_family': 'pygdo', 'mod_fqmn': 'pygdo.form'}.get
        with patch.object(GDO_ITMB_Module, 'table') as inventory, patch.object(GDO_GDOMod, 'table') as prices:
            inventory.return_value.get_by_id.return_value = module
            self.assertEqual(0, InstallGDOMods.seed_prices({'pygdo': [('pygdo-form', '2.50', None, None)]}))
        prices.return_value.get_by_vals.assert_not_called()

    def test_explicit_bundled_offers_and_zero_price(self):
        from gdo.admin.module_admin import module_admin
        from gdo.gdo_website.InstallGDOPrices import py_prices

        rows = {row[0]: row[1:] for row in py_prices()}
        self.assertNotIn('pygdo-admin', rows)
        self.assertTrue(module_admin().is_core_module())
        self.assertFalse(InstallGDOMods.is_priceable('pygdo', 'admin'))
        self.assertEqual((0.00, None, None), rows['pygdo-file'])
        self.assertEqual('0.00', InstallGDOMods.price_value(rows['pygdo-file'][0]))
        for name in ('account', 'file'):
            self.assertTrue(InstallGDOMods.is_priceable('pygdo', name))
        self.assertFalse(InstallGDOMods.is_priceable('pygdo', 'core'))

    def test_bundle_price_default_and_model_registration(self):
        module = module_gdo_website()
        self.assertIn(GDO_GDOMod, module.gdo_classes())
        config = {item.get_name(): item for item in module.gdo_module_config()}
        self.assertEqual('9001', config['pygdo_all_lifetime_price']._initial)
