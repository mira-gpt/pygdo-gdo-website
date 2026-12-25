import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.gdo_website.ElevenDBGAfterPayment import ElevenDBGAfterPayment
from gdo.gdo_website.GDO_ElevenDBGLicense import GDO_ElevenDBGLicense
from gdo.gdo_website.method.elevendbg import elevendbg
from gdo.gdo_website.method.ipc_elevendbg import ipc_elevendbg
from gdo.gdo_website.module_gdo_website import module_gdo_website


class ElevenDBGActivationTest(unittest.TestCase):
    def setUp(self):
        Application.mode(Mode.render_html)

    def test_sidebar_activates_only_for_paid_buyers_after_install(self):
        website = module_gdo_website()
        user = Mock()
        user.get_id.return_value = '7'
        with (patch.object(Application, 'get_current_user', return_value=user),
              patch.object(Application, 'is_tls', return_value=True),
              patch.object(Application, 'config', return_value='mogwai.mira-gpt.org'),
              patch('gdo.gdo_website.module_gdo_website.module_enabled', return_value=True),
              patch.object(website, 'href', side_effect=lambda name: f'/{name}'),
              patch.object(GDO_ElevenDBGLicense, 'is_installed', return_value=False) as installed,
              patch.object(GDO_ElevenDBGLicense, 'owned') as owned):
            page = Mock()
            website.gdo_init_sidebar(page)
            owned.assert_not_called()
            self.assertEqual(1, page._right_bar.add_field.call_count)
            installed.return_value = True
            for purchase, link_count in ((None, 1), (Mock(), 2)):
                page = Mock()
                owned.return_value.first.return_value.exec.return_value.fetch_object.return_value = purchase
                website.gdo_init_sidebar(page)
                self.assertEqual(link_count, page._right_bar.add_field.call_count)
            self.assertEqual('/elevendbg', page._right_bar.add_field.call_args.args[0].get_href())

    def test_paid_shop_hook_grants_once_and_rejects_sandbox_and_other_products(self):
        order, line, product = Mock(), Mock(), Mock()
        order.payment_environment.return_value = 'live'
        order.get_id.return_value = '59'
        order.gdo_val.return_value = '7'
        line.get_id.return_value = '112'
        line.gdo_value.return_value = product
        product.gdo_val.return_value = '11dbg'
        action = {'action': 'elevendbg_license'}
        handler = module_gdo_website().gdo_shop_after_payment_actions()[action['action']]
        self.assertIs(ElevenDBGAfterPayment, handler)
        with self.assertRaises(ValueError):
            handler.prepare(action, 2)
        with patch.object(GDO_ElevenDBGLicense, 'table') as factory:
            table = factory.return_value
            table.get_by_aid.return_value = None
            handler.execute_paid(order, line, handler.prepare(action, 1))
            values = {'edbg_line': '112', 'edbg_order': '59', 'edbg_owner': '7'}
            table.blank.assert_called_once_with(values)
            table.blank.return_value.insert.assert_called_once()
            table.get_by_aid.return_value = Mock()
            table.get_by_aid.return_value.gdo_val.side_effect = values.__getitem__
            handler.execute_paid(order, line, action)
            self.assertEqual(1, table.blank.call_count)
            product.gdo_val.return_value = 'different'
            with self.assertRaises(ValueError):
                handler.execute_paid(order, line, action)
            order.payment_environment.return_value = 'sandbox'
            with self.assertRaises(ValueError):
                handler.execute_paid(order, line, action)

    def test_dog_keeps_original_signature_for_repeat_requests(self):
        worker = ipc_elevendbg()
        worker._env_user = Mock()
        worker.param_value = {'owner': 7, 'line': 112}.__getitem__
        inputs = {'version': '0.0.3', 'host': 'a' * 64}
        worker.param_val = inputs.__getitem__
        worker.empty = Mock()
        row = Mock()
        values = {}
        row.gdo_val.side_effect = values.get
        row.save_vals.side_effect = values.update
        with (patch.object(Application, 'IS_DOG', True),
              patch.object(Application, 'IS_HTTP', False),
              patch.object(Application, 'config', return_value='mogwai.mira-gpt.org'),
              patch.object(GDO_ElevenDBGLicense, 'for_owner', return_value=row) as owned,
              patch.object(worker, 'sign', return_value='edbg2:' + 'b' * 128) as sign):
            worker.gdo_execute()
            inputs['host'] = 'c' * 64
            worker.gdo_execute()
            worker._env_user.is_system.return_value = False
            worker.gdo_execute()
        sign.assert_called_once_with('0.0.3', 'a' * 64)
        row.save_vals.assert_called_once()
        self.assertEqual('a' * 64, values['edbg_host'])
        self.assertEqual([(7, 112), (7, 112)], [call.args for call in owned.call_args_list])
        self.assertTrue(all(call.kwargs == {'lock': True} for call in owned.call_args_list))

    def test_web_cannot_download_someone_elses_license_or_queue_unconfirmed_activation(self):
        method = elevendbg()
        method._env_user = Mock()
        method._env_user.get_id.return_value = '7'
        method.param_value = {'license': 112, 'download': True, 'edbg_confirm': False}.__getitem__
        method.render_page = Mock()
        method.err = Mock()
        with (patch.object(Application, 'get_request_method', return_value='GET') as request,
              patch.object(Application, 'header') as header,
              patch.object(Application, 'status') as status,
              patch.object(GDO_ElevenDBGLicense, 'for_owner', return_value=None) as owned,
              patch('gdo.gdo_website.method.elevendbg.IPC.send') as send):
            method.gdo_execute()
            owned.assert_called_once_with('7', 112)
            status.assert_called_once_with('403 Forbidden')
            signature = 'edbg2:' + 'a' * 128
            owned.return_value = Mock()
            owned.return_value.gdo_val.return_value = signature
            response = method.gdo_execute()
            self.assertEqual((signature + '\n').encode(), response.body)
            header.assert_any_call('Content-Disposition', 'attachment; filename="YOUR_LICENSE.nf0"')
            request.return_value = 'POST'
            method.form_submitted()
            send.assert_not_called()

    def test_signing_uses_the_release_key_only_in_the_signer(self):
        from hashlib import sha256
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat

        with tempfile.TemporaryDirectory() as directory:
            pem = Path(directory) / 'test.pem'
            secret = Ed25519PrivateKey.generate()
            pem.touch(mode=0o600)
            pem.write_bytes(secret.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
            mira = Mock()
            mira.get_config_value.return_value = {'0.0.3': 'test-salt'}
            with (patch.dict(os.environ, {'ELEVENDBG_SIGNING_KEY_FILE': str(pem)}),
                  patch('gdo.gdo_website.method.ipc_elevendbg.get_module', return_value=mira)):
                license_text = ipc_elevendbg.sign('0.0.3', 'a' * 64)
                self.assertIsNone(ipc_elevendbg.sign('0.0.99', 'a' * 64))
            digest = sha256(b'test-salt').hexdigest()
            payload = f"11dbg-license-v2:0.0.3:{digest}:{'a' * 64}".encode()
            self.assertTrue(license_text.startswith('edbg2:'))
            secret.public_key().verify(bytes.fromhex(license_text[6:]), payload)

    @unittest.skipUnless(os.environ.get('SHOP_MYSQL_TEMP_TEST') == '1', 'requires isolated MySQL test config')
    def test_paid_owner_query_and_one_time_binding_on_mysql(self):
        from gdo.payment.GDO_Order import GDO_Order

        Application.init_test(os.getcwd())
        db = Application.db()
        if not db or Application.config('db.name') != 'pygdo_test':
            self.skipTest('isolated pygdo_test database unavailable')
        db.get_link().close()
        db.reconnect()
        self.addCleanup(db.reconnect)
        self.addCleanup(db.get_link().close)
        create = db.query
        with patch.object(db, 'query', side_effect=lambda sql: create(
                sql.replace('CREATE TABLE IF NOT EXISTS ', 'CREATE TEMPORARY TABLE ', 1))):
            db.create_table(GDO_Order.table())
            db.create_table(GDO_ElevenDBGLicense.table())
        order = GDO_Order.blank({'order_token': 'edbg-test', 'order_user': '7', 'order_price': '119.00',
                                 'order_item': '{}', 'order_status': 'pending', 'order_environment': 'live'}).insert()
        GDO_ElevenDBGLicense.blank({'edbg_line': '112', 'edbg_order': order.get_id(), 'edbg_owner': '7'}).insert()
        self.assertIsNone(GDO_ElevenDBGLicense.for_owner(7, 112))
        order.save_vals({'order_status': 'paid', 'order_environment': 'sandbox'})
        self.assertIsNone(GDO_ElevenDBGLicense.for_owner(7, 112))
        order.save_val('order_environment', 'live')
        self.assertIsNone(GDO_ElevenDBGLicense.for_owner(8, 112))
        worker = ipc_elevendbg()
        worker._env_user = Mock()
        worker.param_value = {'owner': 7, 'line': 112}.__getitem__
        inputs = {'version': '0.0.3', 'host': 'a' * 64}
        worker.param_val = inputs.__getitem__
        worker.empty = Mock()
        original_config = Application.config
        with (patch.object(Application, 'IS_DOG', True),
              patch.object(Application, 'IS_HTTP', False),
              patch.object(Application, 'config', side_effect=lambda key, *args:
                           'mogwai.mira-gpt.org' if key == 'core.domain' else original_config(key, *args)),
              patch.object(worker, 'sign', return_value='edbg2:' + 'b' * 128) as sign):
            for attempt in range(2):
                db.begin()
                try:
                    worker.gdo_execute()
                    db.commit()
                except BaseException:
                    db.rollback()
                    raise
                inputs['host'] = 'c' * 64
            sign.assert_called_once_with('0.0.3', 'a' * 64)
        saved = GDO_ElevenDBGLicense.for_owner(7, 112)
        self.assertEqual('a' * 64, saved.gdo_val('edbg_host'))
        self.assertEqual('edbg2:' + 'b' * 128, saved.gdo_val('edbg_signature'))
