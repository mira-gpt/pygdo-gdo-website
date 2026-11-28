from unittest.mock import AsyncMock, Mock, patch

from gdotest.TestUtil import GDOTestCase
from gdo.gdo_website.module_gdo_website import module_gdo_website


class MogwaiSeedTest(GDOTestCase):
    def test_dependencies_only_on_mogwai(self):
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'):
            self.assertEqual(['shop', 'hub', 'sink'], module_gdo_website().gdo_dependencies())
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='example.org'):
            self.assertEqual([], module_gdo_website().gdo_dependencies())

    async def test_sets_missing_url_without_touching_key(self):
        sink = Mock()
        sink.get_config_val.return_value = None
        sink.save_config_val = AsyncMock()
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.sink.module_sink.module_sink.instance', return_value=sink):
            await module_gdo_website().gdo_install()
        sink.get_config_val.assert_called_once_with('sink_hub_url')
        sink.save_config_val.assert_awaited_once_with('sink_hub_url', 'https://codegeex.dev')

    async def test_existing_url_is_preserved(self):
        sink = Mock()
        sink.get_config_val.return_value = 'https://example.org'
        sink.save_config_val = AsyncMock()
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.sink.module_sink.module_sink.instance', return_value=sink):
            await module_gdo_website().gdo_install()
        sink.save_config_val.assert_not_awaited()

    async def test_other_hosts_do_not_seed_sink(self):
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='example.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.sink.module_sink.module_sink.instance') as instance:
            await module_gdo_website().gdo_install()
        instance.assert_not_called()
