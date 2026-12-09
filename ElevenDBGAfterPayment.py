from gdo.gdo_website.GDO_ElevenDBGLicense import GDO_ElevenDBGLicense


class ElevenDBGAfterPayment:
    ACTION = 'elevendbg_license'

    @classmethod
    def prepare(cls, values, quantity=None):
        if values != {'action': cls.ACTION} or (quantity is not None and quantity != 1):
            raise ValueError('ElevenDBG activation requires one license per order line')
        return values

    @staticmethod
    def execute_paid(order, line, _values):
        if order.payment_environment() != 'live':
            raise ValueError('Sandbox orders cannot grant ElevenDBG licenses')
        product = line.gdo_value('order_item_product')
        if product is None or product.gdo_val('product_slug') != '11dbg':
            raise ValueError('Wrong product for ElevenDBG activation')
        values = {'edbg_line': str(int(line.get_id())), 'edbg_order': str(int(order.get_id())),
                  'edbg_owner': str(int(order.gdo_val('order_user')))}
        table = GDO_ElevenDBGLicense.table()
        existing = table.get_by_aid(values['edbg_line'])
        if existing is None:
            table.blank(values).insert()
        elif any(existing.gdo_val(key) != value for key, value in values.items()):
            raise ValueError('ElevenDBG order line was already granted to another purchase')
