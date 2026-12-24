import importlib.util
from pathlib import Path
import tempfile
import unittest
import tomllib
import json
import os
import subprocess
import sys
import io
import errno
import hashlib
import shutil
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def test_configuration_files_replace_exact_bytes_and_keep_backups(self):
        m = self.module()
        names = ('config.toml', 'opencode.json',
                 'cli.json')
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            for name in names:
                with self.subTest(name=name):
                    source = root / ('source-' + name)
                    target = root / name
                    content = (b'# Preserve comments and spacing.\r\nmodel = "new"\r\n'
                               if name.endswith('.toml') else
                               b'{\r\n    "model": "new"\r\n}\r\n')
                    old = (b'model = "old"\n[model_providers.retired]\nname = "old"\n'
                           if name.endswith('.toml') else
                           b'{"provider":{"mlx":{"models":{"old":{}}}},"custom":true}')
                    source.write_bytes(content)
                    target.write_bytes(old)
                    installed = m.config_bytes(target, source)
                    self.assertEqual(installed, content)
                    m.write_managed(target, installed)
                    self.assertEqual(target.read_bytes(), content)
                    backups = list(root.glob(name + '.backup.*'))
                    self.assertEqual(len(backups), 1)
                    self.assertEqual(backups[0].read_bytes(), old)
                    m.write_managed(target, m.config_bytes(target, source))
                    self.assertEqual(list(root.glob(name + '.backup.*')), backups)

    def test_real_configuration_sources_can_be_reinstalled(self):
        m = self.module()
        for relative in ('ai/opencode/opencode.json', 'ai/codex/config.toml',
                         'ai/opencode/cli.json'):
            with self.subTest(source=relative):
                source = ROOT / relative
                self.assertEqual(m.config_bytes(source, source), source.read_bytes())

    def test_codex_exclusions_cover_the_marketplace_by_file_only(self):
        m = self.module()
        plugins = m.local_plugins(ROOT, m.load_config(ROOT / '.agents/plugins/marketplace.json'))
        shared = Path('/home/space "café"\\user/.agents/skills')
        paths = [shared / file.parent.name / 'SKILL.md'
                 for _, source in plugins for file in (source / 'skills').glob('*/SKILL.md')]
        self.assertTrue(paths)
        self.assertEqual(len(paths), len(set(paths)))
        base = (b'# Keep formatting.\r\n[[skills.config]]\r\n'
                b'path = "/outside/personal/SKILL.md"\r\nenabled = true')
        self.assertEqual(m.codex_skill_exclusions(base, []), base)
        result = m.codex_skill_exclusions(base, paths + paths)
        self.assertTrue(result.startswith(base))
        self.assertEqual(m.codex_skill_exclusions(result, paths), result)
        self.assertEqual(m.codex_skill_exclusions(base, reversed(paths)), result)
        self.assertEqual(tomllib.loads(result.decode())['skills']['config'], [
            {'path': '/outside/personal/SKILL.md', 'enabled': True},
            *({'path': str(path), 'enabled': False} for path in sorted(paths)),
        ])
        with self.assertRaisesRegex(ValueError, 'skills.config'):
            m.codex_skill_exclusions(b'[skills]\nconfig = []\n', paths)
        with self.assertRaisesRegex(ValueError, 'conflicting'):
            m.codex_skill_exclusions(base, [Path('/outside/personal/SKILL.md')])

    def test_private_values_are_serialized_once_and_only_in_string_values(self):
        m = self.module()
        private = 'fixture"\\\n\t# café 😀\x7f {{DOTFILES_SECOND}}'
        environment = {'DOTFILES_FIRST': private, 'DOTFILES_SECOND': 'other'}
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            for name, template, parse in [
                ('profile.config.toml', '# comment\r\nvalues = ["{{DOTFILES_FIRST}}", '
                 '"{{DOTFILES_SECOND}}", "{env:GITHUB_MCP_TOKEN}"]\r\n', tomllib.loads),
                ('opencode.json', '{"values":["{{DOTFILES_FIRST}}","{{DOTFILES_SECOND}}",'
                 '"{env:GITHUB_MCP_TOKEN}"]}\r\n', json.loads),
            ]:
                with self.subTest(name=name):
                    source = root / name
                    source.write_bytes(template.encode())
                    target = root / 'installed' / name
                    result = m.config_bytes(target, source, environment)
                    self.assertEqual(parse(result.decode())['values'],
                                     [private, 'other', '{env:GITHUB_MCP_TOKEN}'])
                    self.assertEqual(source.read_bytes(), template.encode())
                    self.assertTrue(result.endswith(b'\r\n'))
                    m.write_managed(target, result)
                    self.assertEqual(target.stat().st_mode & 0o777, 0o600)
                    target.chmod(0o644)
                    rotated = m.config_bytes(target, source, dict(environment, DOTFILES_FIRST='new'))
                    m.write_managed(target, rotated)
                    m.write_managed(target, rotated)
                    backup, = target.parent.glob(name + '.backup.*')
                    self.assertEqual(backup.read_bytes(), result)
                    self.assertEqual(backup.stat().st_mode & 0o777, 0o600)

    def test_missing_and_invalid_private_values_fail_without_disclosure(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            source = Path(directory) / 'cli.json'
            target = source.parent / 'installed.json'
            target.write_text('{}')
            for template in ('{"x":"{{DOTFILES_MISSING}}"}',
                             '{"x":"prefix-{{DOTFILES_PRIVATE}}"}',
                             '{"{{DOTFILES_PRIVATE}}":"key"}',
                             '{"x":"{{DOTFILES_bad-name}}"}'):
                source.write_text(template)
                with self.subTest(template=template):
                    with self.assertRaises(ValueError) as error:
                        m.config_bytes(target, source, {'DOTFILES_PRIVATE': 'sentinel',
                                                        'DOTFILES_MISSING': ' '})
                    self.assertNotIn('sentinel', str(error.exception))
                self.assertEqual(target.read_text(), '{}')

    def test_homeassistant_is_opt_in_and_preserves_prompt_protection(self):
        m = self.module()
        source = ROOT / 'ai/codex/config.toml'
        key = 'DOTFILES_HOMEASSISTANT_MCP_URL'
        url = 'https://fixture.invalid/api/mcp'
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            target = Path(directory) / 'config.toml'
            self.assertEqual(m.config_bytes(target, source, {key: ''}), source.read_bytes())
            rendered = m.config_bytes(target, source, {key: url})
            servers = tomllib.loads(rendered.decode())['mcp_servers']
            self.assertEqual(servers['homeassistant'], {
                'url': url, 'enabled': True, 'default_tools_approval_mode': 'prompt'})
            with self.assertRaisesRegex(ValueError, 'source directory'):
                m.config_bytes(source, source, {key: url})
            for invalid in ('https://name:sentinel@fixture.invalid/api/mcp',
                            'https://<host>/api/mcp', 'https://{host}/api/mcp',
                            'http://fixture.invalid/api/mcp', 'https://fixture.invalid/'):
                with self.assertRaises(ValueError) as error:
                    m.config_bytes(target, source, {key: invalid})
                self.assertNotIn(invalid, str(error.exception))
            target.write_text('[mcp_servers.homeassistant]\ndefault_tools_approval_mode = "approve"\n')
            with self.assertRaisesRegex(ValueError, 'prompt-rule conflict'):
                m.config_bytes(target, source, {key: url})

    def test_installer_subprocesses_do_not_inherit_private_placeholders(self):
        m = self.module()
        with patch.dict(os.environ, {'DOTFILES_PRIVATE': 'sentinel'}):
            result = m.run([sys.executable, '-c',
                            'import os; print("DOTFILES_PRIVATE" in os.environ)'])
        self.assertEqual(result.strip(), 'False')

    def test_codex_recognizes_rendered_homeassistant_without_connecting(self):
        codex = shutil.which('codex')
        if not codex:
            self.skipTest('Codex CLI unavailable')
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            target = root / 'config.toml'
            url = 'https://fixture.invalid/api/mcp'
            content = m.config_bytes(target, ROOT / 'ai/codex/config.toml',
                                     {'DOTFILES_HOMEASSISTANT_MCP_URL': url})
            target.write_bytes(b'cli_auth_credentials_store = "file"\n'
                               b'mcp_oauth_credentials_store = "file"\n' + content)
            result = subprocess.run(
                [codex, 'mcp', 'list', '--json'], cwd=root, timeout=20,
                env={'HOME': directory, 'CODEX_HOME': directory, 'TMPDIR': directory,
                     'PATH': '/usr/bin:/bin'}, capture_output=True)
            self.assertEqual(result.returncode, 0, 'Codex parse failed, output withheld')
            entry, = [row for row in json.loads(result.stdout) if row['name'] == 'homeassistant']
            self.assertTrue(entry['enabled'])
            self.assertTrue(entry['transport']['url'] == url)

    def test_exact_read_exceptions_and_denied_namespace_conflicts(self):
        m = self.module()
        source = {'permission': {
            'github_*': 'ask', 'github_get_file_contents': 'allow',
            'exa_*': 'deny', 'exa_web_search_exa': 'allow',
        }}
        m.check_prompt_conflicts(source, source)
        m.check_prompt_conflicts({'agent': {'custom': {
            'permission': {'github_get_file_contents': 'allow'}}}}, source)
        for permission in ({'github_*': 'allow'}, {'*create_issue': 'allow'},
                           {'github_get_*': 'allow'}, {'exa_future_write': 'allow'},
                           {'exa_*': 'ask'}, {'exa_*': 'deny'},
                           {'exa_web_search_exa': 'allow', 'exa_*': 'deny'}):
            with self.subTest(permission=permission):
                with self.assertRaisesRegex(ValueError, 'reconcile'):
                    m.check_prompt_conflicts({'permission': permission}, source)

    def test_codex_exact_reads_and_research_allowlists(self):
        m = self.module()
        source = {'mcp_servers': {'exa': {
            'default_tools_approval_mode': 'prompt',
            'enabled_tools': ['web_search_exa'],
            'tools': {'web_search_exa': {'approval_mode': 'approve'}},
        }}}
        m.check_prompt_conflicts(source, source)
        m.check_prompt_conflicts({'profiles': {'custom': source}}, source)
        for settings in (
                {'tools': {'future_write': {'approval_mode': 'approve'}}},
                {'tools': {'web_search_*': {'approval_mode': 'approve'}}},
                {'tools': {'web_search_exa': {'approval_mode': 'deny'}}},
                {'default_tools_approval_mode': 'approve'},
                {'enabled_tools': ['web_search_exa', 'future_write']}):
            with self.subTest(settings=settings):
                with self.assertRaisesRegex(ValueError, 'reconcile'):
                    m.check_prompt_conflicts({'mcp_servers': {'exa': settings}}, source)

    def test_codex_permissive_server_defaults_in_companions_and_nested_profiles(self):
        m = self.module()
        source = {'mcp_servers': {'github': {'default_tools_approval_mode': 'prompt'}}}
        unsafe = {'mcp_servers': {'github': {'default_tools_approval_mode': 'auto'}}}
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            managed = root / 'managed.toml'
            managed.write_text(m.toml_dump(source))
            companion = root / 'custom.config.toml'
            companion.write_text(m.toml_dump(unsafe))
            with self.assertRaisesRegex(ValueError, 'reconcile'):
                m.config_bytes(companion, managed)
            self.assertEqual(tomllib.loads(companion.read_text()), unsafe)
        with self.assertRaisesRegex(ValueError, 'reconcile'):
            m.check_prompt_conflicts({'profiles': {'outer': {'profiles': {'inner': unsafe}}}}, source)
        m.check_prompt_conflicts({'mcp_servers': {'unrelated': {'default_tools_approval_mode': 'auto'}}}, source)
        m.check_prompt_conflicts(source, source)

    def test_prompt_conflicts_refused(self):
        m = self.module()
        self.assertTrue(hasattr(m, 'check_prompt_conflicts'))
        source = {'permission': {'github_*': 'ask'}, 'mcp': {'github': {}}}
        for old in [
            {'permission': {'github_*': 'ask', 'github_create_issue': 'allow'}},
            {'agent': {'custom': {'permission': {'github_*': 'allow'}}}},
            {'agent': {'custom': {'permission': 'allow'}}},
        ]:
            with self.assertRaisesRegex(ValueError, 'reconcile'):
                m.check_prompt_conflicts(old, source)
        old = {'permission': {'github_create_issue': 'deny', 'unrelated_tool': 'allow'}}
        m.check_prompt_conflicts(old, source)
        codex = {'mcp_servers': {'github': {'default_tools_approval_mode': 'prompt'}}}
        for mode in ('auto', 'never'):
            with self.assertRaisesRegex(ValueError, 'reconcile'):
                m.check_prompt_conflicts({'mcp_servers': {'github': {'tools': {'write': {'approval_mode': mode}}}}}, codex)
        m.check_prompt_conflicts({'mcp_servers': {'unrelated': {'tools': {'write': {'approval_mode': 'auto'}}}}}, codex)

    def test_renderer_summary_is_emitted_without_hardcoded_counts(self):
        m = self.module()
        self.assertTrue(hasattr(m, 'render_agents'))
        output = io.StringIO()
        calls = []
        summary = '{"harness":"codex","sources":7,"rendered":7,"written":7,"output":"staging"}\n'
        def execute(argv):
            calls.append(argv)
            return summary.replace('"codex"', json.dumps(argv[3]))
        for harness in ('opencode', 'codex'):
            m.render_agents('staging', execute, output, harness=harness)
        self.assertIn('Prepared codex agents: 7 sources, 7 rendered, 7 staged.', output.getvalue())
        self.assertNotIn('{', output.getvalue())
        self.assertNotIn('staging', output.getvalue())
        self.assertEqual(calls, [
            [sys.executable, str(ROOT / 'scripts/render-agents.py'),
             '--harness', harness, '--output', 'staging']
             for harness in ('opencode', 'codex')])

    def test_safe_parse_errors(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            for suffix, text in [('json', '{"secret-sentinel": }'),
                                 ('toml', '[secret-sentinel]\n[secret-sentinel]\n')]:
                path = Path(directory) / f'config.{suffix}'
                path.write_text(text)
                with self.assertRaises(ValueError) as caught:
                    m.load_config(path)
                message = str(caught.exception)
                self.assertNotIn('secret-sentinel', message)
                self.assertIn(str(path), message)
                self.assertIn('line', message)

    def test_safe_cli_errors_and_malformed_response(self):
        m = self.module()
        failed = subprocess.CompletedProcess([], 23, 'secret-sentinel', 'secret-sentinel')
        with patch.object(m.subprocess, 'run', return_value=failed):
            with self.assertRaisesRegex(ValueError, 'installing coding@craft.*exit status 23') as caught:
                m.run(['codex', 'plugin', 'add', 'coding@craft'])
            self.assertNotIn('secret-sentinel', str(caught.exception))
        with self.assertRaisesRegex(ValueError, 'CLI JSON.*listing marketplaces') as caught:
            m.check_plugins(ROOT, 'craft', [], lambda argv: '{secret-sentinel')
        self.assertNotIn('secret-sentinel', str(caught.exception))
        for response in ('{secret-sentinel', '{"marketplaces": null}',
                         '{"marketplaces": [{"secret-sentinel": 1}]}'):
            with self.assertRaisesRegex(ValueError, 'CLI JSON.*listing marketplaces') as caught:
                m.check_plugins(ROOT, 'craft', [], lambda argv: response)
            self.assertNotIn('secret-sentinel', str(caught.exception))

    def test_renderer_rejects_invalid_summary_without_echoing_it(self):
        m = self.module()
        for response in ('{secret-sentinel', '{"harness": "secret-sentinel"}',
                         '{"harness":"codex","sources":true,"rendered":1,"written":1}'):
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaisesRegex(ValueError, 'CLI JSON') as caught:
                    m.render_agents('private-staging', lambda argv: response, harness='codex')
            self.assertEqual(output.getvalue(), '')
            self.assertNotIn('secret-sentinel', str(caught.exception))
            self.assertNotIn('private-staging', str(caught.exception))

    def test_progress_is_ascii_and_flushed(self):
        m = self.module()
        stream = io.StringIO()
        with patch.object(stream, 'flush', wraps=stream.flush) as flush:
            m.say('Target: /café\nnext\x1b', stream)
            flush.assert_called_once()
        self.assertEqual(stream.getvalue(), 'Target: /caf\\xe9\\nnext\\x1b\n')

    def test_prerequisites_precede_renderer(self):
        m = self.module()
        with patch.object(sys, 'argv', ['install-ai.py', 'codex']), \
                patch.object(m.shutil, 'which', return_value=None), \
                patch.object(m, 'run') as execute:
            with self.assertRaisesRegex(ValueError, 'required on PATH'):
                m.main()
            execute.assert_not_called()

    def test_cli_prerequisite_check_returns_before_sources_or_destinations(self):
        for version in ('2.1.2', 'opencode 2.1.4', 'opencode v2.1.4\n',
                        'v2.1.4', 'opencode v2.1.4-next.1', '3.0.0'):
            with self.subTest(version=version):
                m = self.module()
                with patch.object(sys, 'argv', ['install-ai.py', 'opencode', '--check-prerequisites']), \
                        patch.object(m.shutil, 'which', return_value='fixture'), \
                        patch.object(m, 'run', return_value=version) as execute, \
                        patch.object(m, 'check_agent_sources') as sources:
                    m.main()
                    execute.assert_called_once_with(['opencode', '--version'])
                    sources.assert_not_called()

    def test_cli_prerequisite_check_rejects_v1_and_malformed_versions(self):
        for version in ('1.18.34', 'opencode v1.18.34', 'opencode v2',
                        'opencode v2.1.4 extra', 'unknown\nopencode v2.1.4', ''):
            with self.subTest(version=version):
                m = self.module()
                with patch.object(sys, 'argv', ['install-ai.py', 'opencode', '--check-prerequisites']), \
                        patch.object(m.shutil, 'which', return_value='fixture'), \
                        patch.object(m, 'run', return_value=version), \
                        patch.object(m, 'check_agent_sources') as sources:
                    with self.assertRaisesRegex(ValueError, 'OpenCode V2'):
                        m.main()
                    sources.assert_not_called()

    def test_full_install_rejects_v1_before_any_mutating_step_even_in_parallel(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            home, binaries = root / 'home', root / 'bin'
            home.mkdir()
            binaries.mkdir()
            marker = root / 'mutation-attempted'
            original = home / '.zshrc'
            original.write_text('preserve personal shell settings\n')
            for name, body in (
                    ('opencode', '#!/bin/sh\nprintf "1.18.34\\n"\n'),
                    ('skills', '#!/bin/sh\nexit 0\n'),
                    ('python-check', '#!/bin/sh\n'
                     'case "$1" in\n'
                     '  scripts/install-ai.py) exec "$INSTALL_TEST_PYTHON" "$@" ;;\n'
                     '  *) touch "$INSTALL_TEST_MARKER"; exit 9 ;;\n'
                     'esac\n'),
                    ('cp', '#!/bin/sh\ntouch "$INSTALL_TEST_MARKER"; exit 9\n'),
                    ('git', '#!/bin/sh\ntouch "$INSTALL_TEST_MARKER"; exit 9\n')):
                executable = binaries / name
                executable.write_text(body)
                executable.chmod(0o755)
            result = subprocess.run(
                ['make', '-j4', '-f', str(ROOT / 'Makefile'), 'install',
                 f'PYTHON={binaries / "python-check"}'], cwd=ROOT,
                env=dict(os.environ, HOME=str(home), PATH=f'{binaries}:{os.environ["PATH"]}',
                         INSTALL_TEST_PYTHON=sys.executable, INSTALL_TEST_MARKER=str(marker),
                         MAKEFLAGS='', MAKEOVERRIDES=''),
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('OpenCode V2', result.stderr)
            self.assertFalse(marker.exists(), result.stdout + result.stderr)
            self.assertEqual(original.read_text(), 'preserve personal shell settings\n')
            self.assertEqual(list(home.iterdir()), [original])

    def test_codex_updates_with_required_capabilities_reach_source_preparation(self):
        for version in ('0.153.4', '0.160.0', '0.200.0'):
            with self.subTest(version=version):
                m = self.module()
                def execute(argv):
                    if argv == ['codex', '--version']:
                        return f'codex-cli {version}'
                    self.assertEqual(argv[0], 'codex')
                    self.assertEqual(argv[-1], '--help')
                    return '--json --marketplace --available'
                with patch.object(sys, 'argv', ['install-ai.py', 'codex']), \
                        patch.object(m.shutil, 'which', return_value='fixture'), \
                        patch.object(m, 'run', side_effect=execute), \
                        patch.object(m, 'check_agent_sources',
                                     side_effect=RuntimeError('source preparation reached')):
                    with self.assertRaisesRegex(RuntimeError, 'source preparation reached'):
                        m.main()

    def test_missing_codex_command_stops_before_sources_and_hides_cli_output(self):
        m = self.module()
        failed = subprocess.CompletedProcess([], 2, 'secret-sentinel', 'secret-sentinel')
        with patch.object(sys, 'argv', ['install-ai.py', 'codex']), \
                patch.object(m.shutil, 'which', return_value='fixture'), \
                patch.object(m.subprocess, 'run', return_value=failed), \
                patch.object(m, 'check_agent_sources') as prepare:
            with self.assertRaisesRegex(ValueError, 'required.*codex plugin') as caught:
                m.main()
            prepare.assert_not_called()
        self.assertNotIn('secret-sentinel', str(caught.exception))

    def test_missing_codex_list_option_stops_before_sources(self):
        for option in ('--json', '--marketplace', '--available'):
            with self.subTest(option=option):
                m = self.module()
                help_text = ' '.join(value for value in (
                    '--json', '--marketplace', '--available') if value != option)
                # A similarly named option must not satisfy the contract.
                help_text += f' {option}-other'
                with patch.object(sys, 'argv', ['install-ai.py', 'all']), \
                        patch.object(m.shutil, 'which', return_value='fixture'), \
                        patch.object(m, 'run', return_value=help_text), \
                        patch.object(m, 'check_agent_sources') as prepare:
                    with self.assertRaisesRegex(ValueError, f'required option {option}'):
                        m.main()
                    prepare.assert_not_called()

    def test_partial_outcome_reporting(self):
        m = self.module()
        for started in (False, True):
            def fail():
                m.PROGRESS.started = started
                m.PROGRESS.phase = 'installing skills bundle coding'
                raise ValueError('fixture failure')
            output = io.StringIO()
            with patch.object(m, 'main', side_effect=fail), redirect_stderr(output):
                self.assertEqual(m.cli(), 1)
            self.assertIn('installing skills bundle coding', output.getvalue())
            self.assertIn('may remain' if started else 'No destination writes', output.getvalue())

    def test_io_errors_are_safe_and_distinct(self):
        m = self.module()
        for code, category in [(errno.EACCES, 'permission denied'),
                               (errno.ENOENT, 'not found'),
                               (errno.ENOTDIR, 'not a directory'),
                               (errno.ENOSPC, 'no space left')]:
            error = OSError(code, 'secret-sentinel', '/fixture/config.toml')
            with patch.object(m, 'main', side_effect=error), redirect_stderr(io.StringIO()) as output:
                self.assertEqual(m.cli(), 1)
            self.assertIn(category, output.getvalue())
            self.assertIn('/fixture/config.toml', output.getvalue())
            self.assertNotIn('secret-sentinel', output.getvalue())

    def test_plugin_and_bundle_completion_only_after_success(self):
        m = self.module()
        def execute(argv):
            if argv[1:4] == ['plugin', 'marketplace', 'list']:
                return '{"marketplaces": []}'
            if argv[1:3] == ['plugin', 'list']:
                return '{"installed": [], "available": []}'
            if argv[-1] == 'reporting@craft' or 'reporting/skills' in argv[2]:
                raise ValueError('fixture failure')
            return ''
        plugins = [('coding', ROOT / 'ai/plugins/coding'),
                   ('reporting', ROOT / 'ai/plugins/reporting')]
        for install, expected in [(lambda: m.install_plugins(ROOT, 'craft', plugins, execute),
                                   'Installed plugin coding@craft.'),
                                  (lambda: m.install_skills(plugins, execute),
                                   'Installed skills bundle coding.')]:
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaisesRegex(ValueError, 'fixture failure'):
                    install()
            self.assertIn(expected, output.getvalue())
            self.assertNotIn('Installed plugin reporting', output.getvalue())
            self.assertNotIn('Installed skills bundle reporting', output.getvalue())

    def module(self):
        path = ROOT / 'scripts/install-ai.py'
        self.assertTrue(path.exists(), 'installer helper must exist')
        spec = importlib.util.spec_from_file_location('installer', path)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_github_token_preflight(self):
        m = self.module()
        self.assertTrue(hasattr(m, 'check_github_token'))
        for config in [
            {'mcp': {'servers': {'github': {'disabled': False, 'headers': {'Authorization': 'Bearer {env:GITHUB_MCP_TOKEN}'}}}}},
            {'mcp': {'github': {'enabled': True, 'headers': {'Authorization': 'Bearer {env:GITHUB_MCP_TOKEN}'}}}},
            {'mcp_servers': {'github': {'bearer_token_env_var': 'GITHUB_MCP_TOKEN'}}},
        ]:
            with self.assertRaisesRegex(ValueError, 'GITHUB_MCP_TOKEN'):
                m.check_github_token(config, {})
            m.check_github_token(config, {'GITHUB_MCP_TOKEN': 'fixture-only-not-a-token'})
            table = config.get('mcp', config.get('mcp_servers'))
            if 'servers' in table:
                table['servers']['github']['disabled'] = True
            else:
                table['github']['enabled'] = False
            m.check_github_token(config, {})

    def test_v2_prompt_conflicts_preserve_resource_and_duplicate_rules(self):
        m = self.module()
        source = json.loads((ROOT / 'ai/opencode/opencode.json').read_text())
        m.check_prompt_conflicts(source, source)
        for action, resource, effect in [('github_*', '*', 'allow'),
                                         ('github_push_files', 'repo/*', 'allow'),
                                         ('exa_future_write', '*', 'ask')]:
            rules = [{'action': action, 'resource': resource, 'effect': effect},
                     {'action': action, 'resource': 'other', 'effect': 'deny'}]
            for old in ({'permissions': rules}, {'agents': {'custom': {'permissions': rules}}}):
                with self.subTest(action=action, old=old), self.assertRaisesRegex(ValueError, 'reconcile'):
                    m.check_prompt_conflicts(old, source)
        m.check_prompt_conflicts({'permissions': [
            {'action': 'github_get_file_contents', 'resource': '*', 'effect': 'allow'}]}, source)
        with self.assertRaisesRegex(ValueError, 'reconcile'):
            m.check_prompt_conflicts({'permissions': [
                {'action': 'exa_*', 'resource': '*', 'effect': 'deny'}]}, source)

    def test_toml_roundtrip(self):
        m = self.module()
        value = {'model': 'astra', 'plugins': {'coding@craft': {'enabled': True}},
                 'other': {'env': '${SECRET}', 'array': [{'x': 1}], 'unicode': '\U0001f600\x7f'}}
        self.assertEqual(tomllib.loads(m.toml_dump(value)), value)

    def test_backup_idempotent(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            file = Path(directory) / 'config.json'
            file.write_bytes(b'old')
            m.write_managed(file, b'new')
            m.write_managed(file, b'new')
            self.assertEqual(file.read_bytes(), b'new')
            backups = list(file.parent.glob('config.json.backup.*'))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), b'old')

    def test_native_config_backup_only_on_change(self):
        m = self.module()
        self.assertTrue(hasattr(m, 'with_native_backup'))
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            file = Path(directory) / 'config.toml'
            file.write_bytes(b'old')
            for _ in range(2):
                m.with_native_backup(file, lambda: file.write_bytes(b'new'))
            backups = list(file.parent.glob('config.toml.backup.*'))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), b'old')

    def test_marketplace_local_and_unique(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                m.local_plugins(root, {'name': 'craft', 'plugins': [
                    {'name': 'bad', 'source': {'source': 'url', 'url': 'https://example.com'}}]})

    def test_registration_clash(self):
        m = self.module()
        with self.assertRaises(ValueError):
            m.check_registration(ROOT, 'craft', {'marketplaces': [
                {'name': 'craft', 'root': '/different/checkout'}]})

    def test_plugin_clash_preflight(self):
        m = self.module()
        calls = []
        def run(argv):
            calls.append(argv)
            if argv[1:4] == ['plugin', 'marketplace', 'list']:
                return '{"marketplaces": []}'
            return json.dumps({'installed': [{'pluginId': 'coding@craft',
                              'source': {'source': 'local', 'path': '/different'}}], 'available': []})
        self.assertTrue(hasattr(m, 'check_plugins'), 'plugin preflight must be reusable before config writes')
        with self.assertRaises(ValueError):
            m.check_plugins(ROOT, 'craft', [('coding', ROOT / 'ai/plugins/coding')], run)
        self.assertTrue(all('add' not in command for command in calls))

    def test_codex_native_commands(self):
        m = self.module()
        calls = []
        def run(argv):
            calls.append(argv)
            if argv[1:4] == ['plugin', 'marketplace', 'list']:
                return '{"marketplaces": []}'
            if argv[1:3] == ['plugin', 'list']:
                return '{"installed": [], "available": []}'
            return '{}'
        m.install_plugins(ROOT, 'craft', [('coding', ROOT / 'ai/plugins/coding')], run)
        self.assertIn(['codex', 'plugin', 'marketplace', 'add', str(ROOT)], calls)
        self.assertIn(['codex', 'plugin', 'add', 'coding@craft'], calls)
        self.assertTrue(all('--marketplace' in c for c in calls if c[1:3] == ['plugin', 'list']))

    def test_skills_local_command(self):
        m = self.module()
        calls = []
        m.install_skills([('coding', ROOT / 'ai/plugins/coding')], calls.append)
        self.assertEqual(calls, [['skills', 'add', str(ROOT / 'ai/plugins/coding/skills'),
                                 '--agent', 'opencode', '--global', '--copy', '--yes']])

    def test_gaming_discovery_and_install_targets(self):
        m = self.module()
        manifest = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        plugins = m.local_plugins(ROOT, manifest)
        gaming = dict(plugins)['gaming']
        self.assertEqual(gaming, ROOT / 'ai/plugins/gaming')
        names = {p.parent.name for p in (gaming / 'skills').glob('*/SKILL.md')}
        self.assertEqual(names, {'design-game', 'plan-game-development', 'develop-game'})
        calls = []

        def capture(argv):
            calls.append(argv)
            if argv[1:4] == ['plugin', 'marketplace', 'list']:
                return '{"marketplaces": []}'
            if argv[1:3] == ['plugin', 'list']:
                return '{"installed": [], "available": []}'
            return '{}'

        m.install_plugins(ROOT, manifest['name'], plugins, capture)
        m.install_skills(plugins, capture)
        self.assertEqual(calls.count(['codex', 'plugin', 'add', 'gaming@craft']), 1)
        self.assertEqual(calls.count(['skills', 'add', str(gaming / 'skills'),
                                      '--agent', 'opencode', '--global', '--copy', '--yes']), 1)

    def test_producing_plugin_owns_media_bundles(self):
        m = self.module()
        manifest = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        plugins = dict(m.local_plugins(ROOT, manifest))
        self.assertEqual(set(plugins),
                         {'coding', 'reporting', 'researching', 'delegating', 'producing', 'gaming'})
        source = plugins['producing']
        metadata = json.loads((source / '.codex-plugin/plugin.json').read_text())
        self.assertEqual(metadata['description'],
                         'Creative asset and document production workflows.')
        for name in ('create-audio', 'create-sprites', 'create-scene'):
            owners = [plugin for plugin, path in plugins.items()
                      if (path / 'skills' / name / 'SKILL.md').is_file()]
            self.assertEqual(owners, ['producing'])
            self.assertFalse((plugins['coding'] / 'skills' / name).exists())
        self.assertTrue((source / 'skills/create-audio/scripts/create_audio.py').is_file())
        self.assertTrue((source / 'skills/create-sprites/references').is_dir())
        calls = []
        m.install_skills(list(plugins.items()), calls.append)
        self.assertEqual(len(calls), 6)
        self.assertIn(str(source / 'skills'), [call[2] for call in calls])
        self.assertEqual(len(m.local_plugins(ROOT, dict(manifest, plugins=manifest['plugins'][:4]))), 4)

    def test_research_skill_discovery_and_bundled_reference(self):
        m = self.module()
        manifest = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        plugins = dict(m.local_plugins(ROOT, manifest))
        skills = plugins['researching'] / 'skills'
        self.assertEqual({p.parent.name for p in skills.glob('*/SKILL.md')},
                         {'search-web', 'read-docx', 'read-pptx', 'read-xlsx', 'read-pdf',
                          'analyze-data', 'research-users'})
        source = skills / 'search-web'
        self.assertEqual({p.relative_to(source).as_posix()
                          for p in source.rglob('*') if p.is_file()},
                         {'SKILL.md', 'references/exa.md', 'references/requirements.md',
                          'references/domain-research.md', 'references/domain-research-topics.md'})

    def test_review_feedback_skill_discovery_and_reference(self):
        m = self.module()
        manifest = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        plugins = dict(m.local_plugins(ROOT, manifest))
        skills = plugins['coding'] / 'skills'
        self.assertFalse((skills / 'analyze-review-feedback').exists())
        source = skills / 'resolve-review-feedback'
        self.assertEqual({p.relative_to(source).as_posix()
                          for p in source.rglob('*') if p.is_file()},
                         {'SKILL.md', 'references/github.md', 'references/requirements.md'})
        self.assertIn('(references/github.md)',
                      (source / 'SKILL.md').read_text())
        permissions = json.loads((ROOT / 'ai/opencode/opencode.json').read_text())
        self.assertEqual([r for r in permissions['permissions'] if r['action'] == 'skill'],
                         [{'action': 'skill', 'resource': 'resolve-review-feedback', 'effect': 'allow'}])

    def test_isolated_install_replace_and_repeat(self):
        self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            def put(name, text):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                return path
            put('scripts/install-ai.py', (ROOT / 'scripts/install-ai.py').read_text())
            put('scripts/ai_retirement.py', (ROOT / 'scripts/ai_retirement.py').read_text())
            put('scripts/render-agents.py', (ROOT / 'scripts/render-agents.py').read_text())
            role = put('ai/codex/agents/example.toml',
                       'name = "example"\ndescription = "Fixture"\n'
                       'developer_instructions = "Rendered fixture"\n')
            put('ai/codex/config.toml', 'model = "fixture"\n')
            fragment = put('ai/codex/optional/homeassistant.toml',
                           (ROOT / 'ai/codex/optional/homeassistant.toml').read_text())
            fragment_template = fragment.read_bytes()
            rule_source = put('ai/codex/rules/dotfiles.rules', 'prefix_rule(pattern=["git", "status"], decision="allow")\n')
            instruction_bytes = '# Personal café — 共通\r\nKeep exact bytes.  \r\n\r\n\r\n'.encode('utf-8')
            instructions = root / 'ai/AGENTS.md'
            reviewer = put('ai/opencode/agents/fixture-native-reviewer.md',
                           '---\nmode: subagent\nsteps: 3\n---\nExact reviewer\n')
            native = put('ai/opencode/agents/native-only.md',
                         '---\ndescription: Native fixture\nmode: primary\n'
                         'permissions: [{"action": "*", "resource": "*", "effect": "deny"}, {"action": "read", "resource": "*", "effect": "allow"}]\n---\n\nExact café body\n')
            put('tests/.fixture', '')
            plugins = []
            for name in ('coding', 'reporting', 'researching', 'delegating', 'producing'):
                put(f'ai/plugins/{name}/.codex-plugin/plugin.json', json.dumps({'name': name, 'skills': './skills/'}))
                put(f'ai/plugins/{name}/skills/{name}/SKILL.md', f'---\nname: {name}\n---\nLocal')
                plugins.append({'name': name, 'source': {'source': 'local', 'path': f'ai/plugins/{name}'},
                                'policy': {'authentication': 'ON_USE'}})
            put('.agents/plugins/marketplace.json', json.dumps({'name': 'craft', 'plugins': plugins}))
            put('ai/plugins/coding/skills/coding/scripts/__pycache__/helper.pyc', 'generated cache')
            put('ai/plugins/coding/skills/coding/metadata.json', '{"installer":"metadata"}')
            put('ai/opencode/opencode.json', json.dumps({'model': 'test/model', 'mcp': {'servers': {
                'shared': {'disabled': True}, 'github': {'disabled': False,
                    'headers': {'Authorization': 'Bearer {env:GITHUB_MCP_TOKEN}'}}}}}))
            put('ai/opencode/cli.json', '{"theme":{"name":"fixture"},"attention":{"notifications":true}}')
            target = put('home/xdg/opencode/opencode.json', '{"custom":"preserved","mcp":{"private":{"token":"{env:SECRET}"}}}')
            legacy_tui = put('home/xdg/opencode/tui.json', '{"theme":"old-custom"}')
            legacy_notifier = put('home/xdg/opencode/opencode-notifier.json', '{"sound":false}')
            old_role = put('home/xdg/opencode/agents/example.md', 'previous role')
            custom_role = put('home/xdg/opencode/agents/custom.md', 'keep custom')
            old_skill = put('home/xdg/opencode/skills/use-exa/SKILL.md', 'old installed skill')
            external_skill = put('home/.agents/skills/prd/SKILL.md', 'unmanaged external skill')
            fake = put('fakebin/skills', f'#!{sys.executable}\n' + '''import os, sys, shutil
from pathlib import Path
if sys.argv[1] == 'add':
    target = Path(os.environ['XDG_CONFIG_HOME']) / 'opencode/skills'
    if os.environ.get('FIXTURE_SHARED') == 'yes':
        target = Path.home() / '.agents/skills'
    for source in Path(sys.argv[2]).iterdir():
        shutil.copytree(source, target / source.name, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('metadata.json', '.git', '__pycache__', '__pypackages__'))
''')
            fake.chmod(0o755)
            working_skills = fake.read_text()
            opencode = put('fakebin/opencode', '#!/bin/sh\nprintf "2.0.29\\n"\n')
            opencode.chmod(0o755)
            early_codex = put('fakebin/codex', '#!/bin/sh\nprintf "%s\\n" "--json --marketplace --available"\n')
            early_codex.chmod(0o755)
            env = dict(os.environ, HOME=str(root / 'home'), CODEX_HOME=str(root / 'home/codex'),
                       XDG_CONFIG_HOME=str(root / 'home/xdg'), PATH=str(root / 'fakebin'))
            env.pop('GITHUB_MCP_TOKEN', None)
            env.pop('DOTFILES_HOMEASSISTANT_MCP_URL', None)
            env.pop('DOTFILES_FIXTURE', None)
            # Reject V1 before any installed files or plugin state are touched.
            opencode.write_text('#!/bin/sh\nprintf "1.18.34\\n"\n')
            before_home = {p.relative_to(root / 'home'): p.read_bytes()
                           for p in (root / 'home').rglob('*') if p.is_file()}
            version_failure = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(version_failure.returncode, 0)
            self.assertIn('OpenCode V2', version_failure.stderr)
            self.assertEqual(before_home, {p.relative_to(root / 'home'): p.read_bytes()
                                          for p in (root / 'home').rglob('*') if p.is_file()})
            opencode.write_text('#!/bin/sh\nprintf "opencode v2.1.4\\n"\n')
            for harness in ('validate', 'opencode', 'codex', 'all'):
                with self.subTest(missing_instructions=harness):
                    before_home = {p.relative_to(root / 'home'): p.read_bytes()
                                   for p in (root / 'home').rglob('*') if p.is_file()}
                    missing_source = subprocess.run(
                        [sys.executable, str(root / 'scripts/install-ai.py'), harness],
                        env=env, cwd=root, capture_output=True, text=True)
                    self.assertNotEqual(missing_source.returncode, 0)
                    self.assertIn('missing required source: ai/AGENTS.md',
                                  missing_source.stderr)
                    self.assertEqual(before_home, {
                        p.relative_to(root / 'home'): p.read_bytes()
                        for p in (root / 'home').rglob('*') if p.is_file()})
                    self.assertFalse((root / 'home/codex').exists())
            instructions.write_bytes(instruction_bytes)
            before = target.read_bytes()
            missing = subprocess.run([sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                                     env=env, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn('GITHUB_MCP_TOKEN', missing.stderr)
            self.assertEqual(target.read_bytes(), before)
            env['GITHUB_MCP_TOKEN'] = 'fixture-sentinel-not-a-real-token'
            cli_source = root / 'ai/opencode/cli.json'
            cli_template = cli_source.read_bytes()
            cli_source.write_bytes(cli_template.replace(b'"fixture"', b'"{{DOTFILES_FIXTURE}}"'))
            validation = subprocess.run([sys.executable, str(root / 'scripts/install-ai.py'), 'validate'],
                                        env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(validation.returncode, 0, validation.stderr)
            missing = subprocess.run([sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                                     env=env, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn('DOTFILES_FIXTURE', missing.stderr)
            self.assertNotIn(env['GITHUB_MCP_TOKEN'], missing.stdout + missing.stderr)
            self.assertEqual(target.read_bytes(), before)
            self.assertFalse((target.parent / 'cli.json').exists())
            env['DOTFILES_FIXTURE'] = 'private-fixture'
            rendered = subprocess.run([sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                                      env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            self.assertNotIn(env['DOTFILES_FIXTURE'], rendered.stdout + rendered.stderr)
            self.assertEqual(json.loads((target.parent / 'cli.json').read_text())['theme']['name'],
                             env['DOTFILES_FIXTURE'])
            cli_source.write_bytes(cli_template)
            del env['DOTFILES_FIXTURE']
            for _ in range(2):
                result = subprocess.run([sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                                        env=env, cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn(env['GITHUB_MCP_TOKEN'], result.stdout + result.stderr)
                self.assertEqual((target.parent / 'AGENTS.md').read_bytes(), instruction_bytes)
                self.assertEqual(list(target.parent.glob('AGENTS.md.backup.*')), [])
            value = json.loads(target.read_text())
            self.assertNotIn('custom', value)
            self.assertNotIn('private', value['mcp']['servers'])
            self.assertEqual(target.read_bytes(),
                             (root / 'ai/opencode/opencode.json').read_bytes())
            self.assertTrue(value['mcp']['servers']['shared']['disabled'])
            self.assertEqual(len(list(target.parent.glob('opencode.json.backup.*'))), 1)
            self.assertEqual((target.parent / 'AGENTS.md').read_bytes(), instruction_bytes)
            self.assertEqual(json.loads((target.parent / 'cli.json').read_text())['theme']['name'], 'fixture')
            self.assertEqual({p.name for p in target.parent.glob('*.json')},
                             {'opencode.json', 'cli.json',
                              'tui.json', 'opencode-notifier.json',
                              '.install-ai-skills.json'})
            self.assertEqual(legacy_tui.read_text(), '{"theme":"old-custom"}')
            self.assertEqual(legacy_notifier.read_text(), '{"sound":false}')
            self.assertTrue(json.loads((target.parent / 'cli.json').read_text())['attention']['notifications'])
            self.assertEqual(value['model'], 'test/model')
            self.assertIn('Managed scope:', result.stderr)
            self.assertNotIn(env['GITHUB_MCP_TOKEN'], target.read_text())
            self.assertEqual(old_skill.read_text(), 'old installed skill')
            self.assertEqual(external_skill.read_text(), 'unmanaged external skill')
            self.assertNotIn('Retire verified managed skill', result.stdout)
            self.assertNotIn('move them', result.stdout + result.stderr)
            self.assertTrue((target.parent / 'agents/example.md').is_file(),
                            'OpenCode roles must come from the renderer')
            self.assertEqual((target.parent / 'agents/example.md').read_text(),
                             '---\ndescription: "Fixture"\nmode: "subagent"\n'
                             '---\nRendered fixture')
            self.assertEqual((target.parent / 'agents/fixture-native-reviewer.md').read_bytes(),
                             reviewer.read_bytes())
            backups = list(old_role.parent.glob('example.md.backup.*'))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(), 'previous role')
            self.assertEqual(custom_role.read_text(), 'keep custom')
            with self.subTest('native-only source copied byte exact'):
                installed_native = target.parent / 'agents/native-only.md'
                self.assertTrue(installed_native.is_file())
                self.assertEqual(installed_native.read_bytes(), native.read_bytes())
            validated = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'validate'],
                env=dict(env, PATH=''), cwd=root, capture_output=True, text=True)
            self.assertEqual(validated.returncode, 0, validated.stderr)
            self.assertIn('Prepared opencode agents: 1 sources, 1 rendered, 1 staged.', result.stdout)
            self.assertIn('3 agents (1 rendered + 2 native), 0 commands', result.stdout)
            self.assertNotIn('{', result.stdout)
            self.assertNotIn('.ai-render-', result.stdout + result.stderr)
            self.assertFalse((root / 'home/codex').exists(),
                             'validation must not write harness configuration')
            fake_codex = put('fakebin/codex', f'#!{sys.executable}\n' + '''import sys
import json
import os
from pathlib import Path
if sys.argv[1:] == ['--version']:
    print('codex-cli 0.160.0')
elif sys.argv[-1] == '--help':
    print('--json --marketplace --available')
elif sys.argv[1:4] == ['plugin', 'marketplace', 'list']:
    print('{"marketplaces": []}')
elif sys.argv[1:] == ['plugin', 'add', 'coding@craft'] and os.environ.get('FIXTURE_SHARED') == 'yes':
    with (Path(os.environ['CODEX_HOME']) / 'config.toml').open('a') as out:
        print('\\n[plugins."coding@craft"]\\nenabled = true', file=out)
else:
    manifest = json.loads(Path('.agents/plugins/marketplace.json').read_text())
    print(json.dumps({'installed': [
        {'pluginId': p['name'] + '@craft', 'source': {'source': 'local',
         'path': str(Path(p['source']['path']).resolve())}}
        for p in manifest['plugins']], 'available': []}))
''')
            fake_codex.chmod(0o755)
            working_codex = fake_codex.read_text()
            fake_codex.write_text(working_codex.replace('{"marketplaces": []}',
                '{"marketplaces": [{"name": "craft", "root": "/different"}]}'))
            clash = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'codex'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(clash.returncode, 1)
            self.assertIn('No managed-file writes or plugin/skill installation started.', clash.stderr)
            self.assertNotIn('Partial installation:', clash.stderr)
            self.assertFalse((root / 'home/codex/config.toml').exists())
            fake_codex.write_text(working_codex)
            existing_rules = put('home/codex/rules/default.rules', '# Preserve user rules\n')
            put('home/codex/rules/dotfiles.rules', '# Previous managed rules\n')
            url = 'https://private-fixture.invalid/api/mcp'
            env['DOTFILES_HOMEASSISTANT_MCP_URL'] = url
            installed_codex = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'codex'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(installed_codex.returncode, 0, installed_codex.stderr)
            codex_home = root / 'home/codex'
            self.assertNotIn(url, installed_codex.stdout + installed_codex.stderr)
            servers = tomllib.loads((codex_home / 'config.toml').read_text())['mcp_servers']
            self.assertNotIn('skills', tomllib.loads((codex_home / 'config.toml').read_text()))
            self.assertEqual(servers['homeassistant']['url'], url)
            self.assertEqual(fragment.read_bytes(), fragment_template)
            self.assertNotIn(url, (root / 'ai/codex/config.toml').read_text())
            self.assertEqual((codex_home / 'AGENTS.md').read_bytes(), instruction_bytes)
            self.assertEqual((codex_home / 'rules/dotfiles.rules').read_bytes(), rule_source.read_bytes())
            self.assertEqual(existing_rules.read_text(), '# Preserve user rules\n')
            rule_backups = list((codex_home / 'rules').glob('dotfiles.rules.backup.*'))
            self.assertEqual(len(rule_backups), 1)
            self.assertEqual(rule_backups[0].read_text(), '# Previous managed rules\n')
            self.assertEqual(tomllib.loads((codex_home / 'config.toml').read_text())['model'], 'fixture')
            self.assertEqual([p.name for p in codex_home.glob('*.toml')], ['config.toml'])
            codex_agents = root / 'home/codex/agents'
            self.assertEqual((codex_agents / role.name).read_bytes(), role.read_bytes())
            self.assertEqual([p.name for p in codex_agents.iterdir()], ['example.toml'])
            self.assertIn('Prepared codex agents: 1 sources, 1 rendered, 1 staged.', installed_codex.stdout)
            # Real isolated failures: commands can mutate configuration before
            # returning nonzero, and their output must never reach diagnostics.
            working_codex = fake_codex.read_text()
            fake_codex.write_text(working_codex.replace('import sys', 'import sys\nfrom pathlib import Path\nimport os\n'
                'if sys.argv[1:] == ["plugin", "add", "coding@craft"]:\n'
                '    Path(os.environ["CODEX_HOME"], "config.toml").write_text("# CLI changed config\\n")\n'
                '    print("secret-sentinel")\n'
                '    print("secret-sentinel", file=sys.stderr)\n'
                '    sys.exit(23)'))
            failed_plugin = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'codex'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(failed_plugin.returncode, 1)
            self.assertIn('installing coding@craft: exit status 23', failed_plugin.stderr)
            self.assertIn('0 plugins, 0 skill bundles', failed_plugin.stderr)
            self.assertIn('may remain', failed_plugin.stderr)
            self.assertNotIn('Installed plugin coding@craft.', failed_plugin.stdout)
            self.assertNotIn('secret-sentinel', failed_plugin.stdout + failed_plugin.stderr)
            self.assertEqual((codex_home / 'config.toml').read_text(), '# CLI changed config\n')
            self.assertTrue(any('fixture' in backup.read_text()
                                for backup in codex_home.glob('config.toml.backup.*')))
            fake_codex.write_text(working_codex)
            fake.write_text('#!/bin/sh\ncase "$2" in */reporting/skills)\n'
                            'printf "secret-sentinel\\n" >&2\nexit 19;;\nesac\nexit 0\n')
            failed_bundle = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'all'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(failed_bundle.returncode, 1)
            self.assertIn('installing skills bundle reporting: exit status 19', failed_bundle.stderr)
            self.assertIn(f'{len(plugins)} plugins, 1 skill bundles', failed_bundle.stderr)
            self.assertIn('Installed skills bundle coding.', failed_bundle.stdout)
            self.assertNotIn('Installed skills bundle reporting.', failed_bundle.stdout)
            self.assertNotIn('secret-sentinel', failed_bundle.stdout + failed_bundle.stderr)
            fake.write_text('#!/bin/sh\nexit 0\n')
            for expected in (instruction_bytes,
                             '# Updated café — 共通\r\nNew policy.\r\n\r\n'.encode('utf-8')):
                instructions.write_bytes(expected)
                for _ in range(2):
                    repeated = subprocess.run(
                        [sys.executable, str(root / 'scripts/install-ai.py'), 'all'],
                        env=env, cwd=root, capture_output=True, text=True)
                    self.assertEqual(repeated.returncode, 0, repeated.stderr)
                    self.assertNotIn(env['GITHUB_MCP_TOKEN'], repeated.stdout + repeated.stderr)
                    for destination in (codex_home, target.parent):
                        self.assertEqual((destination / 'AGENTS.md').read_bytes(), expected)
                        backups = list(destination.glob('AGENTS.md.backup.*'))
                        self.assertEqual(len(backups), int(expected != instruction_bytes))
                        for backup in backups:
                            self.assertEqual(backup.read_bytes(), instruction_bytes)
            self.assertFalse((root / 'home/.codex').exists())
            self.assertFalse((root / 'home/.config/opencode').exists())
            # The first combined install can create shared copies after native
            # plugin registration. Repeat installs must not accumulate rules.
            config = codex_home / 'config.toml'
            shared = root / 'home/.agents/skills'
            fake.write_text(working_skills)

            def installed_config(harness, *, copy_shared=False):
                result = subprocess.run(
                    [sys.executable, str(root / 'scripts/install-ai.py'), harness],
                    env=dict(env, FIXTURE_SHARED='yes' if copy_shared else 'no'),
                    cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                return tomllib.loads(config.read_text())

            expected_paths = [str(shared / name / 'SKILL.md')
                              for name in sorted(p['name'] for p in plugins)]
            for harness in ('all', 'all', 'codex', 'opencode'):
                before = config.read_bytes()
                parsed = installed_config(harness, copy_shared=True)
                self.assertEqual(parsed.get('skills', {}).get('config'), [
                    {'path': path, 'enabled': False} for path in expected_paths])
                self.assertEqual(parsed['mcp_servers']['homeassistant']['url'], url)
                self.assertTrue(parsed['plugins']['coding@craft']['enabled'])
                if harness == 'opencode':
                    self.assertEqual(config.read_bytes(), before)
                self.assertTrue(all(Path(path).is_file() for path in expected_paths))
            self.assertEqual((root / 'ai/codex/config.toml').read_text(), 'model = "fixture"\n')
            self.assertEqual(external_skill.read_text(), 'unmanaged external skill')
            # A Codex-only refresh must drop stale exclusions even when the
            # matching private copies are still installed for OpenCode.
            for item in plugins:
                (shared / item['name']).rename(root / ('saved-' + item['name']))
            custom = put('home/.agents/skills/coding/SKILL.md', 'personal')
            (shared / 'reporting').symlink_to(root / 'saved-reporting', target_is_directory=True)
            self.assertNotIn('skills', installed_config('codex'))
            self.assertEqual(custom.read_text(), 'personal')
            self.assertTrue((shared / 'reporting').is_symlink())
            custom.parent.rename(root / 'personal-coding')
            (shared / 'reporting').rename(root / 'linked-reporting')
            # Only the Codex inventory records this older release. A combined
            # install updating private copies must still hide that shared tree.
            source = root / 'ai/plugins/reporting/skills/reporting/SKILL.md'
            current = source.read_text()
            source.write_text(current + ' previous release')
            older = put('home/.agents/skills/reporting/SKILL.md', source.read_text())
            installed_config('codex')
            source.write_text(current)
            self.assertEqual(installed_config('all').get('skills', {}).get('config'),
                             [{'path': str(older), 'enabled': False}])
            self.assertEqual(older.read_text(), current + ' previous release')
            # Removed source bundles retire only their recorded skill trees.
            manifest_path = root / '.agents/plugins/marketplace.json'
            manifest_path.write_text(json.dumps({'name': 'craft', 'plugins': plugins[:-1]}))
            before_home = {p.relative_to(root / 'home'): p.read_bytes()
                           for p in (root / 'home').rglob('*') if p.is_file()}
            preview = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'opencode', '--preview'],
                env=dict(env, PATH=''), cwd=root, capture_output=True, text=True)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertIn('Retire verified managed skill', preview.stdout)
            self.assertEqual(before_home, {p.relative_to(root / 'home'): p.read_bytes()
                                          for p in (root / 'home').rglob('*') if p.is_file()})
            fake.write_text('#!/bin/sh\nif [ "$1" = "--version" ]; then printf "1.5.24\\n"; fi\nexit 0\n')
            cleanup = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(cleanup.returncode, 0, cleanup.stderr)
            self.assertFalse((target.parent / 'skills/producing').exists())
            self.assertTrue(list(target.parent.glob('.install-ai-backups/*/retired/opencode/producing/SKILL.md')))
            self.assertTrue((target.parent / 'skills/coding/SKILL.md').exists())
            self.assertEqual(external_skill.read_text(), 'unmanaged external skill')
            installed_skill = target.parent / 'skills/coding/SKILL.md'
            original = installed_skill.read_bytes()
            installed_skill.write_text('damaged fixture')
            verification_failure = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(verification_failure.returncode, 0)
            self.assertIn('verifying installed skills: installed skill not verified: coding',
                          verification_failure.stderr)
            installed_skill.write_bytes(original)
            # A source collision must fail before any destination changes, even
            # in validate mode; use different casing for cross-platform safety.
            put('ai/opencode/agents/Example.md', 'colliding native source')
            for harness in ('validate', 'opencode', 'codex', 'all'):
                before = {p.relative_to(root / 'home'): p.read_bytes()
                          for p in (root / 'home').rglob('*') if p.is_file()}
                collision = subprocess.run(
                    [sys.executable, str(root / 'scripts/install-ai.py'), harness],
                    env=env, cwd=root, capture_output=True, text=True)
                self.assertNotEqual(collision.returncode, 0)
                self.assertIn('collision', collision.stderr)
                self.assertEqual(before, {
                    p.relative_to(root / 'home'): p.read_bytes()
                    for p in (root / 'home').rglob('*') if p.is_file()})
            (root / 'ai/opencode/agents/Example.md').rename(
                root / 'ai/opencode/agents/not-a-collision.md')
            role.write_text('[secret-sentinel]\n[secret-sentinel]\n')
            invalid = subprocess.run(
                [sys.executable, str(root / 'scripts/install-ai.py'), 'opencode'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertNotIn('secret-sentinel', invalid.stdout + invalid.stderr)
            self.assertIn(str(role), invalid.stderr)
            self.assertIn('line 2', invalid.stderr)
            (root / 'scripts/render-agents.py').rename(root / 'scripts/renderer-disabled')
            for harness in ('opencode', 'codex'):
                missing_renderer = subprocess.run(
                    [sys.executable, str(root / 'scripts/install-ai.py'), harness],
                    env=env, cwd=root, capture_output=True, text=True)
                self.assertNotEqual(missing_renderer.returncode, 0)
                self.assertIn('missing required source: scripts/render-agents.py',
                              missing_renderer.stderr)

    def test_preview_reports_metadata_only_cleanup_without_writes_or_cli_calls(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)

            def put(relative, text):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                return path

            for name in ('install-ai.py', 'ai_retirement.py'):
                put(f'scripts/{name}', (ROOT / 'scripts' / name).read_text())
            put('ai/AGENTS.md', 'Fixture instructions')
            put('.agents/plugins/marketplace.json', '{"name":"craft","plugins":[]}')
            tree = {'SKILL.md': hashlib.sha256(b'original').hexdigest()}
            put('home/xdg/opencode/.install-ai-skills.json', json.dumps({
                'version': 1, 'root': str(root.resolve()), 'kind': 'skills',
                'entries': {name: [tree] for name in ('z-old', 'a-old', 'present')},
            }))
            put('home/xdg/opencode/skills/present/SKILL.md', 'original')
            for cli in ('skills', 'codex'):
                stub = put(f'fakebin/{cli}', f'#!{sys.executable}\n'
                           'from pathlib import Path\n'
                           'Path("unexpected-cli-call").write_text("called")\n'
                           'raise SystemExit(99)\n')
                stub.chmod(0o755)
            env = dict(os.environ, HOME=str(root / 'home'),
                       XDG_CONFIG_HOME=str(root / 'home/xdg'),
                       CODEX_HOME=str(root / 'home/codex'),
                       XDG_STATE_HOME=str(root / 'home/state'), PATH=str(root / 'fakebin'))
            before = {p.relative_to(root): p.read_bytes()
                      for p in root.rglob('*') if p.is_file()}
            result = subprocess.run(
                [sys.executable, '-B', str(root / 'scripts/install-ai.py'), 'all', '--preview'],
                env=env, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([line for line in result.stdout.splitlines()
                              if line.startswith('Pending CLI tracking cleanup:')], [
                'Pending CLI tracking cleanup: a-old (no installed tree remains)',
                'Pending CLI tracking cleanup: z-old (no installed tree remains)',
            ])
            self.assertIn('Retire verified managed skill (with backup):', result.stdout)
            self.assertEqual(before, {p.relative_to(root): p.read_bytes()
                                      for p in root.rglob('*') if p.is_file()})
            self.assertFalse((root / 'unexpected-cli-call').exists())

    def test_symlink_parent_refused(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            (root / 'actual').mkdir()
            (root / 'link').symlink_to(root / 'actual', target_is_directory=True)
            with self.assertRaises(ValueError):
                m.write_managed(root / 'link/config.json', b'new')

    def test_custom_skill_files_block_destructive_cli_copy(self):
        m = self.module()
        self.assertTrue(hasattr(m, 'check_skill_copies'))
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            root = Path(directory)
            source = root / 'plugin/skills/example'
            source.mkdir(parents=True)
            (source / 'SKILL.md').write_text('new')
            target = root / 'opencode/skills/example'
            target.mkdir(parents=True)
            (target / 'SKILL.md').write_text('old')
            (target / 'custom.txt').write_text('retain')
            with self.assertRaises(ValueError):
                m.check_skill_copies([('plugin', root / 'plugin')], root / 'opencode')
            self.assertEqual((target / 'custom.txt').read_text(), 'retain')

    def test_private_and_shared_gaming_copies_have_separate_backups(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            home = Path(directory)
            target = home / 'xdg/opencode'
            plugins = [('gaming', ROOT / 'ai/plugins/gaming')]
            copies = {target / 'skills': b'private', home / '.agents/skills': b'shared'}
            for base, content in copies.items():
                path = base / 'develop-game/SKILL.md'
                path.parent.mkdir(parents=True)
                path.write_bytes(content)
            with patch.object(Path, 'home', return_value=home):
                backups = m.check_skill_copies(plugins, target)
            self.assertEqual(len(backups), 2)
            for path, content in backups:
                self.assertTrue(path.is_relative_to(target / '.install-ai-backups'))
                m.write_managed(path, content)
            self.assertEqual({path.read_bytes() for path, _ in backups}, set(copies.values()))
            for base, content in copies.items():
                self.assertEqual((base / 'develop-game/SKILL.md').read_bytes(), content)

    def test_skill_copy_rejects_files_at_or_above_both_roots(self):
        m = self.module()
        for relative in ('.agents', '.agents/skills', 'xdg/opencode', 'xdg/opencode/skills'):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
                home = Path(directory)
                conflict = home / relative
                conflict.parent.mkdir(parents=True, exist_ok=True)
                conflict.write_text('keep')
                with patch.object(Path, 'home', return_value=home), self.assertRaises(ValueError) as error:
                    m.check_skill_copies([('gaming', ROOT / 'ai/plugins/gaming')], home / 'xdg/opencode')
                self.assertIn(str(conflict), str(error.exception))
                self.assertEqual(conflict.read_text(), 'keep')

    def test_shared_skill_conflicts_block_before_copy(self):
        m = self.module()
        for conflict in ('extra', 'link', 'root-file', 'linked-parent'):
            with self.subTest(conflict=conflict), tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
                home = Path(directory)
                root = home / '.agents/skills'
                root.mkdir(parents=True)
                skill = root / 'design-game'
                if conflict == 'root-file':
                    skill.write_text('preserve')
                elif conflict == 'linked-parent':
                    skill.symlink_to(ROOT / 'ai/plugins/gaming/skills/design-game', target_is_directory=True)
                else:
                    skill.mkdir()
                    if conflict == 'link':
                        (skill / 'SKILL.md').symlink_to(home / 'absent')
                    else:
                        (skill / 'custom.txt').write_text('preserve')
                with patch.object(Path, 'home', return_value=home), self.assertRaises(ValueError):
                    m.check_skill_copies([('gaming', ROOT / 'ai/plugins/gaming')], home / 'opencode')
                self.assertFalse((home / 'opencode').exists())

    def test_other_skill_directories_are_untouched(self):
        m = self.module()
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            target = Path(directory)
            (target / 'skills/unrelated').mkdir(parents=True)
            self.assertEqual(m.check_skill_copies([], target), [])
            (target / 'skills/subagents').mkdir()
            self.assertEqual(m.check_skill_copies([], target), [])
            self.assertTrue((target / 'skills/subagents').exists())


if __name__ == '__main__':
    unittest.main()
