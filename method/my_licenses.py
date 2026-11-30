from gdo.base.Render import Mode
from gdo.base.Trans import t
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses
from gdo.table.MethodQueryTable import MethodQueryTable


class my_licenses(MethodQueryTable):
    """List only the signed-in user's assigned module licenses."""

    def gdo_needs_authentication(self):
        return True

    def gdo_user_type(self):
        return 'member,guest,link'

    def gdo_in_channels(self):
        return False

    def gdo_table(self):
        return GDO_ITMB_UserLicenses.table()

    def gdo_table_headers(self):
        return [self.gdo_table().column(name) for name in ('ulic_itmb_module_id', 'ulic_valid_until')]

    def gdo_table_query(self):
        owner = int(self._env_user.get_id())
        if owner <= 0:
            raise ValueError('Invalid license owner')
        return self.gdo_table().select().where(f'ulic_owner={owner}').order('ulic_id DESC')

    def gdo_searched(self):
        return False

    def gdo_filtered(self):
        return False

    def gdo_ordered(self):
        return False

    def render_ulic_valid_until(self, field, _license):
        return (field.render(Mode.render_cell) if field.get_val() is not None
                else t('gdo_website_license_perpetual'))
