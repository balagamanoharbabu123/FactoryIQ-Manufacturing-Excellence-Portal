import unittest
from fastapi.testclient import TestClient
from app.main import app

class API(unittest.TestCase):
    def setUp(self):
        self.c=TestClient(app)
        self.addCleanup(self.c.close)
    def login(self,name):
        r=self.c.post('/api/auth/login',json={'email':name+'@factoryiq.test','password':'FactoryIQ!2026'})
        self.assertEqual(r.status_code,200,r.text)
        self.c.headers['Authorization']='Bearer '+r.json()['token']
    def test_frontend(self):
        self.assertIn('importmap',self.c.get('/').text)
        self.assertIn('javascript',self.c.get('/ui/main.js').headers['content-type'])
        self.assertEqual(self.c.get('/ui/secret.env').status_code,404)
        self.assertEqual(self.c.get('/backend/demo/factoryiq.sqlite3').status_code,404)
    def test_admin_first_login_and_dashboard(self):
        self.login('admin')
        self.assertEqual(self.c.get('/api/auth/me').json()['role'], 'Super Admin')
        data = self.c.get('/api/analytics/executive').json()
        self.assertEqual(len(data['projects']), 15)
        self.assertEqual(len(data['production_records']), 100)
        self.assertGreater(len(data['notifications']), 1)
        self.login('admin')
        self.assertEqual(self.c.get('/api/notifications').json()['total'], len(data['notifications']))

    def test_login(self):
        self.assertEqual(self.c.get('/api/projects').status_code,401)
        self.login('customer')
        self.assertEqual(self.c.get('/api/projects').json()['total'],8)
        self.assertEqual(self.c.get('/api/projects/2').status_code,404)
        self.assertEqual(self.c.post('/api/users',json={}).status_code,403)
        self.assertEqual(self.c.get('/api/documents/2/download').status_code,404)
        self.assertEqual(self.c.post('/api/auth/logout').status_code,200)
        self.assertEqual(self.c.get('/api/projects').status_code,401)
    def test_crud(self):
        self.login('admin')
        d=dict(project=1,name='Example',category='FAQ',body='Read the checklist')
        r=self.c.post('/api/knowledge_articles',json=d)
        self.assertEqual(r.status_code,201,r.text)
        url='/api/knowledge_articles/'+str(r.json()['id'])
        d['body']='Updated'
        self.assertEqual(self.c.put(url,json=d).status_code,200)
        self.assertEqual(self.c.get(url).json()['body'],'Updated')
        self.assertEqual(self.c.delete(url).status_code,200)
        self.assertEqual(self.c.get(url).status_code,404)
        self.assertEqual(self.c.post('/api/inspections',json={}).status_code,422)
    def test_upload(self):
        self.login('engineering')
        url='/api/documents/1/'
        self.assertEqual(self.c.post(url+'upload',files={'file':('a.exe',b'no')}).status_code,422)
        self.assertEqual(self.c.post(url+'upload',files={'file':('a.txt',b'sample')}).status_code,200)
        for state in ['Submitted','Approved']:
            self.assertEqual(self.c.post(url+'review',json={'decision':state,'comment':'Checked'}).status_code,200)
        self.login('customer')
        self.assertEqual(self.c.get(url+'download').content,b'sample')
        self.assertEqual(len(self.c.get('/api/analytics/executive').json()['projects']),8)
