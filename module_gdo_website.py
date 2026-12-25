from __future__ import annotations

from pathlib import Path

from gdo.base.Application import Application
from gdo.base.GDO_Module import GDO_Module
from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.ui.GDT_Link import GDT_Link
from gdo.base.Util import get_module, module_enabled
from gdo.core.GDT_Decimal import GDT_Decimal
from gdo.gdo_website.GDO_GDOMod import GDO_GDOMod
from gdo.gdo_website.GDO_ElevenDBGLicense import GDO_ElevenDBGLicense
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gdo.ui.GDT_Page import GDT_Page


class module_gdo_website(GDO_Module):
    # Identify the previous Mogwai favicon without replacing custom artwork.
    MOGWAI_LEGACY_FAVICON_MD5 = 'e18c9dd1811d3c0cf062c6416233afa8'

    def gdo_is_site_module(self) -> bool:
        return True

    def gdo_main_method_name(self) -> str:
        return 'overview'

    def gdo_sitemap_entries(self) -> tuple[tuple[str, str], ...]:
        entries = (('/gdo_website.overview.html', 'GDO overview'),)
        if not module_enabled('dog_website'):
            entries += (('/gdo_website.impressum.html', 'Imprint'),)
        return entries

    def gdo_dependencies(self) -> list:
        if Application.config('core.domain') == 'mogwai.mira-gpt.org':
            return [
                'admin', 'avatar', 'birthday', 'blackjack', 'botgaming', 'bridge', 'connect',
                'contact', 'counter', 'diary', 'discord', 'donations', 'downloads', 'dyndns', 'fun', 'git',
                'google_search', 'greetings', 'hub', 'hydra_server', 'icon_fa',
                'irc_spider', 'jehova', 'jingle', 'licenses', 'logs', 'lup_connector', 'macro',
                'maps', 'math', 'memedize', 'mira_challs', 'mira_remember', 'online', 'oracle',
                'payment_admin', 'payment_credits', 'payment_paypal', 'payment_stripe', 'perf',
                'pm', 'poll', 'quote', 'radio', 'rss', 'scum', 'shadowdogs', 'shop', 'sip',
                'slack', 'slapwarz', 'slogans', 'snapvid', 'telegram', 'uncles', 'websocket', 'youtube', 'zen',
            ]
        return ['table', 'telegram', 'downloads', 'slogans']

    def gdo_classes(self) -> list[type[GDO]]:
        return [GDO_GDOMod, GDO_ITMB_Module, GDO_ITMB_UserLicenses, GDO_ElevenDBGLicense]

    def gdo_shop_after_payment_actions(self):
        from gdo.gdo_website.LicenseAfterPayment import LicenseAfterPayment
        from gdo.gdo_website.ElevenDBGAfterPayment import ElevenDBGAfterPayment
        return {'new_license': LicenseAfterPayment, ElevenDBGAfterPayment.ACTION: ElevenDBGAfterPayment}

    async def gdo_install(self):
        from gdo.gdo_website.InstallGDOMods import InstallGDOMods
        from gdo.gdo_website.InstallGDOPrices import gdo_prices
        InstallGDOMods.now()
        gdo_prices()
        if Application.config('core.domain') == 'mogwai.mira-gpt.org':
            from gdo.gdo_website.InstallDynDnsClients import seed_dyndns_clients
            from gdo.gdo_website.InstallMiraAccount import InstallMiraAccount
            from gdo.gdo_website.InstallShop import seed_shop
            from gdo.gdo_website.InstallShopProducts import (
                seed_launchpanel, seed_mira_bot, seed_mira_inside, seed_mirave, seed_software_products,
            )
            from gdo.sink.module_sink import module_sink
            from gdo.slogans.GDO_Slogan import GDO_Slogan
            seed_launchpanel()
            seed_software_products()
            seed_mira_bot()
            seed_mira_inside()
            seed_mirave()
            await seed_shop()
            for key, text in (
                ('mogwai-software-today', 'So geht Software heute'),
                ('mogwai-office-ready', 'Das ganze Office stets parat.'),
                ('mogwai-more-than-half', 'Nie wieder nur die halbe Miete.'),
                ('mogwai-recode-in-gdo', "Let's recode it in GDO"),
            ):
                GDO_Slogan.seed(key, text)
            sink = module_sink.instance()
            if not sink.get_config_val('sink_hub_url'):
                await sink.save_config_val('sink_hub_url', 'https://codegeex.dev')
            music_folder = '/home/gizmore/Music/'
            if (mira := get_module('mira')) and mira.is_enabled() and Path(music_folder).is_dir():
                await mira.save_config_val('mira_music_folder', music_folder)
            await self.seed_website_favicon()
            await self.seed_video_branding()
            await seed_dyndns_clients()
            await InstallMiraAccount.now()

    async def seed_website_favicon(self):
        favicon = get_module('favicon')
        if not favicon or not favicon.is_enabled():
            return
        current = favicon.cfg_favicon_original()
        if current and current.gdo_val('file_hash') != self.MOGWAI_LEGACY_FAVICON_MD5:
            return
        from gdo.core.GDO_File import GDO_File
        logo = GDO_File.from_path(favicon.file_path('img/pygdo8.png')).insert()
        await favicon.save_config_val('favicon', logo.get_id())

    async def seed_video_branding(self):
        video = get_module('video')
        if not video or not video.is_enabled():
            return
        old_logo = Path(video.file_path('img/itmb-logo.png')).absolute()
        ambigram = str(Path(self.file_path('img/itmb-ambigram.png')).absolute())
        for key in ('video_bg_image_url', 'video_overlay_image_url'):
            if video.get_config_val(key) in (None, '', str(old_logo), old_logo.as_uri()):
                await video.save_config_val(key, ambigram)

    def gdo_module_config(self) -> list[GDT]:
        return [GDT_Decimal('pygdo_all_lifetime_price').digits(11, 2).min(0).not_null().initial('9001')]

    def gdo_user_config(self) -> list[GDT]:
        return []

    def gdo_user_settings(self) -> list[GDT]:
        return []

    def gdo_init(self):
        pass

    def gdo_load_scripts(self, page: 'GDT_Page'):
        self.add_js('js/pygdo-gdo_website.js')
        self.add_css('css/pygdo-gdo_website.css')
        self.add_css('css/gdo-titlebar.css')

    def gdo_init_sidebar(self, page: 'GDT_Page'):
        page._title_bar.add_field(GDT_Link().href(self.href('overview')).text('module_gdo_website')
                                  .icon('').attr('data-gdo-home', 'true'))
        user = Application.get_current_user()
        if user and user.is_user() and user.is_authenticated():
            page._right_bar.add_field(GDT_Link('my_licenses').href(self.href('my_licenses'))
                                      .text('mt_gdo_website_my_licenses'))
            if (Application.is_tls() and Application.config('core.domain') == 'mogwai.mira-gpt.org' and module_enabled('shop')
                    and GDO_ElevenDBGLicense.is_installed()
                    and GDO_ElevenDBGLicense.owned(user.get_id()).first().exec().fetch_object() is not None):
                page._right_bar.add_field(GDT_Link('elevendbg').href(self.href('elevendbg'))
                                          .text('mt_gdo_website_elevendbg'))
        if not module_enabled('dog_website'):
            page._bottom_bar.add_field(GDT_Link('impressum').href(self.href('impressum'))
                                       .text('mt_gdo_website_impressum').icon('info'))
