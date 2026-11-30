from gdo.base.GDO import GDO
from gdo.core.GDT_AutoInc import GDT_AutoInc
from gdo.core.GDT_User import GDT_User
from gdo.core.GDT_UInt import GDT_UInt
from gdo.date.GDT_DateTime import GDT_DateTime
from gdo.gdo_website.GDT_ITMB_Module import GDT_ITMB_Module


class GDO_ITMB_UserLicenses(GDO):
    """A module license assigned to a PyGDO user."""

    def gdo_cached(self):
        return False

    def gdo_columns(self):
        return [
            GDT_AutoInc('ulic_id'),
            GDT_User('ulic_owner').not_null(),
            GDT_ITMB_Module('ulic_itmb_module_id').not_null(),
            GDT_DateTime('ulic_valid_until'),  # NULL means no expiry.
            GDT_UInt('ulic_order_item_id').unique(),  # Optional for manually issued licenses.
        ]
