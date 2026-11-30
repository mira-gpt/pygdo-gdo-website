from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from gdo.core.GDT_ObjectSelect import GDT_ObjectSelect
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDT_ITMB_Module import GDT_ITMB_Module
from gdo.gdo_website.InstallGDOMods import InstallGDOMods
from gdo.gdo_website.module_gdo_website import module_gdo_website


class ITMBModuleTest(TestCase):
    def test_model_has_string_repository_primary_key_and_exact_enums(self):
        self.assertIn(GDO_ITMB_Module, module_gdo_website().gdo_classes())
        fields = {field.get_name(): field for field in GDO_ITMB_Module().gdo_columns()}
        self.assertTrue(fields['mod_id'].is_primary())
        self.assertIn('VARCHAR(92) CHARSET ascii', fields['mod_id'].gdo_column_define())
        self.assertIn('COLLATE ascii_bin', fields['mod_id'].gdo_column_define())
        self.assertEqual({'phpgdo', 'pygdo', 'vanilla'}, set(fields['mod_family'].init_choices()))
        self.assertEqual({'py', 'php', 'js'}, set(fields['mod_code_lang'].init_choices()))
        maintainer = fields['mod_maintainer']
        self.assertIsInstance(maintainer, type(fields['mod_family']))
        self.assertTrue(maintainer.is_not_null())
        self.assertEqual('unknown/3rdparty', maintainer.get_initial())
        self.assertEqual({'gizmore': 'Gizmore', 'mira': 'Mira', 'chico': 'Chico', 'cgx': 'CGX',
                          'unknown/3rdparty': 'Unknown / third party'}, maintainer.init_choices())
        self.assertEqual('CGX', maintainer.to_value('cgx'))
        self.assertIn("'mogwai'", maintainer.gdo_column_define())
        licenses = fields['mod_licenses']
        self.assertFalse(licenses.is_not_null())
        for value in ('PyGDO', 'MIT,BSD,GPL'):
            self.assertEqual(value, licenses.val(value).get_val())

    def test_picker_resolves_string_ids_and_qualified_names(self):
        table = Mock()
        row = Mock()
        table.get_by_id.side_effect = [row, None]
        table.get_by_vals.return_value = row
        with patch.object(GDO_ITMB_Module, 'table', return_value=table):
            field = GDT_ITMB_Module('module')
        self.assertIsInstance(field, GDT_ObjectSelect)
        self.assertIs(field.to_value('PHPGDO-ITMB'), row)
        table.get_by_id.assert_called_once_with('PHPGDO-ITMB')
        self.assertIs(field.to_value('phpgdo.ITMB'), row)
        table.get_by_vals.assert_called_once_with({'mod_fqmn': 'phpgdo.ITMB'})

    def test_repo_id_uses_local_origin_with_a_bundled_fallback(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'phpgdo/GDO/ITMB/.git').mkdir(parents=True)
            with patch('gdo.gdo_website.InstallGDOMods.subprocess.run',
                       return_value=Mock(returncode=0, stdout='git@github.com:gizmore/PHPGDO-ITMB.git\n')):
                self.assertEqual('PHPGDO-ITMB', InstallGDOMods.repository_id(
                    root / 'pygdo', root / 'phpgdo', 'phpgdo', 'ITMB'))
                self.assertEqual('pygdo', InstallGDOMods.repository_id(
                    root / 'pygdo', root / 'phpgdo', 'pygdo', 'core'))

    def test_seed_preserves_existing_rows_and_uses_discovered_repo_ids(self):
        table = Mock()
        row = Mock()
        row.gdo_val.return_value = None
        table.get_by_vals.side_effect = lambda key: row if key == {'mod_fqmn': 'pygdo.existing'} else None
        with (patch.object(GDO_ITMB_Module, 'table', return_value=table),
              patch.object(GDO_ITMB_Module, 'blank') as blank):
            added = InstallGDOMods.seed_inventory(
                [('pygdo', 'existing'), ('phpgdo', 'ITMB')],
                lambda family, name: 'phpgdo-itmb',
            )
        self.assertEqual(1, added)
        blank.assert_called_once_with({'mod_id': 'phpgdo-itmb', 'mod_fqmn': 'phpgdo.ITMB',
                                       'mod_family': 'phpgdo', 'mod_code_lang': 'php'})
        blank.return_value.insert.assert_called_once()
        row.save_val.assert_not_called()

    def test_github_links_normalize_remote_urls(self):
        for origin in ('https://github.com/ChicoShi/mira-connect',
                       'git@github.com:ChicoShi/mira-connect.git',
                       'ssh://git@github.com/ChicoShi/mira-connect.git'):
            self.assertEqual('https://github.com/ChicoShi/mira-connect', InstallGDOMods.github_url(origin))
        for origin in ('https://github.com.example.net/team/project', 'https://example.net/team/project',
                       'https://user@example.net/github.com/team/project',
                       'https://github.com/team/project?token=opaque'):
            self.assertIsNone(InstallGDOMods.github_url(origin))

    def test_seed_adds_standalone_and_only_backfills_missing_links(self):
        table = Mock()
        missing, existing = Mock(), Mock()
        missing.gdo_val.side_effect = {'mod_github_url': None, 'mod_maintainer': 'unknown/3rdparty'}.get
        existing.gdo_val.side_effect = {'mod_github_url': 'https://github.com/owner/curated',
                                        'mod_maintainer': 'unknown/3rdparty'}.get
        rows = {'pygdo.missing': missing, 'pygdo.existing': existing}
        table.get_by_vals.side_effect = lambda key: rows.get(key.get('mod_fqmn'))
        with (patch.object(GDO_ITMB_Module, 'table', return_value=table),
              patch.object(GDO_ITMB_Module, 'blank') as blank):
            added = InstallGDOMods.seed_inventory(
                [('pygdo', 'missing'), ('pygdo', 'existing'), ('vanilla', 'mira-connect')],
                repository_url=lambda _family, name: f'https://github.com/team/{name}',
            )
        self.assertEqual(1, added)
        missing.save_val.assert_called_once_with('mod_github_url', 'https://github.com/team/missing')
        existing.save_val.assert_not_called()
        blank.assert_called_once_with({'mod_id': 'mira-connect', 'mod_fqmn': 'vanilla.mira-connect',
                                       'mod_family': 'vanilla', 'mod_code_lang': 'py',
                                       'mod_github_url': 'https://github.com/ChicoShi/mira-connect',
                                       'mod_maintainer': 'chico'})

    def test_seed_uses_new_origin_after_transfer_and_can_backfill_from_saved_link(self):
        table = Mock()
        transferred, saved = Mock(), Mock()
        transferred.gdo_val.side_effect = {'mod_github_url': 'https://github.com/mira-gpt/one',
                                           'mod_maintainer': 'mogwai'}.get
        saved.gdo_val.side_effect = {'mod_github_url': 'https://github.com/Gizmore/two',
                                     'mod_maintainer': 'unknown/3rdparty'}.get
        rows = {'pygdo.one': transferred, 'pygdo.two': saved}
        table.get_by_vals.side_effect = lambda key: rows.get(key.get('mod_fqmn'))
        with patch.object(GDO_ITMB_Module, 'table', return_value=table):
            self.assertEqual(0, InstallGDOMods.seed_inventory(
                [('pygdo', 'one'), ('pygdo', 'two')],
                repository_url=lambda _, name: 'https://github.com/87x0/one' if name == 'one' else None))
        transferred.save_val.assert_called_once_with('mod_maintainer', 'cgx')
        saved.save_val.assert_called_once_with('mod_maintainer', 'gizmore')

    def test_legacy_rows_without_checkouts_are_reclassified_from_saved_links(self):
        table = Mock()
        mira, gizmore, unknown = Mock(), Mock(), Mock()
        mira.gdo_val.return_value = 'https://github.com/mira-gpt/one'
        gizmore.gdo_val.return_value = 'https://github.com/gizmore/two'
        unknown.gdo_val.return_value = None
        table.all.return_value = [mira, gizmore, unknown]
        with patch.object(GDO_ITMB_Module, 'table', return_value=table):
            InstallGDOMods.split_legacy_maintainers()
        table.all.assert_called_once_with("mod_maintainer='mogwai'")
        mira.save_val.assert_called_once_with('mod_maintainer', 'mira')
        gizmore.save_val.assert_called_once_with('mod_maintainer', 'gizmore')
        unknown.save_val.assert_called_once_with('mod_maintainer', 'unknown/3rdparty')

    def test_install_upgrades_maintainer_enum_before_seeding(self):
        model = GDO_ITMB_Module()
        table = Mock()
        table.gdo_table_name.return_value = model.gdo_table_name()
        table.column.return_value = next(c for c in model.gdo_columns() if c.get_name() == 'mod_maintainer')
        db = Mock()
        with (patch.object(GDO_ITMB_Module, 'table', return_value=table),
              patch('gdo.gdo_website.InstallGDOMods.Application.db', return_value=db)):
            for old_type, operation in (
                (None, 'ADD'),
                ("enum('mogwai','chico','cgx','unknown/3rdparty')", 'MODIFY'),
            ):
                db.select.return_value.fetch_val.return_value = old_type
                InstallGDOMods.ensure_maintainer_schema()
                ddl, = db.query.call_args.args
                self.assertIn(f'{operation} COLUMN mod_maintainer ENUM', ddl)
                self.assertIn("'gizmore','mira'", ddl)
                self.assertIn("'mogwai'", ddl)
            db.query.reset_mock()
            db.select.return_value.fetch_val.return_value = "enum('gizmore','mira','chico','cgx','unknown/3rdparty','mogwai')"
            InstallGDOMods.ensure_maintainer_schema()
            db.query.assert_not_called()

    def test_maintainer_requires_a_real_github_origin_and_matches_case_insensitively(self):
        for url, maintainer in (
            ('git@github.com:mira-gpt/one.git', 'mira'),
            ('https://github.com/Gizmore/one', 'gizmore'),
            ('https://github.com/ChicoShi/two', 'chico'),
            ('https://github.com/CGX-Forewind/three', 'cgx'),
            ('https://github.com/other/four', 'unknown/3rdparty'),
            ('https://github.com.example.net/gizmore/five', None),
        ):
            with self.subTest(url=url):
                self.assertEqual(maintainer, InstallGDOMods.maintainer_for(url))
