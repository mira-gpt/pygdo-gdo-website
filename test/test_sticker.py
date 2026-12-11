import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.core.GDO_File import GDO_File
from gdo.gdo_website.InstallShopProducts import MIRA_INSIDE_PREVIEW, seed_mira_inside
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
from gdo.shop.ShopDownload import ShopDownload


class StickerTest(unittest.TestCase):
    def test_seed_publishes_once_after_provisioning_the_download(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(Application, 'file_path', return_value='/example/mira-inside.svg') as path,
              patch('gdo.gdo_website.InstallShopProducts.Path.is_file', return_value=True),
              patch.object(ShopDownload, 'provision') as provision,
              patch('gdo.base.Cache.Cache.remove') as invalidate,
              patch.object(GDO_File, 'from_path') as preview):
            product = blank.return_value.insert.return_value
            table.return_value.get_by_vals.side_effect = [None, product]
            preview.return_value.insert.return_value.get_id.return_value = '42'
            flags = {'product_published': '0'}
            product.gdo_val.side_effect = flags.get
            product.save_val.side_effect = flags.__setitem__

            def provision_before_publishing(record, *_):
                self.assertEqual('0', record.gdo_val('product_published'))
                return Mock()

            provision.side_effect = provision_before_publishing
            seed_mira_inside()
            provision.side_effect = None
            seed_mira_inside()
        blank.assert_called_once()
        preview.assert_called_once_with(str(MIRA_INSIDE_PREVIEW))
        path.assert_called_with('protected/shop-downloads/mira-inside.svg')
        values = blank.call_args.args[0]
        self.assertEqual('mira-inside-sticker', values['product_slug'])
        self.assertEqual(('1.00', '0', '0', '42'), tuple(values[key] for key in
                         ('product_price', 'product_published', 'product_needs_shipping', 'product_image')))
        self.assertEqual(2, provision.call_count)
        provision.assert_called_with(product, 'mira-inside.svg', 'Mira Inside — 6er Vorteilspack',
                                     'Sechs Entenaufkleber auf einem druckbaren A4-SVG-Bogen.')
        self.assertEqual(3, product.set_translation.call_count)
        product.save_val.assert_called_once_with('product_published', '1')
        invalidate.assert_called_once_with('downloads', 'total')

    def test_seed_publishes_an_existing_draft_only_when_download_is_ready(self):
        with (patch.object(GDO_ShopProduct, 'table') as table,
              patch.object(GDO_ShopProduct, 'blank') as blank,
              patch.object(Application, 'file_path', return_value='/example/mira-inside.svg'),
              patch('gdo.gdo_website.InstallShopProducts.Path.is_file', side_effect=[False, True, True]),
              patch.object(ShopDownload, 'provision', side_effect=[None, Mock()]) as provision,
              patch('gdo.base.Cache.Cache.remove')):
            product = table.return_value.get_by_vals.return_value
            product.gdo_val.return_value = '0'
            seed_mira_inside()
            provision.assert_not_called()
            seed_mira_inside()
            product.save_val.assert_not_called()
            seed_mira_inside()
        product.save_val.assert_called_once_with('product_published', '1')
        product.set_translation.assert_not_called()
        blank.assert_not_called()
