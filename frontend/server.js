import {createServer} from 'node:http';
import {readFileSync} from 'node:fs';
const api = new URL(process.env.API_BASE).origin;
const files = new Map([
  ['/', ['text/html', readFileSync('public/index.html')]],
  ['/app.js', ['text/javascript', readFileSync('public/app.js')]],
  ['/style.css', ['text/css', readFileSync('public/style.css')]],
  ['/config.json', ['application/json', JSON.stringify({api})]]
]);
createServer((req,res)=>{
  const file = files.get(req.url);
  if (!file) {res.writeHead(404); return res.end();}
  res.writeHead(200, {'Content-Type':file[0]+'; charset=utf-8','Cache-Control':'no-store'});
  res.end(file[1]);
}).listen(Number(process.env.WEB_PORT),'127.0.0.1');
