from gdo.base.GDO import GDO
from gdo.core.GDT_Index import GDT_Index
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_UInt import GDT_UInt
from gdo.core.GDT_User import GDT_User


class GDO_ElevenDBGLicense(GDO):
    """One permanent host binding per paid ElevenDBG order line."""

    def gdo_cached(self):
        return False

    def gdo_columns(self):
        return [
            GDT_UInt('edbg_line').primary().not_null(),
            GDT_UInt('edbg_order').not_null(),
            GDT_User('edbg_owner').not_null(),
            GDT_String('edbg_version').ascii().maxlen(64),
            GDT_String('edbg_host').ascii().maxlen(64),
            GDT_String('edbg_signature').ascii().maxlen(134),
            GDT_Index('edbg_owner_idx').index_fields('edbg_owner'),
        ]

    @classmethod
    def is_installed(cls):
        from gdo.base.GDO_GDOTable import GDO_GDOTable
        return GDO_GDOTable.table().get_by('gdot_name', cls.__name__) is not None

    @classmethod
    def owned(cls, owner):
        from gdo.payment.GDO_Order import GDO_Order
        order = GDO_Order.table().gdo_table_name()
        return (cls.table().select(f'{cls.table().gdo_table_name()}.*')
                .join(f'INNER JOIN {order} AS o ON o.order_id=edbg_order')
                .where(f"edbg_owner={int(owner)} AND o.order_user=edbg_owner"
                       " AND o.order_environment='live' AND o.order_status='paid'").nocache())

    @classmethod
    def for_owner(cls, owner, line, lock=False):
        query = cls.owned(owner).where(f'edbg_line={int(line)}').first()
        if lock:
            query.for_update()
        return query.exec().fetch_object()
