from gdo.base.Application import Application
from gdo.base.GDT_RawResponse import GDT_RawResponse
from gdo.base.IPC import IPC
from gdo.base.Trans import t
from gdo.base.Util import module_enabled
from gdo.core.GDT_Bool import GDT_Bool
from gdo.core.GDT_Container import GDT_Container
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_UInt import GDT_UInt
from gdo.form.MethodForm import MethodForm
from gdo.gdo_website.GDO_ElevenDBGLicense import GDO_ElevenDBGLicense
from gdo.message.GDT_HTML import GDT_HTML
from gdo.ui.GDT_Link import GDT_Link


class elevendbg(MethodForm):
    @classmethod
    def gdo_trigger(cls):
        return ''

    def gdo_connectors(self):
        return 'web'

    def gdo_user_type(self):
        return 'member,guest,link'

    def gdo_has_permission(self, user):
        return (Application.IS_HTTP and user.is_authenticated() and user.is_user()
                and Application.is_tls() and module_enabled('shop')
                and Application.config('core.domain') == 'mogwai.mira-gpt.org'
                and GDO_ElevenDBGLicense.is_installed())

    def gdo_parameters(self):
        return [GDT_UInt('license'), GDT_Bool('download')]

    def gdo_create_form(self, form):
        from gdo.mira.GDT_ElevenDBGSaltMap import VERSION_PATTERN
        form.add_field(GDT_String('edbg_version').ascii().maxlen(64).pattern(rf'\A{VERSION_PATTERN}\Z')
                       .not_null().initial('0.0.3'))
        form.add_field(GDT_String('edbg_host').ascii().minlen(64).maxlen(64)
                       .pattern(r'\A[0-9a-f]{64}\Z').not_null())
        form.add_field(GDT_Bool('edbg_confirm'))
        super().gdo_create_form(form)

    def gdo_execute(self):
        Application.header('Cache-Control', 'private, no-store')
        owner = self._env_user.get_id()
        line = self.param_value('license')
        if line is None and Application.get_request_method() == 'GET':
            rows = GDO_ElevenDBGLicense.owned(owner).order('edbg_line DESC').exec()
            page = GDT_Container().vertical()
            has_purchase = False
            for row in rows:
                has_purchase = True
                page.add_field(GDT_Link().href(self.href(f'license={row.get_id()}'))
                               .text('edbg_purchase', (row.gdo_val('edbg_order'),)))
            if not has_purchase:
                Application.status('403 Forbidden')
                return self.err('err_edbg_access')
            return page
        if not line or not (row := GDO_ElevenDBGLicense.for_owner(owner, line)):
            Application.status('403 Forbidden')
            return self.err('err_edbg_access')
        if signature := row.gdo_val('edbg_signature'):
            if self.param_value('download') and Application.get_request_method() == 'GET':
                Application.header('Content-Disposition', 'attachment; filename="YOUR_LICENSE.nf0"')
                Application.header('X-Content-Type-Options', 'nosniff')
                return GDT_RawResponse((signature + '\n').encode('ascii'), 'text/plain; charset=us-ascii')
            return GDT_Container().vertical().add_fields(
                GDT_HTML().text(t('edbg_existing', (row.gdo_val('edbg_version'),))),
                GDT_Link().href(self.href(f'license={line}&download=1')).text('edbg_download'))
        if Application.get_request_method() == 'GET':
            return self.render_page()
        return super().gdo_execute()

    def render_page(self):
        self.get_form().href(self.href(f"license={self.param_value('license')}"))
        return GDT_Container().vertical().add_fields(GDT_HTML().text(t('edbg_instructions')), self.get_form())

    def form_submitted(self):
        if Application.get_request_method() != 'POST':
            Application.status('405 Method Not Allowed')
            return self.err('err_edbg_access')
        if not self.param_value('edbg_confirm'):
            self.err('err_edbg_confirm')
            return self.render_page()
        line = self.param_value('license')
        # gdo_execute already verified the buyer; Dog checks again under a row lock.
        IPC.send('gdo_website.ipc_elevendbg', [str(self._env_user.get_id()), str(line),
                 self.param_val('edbg_version'), self.param_val('edbg_host')])
        return self.redirect(self.href(f'license={line}'), 'edbg_queued')
