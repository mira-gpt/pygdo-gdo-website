import re
from datetime import timedelta

from gdo.date.Time import Time
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses


class LicenseAfterPayment:
    """Grant one ITMB license for a verified order line."""

    @staticmethod
    def prepare(values, quantity=None):
        if set(values) != {'action', 'module', 'duration'} or values['action'] != 'new_license':
            raise ValueError('A license requires action, module and duration')
        name, duration = values['module'], values['duration']
        if not isinstance(name, str) or not re.fullmatch(r'(?:phpgdo|pygdo|vanilla)\.[A-Za-z0-9_-]{1,96}', name):
            raise ValueError('Invalid ITMB module name')
        if duration is not None and (type(duration) is not int or not 1 <= duration <= 365_000):
            raise ValueError('License duration must be a positive number of days or null')
        if quantity is not None and quantity != 1:
            raise ValueError('License products currently require quantity one')
        module = GDO_ITMB_Module.table().get_by_vals({'mod_fqmn': name})
        if not module:
            raise ValueError('ITMB module not found')
        return {'action': 'new_license', 'module': module.gdo_val('mod_fqmn'), 'duration': duration}

    @staticmethod
    def execute_paid(order, line, values):
        module = GDO_ITMB_Module.table().get_by_vals({'mod_fqmn': values['module']})
        if not module:
            raise ValueError('ITMB module not found')
        owner_id, line_id = int(order.gdo_val('order_user')), int(line.get_id())
        if owner_id <= 0 or line_id <= 0:
            raise ValueError('Invalid license source')
        keys = {'ulic_order_item_id': str(line_id)}
        existing = GDO_ITMB_UserLicenses.table().get_by_vals(keys)
        if existing:
            if (existing.gdo_val('ulic_owner') != str(owner_id) or
                    existing.gdo_val('ulic_itmb_module_id') != module.get_id()):
                raise ValueError('Order line already granted another license')
            return
        duration = values['duration']
        expires = None if duration is None else (Time.get_datetime() + timedelta(days=duration)).strftime('%Y-%m-%d %H:%M:%S')
        GDO_ITMB_UserLicenses.blank({
            **keys, 'ulic_owner': str(owner_id), 'ulic_itmb_module_id': module.get_id(),
            'ulic_valid_until': expires,
        }).insert()
