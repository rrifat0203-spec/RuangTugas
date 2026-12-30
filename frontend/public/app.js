const $=s=>document.querySelector(s);
const kinds={tasks:'tugas',projects:'proyek',members:'anggota'};
let key='',tab='tasks',edit=null,data={},busy=false;
async function request(path,method='GET',body){
  const {api}=await (await fetch('/config.json')).json();
  const res=await fetch(api+'/'+path,{method,headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(res.status===204)return;
  const result=await res.json();
  if(!res.ok)throw Error(typeof result.detail==='string'?result.detail:'Periksa kembali data yang diisi.');
  return result;
}
async function run(action){
  if(busy)return;
  busy=true;
  $('#error').textContent='';
  $('#board').inert=true;
  try{
    if(action)await action();
    const pairs=await Promise.all(Object.keys(kinds).map(async k=>[k,await request(k)]));
    data=Object.fromEntries(pairs);
    $('#team').textContent=data.tasks.team;
    $('#login').hidden=true;
    $('#board').hidden=$('#out').hidden=false;
    $('#key').value='';
    render();
  }catch(e){$('#error').textContent=e instanceof TypeError?'Periksa koneksi ke API.':e.message}
  finally{busy=false;$('#board').inert=false}
}
function fill(row){
  edit=row?.id??null;
  $('#title').value=row?.title??'';
  $('#project').value=row?.project_id??'';
  $('#member').value=row?.member_id??'';
  $('#cancel').hidden=!row;
  $('#save').textContent=row?'Simpan':'+ Tambah';
  if(row)$('#title').focus();
}
function render(){
  const tasks=tab==='tasks',items=data[tab].items,done=items.filter(x=>x.done).length;
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active',b.dataset.tab===tab));
  $('#head').textContent='Daftar '+kinds[tab];
  $('#count').textContent=tasks?done+' dari '+items.length+' selesai':items.length+' '+kinds[tab];
  $('progress').hidden=!tasks;
  $('progress').max=items.length||1;
  $('progress').value=done;
  $('#title').placeholder=(tasks?'Judul ':'Nama ')+kinds[tab];
  for(const [k,label] of [['project','Tanpa proyek'],['member','Belum ditugaskan']]){
    const select=$('#'+k);
    select.hidden=!tasks;
    select.replaceChildren(new Option(label,''),...data[k+'s'].items.map(x=>new Option(x.title,x.id)));
  }
  fill();
  $('ul').replaceChildren();
  $('#empty').hidden=!!items.length;
  $('#empty').textContent='Belum ada '+kinds[tab]+'. Tambahkan melalui formulir di atas.';
  for(const x of items){
    const li=document.createElement('li'),box=document.createElement('div'),name=document.createElement('span'),path=tab+'/'+x.id;
    name.textContent=x.title;
    box.append(name);
    if(tasks){
      const check=document.createElement('input'),info=document.createElement('em');
      check.type='checkbox';check.checked=x.done;check.setAttribute('aria-label','Selesai '+x.title);
      check.onchange=()=>{check.checked=x.done;run(()=>request(path,'PATCH',{done:!x.done}))};
      li.append(check);
      info.textContent=(x.project||'Tanpa proyek')+'  ·  '+(x.member||'Belum ditugaskan');
      box.append(info);
    }
    li.append(box);
    for(const label of ['Ubah','Hapus']){
      const btn=document.createElement('button');
      btn.textContent=label;
      btn.onclick=()=>{
        if(label==='Ubah')fill(x);
        else if(confirm('Hapus '+x.title+'?'))run(()=>request(path,'DELETE'));
      };
      li.append(btn);
    }
    $('ul').append(li);
  }
}
$('#auth').onsubmit=e=>{e.preventDefault();key=$('#key').value.trim();run()};
$('#out').onclick=()=>location.reload();
$('#cancel').onclick=()=>fill();
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;$('#error').textContent='';render()});
$('#entry').onsubmit=e=>{
  e.preventDefault();
  const body={title:$('#title').value.trim()};
  if(tab==='tasks')Object.assign(body,{project_id:Number($('#project').value)||null,member_id:Number($('#member').value)||null});
  run(()=>request(edit?tab+'/'+edit:tab,edit?'PATCH':'POST',body));
};
