from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

from gdo.base.Render import Mode
from gdo.gdo_website.method.my_licenses import my_licenses
from gdo.gdo_website.module_gdo_website import module_gdo_website
from gdo.table.MethodQueryTable import MethodQueryTable


class MyLicensesTest(TestCase):
    def setUp(self):
        mode = patch('gdo.base.Application.Application.get_mode', return_value=Mode.render_cli)
        mode.start()
        self.addCleanup(mode.stop)

    def test_sidebar_link_requires_a_signed_in_user(self):
        module = module_gdo_website()
        for is_user, authenticated, expected in ((True, True, 1), (True, False, 0), (False, True, 0)):
            with self.subTest(is_user=is_user, authenticated=authenticated):
                user = SimpleNamespace(is_user=lambda: is_user, is_authenticated=lambda: authenticated)
                page = MagicMock()
                with (patch('gdo.base.Application.Application.get_current_user', return_value=user),
                      patch('gdo.gdo_website.module_gdo_website.module_enabled', return_value=True),
                      patch.object(module, 'href', side_effect=lambda name: f'/gdo_website.{name}.html')):
                    module.gdo_init_sidebar(page)
                self.assertEqual(expected, page._right_bar.add_field.call_count)
                if expected:
                    link = page._right_bar.add_field.call_args.args[0]
                    self.assertEqual('/gdo_website.my_licenses.html', link.get_href())

    def test_gdo_overview_link_is_in_the_title_bar(self):
        module = module_gdo_website()
        page = MagicMock()
        with (patch('gdo.base.Application.Application.get_current_user', return_value=None),
              patch('gdo.gdo_website.module_gdo_website.module_enabled', return_value=True),
              patch.object(module, 'href', return_value='/gdo_website.overview.html') as href):
            module.gdo_init_sidebar(page)
        href.assert_called_once_with('overview')
        page._left_bar.add_field.assert_not_called()
        page._title_bar.add_field.assert_called_once()
        brand = page._title_bar.add_field.call_args.args[0]
        self.assertEqual('/gdo_website.overview.html', brand.get_href())
        self.assertEqual('true', brand.get_attrs()['data-gdo-home'])

    def test_query_and_pagination_count_use_the_requesting_user(self):
        method = my_licenses()
        self.assertIsInstance(method, MethodQueryTable)
        self.assertTrue(method.gdo_needs_authentication())
        self.assertFalse(method.gdo_in_channels())
        self.assertFalse(method.gdo_ordered())
        method._env_user = SimpleNamespace(get_id=lambda: '42', is_system=lambda: False,
                                           is_authenticated=lambda: False)
        self.assertFalse(method.has_permission(method._env_user, display_error=False))
        query = MagicMock()
        query.where.return_value = query.order.return_value = query
        query.only_select.return_value = query.no_order.return_value = query
        query.exec.return_value.fetch_val.return_value = 2
        with patch.object(method, 'gdo_table') as table:
            table.return_value.select.return_value = query
            self.assertIs(query, method.gdo_table_query())
            self.assertEqual(2, method.get_num_results())
            self.assertEqual(['ulic_owner=42', 'ulic_owner=42'],
                             [call.args[0] for call in query.where.call_args_list])
            method._env_user = SimpleNamespace(get_id=lambda: '0')
            with self.assertRaisesRegex(ValueError, 'Invalid license owner'):
                method.gdo_table_query()

    def test_missing_expiry_is_perpetual(self):
        method = my_licenses()
        field = MagicMock()
        field.get_val.return_value = None
        with patch('gdo.gdo_website.method.my_licenses.t', return_value='Perpetual') as translate:
            self.assertEqual('Perpetual', method.render_ulic_valid_until(field, None))
        translate.assert_called_once_with('gdo_website_license_perpetual')
        field.get_val.return_value = '2027-01-01 00:00:00'
        self.assertIs(field.render.return_value, method.render_ulic_valid_until(field, None))
        field.render.assert_called_once_with(Mode.render_cell)
