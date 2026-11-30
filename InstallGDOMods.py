import re
import subprocess
from pathlib import Path

from gdo.base.Application import Application
from gdo.gdo_website.GDO_GDOMod import GDO_GDOMod
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module, GDT_ITMB_Maintainer


class InstallGDOMods:
    """Seed missing local modules without changing any existing prices."""

    PLACEHOLDER_PRICES = {
        'gdomod_monthly_price': '1.99',
        'gdomod_yearly_price': '19.99',
        'gdomod_lifetime_price': '99.99',
    }
    STANDALONE = {
        'mira-connect': ('py', 'https://github.com/ChicoShi/mira-connect'),
    }
    OWNER_MAINTAINERS = {
        'gizmore': 'gizmore', 'mira-gpt': 'mira',
        'chicoshi': 'chico',
        '87x0': 'cgx', 'cgx-forewind': 'cgx',
    }

    @staticmethod
    def discover(pygdo_root, phpgdo_root):
        found = set()
        roots = (('pygdo', Path(pygdo_root) / 'gdo', 'module_', '.py'),
                 ('phpgdo', Path(phpgdo_root) / 'GDO', 'Module_', '.php'))
        for framework, root, prefix, suffix in roots:
            if not root.is_dir():
                continue
            for directory in root.iterdir():
                if not directory.is_dir():
                    continue
                name = directory.name
                if not name.isascii() or len(name) > 96:
                    continue
                # PHP also has provider repositories such as phpgdo-mysql
                # containing Module_DBMS.php; keep their directory identity.
                entry = directory / (prefix + name + suffix)
                if entry.is_file() or (framework == 'phpgdo' and
                                       any(p.is_file() for p in directory.glob('Module_*.php'))):
                    found.add((framework, name))
        return sorted(found)

    @classmethod
    def now(cls):
        root = Path(Application.file_path()).resolve()
        # A missing sibling PHP checkout is valid; no absent catalog entries are invented.
        php = root.parent / 'phpgdo'
        modules = cls.discover(root, php)
        cls.ensure_maintainer_schema()
        cls.seed_local_inventory(root, php, modules)
        return cls.seed(modules)

    @staticmethod
    def ensure_maintainer_schema():
        # The module install hook runs before gdoadm's generic table migration.
        db = Application.db()
        table = GDO_ITMB_Module.table()
        name = table.gdo_table_name()
        column = table.column('mod_maintainer')
        current = db.select(
            'SELECT COLUMN_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE()'
            f" AND TABLE_NAME='{name}' AND COLUMN_NAME='mod_maintainer'", False,
        ).fetch_val()
        if current is None:
            db.query(f'ALTER TABLE {name} ADD COLUMN {column.gdo_column_define()}')
        else:
            # Preserve the legacy entry; the backfill will replace its values.
            old_choices = re.findall(r"'([^']*)'", current)
            expected = set(column.init_choices()) | {GDT_ITMB_Maintainer.LEGACY}
            if not current.startswith('enum(') or not set(old_choices) <= expected:
                raise RuntimeError('Unexpected ITMB maintainer column; refusing to change its values')
            if set(old_choices) != expected:
                db.query(f'ALTER TABLE {name} MODIFY COLUMN {column.gdo_column_define()}')

    @classmethod
    def seed_local_inventory(cls, root, php, modules):
        origins = {(family, name): cls.repository_origin(root, php, family, name) for family, name in modules}
        added = cls.seed_inventory(
            [*modules, *(('vanilla', name) for name in cls.STANDALONE)],
            lambda family, name: cls.repository_name(origins.get((family, name))) or cls.fallback_id(family, name),
            lambda family, name: cls.github_url(origins.get((family, name))),
        )
        cls.split_legacy_maintainers()
        return added

    @classmethod
    def split_legacy_maintainers(cls):
        # Remaining legacy rows were not found in the local checkout scan.
        for row in GDO_ITMB_Module.table().all('mod_maintainer=' +
                                               GDO_ITMB_Module.quote(GDT_ITMB_Maintainer.LEGACY)):
            row.save_val('mod_maintainer', cls.maintainer_for(row.gdo_val('mod_github_url'))
                         or GDO_ITMB_Module.UNKNOWN_MAINTAINER)

    @staticmethod
    def fallback_id(family, name):
        return family if name.lower() == 'core' else f'{family}-{name.lower().replace("_", "-")}'[:92]

    @classmethod
    def repository_id(cls, pygdo_root, phpgdo_root, family, name):
        return cls.repository_name(cls.repository_origin(pygdo_root, phpgdo_root, family, name)) or cls.fallback_id(family, name)

    @staticmethod
    def repository_origin(pygdo_root, phpgdo_root, family, name):
        root, modules_dir = (pygdo_root, 'gdo') if family == 'pygdo' else (phpgdo_root, 'GDO')
        directory = Path(root) if name.lower() == 'core' else Path(root) / modules_dir / name
        if (directory / '.git').exists():
            try:
                result = subprocess.run(
                    ['git', '-c', f'safe.directory={directory.resolve()}', '-C', str(directory),
                     'config', '--local', '--get', 'remote.origin.url'],
                    capture_output=True, text=True, check=False, timeout=2,
                )
                if result.returncode == 0:
                    return result.stdout.strip()
            except (OSError, subprocess.TimeoutExpired):
                pass
        return None

    @staticmethod
    def repository_name(origin):
        if origin:
            repo = origin.rstrip('/').rsplit('/', 1)[-1].removesuffix('.git')
            if re.fullmatch(r'[A-Za-z0-9_.-]{1,92}', repo):
                return repo
        return None

    @staticmethod
    def github_url(origin):
        if not isinstance(origin, str) or not origin:
            return None
        match = re.fullmatch(
            r'(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)'
            r'([A-Za-z0-9-]{1,39})/([A-Za-z0-9_.-]{1,100})/?',
            origin, re.IGNORECASE,
        )
        if match:
            owner, repo = match.groups()
            repo = repo.removesuffix('.git')
            if repo not in ('', '.', '..'):
                return f'https://github.com/{owner}/{repo}'
        return None

    @classmethod
    def maintainer_for(cls, url):
        if canonical := cls.github_url(url):
            owner = canonical.split('/')[3].casefold()
            return cls.OWNER_MAINTAINERS.get(owner, GDO_ITMB_Module.UNKNOWN_MAINTAINER)
        return None

    @classmethod
    def seed_inventory(cls, modules, repository_id=None, repository_url=None):
        table = GDO_ITMB_Module.table()
        languages = {'phpgdo': 'php', 'pygdo': 'py'}
        added = 0
        for family, name in modules:
            if family == 'vanilla' and name in cls.STANDALONE:
                lang, url = cls.STANDALONE[name]
                repo = name
            elif family in languages and re.fullmatch(r'[A-Za-z0-9_-]{1,96}', name):
                lang = languages[family]
                url = repository_url(family, name) if repository_url else None
                repo = (repository_id or cls.fallback_id)(family, name)
            else:
                continue
            fqmn = f'{family}.{name}'
            existing = table.get_by_vals({'mod_fqmn': fqmn})
            if existing is None:
                if family != 'vanilla' and table.get_by_vals({'mod_id': repo}) is not None:
                    repo = cls.fallback_id(family, name)
                if table.get_by_vals({'mod_id': repo}) is not None:
                    raise ValueError(f'Conflicting ITMB repository ID for {fqmn}: {repo}')
                values = {'mod_id': repo, 'mod_fqmn': fqmn, 'mod_family': family, 'mod_code_lang': lang}
                if url:
                    values['mod_github_url'] = url
                if maintainer := cls.maintainer_for(url):
                    values['mod_maintainer'] = maintainer
                GDO_ITMB_Module.blank(values).insert()
                added += 1
            else:
                saved_url = existing.gdo_val('mod_github_url')
                if url and not saved_url:
                    existing.save_val('mod_github_url', url)
                # Prefer the current origin so a repository transfer is reflected
                # after updating the checkout, even if the catalog link was curated.
                maintainer = cls.maintainer_for(url) or cls.maintainer_for(saved_url)
                if maintainer and maintainer != existing.gdo_val('mod_maintainer'):
                    existing.save_val('mod_maintainer', maintainer)
        return added

    @classmethod
    def seed(cls, modules):
        table = GDO_GDOMod.table()
        added = 0
        for framework, name in modules:
            key = {'gdomod_framework': framework, 'gdomod_name': name}
            if not table.get_by_vals(key):
                GDO_GDOMod.blank({**key, **cls.PLACEHOLDER_PRICES}).insert()
                added += 1
        return added
