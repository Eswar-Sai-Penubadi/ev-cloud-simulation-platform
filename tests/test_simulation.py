"""Regression checks for the model and its standalone command line interface."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from simulator.model import run_simulation

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = json.loads((ROOT / 'simulator/sample_scenario.json').read_text())


class SimulationTests(unittest.TestCase):
    def test_sample_matches_reference(self):
        expected = json.loads((ROOT / 'examples/city_kpis.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/run_simulation.py'), '--output-dir', temp],
                check=True, capture_output=True, text=True,
            )
            report = json.loads((Path(temp) / 'local_simulation_kpis.json').read_text())
            result = json.loads(Path(report.pop('result_file')).read_text())
            self.assertEqual(report, expected)
            self.assertEqual(len(result['series']), expected['sample_count'])

    def test_deterministic_telemetry(self):
        scenario = dict(SAMPLE, duration_s=60)
        series = run_simulation(scenario)['series']
        self.assertEqual(series, run_simulation(scenario)['series'])
        self.assertEqual([p['t'] for p in series], list(range(60)))
        self.assertTrue(all(0 <= p['soc'] <= 1 for p in series))

    def test_payload_changes_energy_on_the_same_route(self):
        light = run_simulation(dict(SAMPLE, payload_kg=0))
        heavy = run_simulation(dict(SAMPLE, payload_kg=500))
        self.assertEqual(light['distance_km'], heavy['distance_km'])
        self.assertGreater(light['series'][-1]['soc'], heavy['series'][-1]['soc'])

    def test_poor_cooling_increases_final_temperature(self):
        normal = run_simulation(SAMPLE)
        impaired = run_simulation(dict(SAMPLE, fault='poor_cooling'))
        self.assertGreater(impaired['series'][-1]['temp_c'], normal['series'][-1]['temp_c'])

    def test_invalid_duration(self):
        for duration in (0, 7201):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                run_simulation(dict(SAMPLE, duration_s=duration))
