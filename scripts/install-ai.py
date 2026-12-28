#!/usr/bin/env python3
"""Local AI configuration installer. Requires Python 3.11+, no pip packages.

Managed files replace installed files with private backups. Codex excludes
verified shared skill copies. Native environment references stay intact.
No login, dependency bootstrap, shell setup, or binary install.
"""
import argparse
import datetime
import errno
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import TextIO
from urllib.parse import urlsplit

if sys.version_info < (3, 11):
    sys.exit('install-ai: Python 3.11+ required; use make PYTHON=python3.11')
import tomllib

ROOT = Path(__file__).resolve().parents[1]


class Progress:
    """Track conservative destination outcomes, not a rollback transaction."""

    phase: str = 'preparing sources'
    started: bool = False
    destination_preflight: bool = False
    files: int = 0
    plugins: int = 0
    bundles: int = 0


PROGRESS = Progress()


def say(message: str, output: TextIO | None = None) -> None:
    """Emit flushed, plain ASCII progress without terminal control characters."""
    text = ''.join(char if ' ' <= char <= '~' else ascii(char)[1:-1]
                   for char in message)
    print(text, file=output, flush=True)


def display_path(path: str | Path) -> str:
    """Hide implementation-only staging names from diagnostics."""
    parts = Path(path).parts
    if any(part.startswith(('.ai-', '.render-agent-')) for part in parts):
        return 'agent/file staging'
    return str(path)


def io_error(error: OSError, path: str | Path | None = None) -> str:
    """Describe filesystem failures without platform exception text."""
    category = {errno.ENOENT: 'not found', errno.EACCES: 'permission denied',
                errno.EPERM: 'operation not permitted', errno.ENOTDIR: 'not a directory',
                errno.EISDIR: 'is a directory', errno.ENOSPC: 'no space left',
                errno.EROFS: 'read-only filesystem', errno.EEXIST: 'already exists',
                errno.ELOOP: 'symlink loop'}.get(error.errno or 0, 'I/O failure')
    location = path or error.filename
    return f'{category}: {display_path(location)}' if location else category


def parse_json(text: str, context: str) -> dict:
    """Decode JSON with only numeric error locations exposed."""
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f'{context}: invalid JSON at line {error.lineno}, column {error.colno}') from None
    if not isinstance(value, dict):
        raise ValueError(f'{context}: expected a JSON object')
    return value


def operation(argv: list[str]) -> str:
    """Map installer-owned commands to safe operations, never entire argv."""
    if argv[0] == 'opencode':
        return 'checking OpenCode V2 version'
    if argv[0] == 'codex':
        if argv[-1] == '--help':
            return 'checking Codex plugin CLI capabilities'
        if argv[1:4] == ['plugin', 'marketplace', 'list']:
            return 'listing marketplaces'
        if argv[1:4] == ['plugin', 'marketplace', 'add']:
            return 'registering local marketplace'
        if argv[1:3] == ['plugin', 'add'] and re.fullmatch(r'[a-z0-9-]+@[a-z0-9-]+', argv[-1]):
            return f'installing {argv[-1]}'
        if argv[1:3] == ['plugin', 'remove']:
            return 'removing retired managed plugin'
        return 'listing plugins'
    if argv[0] == 'skills':
        if argv[1] == 'remove':
            return 'removing retired managed skill'
        return PROGRESS.phase if PROGRESS.phase.startswith('installing skills bundle ') else 'installing skills'
    return 'checking/rendering agents from ai/codex/agents'


def check_github_token(config, environment):
    for table in ('mcp', 'mcp_servers'):
        servers = config.get(table, {})
        if table == 'mcp':
            servers = servers.get('servers', servers)
        github = servers.get('github', {})
        if (not isinstance(github, dict) or github.get('enabled') is False
                or github.get('disabled') is True):
            continue
        header = github.get('headers', {}).get('Authorization', '')
        required = (github.get('bearer_token_env_var') == 'GITHUB_MCP_TOKEN' or
                    ('Bearer' in header and '{env:GITHUB_MCP_TOKEN}' in header))
        if required and not environment.get('GITHUB_MCP_TOKEN', '').strip():
            raise ValueError('GITHUB_MCP_TOKEN is required for enabled GitHub MCP; export it securely before installing (value is never printed or copied)')


def toml_value(value):
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).replace('\x7f', '\\u007f')
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (int, float)):
        return str(value).lower()
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
        return value.isoformat()
    if isinstance(value, list):
        return '[' + ', '.join(toml_value(v) for v in value) + ']'
    if isinstance(value, dict):
        return '{ ' + ', '.join(f'{toml_value(k)} = {toml_value(v)}' for k, v in value.items()) + ' }'
    raise ValueError('unsupported TOML value')


def toml_dump(value):
    lines = []
    def table(data, path):
        if path:
            lines.append('[' + '.'.join(toml_value(k) for k in path) + ']')
        for key, val in data.items():
            if not isinstance(val, dict):
                lines.append(f'{toml_value(key)} = {toml_value(val)}')
        for key, val in data.items():
            if isinstance(val, dict):
                table(val, [*path, key])
    table(value, [])
    text = '\n'.join(lines) + '\n'
    tomllib.loads(text)
    return text


def write_managed(path, content):
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ValueError(f'managed file is a symlink: {path}; resolve manually')
    previous = path.read_bytes() if path.exists() else None
    if previous == content:
        if path.suffix in ('.toml', '.json') and path.stat().st_mode & 0o077:
            path.chmod(0o600)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if previous is not None:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        backup = path.with_name(path.name + '.backup.' + stamp)
        with os.fdopen(os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'wb') as stream:
            stream.write(previous)
            stream.flush()
            os.fsync(stream.fileno())
    # Same-directory atomic replacement, private permissions even for new files.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.ai-', delete=False) as stream:
        stage = Path(stream.name)
        try:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
            stage.replace(path)
        finally:
            stage.unlink(missing_ok=True)


def with_native_backup(path, operation):
    """Retain pre-command config if the native CLI changes it, even on failure."""
    before = path.read_bytes() if path.exists() else None
    try:
        return operation()
    finally:
        after = path.read_bytes() if path.exists() else None
        if before is not None and before != after:
            stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            write_managed(path.with_name(path.name + '.backup.' + stamp), before)


def local_plugins(root, manifest):
    name = manifest['name']
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', name):
        raise ValueError('invalid marketplace name')
    result, names, skills = [], set(), set()
    for entry in manifest['plugins']:
        source = entry['source']
        if source.get('source') != 'local':
            raise ValueError('only checkout-local plugin sources are allowed')
        path = (root / source['path']).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError('plugin source escapes checkout')
        plugin = load_config(path / '.codex-plugin/plugin.json')
        plugin_name = plugin['name']
        if plugin_name != entry['name'] or plugin_name in names:
            raise ValueError('plugin identifiers mismatch or duplicate')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', plugin_name):
            raise ValueError('invalid plugin name')
        if entry.get('policy', {}).get('authentication') != 'ON_USE':
            raise ValueError('plugins must not request install-time authentication')
        if plugin.get('skills') != './skills/':
            raise ValueError('plugin skills must be local ./skills/')
        found = list((path / 'skills').glob('*/SKILL.md'))
        if not found:
            raise ValueError(f'no local skills for {plugin_name}')
        for file in path.rglob('*'):
            if file.is_symlink():
                raise ValueError(f'plugin symlinks are not copy-safe: {file}')
        for file in found:
            frontmatter = re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)', file.read_text(), re.DOTALL)
            if not frontmatter:
                raise ValueError(f'missing skill frontmatter: {file.parent.name}')
            names_in_header = re.findall(r'^name:\s*[\"\']?([a-z0-9-]+)[\"\']?\s*$', frontmatter[1], re.MULTILINE)
            if names_in_header != [file.parent.name]:
                raise ValueError(f'skill name must match local directory: {file.parent.name}')
            if file.parent.name in skills:
                raise ValueError(f'duplicate skill: {file.parent.name}')
            skills.add(file.parent.name)
        names.add(plugin_name)
        result.append((plugin_name, path))
    return result


def run(argv):
    env = dict(os.environ, DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
    # Installer-only values are unnecessary for native CLI and renderer calls.
    env = {key: value for key, value in env.items() if not key.startswith('DOTFILES_')}
    label = operation(argv)
    try:
        result = subprocess.run(argv, cwd=ROOT, env=env, capture_output=True,
                                text=True, errors='replace')
    except OSError as error:
        raise ValueError(f'{label}: {io_error(error)}') from None
    if result.returncode:
        # Avoid echoing harness errors which may contain credential values.
        raise ValueError(f'{label}: exit status {result.returncode}; inspect configuration locally')
    return result.stdout


def check_codex_cli():
    """Require the plugin interface we use, independently of release numbers."""
    commands = (
        (['plugin', 'marketplace', 'list'], ['--json']),
        (['plugin', 'marketplace', 'add'], []),
        (['plugin', 'list'], ['--marketplace', '--json', '--available']),
        (['plugin', 'add'], []),
        (['plugin', 'remove'], []),
    )
    for command, options in commands:
        label = 'codex ' + ' '.join(command)
        try:
            help_text = run(['codex', *command, '--help'])
        except ValueError as error:
            raise ValueError(f'cannot check required command {label}: {error}') from None
        for option in options:
            if not re.search(r'(?<![\w-])' + re.escape(option) + r'(?![\w-])', help_text):
                raise ValueError(f'Codex CLI lacks required option {option} for {label}; '
                                 'update Codex explicitly before installing')


def check_registration(root, name, listing):
    matches = [row for row in listing['marketplaces'] if row['name'] == name]
    for row in matches:
        source = row.get('marketplaceSource')
        if Path(row['root']).resolve() != root.resolve() or (source and (
                source.get('sourceType') != 'local' or Path(source.get('source', '')).resolve() != root.resolve())):
            raise ValueError(f'marketplace {name} source clash; inspect codex plugin marketplace list and remove/re-register manually')
    if len(matches) > 1:
        raise ValueError(f'duplicate marketplace {name}; resolve registrations manually')


def render_agents(staging, execute=run, output=None, *, harness='opencode'):
    """Expose the renderer's actual counts, never inferred availability."""
    summary = parse_json(execute([sys.executable, str(ROOT / 'scripts/render-agents.py'),
                                 '--harness', harness, '--output', str(staging)]),
                         f'renderer CLI JSON for {harness}')
    if summary.get('harness') != harness or any(
            type(summary.get(key)) is not int or summary[key] < 0
            for key in ('sources', 'rendered', 'written')):
        raise ValueError(f'invalid renderer CLI JSON counts for {harness}')
    say(f"Prepared {harness} agents: {summary['sources']} sources, "
        f"{summary['rendered']} rendered, {summary['written']} staged.", output)
    return summary


def check_prompt_conflicts(old, source):
    permissions = source.get('permission', {})
    if 'permissions' in source:
        permissions = {rule['action']: rule['effect'] for rule in source['permissions']
                       if rule['resource'] == '*'}
    guarded = {key[:-1]: value for key, value in permissions.items()
               if key.endswith('_*') and value in ('ask', 'deny')}
    reads = {key for key, value in permissions.items()
             if value == 'allow' and not re.search(r'[*?\[]', key)}
    def overlaps(pattern, prefix):
        literal = re.split(r'[*?\[]', pattern, maxsplit=1)[0]
        return literal.startswith(prefix) or prefix.startswith(literal)
    def permits(value, default):
        if isinstance(value, dict):
            return any(permits(v, default) for v in value.values())
        return value == 'allow' or value is True or (default == 'deny' and value == 'ask')
    def check_permission(value):
        if isinstance(value, list):
            # Inspect each ordered rule without collapsing duplicate actions or
            # resource exceptions. Any broader grant still needs reconciliation.
            for rule in value:
                if (not isinstance(rule, dict)
                        or not all(isinstance(rule.get(key), str)
                                   for key in ('action', 'resource', 'effect'))
                        or rule['effect'] not in ('allow', 'ask', 'deny')):
                    return True
                action, effect = rule['action'], rule['effect']
                if any(action not in reads and overlaps(action, prefix) and permits(effect, default)
                       for prefix, default in guarded.items()):
                    return True
            # Retain detection of a custom deny that masks expected read exceptions.
            for prefix, default in guarded.items():
                if default != 'deny':
                    continue
                for index, rule in enumerate(value):
                    if rule == {'action': prefix + '*', 'resource': '*', 'effect': 'deny'}:
                        after = value[index + 1:]
                        if any(not any(r == {'action': name, 'resource': '*', 'effect': 'allow'}
                                       for r in after) for name in reads if name.startswith(prefix)):
                            return True
            return False
        if isinstance(value, dict):
            # A bare/trailing namespace deny may be a deliberate custom block,
            # not our default-before-exceptions policy. Never guess its origin.
            order = list(value)
            for prefix, default in guarded.items():
                pattern = prefix + '*'
                if default == 'deny' and value.get(pattern) == 'deny':
                    if any(name not in value or order.index(name) < order.index(pattern)
                           for name in reads if name.startswith(prefix)):
                        return True
            return any(key not in reads and overlaps(key, prefix) and permits(action, default)
                       for key, action in value.items() for prefix, default in guarded.items())
        return any(permits(value, default) for default in guarded.values())
    conflict = check_permission(old.get('permission', {}))
    conflict |= check_permission(old.get('permissions', []))
    for agent in [*old.get('agent', {}).values(), *old.get('agents', {}).values()]:
        if isinstance(agent, dict):
            conflict |= check_permission(agent.get('permission', {}))
            conflict |= check_permission(agent.get('permissions', []))
            conflict |= check_permission(agent.get('tools', {}))
    for name, settings in source.get('mcp_servers', {}).items():
        if settings.get('default_tools_approval_mode') != 'prompt':
            continue
        existing = old.get('mcp_servers', {}).get(name, {})
        conflict |= existing.get('default_tools_approval_mode', 'prompt') != 'prompt'
        if 'enabled_tools' in settings and 'enabled_tools' in existing:
            conflict |= not set(existing['enabled_tools']) <= set(settings['enabled_tools'])
        for tool_name, tool in existing.get('tools', {}).items():
            if isinstance(tool, dict) and tool.get('enabled') is not False:
                # Codex disables tools with enabled=false, not approval_mode=deny.
                # Reject unsupported values rather than replacing a custom block.
                allowed = {'prompt'}
                if settings.get('tools', {}).get(tool_name, {}).get('approval_mode') == 'approve':
                    allowed.add('approve')
                conflict |= tool.get('approval_mode', 'prompt') not in allowed
    if conflict:
        raise ValueError('existing managed MCP prompt-rule conflict; reconcile OpenCode permission/agent overrides or Codex mcp_servers default_tools_approval_mode/tool approval_mode settings manually before installing. Values are not printed.')
    for profile in old.get('profiles', {}).values():
        if isinstance(profile, dict):
            check_prompt_conflicts(profile, source)


def check_plugins(root, name, plugins, execute=run):
    listing = parse_json(execute(['codex', 'plugin', 'marketplace', 'list', '--json']),
                         'CLI JSON while listing marketplaces')
    try:
        check_registration(root, name, listing)
    except (KeyError, TypeError, AttributeError):
        raise ValueError('invalid CLI JSON structure while listing marketplaces') from None
    current = parse_json(execute(['codex', 'plugin', 'list', '--marketplace', name, '--json', '--available']),
                         'CLI JSON while listing plugins')
    expected = {f'{p}@{name}': path.resolve() for p, path in plugins}
    try:
        for row in current['installed'] + current['available']:
            if row['pluginId'] in expected:
                source = row['source']
                if source.get('source') != 'local' or Path(source['path']).resolve() != expected[row['pluginId']]:
                    raise ValueError('installed plugin source clash; resolve manually before installing')
    except (KeyError, TypeError, AttributeError):
        raise ValueError('invalid CLI JSON structure while listing plugins') from None


def install_plugins(root, name, plugins, execute=run):
    check_plugins(root, name, plugins, execute)
    PROGRESS.phase = 'registering local marketplace'
    say(f'Registering local marketplace {name}: {root}')
    execute(['codex', 'plugin', 'marketplace', 'add', str(root)])
    say(f'Registered local marketplace {name}.')
    # Native add refreshes local cached content as well as enabling registration.
    for plugin, _ in plugins:
        PROGRESS.phase = f'installing {plugin}@{name}'
        say(f'Installing {plugin}@{name}...')
        execute(['codex', 'plugin', 'add', f'{plugin}@{name}'])
        PROGRESS.plugins += 1
        say(f'Installed plugin {plugin}@{name}.')


def install_skills(plugins, execute=run):
    for name, path in plugins:
        PROGRESS.phase = f'installing skills bundle {name}'
        say(f'Installing skills bundle {name}...')
        execute(['skills', 'add', str(path / 'skills'), '--agent', 'opencode', '--global', '--copy', '--yes'])
        PROGRESS.bundles += 1
        say(f'Installed skills bundle {name}.')


def check_skill_copies(plugins, target, *, desired=None):
    """Preflight both possible CLI copy destinations before replacing any files."""
    backups = []
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    backup_root = target / '.install-ai-backups' / stamp
    # Keep the existing private backup layout. Global OpenCode copies can
    # instead land in the shared root, even with a custom XDG_CONFIG_HOME.
    roots = [(target / 'skills', 'skills'), (Path.home() / '.agents/skills', 'shared-skills')]
    for _, plugin in plugins:
        for skill in (plugin / 'skills').glob('*/SKILL.md'):
            source = skill.parent
            for base, label in roots:
                destination = base / source.name
                # Check parents first. A file at a copy root makes its children
                # appear absent, even though the CLI cannot create them.
                for path in (*reversed(destination.parents), destination):
                    if path.is_symlink():
                        raise ValueError(f'skill destination uses a symlink: {path}; resolve manually')
                    if path.exists() and not path.is_dir():
                        raise ValueError(f'skill destination is not a directory: {path}')
                for old in destination.rglob('*'):
                    relative = old.relative_to(destination)
                    new = source / relative
                    key = relative.as_posix() + ('/' if old.is_dir() else '')
                    if (old.is_symlink() or not (old.is_dir() or old.is_file())
                            or not new.exists() or old.is_dir() != new.is_dir()
                            or (desired is not None and key not in desired[source.name])):
                        raise ValueError(f'skill copy would replace or remove an unmanaged asset: {old}; inspect the destination before installing')
                    if old.is_file():
                        content = old.read_bytes()
                        if content != new.read_bytes():
                            backups.append((backup_root / label / source.name / relative, content))
    return backups


def load_config(path):
    if not path.exists():
        return {}
    try:
        text = path.read_text()
        return (tomllib.loads(text) if path.suffix == '.toml'
                else parse_json(text, f'configuration {display_path(path)}'))
    except tomllib.TOMLDecodeError as error:
        # Python 3.11 includes config keys in some messages. Only use the
        # anchored parser-generated location suffix, never the message body.
        location = re.search(r'\(at (line [0-9]+, column [0-9]+|end of document)\)\Z', str(error))
        suffix = f' at {location[1]}' if location else ''
        raise ValueError(f'configuration {display_path(path)}: invalid TOML{suffix}') from None
    except UnicodeError:
        raise ValueError(f'configuration {display_path(path)}: invalid text encoding') from None
    except OSError as error:
        raise ValueError(f'reading configuration: {io_error(error, path)}') from None


PLACEHOLDER = re.compile(r'"\{\{(DOTFILES_[A-Z][A-Z0-9_]*)\}\}"')
HOMEASSISTANT_URL = 'DOTFILES_HOMEASSISTANT_MCP_URL'


def validate_homeassistant_url(value):
    try:
        url = urlsplit(value)
        valid = (url.scheme == 'https' and url.hostname and url.username is None
                 and url.path == '/api/mcp'
                 and not re.search(r'[\s\\?#<>{}"|^\x00-\x1f\x7f]', value)
                 and url.port != 0)
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f'{HOMEASSISTANT_URL} must be an HTTPS /api/mcp URL without credentials')


def render_config(source, environment, *, validate=False):
    """Render complete double-quoted string values and preserve surrounding bytes."""
    text = source.read_bytes().decode('utf-8')
    if source.name == 'config.toml':
        fragment = source.parent / 'optional/homeassistant.toml'
        if fragment.is_file() and (validate or environment.get(HOMEASSISTANT_URL)):
            if not validate:
                validate_homeassistant_url(environment[HOMEASSISTANT_URL])
            text += '\n' + fragment.read_bytes().decode('utf-8')
    parse = tomllib.loads if source.suffix == '.toml' else json.loads
    template = parse(text)
    if '{{DOTFILES_' not in text:
        return text.encode(), template

    # Count only parsed values. Reject markers in keys, comments or fragments
    # before looking up any private values.
    def value_markers(value):
        if isinstance(value, dict):
            for item in value.values():
                yield from value_markers(item)
        elif isinstance(value, list):
            for item in value:
                yield from value_markers(item)
        elif isinstance(value, str) and value.startswith('{{DOTFILES_'):
            yield value

    names = PLACEHOLDER.findall(text)
    markers = ['{{' + name + '}}' for name in names]
    if len(names) != text.count('{{DOTFILES_') or sorted(markers) != sorted(value_markers(template)):
        raise ValueError(f'{source.name}: expected a complete double-quoted DOTFILES placeholder value')

    def replace(match):
        name = match[1]
        value = 'validation' if validate else environment.get(name, '')
        if not value.strip():
            raise ValueError(f'{source.name}: export {name} before installation')
        # A TOML basic string is also a valid JSON string.
        return toml_value(value)

    rendered = PLACEHOLDER.sub(replace, text)
    try:
        return rendered.encode(), parse(rendered)
    except ValueError:
        raise ValueError(f'{source.name}: invalid rendered configuration') from None


def codex_skill_exclusions(content, paths):
    """Append path-only rules without rewriting source or native plugin settings."""
    paths = set(paths)
    if not paths:
        return content
    try:
        config = tomllib.loads(content.decode())
        existing = config.get('skills', {}).get('config', [])
        by_path = {rule['path']: rule.get('enabled') for rule in existing if 'path' in rule}
        extra = []
        for path in sorted(paths):
            if not path.is_absolute():
                raise ValueError('Codex skill exclusions require absolute paths')
            if str(path) in by_path:
                if by_path[str(path)] is not False:
                    raise ValueError('conflicting Codex skills.config path rule')
                continue
            extra.append(f'\n[[skills.config]]\npath = {toml_value(str(path))}\nenabled = false\n')
        result = content + ''.join(extra).encode()
        tomllib.loads(result.decode())
        return result
    except (tomllib.TOMLDecodeError, AttributeError, TypeError, UnicodeError):
        raise ValueError('invalid Codex skills.config; use [[skills.config]] tables') from None


def config_bytes(path, source, environment=None, base_config=None):
    content, managed = render_config(source, environment or {})
    if content != source.read_bytes() and path.resolve().is_relative_to(ROOT / 'ai'):
        raise ValueError('refusing to write private configuration into the AI source directory')
    old = load_config(path)
    if base_config is not None:
        check_prompt_conflicts(old, base_config)
    check_prompt_conflicts(old, managed)
    return content


def check_agent_sources(root):
    """Keep generated and native source names disjoint on every platform."""
    names = set()
    native = sorted((root / 'ai/opencode/agents').glob('*.md'))
    for file in [*sorted((root / 'ai/codex/agents').glob('*.toml')), *native]:
        if file.is_symlink() or any(parent.is_symlink() for parent in file.parents):
            raise ValueError(f'agent source uses a symlink: {file}')
        if not file.is_file():
            raise ValueError(f'not a regular agent source: {file}')
        name = file.stem.casefold()
        if name in names:
            raise ValueError(f'agent source filename collision: {file.name}')
        names.add(name)
    return native


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=['all', 'codex', 'opencode', 'validate'])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preview', action='store_true', help='show retirement plan without writes')
    mode.add_argument('--check-prerequisites', action='store_true',
                      help='check CLI prerequisites only; do not prepare sources or install')
    args = parser.parse_args()
    if args.check_prerequisites and args.target == 'validate':
        parser.error('--check-prerequisites requires an installation target')
    PROGRESS.phase = 'checking prerequisites'
    targets = ['codex', 'opencode'] if args.target in ('all', 'validate') else [args.target]
    if args.target != 'validate' and not args.preview:
        say('Checking installer prerequisites...')
        dependencies = (['codex'] if 'codex' in targets else []) + ['skills']
        if 'opencode' in targets:
            dependencies.append('opencode')
        for tool in dependencies:
            if not shutil.which(tool):
                raise ValueError(f'{tool} is required on PATH; install it explicitly (no network bootstrap)')
        if 'codex' in targets:
            check_codex_cli()
        if 'opencode' in targets:
            version = run(['opencode', '--version']).strip()
            match = re.fullmatch(r'(?:opencode\s+)?v?(\d+)\.\d+\.\d+(?:[-+][\w.-]+)?', version)
            if not match or int(match[1]) < 2:
                raise ValueError('OpenCode V2 (2.x or newer) is required; upgrade separately before installing native V2 configuration')
    if args.check_prerequisites:
        say('CLI prerequisites passed; no source/destination preparation or installation performed.')
        return
    PROGRESS.phase = 'preparing sources'
    native_agents = check_agent_sources(ROOT)
    manifest = load_config(ROOT / '.agents/plugins/marketplace.json')
    plugins = local_plugins(ROOT, manifest)
    common_instructions = ROOT / 'ai/AGENTS.md'
    if not common_instructions.is_file():
        raise ValueError('missing required source: ai/AGENTS.md')
    retirement = None
    skill_retirement = None
    plugin_retirement = None
    desired = {}
    home = Path.home()
    codex_home = Path(os.environ.get('CODEX_HOME', home / '.codex'))
    opencode_home = Path(os.environ.get('XDG_CONFIG_HOME', home / '.config')) / 'opencode'
    skill_target, other_home = ((opencode_home, codex_home) if 'opencode' in targets
                                else (codex_home, opencode_home))
    codex_config = codex_home / 'config.toml'
    exclusions = set()
    if args.target != 'validate':
        spec = importlib.util.spec_from_file_location('ai_retirement', ROOT / 'scripts/ai_retirement.py')
        assert spec and spec.loader
        retirement = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(retirement)
        if not skill_target.is_absolute():
            raise ValueError('CODEX_HOME and XDG_CONFIG_HOME must be absolute paths when set')
        desired = {p.parent.name: retirement.skill_copy_fingerprint(p.parent)
                   for _, source in plugins for p in (source / 'skills').glob('*/SKILL.md')}
        skill_retirement = retirement.Skills(
            ROOT, skill_target, home / '.agents/skills', desired,
            agent='opencode' if 'opencode' in targets else 'codex',
            lock_path=(Path(os.environ['XDG_STATE_HOME']) / 'skills/.skill-lock.json'
                       if os.environ.get('XDG_STATE_HOME') else None))
        skill_retirement.prepare()
        if skill_retirement.pending and not args.preview:
            if run(['skills', '--version']).strip() != '1.5.24':
                raise ValueError('Skills CLI 1.5.24 required for scoped retirement; preview and reconcile the CLI version')
        if 'codex' in targets:
            if not codex_home.is_absolute():
                raise ValueError('CODEX_HOME must be absolute')
            retirement.safe(codex_home)
            plugin_retirement = retirement.Plugins(ROOT, codex_home, manifest['name'], plugins)
            if args.preview:
                plugin_retirement.prepare(None)
            else:
                PROGRESS.destination_preflight = True
                codex_home.mkdir(parents=True, exist_ok=True)
                check_plugins(ROOT, manifest['name'], plugins)
                installed = parse_json(run(['codex', 'plugin', 'list', '--marketplace',
                                            manifest['name'], '--json']), 'CLI JSON while listing plugins')
                plugin_retirement.prepare(installed['installed'])
        for path in skill_retirement.retired:
            say(f'Retire verified managed skill (with backup): {path}')
        retired_names = {path.name for path in skill_retirement.retired}
        for name in sorted(skill_retirement.pending - retired_names):
            say(f'Pending CLI tracking cleanup: {name} (no installed tree remains)')
        for path in skill_retirement.conflicts:
            say(f'Preserving unverified or customized retired skill; reconcile manually: {path}')
        if plugin_retirement:
            for identifier in plugin_retirement.retired:
                say(f'Retire previously managed Codex plugin: {identifier}')
        if args.preview:
            say(f'Preview: {len(plugins)} current bundles; no installation or cleanup performed.')
            return
    plans = []
    inventories = []
    skill_backups = []
    instructions = common_instructions.read_bytes()
    for harness in targets:
        PROGRESS.phase = f'preparing {harness}'
        source = ROOT / 'ai' / harness
        target = codex_home if harness == 'codex' else opencode_home
        if not target.is_absolute():
            raise ValueError('CODEX_HOME and XDG_CONFIG_HOME must be absolute paths when set')
        filename = 'config.toml' if harness == 'codex' else 'opencode.json'
        required = [source / filename,
                    ROOT / 'scripts/render-agents.py']
        for file in required:
            if not file.is_file():
                raise ValueError(f'missing required source: {file.relative_to(ROOT)}')
        for file in source.rglob('*'):
            if file.suffix in ('.json', '.toml'):
                load_config(file)
        if harness == 'opencode' and (target / 'opencode.jsonc').exists() and args.target != 'validate':
            raise ValueError('opencode.jsonc already exists; reconcile it with opencode.json manually before installing')
        base_config = None
        for file in [source / filename, *sorted(source.glob('*.config.toml')),
                     *sorted(source.glob('cli.json'))]:
            if args.target == 'validate':
                content, _ = render_config(file, {}, validate=True)
                if file.name == 'config.toml':
                    codex_skill_exclusions(content, [Path('/validation/.agents/skills/example/SKILL.md')])
                continue
            content = config_bytes(target / file.name, file, os.environ, base_config)
            if file.name == 'config.toml':
                assert skill_retirement is not None
                if codex_config.resolve().is_relative_to(ROOT / 'ai'):
                    raise ValueError('refusing to write Codex configuration into the AI source directory')
                # Check compatibility before writes, including on a fresh home
                # where the copies will only appear after skills add.
                if args.target == 'all':
                    codex_skill_exclusions(content, (skill_retirement.shared / name / 'SKILL.md'
                                                     for name in desired))
                exclusions = skill_retirement.verified_shared(other_home)
                content = codex_skill_exclusions(content, exclusions)
            data = tomllib.loads(content.decode()) if file.suffix == '.toml' else json.loads(content)
            if file.name == filename:
                base_config = data
            check_github_token(data, os.environ)
            plans.append((target / file.name, content))
        if harness == 'codex':
            rule_source = source / 'rules' / 'dotfiles.rules'
            if not rule_source.is_file():
                raise ValueError(f'missing required source: {rule_source.relative_to(ROOT)}')
            plans.append((target / 'rules' / rule_source.name, rule_source.read_bytes()))
        plans.append((target / 'AGENTS.md', instructions))
        if harness == 'opencode':
            if args.target != 'validate':
                skill_backups = check_skill_copies(plugins, target, desired=desired)
            for file in native_agents:
                plans.append((target / 'agents' / file.name, file.read_bytes()))
            for folder in ('commands',):
                for file in sorted((source / folder).rglob('*')):
                    if file.is_file():
                        plans.append((target / folder / file.relative_to(source / folder), file.read_bytes()))
        if args.target != 'validate':
            say(f'Managed scope: {target} - config files, AGENTS.md and same-name shipped agents/commands are replaced with backups when changed. Unrelated files remain.', sys.stderr)
        # Parse canonical TOML locally for safe file/line errors even when only
        # the OpenCode target is selected; renderer diagnostics stay private.
        for file in sorted((ROOT / 'ai/codex/agents').glob('*.toml')):
            load_config(file)
        run([sys.executable, str(ROOT / 'scripts/render-agents.py'),
             '--harness', harness, '--check'])
        if args.target != 'validate':
            with tempfile.TemporaryDirectory(prefix='.ai-render-', dir=ROOT) as staging:
                summary = render_agents(staging, harness=harness)
                suffix = '*.toml' if harness == 'codex' else '*.md'
                generated = sorted(Path(staging).rglob(suffix))
                if not generated:
                    raise ValueError(f'agent renderer produced no {harness} definitions')
                if len(generated) != summary['written'] or summary['rendered'] != len(generated):
                    raise ValueError(f'agent renderer count mismatch for {harness}')
                for file in generated:
                    if harness == 'codex':
                        load_config(file)
                    plans.append((target / 'agents' / file.relative_to(staging),
                                  file.read_bytes()))
            native_count = len(native_agents) if harness == 'opencode' else 0
            commands = sum(path.is_relative_to(target / 'commands') for path, _ in plans)
            inventories.append((target, len(generated), native_count, commands))
    if args.target == 'validate':
        say('AI sources valid (local structure and JSON/TOML syntax; no harness or MCP started).')
        return
    PROGRESS.phase = 'preflighting destinations'
    # Preflight managed destinations before any config writes.
    for path, _ in plans:
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
            raise ValueError(f'managed destination uses a symlink: {path}; resolve manually')
    if 'codex' in targets:
        PROGRESS.destination_preflight = True
        codex_home.mkdir(parents=True, exist_ok=True)
        PROGRESS.phase = 'checking local plugin registrations'
        check_plugins(ROOT, manifest['name'], plugins)
    for path, _ in plans:
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
            raise ValueError(f'managed destination uses a symlink: {path}; resolve manually')
    for path, content in plans:
        PROGRESS.phase = f'writing {display_path(path)}'
        PROGRESS.started = True
        write_managed(path, content)
        PROGRESS.files += 1
        if path.name == 'AGENTS.md' or path.parent in [item[0] for item in inventories]:
            say(f'Installed config/policy: {path}')
    for target, rendered, native, commands in inventories:
        say(f'Installed files in {target}: {rendered + native} agents '
            f'({rendered} rendered + {native} native), {commands} commands.')
    if 'codex' in targets:
        PROGRESS.phase = f'installing Codex plugins; config {codex_config}'
        with_native_backup(codex_config,
                           lambda: install_plugins(ROOT, manifest['name'], plugins))
        assert plugin_retirement is not None
        plugin_retirement.verify(run)
    if 'opencode' in targets:
        assert retirement is not None
        for path, content in skill_backups:
            PROGRESS.phase = f'backing up skill asset {display_path(path)}'
            write_managed(path, content)
        install_skills(plugins)
        PROGRESS.phase = 'verifying installed skills'
        # A successful CLI exit is insufficient: verify the actual installed
        # trees before retiring any old instructions or recording ownership.
        for name, expected in desired.items():
            paths = [skill_target / 'skills' / name, Path.home() / '.agents/skills' / name]
            if not any(p.exists() and retirement.fingerprint(p) == expected for p in paths):
                raise ValueError(f'installed skill not verified: {name}')
    PROGRESS.phase = 'reconciling retired managed skills/plugins'
    assert skill_retirement is not None
    skill_retirement.apply(run)
    skill_retirement.record()
    if plugin_retirement:
        with_native_backup(codex_config, lambda: plugin_retirement.apply(run))
        plugin_retirement.record()
        PROGRESS.phase = 'verifying Codex shared skill exclusions'
        # The CLI can copy into either root. Check the shared tree itself,
        # then extend the live TOML so native registration edits survive.
        verified = skill_retirement.verified_shared(other_home)
        if not exclusions <= verified:
            raise ValueError('managed shared skills changed during installation; inspect and retry')
        retirement.safe(codex_config)
        content = codex_skill_exclusions(codex_config.read_bytes(), verified)
        write_managed(codex_config, content)
        say(f'Codex excludes {len(verified)} verified shared skill copies.')
    say(f'Completed {PROGRESS.plugins} plugins and {PROGRESS.bundles} skill bundles.')
    say('AI configuration installed. Restart the selected harness. No authentication performed.')


def cli() -> int:
    """Report safe errors and conservative partial outcomes at the CLI boundary."""
    global PROGRESS
    PROGRESS = Progress()
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        # Source/config parse errors can contain secrets. Do not print raw values.
        if type(error) is ValueError:
            detail = str(error)
        elif isinstance(error, OSError):
            detail = io_error(error)
        else:
            detail = 'invalid configuration or CLI response structure; inspect locally'
        say(f'install-ai: {PROGRESS.phase}: {detail}', sys.stderr)
        if PROGRESS.started:
            say(f'Partial installation: earlier changes may remain. Completed '
                f'{PROGRESS.files} managed files, {PROGRESS.plugins} plugins, '
                f'{PROGRESS.bundles} skill bundles. The failing operation may also have changed files; no automatic rollback.', sys.stderr)
        elif PROGRESS.destination_preflight:
            say('No managed-file writes or plugin/skill installation started. '
                'Destination preflight may have created directories or CLI state.', sys.stderr)
        else:
            say('No destination writes or plugin/skill installation started.', sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(cli())
