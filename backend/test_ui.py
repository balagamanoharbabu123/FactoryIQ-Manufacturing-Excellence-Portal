"""Offline checks for the static UI, without contacting any CDN."""
import json
import re
import unittest
from starlette.applications import Starlette
from starlette.testclient import TestClient
from app.web import attach_frontend, ASSETS

class BrowserFiles(unittest.TestCase):
    def setUp(self):
        app=Starlette()
        attach_frontend(app)
        self.c=TestClient(app)
        self.addCleanup(self.c.close)

    def test_module_graph(self):
        r=self.c.get('/')
        self.assertEqual(r.status_code,200)
        mapping=json.loads(r.text.split('<script type="importmap">')[1].split('</script>')[0])['imports']
        for name in ASSETS:
            response=self.c.get('/ui/'+name)
            self.assertEqual(response.status_code,200)
            if name.endswith('.css'):
                self.assertIn('text/css',response.headers['content-type'])
                continue
            self.assertIn('javascript',response.headers['content-type'])
            self.assertNotIn('import.meta.env',response.text)
            for module in re.findall(r"""from ['"]([^'"]+)['"]""",response.text):
                if module.startswith('./'):
                    self.assertIn(module[2:],ASSETS)
                else:
                    self.assertTrue(mapping[module].startswith('https://esm.sh/'))
        self.assertIn("'/api'",self.c.get('/ui/api.js').text)

    def test_private_files(self):
        for path in ['/ui/.env','/ui/factoryiq.sqlite3','/backend/app/main.py','/ui/%2e%2e%2fbackend%2f.env']:
            self.assertEqual(self.c.get(path).status_code,404)

if __name__=='__main__':
    unittest.main()
