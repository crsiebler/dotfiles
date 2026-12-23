"""Portable bundle/resource contracts, not model-behavior evaluations."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'ai/plugins/coding/skills'


class CodingWorkflowContractTest(unittest.TestCase):
    def test_interface_guidance_resolves_by_skill_name_and_bundled_reference(self):
        fixture = ROOT / 'tests/fixtures/workflow_skill_evals/design-interface/integration.json'
        data = json.loads(fixture.read_text())
        name = data['skill_name']
        provider = ROOT / 'ai/plugins/producing/skills' / name / 'SKILL.md'
        entry = provider.read_text()
        self.assertIn(f'name: {name}', entry.split('---', 2)[1].splitlines())
        links = set(re.findall(r'\]\(references/([^)]+)\)', entry))
        cases = data['evals']
        standards = {'apply-web-standards', 'apply-app-standards'}
        callers = standards | {'develop-code', 'review-code', 'verify-interface'}
        self.assertEqual(callers, {case['caller'] for case in cases})
        for caller in sorted(callers):
            with self.subTest(caller=caller):
                bundle = SKILLS / caller
                self.assertIn(f'`{caller}`', entry)
                body = (bundle / 'SKILL.md').read_text().split('---', 2)[2]
                self.assertIn(f'`{name}`', body)
                self.assertIn(f'`{name}`', (bundle / 'references/requirements.md').read_text())
                scenarios = [case for case in cases if case['caller'] == caller]
                self.assertEqual({False, True}, {bool(case['references']) for case in scenarios})
                for case in scenarios:
                    self.assertTrue(case['prompt'] and case['expectations'])
                    if caller in standards and case['references']:
                        local = case['caller_reference']
                        self.assertIn(local, re.findall(r'\]\(([^)]+)\)', body))
                        self.assertTrue((bundle / local).is_file())
                    for reference in case['references']:
                        self.assertIn(reference, links)
                        self.assertTrue((provider.parent / 'references' / reference).is_file())

    def test_both_ui_checks_resolve_the_same_design_palette_section(self):
        provider = ROOT / 'ai/plugins/producing/skills/design-interface'
        reference = 'references/checks.md'
        checks = (provider / reference).read_text()
        section = 'Palette and appearance checks'
        target = section.lower().replace(' ', '-')
        self.assertIn(f'## {section}', checks.splitlines())
        palette = checks.split(f'## {section}\n', 1)[1].split('\n## ', 1)[0]
        self.assertIn('](visual.md#three-color-rule)', palette)
        visual = (provider / 'references/visual.md').read_text()
        self.assertRegex(visual, r'(?m)^#+ Three-color rule$')
        for caller in ('review-code', 'verify-interface'):
            with self.subTest(caller=caller):
                body = (SKILLS / caller / 'SKILL.md').read_text()
                self.assertIn(f'`{reference}#{target}`', body)

    def test_push_requires_documented_checks_and_integrated_review(self):
        shipping = ' '.join((SKILLS / 'manage-changes/SKILL.md').read_text().split())
        self.assertIn('including push-only requests', shipping)
        self.assertIn('references/pre-push.md', shipping)
        checks = (SKILLS / 'manage-changes/references/pre-push.md').read_text()
        self.assertIn('AGENTS.md', checks)
        self.assertIn('Block the push', checks)
        self.assertIn('references/integrated-delivery.md', checks)
        review = (SKILLS / 'review-code/references/integrated-delivery.md').read_text()
        self.assertIn('base commit and candidate tree', review)
        self.assertIn('one targeted follow-up', review)

    def test_final_coding_catalog_has_only_current_entry_points(self):
        expected = {'develop-code', 'review-code', 'resolve-review-feedback',
                    'format-code', 'run-tests', 'verify-interface', 'manage-changes',
                    'write-requirements', 'prepare-implementation', 'run-agent-team', 'archive-run', 'map-codebase',
                    'review-story', 'create-skill', 'create-mcp-server',
                    'apply-language-standards', 'apply-web-standards',
                    'apply-app-standards', 'apply-infrastructure-standards',
                    'apply-database-standards', 'apply-integration-standards',
                    'apply-blockchain-standards', 'apply-ai-standards',
                    'operate-systems', 'assess-controls'}
        actual = {path.parent.name for path in SKILLS.glob('*/SKILL.md')}
        self.assertEqual(actual, expected)
        for path in SKILLS.glob('*/SKILL.md'):
            header = path.read_text().split('---', 2)[1]
            self.assertEqual(re.findall(r'^name: (.+)$', header, re.M),
                             [path.parent.name])

    def test_review_copy_contains_reachable_scopes_and_local_resources(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            bundle = Path(directory) / 'review-code'
            shutil.copytree(SKILLS / 'review-code', bundle)
            root = bundle / 'SKILL.md'
            root_links = re.findall(r'\]\(([^)]+)\)', root.read_text())
            scopes = {'local-changes', 'pull-request', 'component-review', 'codebase-audit'}
            self.assertTrue({f'references/scopes/{name}.md' for name in scopes}
                            .issubset(root_links))
            for path in bundle.rglob('*.md'):
                for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                    if '://' in link or link.startswith('#'):
                        continue
                    target = (path.parent / link.split('#')[0]).resolve()
                    self.assertTrue(target.is_relative_to(bundle.resolve()), link)
                    self.assertTrue(target.is_file(), link)

    def test_development_bundle_has_unique_matching_metadata(self):
        source = SKILLS / 'develop-code/SKILL.md'
        self.assertTrue(source.is_file(), 'Missing unified development entry point')
        header = source.read_text().split('---', 2)[1]
        self.assertEqual(re.findall(r'^name: (.+)$', header, re.M), ['develop-code'])
        descriptions = re.findall(r'^description: (.+)$', header, re.M)
        self.assertEqual(len(descriptions), 1)
        self.assertTrue(descriptions[0].strip())
        names = []
        for path in (ROOT / 'ai/plugins').glob('*/skills/*/SKILL.md'):
            header = path.read_text().split('---', 2)[1]
            names.extend(re.findall(r'^name: (.+)$', header, re.M))
        self.assertEqual(names.count('develop-code'), 1)

    def test_development_copy_resolves_all_bundled_links(self):
        source = SKILLS / 'develop-code'
        self.assertTrue(source.is_dir(), 'Missing development bundle')
        with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
            bundle = Path(directory) / 'isolated/develop-code'
            shutil.copytree(source, bundle)
            required = {'SKILL.md', 'references/testing-strategy.md',
                        'references/testing-anti-patterns.md',
                        'references/actions/feature.md',
                        'references/actions/bugfix.md',
                        'references/actions/refactor.md'}
            self.assertTrue(required.issubset(
                {str(p.relative_to(bundle)) for p in bundle.rglob('*.md')}))
            visited, pending = set(), [bundle / 'SKILL.md']
            while pending:
                path = pending.pop().resolve()
                if path in visited:
                    continue
                visited.add(path)
                for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                    if '://' in link or link.startswith('#'):
                        continue
                    target = (path.parent / link.split('#')[0]).resolve()
                    self.assertTrue(target.is_relative_to(bundle.resolve()), link)
                    self.assertTrue(target.is_file(), link)
                    if target.suffix == '.md':
                        pending.append(target)
            self.assertTrue(required.issubset(
                {str(p.relative_to(bundle.resolve())) for p in visited}))

    def test_substantive_testing_reference_preserves_baseline_bytes(self):
        fixture = json.loads((ROOT / 'tests/fixtures/coding_workflow_evals.json').read_text())
        original = 'ai/plugins/coding/skills/develop-with-tests/references/testing-anti-patterns.md'
        digest = next(item['sha256'] for item in fixture['baseline']['artifacts']
                      if item['path'] == original)
        target = SKILLS / 'develop-code/references/testing-anti-patterns.md'
        self.assertTrue(target.is_file(), 'Missing preserved testing guidance')
        self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main()
