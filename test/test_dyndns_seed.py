from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from gdo.gdo_website.InstallDynDnsClients import seed_dyndns_clients


class DynDnsSeedTest(IsolatedAsyncioTestCase):
    async def test_seed_uses_telegram_uid_and_preserves_existing_mapping(self):
        with (patch('gdo.gdo_website.InstallDynDnsClients.GDO_DynDnsClient.table') as table,
              patch('gdo.gdo_website.InstallDynDnsClients.GDO_Server.get_by_name_or_connector') as find):
            clients = table.return_value
            existing = Mock()
            existing.gdo_val.return_value = 'custom'
            clients.get_by_id.side_effect = [None, existing]
            telegram = find.return_value
            telegram.get_connector_name.return_value = 'telegram'
            telegram.get_or_create_user = AsyncMock(return_value=Mock(get_id=lambda: '27'))
            await seed_dyndns_clients()
            await seed_dyndns_clients()
            telegram.get_or_create_user.assert_awaited_once_with('8989806668')
            clients.blank.assert_called_once_with({'ddc_key': 'chico', 'ddc_user': '27', 'ddc_subdomain': 'chico'})
            clients.blank.return_value.insert.assert_called_once_with()
            existing.save_val.assert_not_called()

    async def test_backfills_only_the_missing_subdomain(self):
        with patch('gdo.gdo_website.InstallDynDnsClients.GDO_DynDnsClient.table') as table:
            clients = table.return_value
            existing = clients.get_by_id.return_value
            existing.gdo_val.return_value = None
            await seed_dyndns_clients()
            existing.save_val.assert_called_once_with('ddc_subdomain', 'chico')
            clients.blank.assert_not_called()
