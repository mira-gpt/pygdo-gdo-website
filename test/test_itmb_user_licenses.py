from unittest import TestCase
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.base.Cache import Cache
from gdo.base.Render import Mode
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses
from gdo.gdo_website.module_gdo_website import module_gdo_website


class ITMBUserLicensesTest(TestCase):
    def test_schema(self):
        classes = module_gdo_website().gdo_classes()
        self.assertLess(classes.index(GDO_ITMB_Module), classes.index(GDO_ITMB_UserLicenses))
        with (patch.object(Application.STORAGE, 'mode', Mode.render_cli, create=True),
              patch.multiple(Cache, TCACHE={}, CCACHE={}, PCACHE={}, OCACHE={}, NCACHE=[], create=True)):
            fields = {field.get_name(): field for field in GDO_ITMB_UserLicenses().gdo_columns()}
            self.assertIn('REFERENCES gdo_user(user_id)', fields['ulic_owner'].column_define_fk())
            module_id = fields['ulic_itmb_module_id']
            self.assertTrue(module_id.is_not_null())
            definition = ' '.join(module_id.gdo_column_define().split())
            self.assertIn('VARCHAR(92) CHARSET ascii COLLATE ascii_bin', definition)
            self.assertIn('REFERENCES gdo_itmb_module(mod_id)', module_id.column_define_fk())
        self.assertEqual(
            ['ulic_id', 'ulic_owner', 'ulic_itmb_module_id', 'ulic_valid_until', 'ulic_order_item_id'],
            list(fields),
        )
        self.assertTrue(fields['ulic_id'].is_primary())
        self.assertIn('AUTO_INCREMENT', fields['ulic_id'].gdo_column_define())
        self.assertTrue(fields['ulic_owner'].is_not_null())
        self.assertFalse(fields['ulic_valid_until'].is_not_null())
        self.assertIn('DATETIME', fields['ulic_valid_until'].gdo_column_define())
        self.assertTrue(fields['ulic_order_item_id'].is_unique())
        self.assertFalse(fields['ulic_order_item_id'].is_not_null())
