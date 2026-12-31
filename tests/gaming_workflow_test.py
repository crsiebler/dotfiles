"""Check portable entry points and evaluation inputs without invoking a model."""

import json
from pathlib import Path
import re
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / 'ai/plugins'
COMMANDS = {'design-game': 'design-game', 'plan-game': 'plan-game-development',
            'develop-game': 'develop-game'}
SCENE = 'create-scene'
SCENE_GUIDES = {'2D': '2d-scenes.md', '2.5D': '2-5d-scenes.md', '3D': '3d-scenes.md'}
EVALS = ROOT / 'tests/fixtures/workflow_skill_evals'


class GamingWorkflowTest(unittest.TestCase):
    def test_command_targets_and_policy_discovery(self):
        policy = (ROOT / 'ai/AGENTS.md').read_text()
        planner = tomllib.loads((ROOT / 'ai/codex/agents/planner.toml').read_text())
        for command, skill in COMMANDS.items():
            with self.subTest(command=command):
                source = ROOT / 'ai/opencode/commands' / (command + '.md')
                body = source.read_text().split('---', 2)[2]
                self.assertIn(f'`{skill}`', body)
                self.assertEqual(body.count('$ARGUMENTS'), 1)
                self.assertIn(f'`{skill}`', policy)
                if skill != 'develop-game':
                    self.assertIn(skill, planner['developer_instructions'])

    def test_adjacent_skill_descriptions_expose_the_boundary(self):
        for source, neighbor in {
            'coding/skills/write-requirements': 'design-game',
            'coding/skills/prepare-implementation': 'plan-game-development',
            'coding/skills/develop-code': 'develop-game',
            'producing/skills/design-interface': 'design-game',
            f'producing/skills/{SCENE}': 'develop-game',
            'gaming/skills/develop-game': SCENE,
        }.items():
            with self.subTest(source=source):
                header = (PLUGINS / source / 'SKILL.md').read_text().split('---', 2)[1]
                self.assertIn(neighbor, re.findall(r'^description: (.+)$', header, re.M)[0])

    def test_handoff_keeps_gameplay_and_standalone_tooling_distinct(self):
        packet = PLUGINS / 'delegating/skills/prepare-handoff/references/implementation-task.md'
        instructions = ' '.join(packet.read_text().split())
        for outcome, skill in [('gameplay', 'develop-game'), ('standalone tooling', 'develop-code')]:
            self.assertRegex(instructions, rf'{outcome}[^.]*`{skill}`')

    def test_scene_discovery_and_dimension_guides(self):
        entry = PLUGINS / 'producing' / 'skills' / SCENE / 'SKILL.md'
        self.assertTrue(entry.is_file(), entry)
        _, header, body = entry.read_text().split('---', 2)
        description = re.search(r'^description: (.+)$', header, re.M).group(1)
        links = set(re.findall(r'\]\((references/[^)]+)\)', body))
        for dimension, guide in SCENE_GUIDES.items():
            with self.subTest(dimension=dimension):
                self.assertRegex(description, rf'\b{re.escape(dimension)}\b')
                self.assertIn(f'references/{guide}', links)
                self.assertTrue((entry.parent / 'references' / guide).is_file())

    def test_game_scenarios_cover_both_sides_of_discovery(self):
        names = {p.parent.name for p in PLUGINS.glob('*/skills/*/SKILL.md')}
        for skill in (*COMMANDS.values(), SCENE):
            fixture = EVALS / skill / 'evals.json'
            self.assertTrue(fixture.is_file(), skill)
            data = json.loads(fixture.read_text())
            self.assertEqual(data['skill_name'], skill)
            cases = data['evals']
            self.assertEqual(len({case['id'] for case in cases}), len(cases))
            self.assertEqual({case['split'] for case in cases}, {'representative', 'held-out'})
            self.assertEqual({case['primary'] == skill for case in cases}, {True, False})
            own_cases = [case for case in cases if case['primary'] == skill]
            self.assertEqual({case['split'] for case in own_cases}, {'representative', 'held-out'})
            for case in cases:
                self.assertIn(case['primary'], names)
                self.assertTrue(case['prompt'] and case['expected_output'] and case['expectations'])

    def test_mechanic_catalog_and_scenario_coverage(self):
        skills = PLUGINS / 'gaming/skills'
        catalog = skills / 'design-game/references/mechanic-patterns.md'
        headings = re.findall(r'^### (\d+)\. (.+)$', catalog.read_text(), re.M)
        numbers = [int(number) for number, _ in headings]
        self.assertCountEqual(numbers, range(1, 21))
        self.assertEqual(len({title for _, title in headings}), len(numbers))

        covered = set()
        for skill in COMMANDS.values():
            cases = json.loads((EVALS / skill / 'evals.json').read_text())['evals']
            splits = set()
            for case in cases:
                if 'mechanics' not in case:
                    continue
                with self.subTest(skill=skill, case=case['id']):
                    self.assertEqual(case['primary'], skill)
                    ids = case['mechanics']
                    self.assertIsInstance(ids, list)
                    self.assertTrue(ids)
                    for number in ids:
                        self.assertIs(type(number), int)
                        self.assertIn(number, numbers)
                    self.assertEqual(len(ids), len(set(ids)))
                    covered.update(ids)
                    splits.add(case['split'])
            self.assertEqual(splits, {'representative', 'held-out'}, skill)
        self.assertEqual(covered, set(numbers))

    def test_scene_evaluations_cover_visual_risks_and_neighboring_tasks(self):
        for skill, risks in {
            'design-game': {'environmental-storytelling'},
            'plan-game-development': {'visual-budget'},
            'develop-game': {'visual-regression', 'camera-motion'},
            SCENE: {'scene-variants', 'camera-motion'},
        }.items():
            with self.subTest(skill=skill):
                fixture = EVALS / skill / 'evals.json'
                self.assertTrue(fixture.is_file(), skill)
                cases = json.loads(fixture.read_text())['evals']
                covered = {case.get('focus') for case in cases if case['primary'] == skill}
                self.assertEqual(risks - covered, set())
                targets = {case['primary'] for case in cases}
                if skill == SCENE:
                    neighbors = {'develop-game', 'create-model', 'animate-model',
                                 'build-modular-kit', 'create-sprites', 'create-gif'}
                    self.assertEqual(neighbors - targets, set())
                    scenarios = {(case['dimension'], case['split']) for case in cases
                                 if case['primary'] == SCENE}
                    self.assertEqual(scenarios, {(dimension, split) for dimension in SCENE_GUIDES
                                                 for split in ('representative', 'held-out')})
                if skill == 'develop-game':
                    self.assertIn(SCENE, targets)


if __name__ == '__main__':
    unittest.main()
