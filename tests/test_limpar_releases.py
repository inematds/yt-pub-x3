import datetime as dt
import importlib.util
import os
import unittest

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts', 'limpar-releases.py')
spec = importlib.util.spec_from_file_location('limpar_releases', P)
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


class Limpeza(unittest.TestCase):
    def test_prazo(self):  # s51 termina em 20/12/2026
        self.assertEqual(L.vencidas(['social-2026-s51'], dt.date(2027, 1, 17)), [])
        self.assertEqual(L.vencidas(['social-2026-s51'], dt.date(2027, 1, 18)), ['social-2026-s51'])

    def test_so_tags_semanais(self):
        self.assertEqual(L.vencidas(['social', 'v1.0.0', 'social-2026-s99', 'social-2026-s01-x'], dt.date(2030, 1, 1)), [])


if __name__ == '__main__':
    unittest.main()
