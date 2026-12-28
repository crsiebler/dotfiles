"""Exercise the portable movement plan and the Blender checker on a synthetic rig."""

import json
import math
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / 'ai/plugins/producing/skills/animate-model'
SCRIPT = SKILL / 'scripts/check_locomotion.py'
EXAMPLE = SKILL / 'references/gait.example.json'
BLENDER = os.environ.get('BLENDER') or shutil.which('blender')
if not BLENDER and Path('/Applications/Blender.app/Contents/MacOS/Blender').is_file():
    BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'


class LocomotionTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(EXAMPLE.is_file(), 'Missing per-movement gait example')
        self.assertTrue(SCRIPT.is_file(), 'Missing automated Blender motion check')

    def test_preflight_converts_steps_to_strides(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--plan', str(EXAMPLE)],
            text=True,
            capture_output=True,
            cwd=HERE,
            check=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report['stride_frames'], 24)
        self.assertAlmostEqual(report['speed_m_s'], 1.2)
        self.assertEqual(report['status'], 'plan_only')

    def test_reject_incomplete_or_ambiguous_measurements(self):
        validate = runpy.run_path(str(SCRIPT))['validate_plan']
        for field, bad in [
            ('source', ' '),
            ('observation', ''),
            ('cadence_spm', True),
            ('steps_per_stride', 0),
            ('stride_m', -1),
            ('torso_lean_deg', math.nan),
            ('follow_through_frames', [1]),
            ('direction', [0, 0, 0]),
            ('mode', 'unknown'),
            ('loop', 'false'),
            ('end', 2),
            ('end', 27),
            ('limits_deg', {}),
            ('limits_deg', {'Wrist.L': {'Z': [15, -15]}}),
            ('contacts', []),
            ('tolerances', {'slide_m': math.inf}),
        ]:
            with self.subTest(field=field, bad=bad):
                plan = json.loads(EXAMPLE.read_text())
                plan[field] = bad
                with self.assertRaises(ValueError):
                    validate(plan)

    def test_contact_windows(self):
        validate = runpy.run_path(str(SCRIPT))['validate_plan']
        for start, end, loop in [
            (2, 2, True),
            (0, 7, True),
            (4, 26, True),
            (24, 2, False),
            (25, 1, True),
        ]:
            with self.subTest(start=start, end=end):
                plan = json.loads(EXAMPLE.read_text())
                plan['contacts'][0].update(start=start, end=end)
                plan['loop'] = loop
                with self.assertRaises(ValueError):
                    validate(plan)

    @unittest.skipUnless(BLENDER, 'Blender required for evaluated motion checks')
    def test_blender_motion_checks(self):
        with tempfile.TemporaryDirectory(dir=HERE) as scratch:
            # Exercise the same isolated script path used by a relocated skill.
            script = shutil.copy(SCRIPT, scratch)
            cmd = [
                BLENDER,
                '--background',
                '--factory-startup',
                '--disable-autoexec',
                '--python-exit-code',
                '1',
                '--python',
                str(HERE / 'fixtures/locomotion_blender.py'),
                '--python',
                script,
                '--',
                str(EXAMPLE),
            ]
            for broken in (False, True):
                with self.subTest(broken=broken):
                    result = subprocess.run(
                        cmd,
                        cwd=scratch,
                        text=True,
                        capture_output=True,
                        timeout=60,
                        env=dict(os.environ, TMPDIR=scratch, BREAK_PLANT=str(int(broken))),
                    )
                    log = result.stdout + result.stderr
                    self.assertEqual(result.returncode, int(broken), log)
                    reports = [
                        json.loads(line)
                        for line in result.stdout.splitlines()
                        if line.startswith('{') and '"status"' in line
                    ]
                    self.assertEqual(len(reports), 1, log)
                    (report,) = reports
                    self.assertEqual(report['status'], 'fail' if broken else 'pass', log)
                    self.assertEqual(report['samples'], 25)
                    if broken:
                        self.assertEqual(report['failures'], ['slide_m'])
                        self.assertEqual(report['peaks']['slide_m']['frame'], 5)
                        self.assertEqual(report['peaks']['slide_m']['bone'], 'Foot.L')


if __name__ == '__main__':
    unittest.main()
