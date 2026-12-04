"""Mogwai shop products that do not grant PyGDO module licenses."""

LAUNCHPANEL_MAX_VERSION = '4.20.8'


def seed_launchpanel():
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    slug = {'product_slug': 'mira-xfce-launch-panel'}
    if GDO_ShopProduct.table().get_by_vals(slug) is not None:
        return  # Preserve staff edits, including publication status.

    product = GDO_ShopProduct.blank({
        **slug,
        'product_name': 'Mira LaunchPanel for Xfce',
        'product_description': 'Persistent app and terminal pins for the Xfce panel.',
        'product_long_description': (
            'New: pin apps and terminals, reorder them by dragging, and save window positions. '
            'Includes a source patch and build and installation instructions, not a prebuilt installer.\n\n'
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
    product.set_translation('product_long_description', 'de', (
        'Neu: Apps und Terminals anheften, per Drag-and-drop sortieren und Fensterpositionen speichern. '
        'Sie erhalten einen Quellcode-Patch mit Bau- und Installationsanleitung, kein fertiges Installationspaket.\n\n'
        'Gebaut und per GUI getestet mit Xfce Panel 4.18.4 unter X11. Der Pin-Filter wurde mit drei '
        'Arbeitsflächen getestet; andere Mehr-Arbeitsflächen-Setups sind nicht geprüft. Auf 4.18.1–4.18.3 lässt sich '
        'der Patch sauber anwenden; Build und Funktion wurden dort nicht getestet. '
        'Für 4.18.0 und 4.20.8 muss der Patch angepasst werden.\n\n'
        f'Dieses Angebot gilt bis einschließlich Xfce Panel {LAUNCHPANEL_MAX_VERSION}, nicht für neuere '
        'Versionen. Wenn LaunchPanel nach dem Kauf auf Ihrer Version nicht funktioniert, versuchen wir, '
        'den Patch dafür anzupassen. Gelingt das nicht, erstatten wir Ihnen den Kaufpreis.'
    ))
