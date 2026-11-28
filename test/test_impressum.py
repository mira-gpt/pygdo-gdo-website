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

    def test_footer_has_logo_and_impressum_link(self):
        module = module_gdo_website()
        page = MagicMock()
        with patch.object(module, 'href', side_effect=lambda name: '/' + name), \
             patch.object(module, 'www_path', return_value='/logo.jpg'):
            module.gdo_init_sidebar(page)
        fields = [call.args[0] for call in page._bottom_bar.add_field.call_args_list]
        self.assertIn('/logo.jpg', fields[0].render_html())
        self.assertEqual('/impressum', fields[1]._href)

    def test_method_uses_editable_imprint_template(self):
        template = MagicMock()
        with patch('gdo.gdo_website.method.impressum.GDT_Template', return_value=template):
            impressum().gdo_execute()
        template.template.assert_called_once_with('gdo_website', 'impressum.html', {})
        path = Path(__file__).resolve().parents[1] / 'tpl' / 'impressum.html'
        self.assertIn('<h1>Impressum</h1>', path.read_text())
