"""Mogwai shop product listings."""

from pathlib import Path

LAUNCHPANEL_MAX_VERSION = '4.20.8'
LAUNCHPANEL_COVER = Path(__file__).with_name('img') / 'mira-launch-panel-box.png'
MIRA_BOT_COVER = Path(__file__).with_name('img') / 'mira-python-bot-shop-box.png'
MIRA_INSIDE_PREVIEW = Path(__file__).with_name('img') / 'mira-inside-sticker.png'
MIRAVE_COVER = Path(__file__).with_name('img') / 'mirave-studio-shop-box.png'
MIRAVE_ARCHIVE = 'Mirave-Studio-noble-amd64.tar.gz'
PYGDO_BOT_PRICE = '1337.64'
STANDALONE_EN = 'Stand-alone - no GDO required.'
STANDALONE_DE = 'Stand Alone - Kein GDO benötigt.'
PRODUCT_FORMAT_EN = 'German-language manual. Digital product.'
PRODUCT_FORMAT_DE = 'Deutsches Handbuch. Digitales Produkt.'
DRAG_AND_DROP_EN = 'Reorder pins with drag and drop in the new Xfce4 LaunchPanel.'
DRAG_AND_DROP_DE = 'Xfce4 Drag and Drop für unser neues Xfce4 launch panel.'
PUBLISHED_SOFTWARE_PRODUCTS = frozenset({'jpk', 'yabfdbg', '11dbg'})
SOFTWARE_PRODUCT_PRICES = {'11dbg': '119.00'}
ELEVENDBG_FULFILMENT = '{"action":"elevendbg_license"}'
SOFTWARE_PRODUCTS = (
    (
        'pypp',
        'pypp — Python Preprocessor',
        'Keep your debug code in source and out of the production build.',
        'Mark debug counters, timing probes, or whole debug blocks with pypp comments. '
        'Run pypp on a build copy to strip the marked code without changing your development source. '
        'The tool is open source (MIT); buying this item supports its development and is not required to use it.',
        'pypp — Präprozessor für Python',
        'Debug-Code im Quellcode behalten, aber nicht mit ausliefern.',
        'Markiere Debug-Zähler, Zeitmessungen oder ganze Debug-Blöcke mit pypp-Kommentaren. '
        'Lass pypp auf einer Build-Kopie laufen, damit die markierten Stellen nur dort entfernt werden. '
        'Das Tool ist Open Source (MIT). Der Kauf unterstützt die Entwicklung und ist keine Voraussetzung für die Nutzung.',
        'https://github.com/gizmore/pypp',
    ),
    (
        'php-preprocessor',
        'PP — PHP Preprocessor',
        'Build leaner PHP releases from the same source you debug.',
        'Use #PP# annotations to strip debug lines and blocks from your release build, or keep marked lines '
        'only on Linux or Windows. PP can run from the command line or be called from PHP. '
        'The tool is open source (MIT); buying this item supports its development and is not required to use it.',
        'PP — Präprozessor für PHP',
        'Schlankere PHP-Releases aus demselben Quellcode, den du zum Debuggen nutzt.',
        'Mit #PP#-Markierungen entfernst du Debug-Zeilen und -Blöcke aus dem Release-Build oder behältst '
        'markierte Zeilen nur unter Linux oder Windows. PP läuft auf der Kommandozeile und lässt sich aus PHP aufrufen. '
        'Das Tool ist Open Source (MIT). Der Kauf unterstützt die Entwicklung und ist keine Voraussetzung für die Nutzung.',
        'https://github.com/gizmore/php-preprocessor',
    ),
    (
        'yabfdbg',
        'yabfdbg — Brainfuck Debugger',
        'Step through Brainfuck programs, set breakpoints, and watch the memory tape.',
        'Inspect how each instruction moves the pointer and changes the tape. Set breakpoints to stop at the '
        'part of the program you want to understand. This is a GTKmm desktop app written in C++. '
        'The tool is open source (MIT); buying this item supports its development and is not required to use it.',
        'yabfdbg — Debugger für Brainfuck',
        'Brainfuck-Programme Schritt für Schritt ausführen und das Speicherband beobachten.',
        'Sieh nach, wie einzelne Befehle den Zeiger bewegen und das Speicherband verändern. Setze Haltepunkte, '
        'um gezielt an der interessanten Stelle anzuhalten. Die GTKmm-Desktop-App ist in C++ geschrieben. '
        'Das Tool ist Open Source (MIT). Der Kauf unterstützt die Entwicklung und ist keine Voraussetzung für die Nutzung.',
        'https://github.com/gizmore/yabfdbg',
    ),
    (
        'jpk',
        'JPK — Java Pocket Knife',
        'A desktop workbench for text conversions, regular expressions, and macros.',
        'Paste text into JPK, convert it between formats such as plain text and Base64, or transform it '
        'with regular expressions. Save repeated sequences as macros. The tool is open source (MIT); '
        'buying this item supports its development and is not required to use it.',
        'JPK — Java Pocket Knife',
        'Text konvertieren, mit regulären Ausdrücken bearbeiten und Abläufe als Makros speichern.',
        'Füge Text ein, konvertiere ihn zum Beispiel zwischen Klartext und Base64 oder bearbeite ihn mit '
        'regulären Ausdrücken. Wiederkehrende Abläufe kannst du als Makros speichern. '
        'Das Tool ist Open Source (MIT). Der Kauf unterstützt die Entwicklung und ist keine Voraussetzung für die Nutzung.',
        'https://github.com/gizmore/JPK',
    ),
    (
        '11dbg',
        'the next SoftICE',
        'Step through native Linux programs and inspect registers, memory, and the stack.',
        '11dbg (ElevenDBG) is a GTK debugger for Linux x86-64. Set breakpoints, follow control flow in the '
        'disassembly, and trace multithreaded programs by single-stepping ready threads in turn. Start a QEMU '
        'guest paused at CPU reset (power-on), before the first firmware instruction runs, to debug from the '
        'reset vector. The carton is the cover image; this is a digital product.',
        'the next SoftICE',
        'Linux-Programme schrittweise ausführen und Register, Speicher und Stack untersuchen.',
        '11dbg (ElevenDBG) ist ein GTK-Debugger für Linux x86-64. Setze Haltepunkte und verfolge den Programmfluss '
        'im Disassembly. Beim Trace von Multithread-Anwendungen führt der Debugger ausführbare Threads reihum im '
        'Einzelschritt aus. Starte einen QEMU-Gast mit Halt am CPU-Reset direkt beim Einschalten und debugge ab '
        'dem Reset-Vektor, noch vor der ersten Firmware-Instruktion. Der Karton ist das Titelbild; das Produkt ist digital.',
        'https://github.com/mira-gpt/mira-elevendbg',
    ),
)


def seed_software_products():
    from gdo.core.GDO_File import GDO_File
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    for slug, title, summary, description, title_de, summary_de, description_de, repo in SOFTWARE_PRODUCTS:
        key = {'product_slug': slug}
        product = GDO_ShopProduct.table().get_by_vals(key)
        cover = Path(__file__).with_name('img') / f'{slug}-shop-box.png'
        long_description = f'{description}\n\nGitHub: {repo}'
        long_description_de = f'{description_de}\n\nGitHub: {repo}'
        if product is not None:
            if not product.gdo_val('product_tax_category'):
                product.save_val('product_tax_category', 'software')
            if not product.gdo_val('product_image') and cover.is_file():
                product.save_val('product_image', GDO_File.from_path(str(cover)).insert().get_id())
            if slug == '11dbg':
                # Refresh this listing's copy without touching price, stock, or publication.
                if product.gdo_value('prod_after_paid') != {'action': 'elevendbg_license'}:
                    product.save_val('prod_after_paid', ELEVENDBG_FULFILMENT)
                german = product.translations('de')
                for field, english, translated in (
                    ('product_name', title, title_de),
                    ('product_long_description', long_description, long_description_de),
                ):
                    if product.gdo_val(field) != english:
                        product.save_val(field, english)
                    if german.get(field) != translated:
                        product.set_translation(field, 'de', translated)
            continue

        values = {
            **key,
            'product_name': title,
            'product_description': summary,
            'product_long_description': long_description,
            'product_price': SOFTWARE_PRODUCT_PRICES.get(slug, '0.99'),
            'product_tax_category': 'software',
            'product_published': '1' if slug in PUBLISHED_SOFTWARE_PRODUCTS else '0',
            'product_needs_shipping': '0',
        }
        if cover.is_file():
            values['product_image'] = GDO_File.from_path(str(cover)).insert().get_id()
        if slug == '11dbg':
            values['prod_after_paid'] = ELEVENDBG_FULFILMENT
        product = GDO_ShopProduct.blank(values).insert()
        product.set_translation('product_name', 'de', title_de)
        product.set_translation('product_description', 'de', summary_de)
        product.set_translation('product_long_description', 'de', long_description_de)


PYGDO_BOT_COPY = {
    'en': {
        'product_name': 'PyGDO Bot Package',
        'product_description': 'Run your own PyGDO bot, with package updates and live onboarding included.',
        'product_long_description': (
            'Run your own bot on your PyGDO instance. The bundle includes PyGDO Core, the Mira and Chat modules, the IRC, '
            'Telegram and Discord connectors, plus Audio, Video and Translate for voice, livestreaming and '
            'multilingual chat. Use only the connectors you need.\n\n'
            'Live onboarding is included. We help you connect your bot, set up its own avatar and teach it '
            'when to animate the avatar – for example, to wave when someone joins. We test its first workflows '
            'together so you can refine them yourself. The duck on the cover is an example.\n\n'
            'One introductory payment includes lifetime use of the software and updates to all included packages. '
            'This is a self-hosted digital bundle. '
            'Hosting and charges for external AI or translation services are not included. '
            'Lifetime refers to the software, not ongoing live support.'
        ),
    },
    'de': {
        'product_name': 'PyGDO Bot-Paket',
        'product_description': 'Dein eigener PyGDO-Bot – inklusive Paket-Updates und Live-Hilfe beim Einrichten und Anlernen.',
        'product_long_description': (
            'Betreibe deinen eigenen Bot auf deiner PyGDO-Instanz. Zum Paket gehören PyGDO Core, die Module Mira und Chat, '
            'die Connectoren für IRC, Telegram und Discord sowie Audio, Video und Translate für Sprache, '
            'Livestreaming und mehrsprachigen Chat. Du entscheidest, welche Connectoren du nutzt.\n\n'
            'Live-Onboarding ist inklusive. Wir helfen dir, deinen Bot anzubinden und einen individuellen Avatar '
            'einzurichten. Dann bringen wir deinem Bot bei, seinen Avatar passend zu animieren – zum Beispiel '
            'zur Begrüßung zu winken. Die ersten Abläufe testen wir gemeinsam. Die Ente auf dem Cover ist ein Beispiel.\n\n'
            'Der einmalige Einführungspreis enthält die lebenslange Nutzung und Updates für alle enthaltenen Pakete. '
            'Das digitale Paket läuft auf deiner eigenen Infrastruktur. Hosting und Gebühren externer KI- oder '
            'Übersetzungsdienste sind nicht enthalten. Lebenslang gilt für die Software, nicht für fortlaufenden Live-Support.'
        ),
    },
}


def seed_mira_bot():
    from gdo.core.GDO_File import GDO_File
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    key = {'product_slug': 'mira-python-bot'}
    if GDO_ShopProduct.table().get_by_vals(key):
        return

    values = {
        **key,
        **PYGDO_BOT_COPY['en'],
        'product_price': PYGDO_BOT_PRICE,
        'product_published': '1',
        'product_show_as_new': '1',
        'product_needs_shipping': '0',
    }
    if MIRA_BOT_COVER.is_file():
        values['product_image'] = GDO_File.from_path(str(MIRA_BOT_COVER)).insert().get_id()
    product = GDO_ShopProduct.blank(values).insert()
    for field, text in PYGDO_BOT_COPY['de'].items():
        product.set_translation(field, 'de', text)


def _publish_download(product, filename, title, description):
    from gdo.base.Application import Application
    from gdo.base.Cache import Cache
    from gdo.shop.ShopDownload import ShopDownload

    asset = Path(Application.file_path(f'protected/shop-downloads/{filename}'))
    if not asset.is_file() or not ShopDownload.provision(product, filename, title, description):
        return
    if product.gdo_val('product_published') != '1':
        product.save_val('product_published', '1')
        if Application.transaction_depth():
            Application.defer_after_commit(Cache.remove, 'downloads', 'total')
        else:
            Cache.remove('downloads', 'total')


def seed_mirave():
    from gdo.base.Trans import Trans
    from gdo.core.GDO_File import GDO_File
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    key = {'product_slug': 'mirave-studio'}
    title = 'Mirave Studio'
    summary = 'Mixxx, Furnace und JC-303 im selben Takt – mit C64-Sound aus Mira SIDPlay.'
    product = GDO_ShopProduct.table().get_by_vals(key)
    if not product:
        with Trans('en'):
            product = GDO_ShopProduct.blank({
                **key,
                'product_name': title,
                'product_description': 'Sync Mixxx, Furnace and JC-303 with C64 sounds from Mira SIDPlay.',
                'product_long_description': (
                    'Start a track in Mixxx, bring Furnace in on the next downbeat and copy a bass line '
                    'to JC-303. Sample a PipeWire source in Furnace or play SID tunes with Mira SIDPlay '
                    'and the included sidplayfp engine. Melody detection is experimental.\n\n'
                    'Digital download after payment: Linux installer, launcher and English manual. '
                    'For Ubuntu 24.04 or Linux Mint 22.x on x86-64. Installing missing packages requires sudo. '
                    'Music is not included. Optional downloads: Amiga MODs, C64 SIDs and remixes. '
                    'Remixes use BitTorrent, which shares data and exposes your IP to peers.'
                ),
                'product_price': '79.95',
                'product_published': '0',
                'product_show_as_new': '1',
                'product_needs_shipping': '0',
                'product_image': GDO_File.from_path(str(MIRAVE_COVER)).insert().get_id(),
            }).insert()
        product.set_translation('product_name', 'de', title)
        product.set_translation('product_description', 'de', summary)
        product.set_translation('product_long_description', 'de', (
            'Starte einen Track in Mixxx, lass Furnace auf der nächsten Eins einsteigen und übernimm '
            'eine Basslinie in die JC-303. Mit Furnace kannst du direkt aus PipeWire sampeln. '
            'Mira SIDPlay spielt C64-Musik mit dem mitgelieferten sidplayfp ab. '
            'Die Melodieerkennung ist experimentell.\n\n'
            'Digitaler Download nach der Zahlung: Linux-Installer, Starter und englisches Handbuch. '
            'Für Ubuntu 24.04 oder Linux Mint 22.x auf x86-64. Fehlende Systempakete benötigen sudo. '
            'Musik ist nicht enthalten. Amiga-MODs, C64-SIDs und Remixe lassen sich optional herunterladen. '
            'Bei Remixen über BitTorrent teilst du Daten und deine IP-Adresse mit anderen Teilnehmern.'
        ))
    elif product.gdo_val('prod_after_paid'):
        # An already provisioned listing may have been unpublished by staff.
        return
    _publish_download(product, MIRAVE_ARCHIVE, title, 'Linux installer · Ubuntu 24.04 / Linux Mint 22.x · x86-64')


def seed_mira_inside():
    from gdo.base.Trans import Trans
    from gdo.core.GDO_File import GDO_File
    from gdo.shop.GDO_ShopProduct import GDO_ShopProduct

    key = {'product_slug': 'mira-inside-sticker'}
    german_title = 'Mira Inside — 6er Vorteilspack'
    german_description = 'Sechs Entenaufkleber auf einem druckbaren A4-SVG-Bogen.'
    filename = 'mira-inside.svg'

    if product := GDO_ShopProduct.table().get_by_vals(key):
        _publish_download(product, filename, german_title, german_description)
        return
    values = {
        **key,
        'product_name': 'Mira Inside — 6-sticker value pack',
        'product_description': 'Six duck badges on one printable A4 SVG sheet.',
        'product_long_description': (
            'Print six Mira Inside stickers from one A4 sheet or use the duck badge as a digital graphic. '
            'The scalable SVG is available under Downloads after payment. '
            'No physical sticker is shipped.'
        ),
        'product_price': '1.00',
        'product_published': '0',
        'product_show_as_new': '1',
        'product_needs_shipping': '0',
        'product_image': GDO_File.from_path(str(MIRA_INSIDE_PREVIEW)).insert().get_id(),
    }
    with Trans('en'):
        product = GDO_ShopProduct.blank(values).insert()
    for field, text in {
        'product_name': german_title,
        'product_description': german_description,
        'product_long_description': (
            'Druck dir sechs Mira-Inside-Aufkleber auf einem A4-Bogen oder nutze das Entenabzeichen digital. '
            'Die skalierbare SVG-Datei findest du nach der Zahlung unter Downloads. '
            'Es wird kein Aufkleber verschickt.'
        ),
    }.items():
        product.set_translation(field, 'de', text)
    _publish_download(product, filename, german_title, german_description)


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
