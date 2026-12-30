import os
from secrets import token_hex
import unittest
from fastapi.testclient import TestClient

a, b = token_hex(24), token_hex(24)
os.environ.update(TOKEN_A=a, TOKEN_B=b,
                  WEB_ORIGIN="http://127.0.0.1:5173")
from app import app

client = TestClient(app)
A, B = [{"Authorization": "Bearer "+key} for key in (a,b)]


class TestAPI(unittest.TestCase):
    def test_access(self):
        for h in ({}, {"Authorization": "Bearer salah"}):
            self.assertEqual(client.get("/tasks", headers=h).status_code, 401)

    def test_input(self):
        for data in ({"title":" "}, {"title":"x"*121}, {"title":"ok","tenant":"Tim B"}):
            self.assertEqual(client.post("/tasks", headers=A, json=data).status_code, 422)

    def test_isolation(self):
        r = client.post("/tasks", headers=A, json={"title":"Tinjau laporan"})
        self.assertEqual(r.status_code, 201)
        path = "/tasks/"+str(r.json()["id"])
        self.assertEqual(client.get("/tasks", headers=B).json()["items"], [])
        self.assertEqual(client.patch(path, headers=B, json={"done":True}).status_code, 404)
        self.assertEqual(client.delete(path, headers=B).status_code, 404)
        self.assertEqual(client.get("/tasks", headers=A).json()["items"][0]["done"], 0)
        self.assertEqual(client.patch(path, headers=A, json={"done":True}).json()["done"], 1)
        self.assertEqual(client.delete(path, headers=A).status_code, 204)
        self.assertEqual(client.get("/tasks", headers=A).json()["items"], [])

    def test_cors(self):
        for origin, expected in (("http://127.0.0.1:5173",200),("https://example.org",400)):
            r = client.options("/tasks", headers={"Origin":origin,"Access-Control-Request-Method":"POST"})
            self.assertEqual(r.status_code,expected)

    def test_relations(self):
        ids = {}
        for kind in ('projects','members'):
            path = '/'+kind
            r = client.post(path, json={'title':'Baru'}, headers=A)
            self.assertEqual(r.status_code,201)
            n = r.json()['id']
            ids[kind[:-1]+'_id'] = n
            url = path+'/'+str(n)
            self.assertEqual(client.get(url,headers=B).status_code,404)
            self.assertEqual(client.patch(url,headers=A,json={'title':kind}).status_code,200)
        payload = dict(ids,title='Demo')
        self.assertEqual(client.post('/tasks',headers=B,json=payload).status_code,422)
        task = client.post('/tasks',headers=A,json=payload).json()
        self.assertEqual((task['project'],task['member']),('projects','members'))
        for field,n in ids.items():
            url = '/'+field[:-3]+'s/'+str(n)
            self.assertEqual(client.delete(url,headers=A).status_code,409)
            self.assertEqual(client.patch('/tasks/'+str(task['id']),headers=A,json={field:None}).status_code,200)
            self.assertEqual(client.delete(url,headers=A).status_code,204)
        client.delete('/tasks/'+str(task['id']),headers=A)
