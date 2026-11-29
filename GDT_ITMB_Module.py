from gdo.core.GDT_ObjectSelect import GDT_ObjectSelect
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module


class GDT_ITMB_Module(GDT_ObjectSelect):
    """Select an ITMB module by ID or qualified name from the inventory."""

    def __init__(self, name):
        super().__init__(name)
        self.table(GDO_ITMB_Module.table())

    def gdo_query(self):
        return super().gdo_query().order('mod_fqmn ASC')

    def to_value(self, val):
        if val is None:
            return super().to_value(val)
        # WithObject treats only numeric strings as IDs and lowercases names.
        return (self._table.get_by_id(val)
                or self._table.get_by_vals({'mod_fqmn': val}))
