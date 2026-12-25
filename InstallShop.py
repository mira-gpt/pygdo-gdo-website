"""Mogwai's optional, operator-supplied shop settings."""
import os
import pwd
import stat
import tomllib
from decimal import Decimal
from pathlib import Path

from gdo.base.Application import Application
from gdo.billing.module_billing import module_billing
from gdo.shop.CouponAdminService import CouponAdminService
from gdo.shop.GDO_ShopCoupon import GDO_ShopCoupon
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
from gdo.shop.module_shop import module_shop
from gdo.tax.GDO_TaxRule import GDO_TaxRule
from gdo.tax.TaxApi import TaxApi


def read_settings(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise ValueError('shop.toml must be private and installer-owned')
        return tomllib.load(stream)['shop']


def ensure_software_rule(rule):
    conditions = ('seller_country', 'seller_registration', 'billing_country', 'product_category', 'product_type')
    found = False
    for existing in TaxApi.stored_rules(lock=True):
        if any(existing.get(key) and existing[key] != rule['tax_' + key] for key in conditions):
            continue
        if existing.get('effective_to') and existing['effective_to'] <= rule['tax_effective_from']:
            continue
        if (found or any(existing.get(key) != rule['tax_' + key] for key in conditions)
                or existing.get('customer_type') or existing.get('shipping_country')
                or existing.get('requires_verified_tax_id') or existing.get('effective_to')
                or existing['effective_from'] != rule['tax_effective_from']
                or Decimal(existing['rate']) != Decimal(rule['tax_rate'])):
            raise ValueError('Existing tax rule overlaps the configured software rule')
        found = True
    if not found:
        GDO_TaxRule.blank(rule).insert()


def seed_gift(values):
    # Never reactivate an existing code, change its reward or reset its usage.
    if GDO_ShopCoupon.table().get_by('coupon_code', values['coupon_code']):
        return
    product = GDO_ShopProduct.table().get_by('product_slug', '11dbg')
    if (not product or product.gdo_val('product_published') != '1'
            or product.gdo_val('product_needs_shipping') != '0'
            or product.gdo_val('product_tax_category') != 'software'
            or product.gdo_value('prod_after_paid') != {'action': 'elevendbg_license'}):
        raise ValueError('11dbg is not ready for gift redemption')
    coupon = GDO_ShopCoupon.blank(values).insert()
    CouponAdminService.set_reward(coupon.get_id(), product.get_id(), 1, '0')


async def seed_shop(path=None):
    if Application.config('core.domain') != 'mogwai.mira-gpt.org':
        return
    if path is None:
        path = Path(pwd.getpwuid(os.geteuid()).pw_dir) / '.config/pygdo/shop.toml'
    settings = read_settings(path)
    if settings is None:
        return
    shop, billing = module_shop.instance(), module_billing.instance()
    missing = []
    for module, key, limit in ((shop, 'shop_seller_registration', 64),
                               (billing, 'billing_issuer_name', 160),
                               (billing, 'billing_issuer_address', 2000)):
        value = settings.get(key)
        if not isinstance(value, str) or not 0 < len(value.strip()) <= limit:
            raise ValueError(f'Invalid {key} in shop.toml')
        current = module.get_config_val(key)
        if not current:
            missing.append((module, key, value.strip()))
        elif current != value.strip():
            raise ValueError(f'Existing {key} differs from shop.toml')

    rule = TaxApi.validate_rule({
        'tax_label': 'DE digital software', 'tax_product_type': 'digital',
        'tax_product_category': 'software', 'tax_billing_country': 'DE', 'tax_seller_country': 'DE',
        'tax_seller_registration': settings['shop_seller_registration'],
        'tax_rate': settings['software_rate'], 'tax_effective_from': settings['effective_from'],
    })
    gift = None
    if 'gift_code' in settings:
        gift = CouponAdminService.validate_coupon({
            'coupon_code': settings['gift_code'], 'coupon_enabled': '1', 'coupon_limit': '1'})

    db = Application.db()
    if db.is_in_transaction():
        raise RuntimeError('Shop seed requires its own transaction')
    db.begin()
    try:
        ensure_software_rule(rule)
        if gift:
            seed_gift(gift)
        for module, key, value in missing:
            await module.save_config_val(key, value)
        db.commit()
    except BaseException:
        db.rollback()
        raise
