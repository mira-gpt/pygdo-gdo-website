from unittest.mock import AsyncMock, Mock, call, patch

from gdotest.TestUtil import GDOTestCase
from gdo.gdo_website.module_gdo_website import module_gdo_website


class MogwaiSeedTest(GDOTestCase):
    async def test_favicon_seed_uses_module_api_and_preserves_a_custom_icon(self):
        module = module_gdo_website()
        favicon = Mock(save_config_val=AsyncMock(), file_path=Mock(return_value='/example/pygdo8.png'))
        legacy = Mock()
        legacy.gdo_val.return_value = module.MOGWAI_LEGACY_FAVICON_MD5
        custom = Mock()
        custom.gdo_val.return_value = 'a different image'
        favicon.cfg_favicon_original.side_effect = [legacy, custom, None]
        with patch('gdo.gdo_website.module_gdo_website.get_module', return_value=favicon) as get_module, \
                patch('gdo.core.GDO_File.GDO_File.from_path') as from_path:
            from_path.return_value.insert.return_value.get_id.return_value = '42'
            await module.seed_website_favicon()
            await module.seed_website_favicon()
            await module.seed_website_favicon()
        self.assertEqual([call('favicon')] * 3, get_module.call_args_list)
        self.assertEqual([call('img/pygdo8.png')] * 2, favicon.file_path.call_args_list)
        self.assertEqual([call('/example/pygdo8.png')] * 2, from_path.call_args_list)
        self.assertEqual([call('favicon', '42')] * 2, favicon.save_config_val.await_args_list)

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
        self.seed_launchpanel = self.enterContext(patch('gdo.gdo_website.InstallShopProducts.seed_launchpanel'))
        self.seed_shop = self.enterContext(patch('gdo.gdo_website.InstallShop.seed_shop'))
        self.enterContext(patch('gdo.gdo_website.InstallShopProducts.seed_software_products'))
        self.enterContext(patch('gdo.gdo_website.InstallShopProducts.seed_mira_bot'))
        self.seed_mira_inside = self.enterContext(patch('gdo.gdo_website.InstallShopProducts.seed_mira_inside'))
        self.seed_mirave = self.enterContext(patch('gdo.gdo_website.InstallShopProducts.seed_mirave'))
        self.seed_slogan = self.enterContext(patch('gdo.slogans.GDO_Slogan.GDO_Slogan.seed'))

    def test_telegram_is_required_and_demo_modules_are_mogwai_only(self):
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'):
            self.assertTrue({'shop', 'hub', 'telegram', 'dyndns', 'slogans'} <=
                            set(module_gdo_website().gdo_dependencies()))
        with patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='example.org'):
            self.assertEqual(['table', 'telegram', 'downloads', 'slogans'], module_gdo_website().gdo_dependencies())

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
        self.seed_launchpanel.assert_called_once_with()
        self.seed_shop.assert_awaited_once_with()
        self.seed_mira_inside.assert_called_once_with()
        self.seed_mirave.assert_called_once_with()
        self.assertEqual([
            call('mogwai-software-today', 'So geht Software heute'),
            call('mogwai-office-ready', 'Das ganze Office stets parat.'),
            call('mogwai-more-than-half', 'Nie wieder nur die halbe Miete.'),
            call('mogwai-recode-in-gdo', "Let's recode it in GDO"),
        ], self.seed_slogan.call_args_list)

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
        self.seed_launchpanel.assert_not_called()
        self.seed_mira_inside.assert_not_called()
        self.seed_mirave.assert_not_called()
        self.seed_slogan.assert_not_called()

    async def test_mogwai_seeds_existing_music_folder(self):
        mira = Mock(save_config_val=AsyncMock())
        with (patch('gdo.gdo_website.module_gdo_website.Application.config', return_value='mogwai.mira-gpt.org'),
              patch('gdo.gdo_website.InstallGDOMods.InstallGDOMods.now'),
              patch('gdo.gdo_website.InstallDynDnsClients.seed_dyndns_clients', new_callable=AsyncMock),
              patch('gdo.gdo_website.InstallMiraAccount.InstallMiraAccount.now', new_callable=AsyncMock),
              patch('gdo.sink.module_sink.module_sink.instance'),
              patch('gdo.gdo_website.module_gdo_website.get_module',
                    side_effect={'mira': mira, 'video': None, 'favicon': None}.__getitem__) as get_module,
              patch('gdo.gdo_website.module_gdo_website.Path.is_dir', side_effect=[True, False])):
            await module_gdo_website().gdo_install()
            await module_gdo_website().gdo_install()
        self.assertEqual([('mira',), ('favicon',), ('video',)] * 2, [item.args for item in get_module.call_args_list])
        mira.save_config_val.assert_awaited_once_with('mira_music_folder', '/home/gizmore/Music/')
