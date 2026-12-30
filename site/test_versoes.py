"""Simula a promoção de uma identidade sem publicar dados de teste."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from catalogo import assets, initial
from gerar import brands, build


class Publication(unittest.TestCase):
    def test_latest(self):
        def fixture(key, name, commit):
            files = assets(key, name, initial)
            if commit != initial:
                rel, data = files['horizontal-cor.svg']
                files['horizontal-cor.svg'] = (rel, data.replace(b'#1F67B0', commit.encode()))
            return files

        catalog = {key:{1:initial} for key in brands}
        with TemporaryDirectory() as temp, patch('gerar.assets', fixture):
            root = Path(temp)
            base = root/'compasso'
            build(root, catalog)
            original = (base/'v1/horizontal-cor.svg').read_bytes()
            archive = (base/'v1/kit.zip').read_bytes()
            catalog['compasso'].update({10:'#773344', 2:'#227744'})
            build(root, catalog)
            self.assertEqual(original, (base/'v1/horizontal-cor.svg').read_bytes())
            self.assertEqual(archive, (base/'v1/kit.zip').read_bytes())
            self.assertIn(b'#227744', (base/'v2/horizontal-cor.svg').read_bytes())
            self.assertIn(b'#773344', (base/'latest/horizontal-cor.svg').read_bytes())
            self.assertTrue((base/'v10/horizontal-cor.svg').samefile(base/'svg/compasso-cor.svg'))
            self.assertTrue((base/'v1/avatar-cor.png').samefile(base/'v10/avatar-cor.png'))
            self.assertTrue((base/'v10/kit.zip').samefile(base/'latest/kit.zip'))
            self.assertIn('/compasso/v1/horizontal-cor.svg', (base/'v1/index.html').read_text('utf-8'))
            for key in brands:
                index = json.loads((root/key/'versoes.json').read_text('utf-8'))
                self.assertEqual(index['latest'], 'v10' if key=='compasso' else 'v1')
            catalog['compasso'][11] = initial
            with self.assertRaisesRegex(ValueError, 'Identidade repetida'):
                build(root, catalog)


if __name__ == '__main__':
    unittest.main()
