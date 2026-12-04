import unittest
from unittest.mock import patch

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
