import unittest
from pathlib import Path
import tomllib
from unittest.mock import patch

from gdo.base.Trans import Trans
from gdo.gdo_website.method.overview import overview


class OverviewTest(unittest.TestCase):
    def test_intro_and_future_licensing(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            html = overview().gdo_execute().render_html()
        self.assertIn('Build things', html)
        self.assertIn('github.com/gizmore/pygdo', html)
        self.assertIn('licenses for various modules in the future', html)
        self.assertNotIn('<form', html)

    def test_explains_independent_instances_and_existing_systems(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            html = overview().gdo_execute().render_html()
        for text in ('Decentralized by design', 'its own permissions', 'Bash',
                     'chat bot is offline', 'IRC, Telegram or Discord', 'email',
                     'exactly one maintainer team', 'routine changes go to <code>main</code>',
                     'Branches are for bigger experiments', 'On Mogwai, <code>dev == prod</code>'):
            self.assertIn(text, html)

    def test_agent_workflow_uses_the_current_language(self):
        lang_dir = Path(__file__).resolve().parents[1] / 'lang'
        translations = {lang: tomllib.loads((lang_dir / f'gdo_website_{lang}.toml').read_text())
                        for lang in ('de', 'en')}
        with patch.object(Trans, 'CACHE', translations), \
             patch('gdo.base.Application.Application.get_mode', return_value=None):
            for lang, words in (('de', 'Sprache ist (fast) das einzige Protokoll.'),
                                ('en', 'Language is (almost) the only protocol.')):
                with self.subTest(lang=lang), Trans(lang):
                    html = overview().gdo_execute().render_html()
                    self.assertIn(words, html)
                    self.assertIn(translations[lang]['gdo_website_agent_workflow_title'], html)
                    self.assertIn(translations[lang]['gdo_website_agent_teamwork'], html)
