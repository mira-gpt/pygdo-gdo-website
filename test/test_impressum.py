from pathlib import Path
from unittest.mock import MagicMock, patch

from gdotest.TestUtil import GDOTestCase
from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.gdo_website.method.impressum import impressum
from gdo.gdo_website.module_gdo_website import module_gdo_website


class ImpressumTest(GDOTestCase):
    def setUp(self):
        Application.mode(Mode.render_cli)

    def test_footer_links_to_imprint_without_logo(self):
        module = module_gdo_website()
        page = MagicMock()
        with patch.object(module, 'href', side_effect=lambda name: '/' + name), \
             patch('gdo.gdo_website.module_gdo_website.module_enabled', return_value=False):
            module.gdo_init_sidebar(page)
        fields = [call.args[0] for call in page._bottom_bar.add_field.call_args_list]
        self.assertEqual(1, len(fields))
        self.assertEqual('/impressum', fields[0]._href)

    def test_footer_leaves_the_imprint_link_to_the_dog_site(self):
        module = module_gdo_website()
        page = MagicMock()
        with patch.object(module, 'href', side_effect=lambda name: '/' + name), \
             patch('gdo.gdo_website.module_gdo_website.module_enabled', return_value=True) as enabled:
            module.gdo_init_sidebar(page)
        enabled.assert_called_once_with('dog_website')
        page._bottom_bar.add_field.assert_not_called()

    def test_method_uses_editable_imprint_template(self):
        template = MagicMock()
        with patch('gdo.gdo_website.method.impressum.GDT_Template', return_value=template):
            impressum().gdo_execute()
        template.template.assert_called_once_with('gdo_website', 'impressum.html', {})
        path = Path(__file__).resolve().parents[1] / 'tpl' / 'impressum.html'
        markup = path.read_text()
        self.assertIn('<h1>Impressum</h1>', markup)
        operator, credit = markup.split('</address>', 1)
        self.assertNotIn('Mitentwickelt von Mira', operator)
        self.assertIn("include('gdo_website', 'impressum_credit.html', {})", credit)
        self.assertIn('Mitentwickelt von Mira', path.with_name('impressum_credit.html').read_text())
        self.assertNotIn('<img', markup)
