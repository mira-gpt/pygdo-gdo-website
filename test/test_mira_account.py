from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from gdo.gdo_website.InstallMiraAccount import InstallMiraAccount


class MiraAccountTest(IsolatedAsyncioTestCase):
    async def test_does_not_seed_on_another_host(self):
        with patch('gdo.gdo_website.InstallMiraAccount.Application.config', return_value='example.org'):
            self.assertIsNone(await InstallMiraAccount.now(Path('/nonexistent')))

    async def test_seed_creates_once_and_does_not_reset_password(self):
        password = 'test-only-secret-not-for-production'
        settings = {}
        user = Mock()
        user.is_deleted.return_value = False
        user.get_setting_val.side_effect = settings.get
        login, mail = Mock(), Mock()
        login.set_password_hash_for.side_effect = lambda user, value: settings.update(password=value)
        mail.set_email_for.side_effect = lambda user, value, **kwargs: settings.update(email=value)
        server = Mock()
        server.get_user_by_name.side_effect = [None, user]
        server.get_user_with_settings.side_effect = [None, user]
        server.create_user = AsyncMock(return_value=user)
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'secrets.toml'
            path.touch(mode=0o600)
            path.write_text(f'[mira_web]\npassword = "{password}"\n')
            with (patch('gdo.gdo_website.InstallMiraAccount.Application.config',
                        return_value=InstallMiraAccount.DOMAIN),
                  patch('gdo.gdo_website.InstallMiraAccount.Web.get_server', return_value=server),
                  patch('gdo.gdo_website.InstallMiraAccount.ModuleLoader.instance',
                        return_value=Mock(get_module={'login': login, 'mail': mail}.get)),
                  patch('gdo.gdo_website.InstallMiraAccount.GDT_Password.hash', return_value='test-hash')):
                self.assertIs(await InstallMiraAccount.now(path), user)
                self.assertIs(await InstallMiraAccount.now(path), user)
        server.create_user.assert_awaited_once_with('Mira')
        login.set_password_hash_for.assert_called_once_with(user, 'test-hash')
        mail.set_email_for.assert_called_once_with(user, 'mira@mira-gpt.org', confirmed=False)
