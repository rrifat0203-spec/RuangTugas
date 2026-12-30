// Jalankan setelah dua server lokal aktif. Tidak mencetak token.
import assert from 'node:assert/strict';
const web = 'http://127.0.0.1:'+process.env.WEB_PORT;
for (const path of ['/', '/app.js', '/style.css']) {
  assert.equal((await fetch(web+path)).status,200);
}
assert.equal((await fetch(web+'/.env')).status,404);
const {api} = await (await fetch(web+'/config.json')).json();
assert.equal(api,'http://127.0.0.1:'+process.env.API_PORT);
const request = (key, method='GET', path='', data) => fetch(api+'/tasks'+path,{
  method, redirect:'error',headers:{Origin:web,Authorization:'Bearer '+key,'Content-Type':'application/json'},
  body:JSON.stringify(data)
});
const {TOKEN_A:a,TOKEN_B:b}=process.env;
const r=await request(a,'POST','',{title:'Uji koneksi sementara'});
assert.equal(r.status,201);
const {id}=await r.json();
try {
  assert.equal(r.headers.get('access-control-allow-origin'),web);
  assert.ok((await (await request(a)).json()).items.some(x=>x.id===id));
  assert.ok(!(await (await request(b)).json()).items.some(x=>x.id===id));
  assert.equal((await request(b,'DELETE','/'+id)).status,404);
  assert.equal((await request(a,'PATCH','/'+id,{done:true})).status,200);
} finally {
  assert.equal((await request(a,'DELETE','/'+id)).status,204);
}
console.log('LULUS: aset web, konfigurasi, CORS, CRUD dan isolasi dua tim');
