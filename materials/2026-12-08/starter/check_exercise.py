from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('inspect_catalog.py')


def run(*args):
    return subprocess.run([sys.executable, '-B', str(SCRIPT), *args], cwd=SCRIPT.parent,
                          capture_output=True, text=True, check=False)


class StartupTests(unittest.TestCase):
    def test_valid_catalog(self):
        result = run('--data', 'catalog.json')
        self.assertEqual((result.returncode, result.stdout.strip()), (0, 'titles=2'))
        self.assertIn('stage=load status=ok', result.stderr)

    def test_missing_argument(self):
        result = run()
        self.assertEqual((result.returncode, result.stdout), (2, ''))
        self.assertNotIn('stage=load', result.stderr)

    def assert_load_failure(self, path, code):
        result = run('--data', str(path))
        self.assertEqual((result.returncode, result.stdout), (1, ''))
        self.assertEqual(result.stderr.splitlines(), ['stage=args status=ok',
                         f'stage=load status=error code={code}'])

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assert_load_failure(Path(directory) / 'absent.json', 'not_found')

    def test_invalid_json(self):
        self.assert_load_failure('broken.json', 'invalid_json')

    def test_directory_is_not_a_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assert_load_failure(directory, 'read_error')

    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'invalid.json'
            path.write_bytes(b'\xff')
            self.assert_load_failure(path, 'invalid_encoding')

    def test_valid_json_can_still_violate_catalog_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'wrong.json'
            path.write_text('{"titles": [42]}', encoding='utf-8')
            self.assert_load_failure(path, 'invalid_catalog')


if __name__ == '__main__':
    unittest.main()
