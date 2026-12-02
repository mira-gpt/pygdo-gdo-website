from unittest.mock import AsyncMock, Mock, call, patch

from gdotest.TestUtil import GDOTestCase
from gdo.gdo_website.module_gdo_website import module_gdo_website


class MogwaiSeedTest(GDOTestCase):
    async def test_video_branding_replaces_legacy_logo_only(self):
        module = module_gdo_website()
        old_logo = '/example/gdo/video/img/itmb-logo.png'
        ambigram = '/example/gdo/gdo_website/img/itmb-ambigram.png'
        for background, overlay, expected in (
            (old_logo, 'file://' + old_logo, [call('video_bg_image_url', ambigram),
                                             call('video_overlay_image_url', ambigram)]),
            ('/example/custom.png', ambigram, []),
        ):
            video = Mock(save_config_val=AsyncMock(), file_path=Mock(return_value=old_logo))
            video.get_config_val.side_effect = {
                'video_bg_image_url': background, 'video_overlay_image_url': overlay,
            }.__getitem__
            with patch('gdo.gdo_website.module_gdo_website.get_module', return_value=video), \
                    patch.object(module, 'file_path', return_value=ambigram):
                await module.seed_video_branding()
            self.assertEqual(expected, video.save_config_val.await_args_list)

    def setUp(self):
        super().setUp()
        self.enterContext(patch('gdo.gdo_website.InstallGDOPrices.gdo_prices'))

    def test_telegram_is_required_and_demo_modules_are_mogwai_only(self):
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'):
            self.assertEqual(['table', 'shop', 'hub', 'sink', 'telegram', 'dyndns'],
                             module_gdo_website().gdo_dependencies())
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='example.org'):
            self.assertEqual(['table', 'telegram'], module_gdo_website().gdo_dependencies())

    async def test_sets_missing_url_without_touching_key(self):
        sink = Mock()
        sink.get_config_val.return_value = None
        sink.save_config_val = AsyncMock()
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.gdo_website.InstallDynDnsClients.seed_dyndns_clients', new_callable=AsyncMock) as seed, \
             patch('gdo.gdo_website.InstallMiraAccount.InstallMiraAccount.now', new_callable=AsyncMock), \
             patch('gdo.gdo_website.module_gdo_website.get_module', return_value=None), \
             patch('gdo.sink.module_sink.module_sink.instance', return_value=sink):
            await module_gdo_website().gdo_install()
        sink.get_config_val.assert_called_once_with('sink_hub_url')
        sink.save_config_val.assert_awaited_once_with('sink_hub_url', 'https://codegeex.dev')
        seed.assert_awaited_once_with()

    async def test_existing_url_is_preserved(self):
        sink = Mock()
        sink.get_config_val.return_value = 'https://example.org'
        sink.save_config_val = AsyncMock()
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.gdo_website.InstallDynDnsClients.seed_dyndns_clients', new_callable=AsyncMock), \
             patch('gdo.gdo_website.InstallMiraAccount.InstallMiraAccount.now', new_callable=AsyncMock), \
             patch('gdo.gdo_website.module_gdo_website.get_module', return_value=None), \
             patch('gdo.sink.module_sink.module_sink.instance', return_value=sink):
            await module_gdo_website().gdo_install()
        sink.save_config_val.assert_not_awaited()

    async def test_other_hosts_do_not_seed_sink(self):
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='example.org'), \
             patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'), \
             patch('gdo.gdo_website.module_gdo_website.get_module') as get_module, \
             patch('gdo.sink.module_sink.module_sink.instance') as instance:
            await module_gdo_website().gdo_install()
        instance.assert_not_called()
        get_module.assert_not_called()

    async def test_mogwai_seeds_existing_music_folder(self):
        mira = Mock(save_config_val=AsyncMock())
        with (patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'),
              patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'),
              patch('gdo.gdo_website.InstallDynDnsClients.seed_dyndns_clients', new_callable=AsyncMock),
              patch('gdo.gdo_website.InstallMiraAccount.InstallMiraAccount.now', new_callable=AsyncMock),
              patch('gdo.sink.module_sink.module_sink.instance'),
              patch('gdo.gdo_website.module_gdo_website.get_module',
                    side_effect={'mira': mira, 'video': None}.__getitem__) as get_module,
              patch('gdo.gdo_website.module_gdo_website.Path.is_dir', side_effect=[True, False])):
            await module_gdo_website().gdo_install()
            await module_gdo_website().gdo_install()
        self.assertEqual([('mira',), ('video',)] * 2, [item.args for item in get_module.call_args_list])
        mira.save_config_val.assert_awaited_once_with('mira_music_folder', '/home/gizmore/Music/')
