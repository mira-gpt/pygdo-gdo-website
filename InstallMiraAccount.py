import os
import stat
import tomllib
from pathlib import Path

from gdo.base.Application import Application
from gdo.base.ModuleLoader import ModuleLoader
from gdo.core.GDT_Password import GDT_Password
from gdo.core.connector.Web import Web


class InstallMiraAccount:
    USERNAME = 'Mira'
    EMAIL = 'mira@mira-gpt.org'
    DOMAIN = 'mogwai.mira-gpt.org'

    @classmethod
    async def now(cls, path: Path | None = None):
        if Application.config('core.domain') != cls.DOMAIN:
            return None
        path = path if path is not None else Path(__file__).with_name('secrets.toml')
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            return None
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
                raise RuntimeError('Mira seed requires a private secrets.toml owned by the installer.')
            try:
                section = tomllib.load(stream).get('mira_web')
            except (tomllib.TOMLDecodeError, UnicodeError):
                raise RuntimeError('Invalid Mira seed secrets.toml.') from None
            password = section.get('password') if isinstance(section, dict) else None
        if not isinstance(password, str) or not 24 <= len(password.encode()) <= 72:
            raise RuntimeError('Mira seed requires a strong password in secrets.toml.')

        loader = ModuleLoader.instance()
        login, mail = loader.get_module('login'), loader.get_module('mail')
        if not login or not login.is_enabled() or not mail or not mail.is_enabled():
            raise RuntimeError('Mira seed requires enabled Login and Mail modules.')
        server = Web.get_server()
        user = server.get_user_by_name(cls.USERNAME)
        email_user = server.get_user_with_settings([('email', '=', cls.EMAIL)])
        if email_user and (not user or email_user.get_id() != user.get_id()):
            raise RuntimeError('The Mira seed address is already in use.')
        if user:
            if user.is_deleted():
                raise RuntimeError('The Mira Web account is deleted.')
            email = user.get_setting_val('email')
            if email and email != cls.EMAIL:
                raise RuntimeError('The existing Mira Web account has another email address.')
            if not email:
                linked = user.get_linked_user()
                if (not linked or linked.get_name().casefold() != 'mira'
                        or linked.get_server().get_connector_name() != 'bash'):
                    raise RuntimeError('The existing Mira Web account could not be identified.')
        else:
            user = await server.create_user(cls.USERNAME)
            email = None

        if not email:
            mail.set_email_for(user, cls.EMAIL, confirmed=False)
        if not user.get_setting_val('password'):
            login.set_password_hash_for(user, GDT_Password.hash(password))
        return user
