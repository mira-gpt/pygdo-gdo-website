from gdo.base.GDO import GDO
from gdo.core.GDT_Enum import GDT_Enum
from gdo.core.GDT_String import GDT_String
from gdo.net.GDT_Url import GDT_Url


class GDT_ITMB_Maintainer(GDT_Enum):
    LEGACY = 'mogwai'

    def gdo_column_define(self) -> str:
        # The generic migration copies old rows verbatim before install seeds
        # run. Keep the old value in SQL but not among the selectable choices.
        return (GDT_Enum(self.get_name()).choices({**self.init_choices(), self.LEGACY: 'Mogwai (legacy)'})
                .not_null().initial(self.get_initial()).gdo_column_define())


class GDO_ITMB_Module(GDO):
    """Stable inventory entry for a module or standalone repository."""

    UNKNOWN_MAINTAINER = 'unknown/3rdparty'
    MAINTAINERS = {
        'gizmore': 'Gizmore',
        'mira': 'Mira',
        'chico': 'Chico',
        'cgx': 'CGX',
        UNKNOWN_MAINTAINER: 'Unknown / third party',
    }

    def gdo_columns(self):
        return [
            GDT_String('mod_id').ascii().maxlen(92).not_null().primary()
            .pattern(r'\A[A-Za-z0-9_.-]+\Z').case_s(),
            GDT_String('mod_fqmn').ascii().maxlen(104).not_null().unique()
            .pattern(r'\A(?:phpgdo|pygdo|vanilla)\.[A-Za-z0-9_-]+\Z'),
            GDT_Enum('mod_family').choices({name: name for name in ('phpgdo', 'pygdo', 'vanilla')}).not_null(),
            GDT_Enum('mod_code_lang').choices({name: name for name in ('py', 'php', 'js')}).not_null(),
            GDT_Url('mod_github_url').maxlen(256),
            GDT_String('mod_licenses').maxlen(255),
            GDT_ITMB_Maintainer('mod_maintainer').choices(self.MAINTAINERS.copy())
            .not_null().initial(self.UNKNOWN_MAINTAINER),
        ]

    def name_column(self):
        return self.table().column('mod_fqmn')

    def render_name(self):
        return self.gdo_val('mod_fqmn')
