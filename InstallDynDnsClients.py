from gdo.core.GDO_Server import GDO_Server
from gdo.dyndns.GDO_DynDnsClient import GDO_DynDnsClient


async def seed_dyndns_clients():
    table = GDO_DynDnsClient.table()
    if client := table.get_by_id('chico'):
        if client.gdo_val('ddc_subdomain') is None:
            client.save_val('ddc_subdomain', 'chico')
        return
    telegram = GDO_Server.get_by_name_or_connector('Telegram')
    if telegram is not None and telegram.get_connector_name() == 'telegram':
        simion = await telegram.get_or_create_user('8989806668')
        table.blank({'ddc_key': 'chico', 'ddc_user': simion.get_id(), 'ddc_subdomain': 'chico'}).insert()
