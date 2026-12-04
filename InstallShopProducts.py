"""Mogwai shop products that do not grant PyGDO module licenses."""

from pathlib import Path

LAUNCHPANEL_MAX_VERSION = '4.20.8'
LAUNCHPANEL_COVER = Path(__file__).with_name('img') / 'mira-launch-panel-box.png'
STANDALONE_EN = 'Stand-alone - no GDO required.'
STANDALONE_DE = 'Stand Alone - Kein GDO benötigt.'
PRODUCT_FORMAT_EN = 'German-language manual. Digital product.'
PRODUCT_FORMAT_DE = 'Deutsches Handbuch. Digitales Produkt.'
DRAG_AND_DROP_EN = 'Reorder pins with drag and drop in the new Xfce4 LaunchPanel.'
DRAG_AND_DROP_DE = 'Xfce4 Drag and Drop für unser neues Xfce4 launch panel.'


def _append_missing_notes(description, *notes):
    description = description or ''
    return '\n\n'.join(filter(None, (description, *(note for note in notes if note not in description))))


def seed_launchpanel():
    from gdo.core.GDO_File import GDO_File
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    slug = {'product_slug': 'mira-xfce-launch-panel'}
    field = 'product_long_description'
    if product := GDO_ShopProduct.table().get_by_vals(slug):
        # Backfill the cover and note without replacing staff-edited product data.
        if not product.gdo_val('product_image'):
            product.save_val('product_image', GDO_File.from_path(str(LAUNCHPANEL_COVER)).insert().get_id())
        description = product.gdo_val(field)
        updated = _append_missing_notes(description, STANDALONE_EN, PRODUCT_FORMAT_EN, DRAG_AND_DROP_EN)
        if updated != description:
            product.save_val(field, updated)
        german = product.translations('de').get(field)
        updated = (_append_missing_notes(german, STANDALONE_DE, PRODUCT_FORMAT_DE, DRAG_AND_DROP_DE) if german
                   else launchpanel_description_de())
        if updated != german:
            product.set_translation(field, 'de', updated)
        return

    product = GDO_ShopProduct.blank({
        **slug,
        'product_name': 'Mira LaunchPanel for Xfce',
        'product_description': 'Persistent app and terminal pins for the Xfce panel.',
        'product_image': GDO_File.from_path(str(LAUNCHPANEL_COVER)).insert().get_id(),
        field: (
            f'{DRAG_AND_DROP_EN}\n\n'
            'Pin apps and terminals and save window positions. '
            'Includes a source patch and build and installation instructions, not a prebuilt installer.\n\n'
            f'{STANDALONE_EN} {PRODUCT_FORMAT_EN}\n\n'
            'Built and GUI-tested on Xfce Panel 4.18.4 under X11. Pin filtering was tested with three workspaces; '
            'other multi-workspace setups have not been verified. '
            'The patch applies cleanly to '
            '4.18.1–4.18.3, but those versions have not been built or tested. '
            '4.18.0 and 4.20.8 require changes to the patch.\n\n'
            f'This offer covers Xfce Panel versions up to {LAUNCHPANEL_MAX_VERSION} inclusive; '
            'newer versions are excluded. If LaunchPanel does not work on your version after '
            'purchase, we will try to adapt it. If we cannot, we will refund the purchase price.'
        ),
        'product_price': '3.49',
        'product_published': '0',
        'product_needs_shipping': '0',
    }).insert()
    product.set_translation('product_name', 'de', 'Mira LaunchPanel für Xfce')
    product.set_translation('product_description', 'de', 'Feste Startsymbole (Pins) für Apps und Terminals im Xfce-Panel.')
    product.set_translation(field, 'de', launchpanel_description_de())


def launchpanel_description_de():
    return (
        f'{DRAG_AND_DROP_DE}\n\n'
        'Apps und Terminals anheften und Fensterpositionen speichern. '
        'Sie erhalten einen Quellcode-Patch mit Bau- und Installationsanleitung, kein fertiges Installationspaket.\n\n'
        f'{STANDALONE_DE} {PRODUCT_FORMAT_DE}\n\n'
        'Gebaut und per GUI getestet mit Xfce Panel 4.18.4 unter X11. Der Pin-Filter wurde mit drei '
        'Arbeitsflächen getestet; andere Mehr-Arbeitsflächen-Setups sind nicht geprüft. Auf 4.18.1–4.18.3 lässt sich '
        'der Patch sauber anwenden; Build und Funktion wurden dort nicht getestet. '
        'Für 4.18.0 und 4.20.8 muss der Patch angepasst werden.\n\n'
        f'Dieses Angebot gilt bis einschließlich Xfce Panel {LAUNCHPANEL_MAX_VERSION}, nicht für neuere '
        'Versionen. Wenn LaunchPanel nach dem Kauf auf Ihrer Version nicht funktioniert, versuchen wir, '
        'den Patch dafür anzupassen. Gelingt das nicht, erstatten wir Ihnen den Kaufpreis.'
    )
