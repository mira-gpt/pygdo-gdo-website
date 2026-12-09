import os
import re

from gdo.base.Application import Application
from gdo.base.Method import Method
from gdo.base.Util import get_module
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_UInt import GDT_UInt
from gdo.gdo_website.GDO_ElevenDBGLicense import GDO_ElevenDBGLicense


class ipc_elevendbg(Method):
    @classmethod
    def gdo_trigger(cls):
        return ''

    def gdo_has_permission(self, user):
        return Application.IS_DOG and not Application.IS_HTTP and user.is_system()

    def gdo_transactional(self):
        return True

    def gdo_parameters(self):
        from gdo.mira.GDT_ElevenDBGSaltMap import VERSION_PATTERN
        return [GDT_UInt('owner').min(1).positional(), GDT_UInt('line').min(1).positional(),
                GDT_String('version').ascii().maxlen(64).pattern(rf'\A{VERSION_PATTERN}\Z').not_null().positional(),
                GDT_String('host').ascii().minlen(64).maxlen(64)
                .pattern(r'\A[0-9a-f]{64}\Z').not_null().positional()]

    def gdo_execute(self):
        if (not self.gdo_has_permission(self._env_user)
                or Application.config('core.domain') != 'mogwai.mira-gpt.org'):
            return self.empty()
        row = GDO_ElevenDBGLicense.for_owner(self.param_value('owner'), self.param_value('line'), lock=True)
        if row is None or row.gdo_val('edbg_signature'):
            return self.empty()
        version, host = self.param_val('version'), self.param_val('host')
        if signature := self.sign(version, host):
            row.save_vals({'edbg_version': version, 'edbg_host': host, 'edbg_signature': signature})
        return self.empty()

    @staticmethod
    def sign(version, host):
        from cryptography.exceptions import UnsupportedAlgorithm
        from gdo.mira.GDT_ElevenDBGSaltMap import SALT_PATTERN
        from gdo.mira.method.license_11dbg import sign_host

        path = os.environ.get('ELEVENDBG_SIGNING_KEY_FILE', '')
        mira = get_module('mira')
        if not os.path.isabs(path) or not mira or not mira.is_enabled():
            return None
        try:
            versions = mira.get_config_value('mira_11dbg_keys')
            salt = versions.get(version) if isinstance(versions, dict) else None
            if isinstance(salt, str) and re.fullmatch(SALT_PATTERN, salt):
                return sign_host(host, path, version, salt)
        except (OSError, ValueError, TypeError, UnsupportedAlgorithm):
            pass
        return None
