import unittest
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.core.GDO_File import GDO_File
from gdo.gdo_website.InstallShopProducts import MIRAVE_ARCHIVE, MIRAVE_COVER, seed_mirave
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
from gdo.shop.ShopDownload import ShopDownload


class MiraveTest(unittest.TestCase):
    def test_waits_for_archive_and_preserves_staff_edits_after_publication(self):
        self.assertTrue(MIRAVE_COVER.is_file())
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(GDO_File, 'from_path') as cover,
              patch.object(Application, 'file_path', return_value='/example/' + MIRAVE_ARCHIVE),
              patch('gdo.gdo_website.InstallShopProducts.Path.is_file', side_effect=[False, True]),
              patch.object(ShopDownload, 'provision') as provision,
              patch('gdo.base.Cache.Cache.remove')):
            product = blank.return_value.insert.return_value
            table.return_value.get_by_vals.side_effect = [None, product, product]
            flags = {'product_published': '0'}
            product.gdo_val.side_effect = flags.get
            seed_mirave()
            provision.assert_not_called()
            product.save_val.assert_not_called()
            seed_mirave()
            flags['prod_after_paid'] = '{"action":"shop_download","download":1}'
            seed_mirave()
        blank.assert_called_once()
        values = blank.call_args.args[0]
        self.assertEqual(('mirave-studio', '79.95', '0', '0'), tuple(values[key] for key in
                         ('product_slug', 'product_price', 'product_published', 'product_needs_shipping')))
        cover.assert_called_once_with(str(MIRAVE_COVER))
        self.assertEqual(3, product.set_translation.call_count)
        provision.assert_called_once()
        self.assertEqual(MIRAVE_ARCHIVE, provision.call_args.args[1])
        product.save_val.assert_called_once_with('product_published', '1')
