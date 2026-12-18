const $=id=>document.getElementById(id), esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const cats=['Técnico','Microtarefas','Casa e robótica'],date=s=>s?new Date(s).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short',timeZone:'America/Sao_Paulo'}):'Sem coleta'
const dialog=document.querySelector('dialog'),jobs=data.jobs,filters=['query','cat','area','pay']
let saved=new Set(),tab='pick',limit=24
try{saved=new Set(JSON.parse(localStorage.getItem('lab.saved')||'[]'))}catch{}
const stale=j=>j.stale||Date.now()-Date.parse(j.checked)>172800000||(j.end&&Date.parse(j.end)<Date.now())
$('date').textContent='Edição de '+date(data.time)+' · Brasília'
$('wave').innerHTML=Array.from({length:42},(_,i)=>`<path fill="none" stroke="${i%9?'#9ae6af':'#e0ff88'}" opacity=".65" stroke-width=".8" d="M0 ${184+i} C170 ${195-5*i} 165 ${-70+8*i} 320 ${110+i} S500 ${-35+i*4} 610 ${12+3*i}"/>`).join('')
const live=jobs.filter(j=>!stale(j)&&!j.pool)
$('status').textContent=`${live.length} anúncios recentes na coleta  ·  ${live.filter(j=>j.area==='Brasil').length} com Brasil indicado  ·  ${new Set(jobs.map(j=>j.name)).size} plataformas`+(data.sources.some(s=>s.error)?' · Coleta parcial':'')
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
function card(j){
 const i=jobs.indexOf(j),on=saved.has(j.url)
 return `<article><div class="meta"><span class="logo" aria-hidden="true">${esc(j.name[0])}</span>${esc(j.name)}<button class="save" aria-label="Salvar ${esc(j.title)}" aria-pressed="${on}" data-save="${i}"><svg width="20" height="20" viewBox="0 0 24 24" fill="${on?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8"><path d="M6 3H18V21L12 17L6 21Z" stroke-linejoin="round"/></svg></button></div>
 <h3>${esc(j.title)}</h3><div><span class="tag c${j.cat}">${cats[j.cat]}</span> &nbsp; <small>${esc(j.area)}${j.pool?' · Cadastro':''}${stale(j)?' · Revalidar':''}</small></div>
 <p>${esc(j.note)}</p><div class="bottom"><b>${esc(j.pay||'Não divulgado')}</b><button data-detail="${i}" aria-label="Detalhes de ${esc(j.title)}">Detalhes ↗</button></div></article>`
}
function draw(){
 document.querySelectorAll('nav button').forEach(b=>{b.classList.toggle('active',b.dataset.tab===tab);b.setAttribute('aria-pressed',b.dataset.tab===tab)})
 const q=norm($('query').value.trim())
 const hits=jobs.filter(j=>(tab==='all'||(tab==='pick'?j.pick&&!stale(j):saved.has(j.url)))&&
 (!$('cat').value||$('cat').value==j.cat)&&(!$('area').value||$('area').value===j.area)&&
 (!$('pay').value||Boolean(j.pay)===($('pay').value==='1'))&&norm([j.title,j.name,j.note,cats[j.cat],j.area].join(' ')).includes(q))
 $('count').textContent=tab==='pick'?cats.map((c,i)=>c+' '+hits.filter(j=>j.cat===i).length).join('   ·   '):hits.length+' resultados'
 $('list').innerHTML=hits.slice(0,limit).map(card).join('')||`<div class="empty">${tab==='saved'&&!saved.size?'Use o ícone de marcador para salvar uma vaga.':'Nenhuma oportunidade nesta seleção.'}<br><button data-tab="all">Ver catálogo completo</button></div>`
 $('more').hidden=hits.length<=limit
}
function reset(){filters.forEach(k=>$(k).value='');limit=24;draw()}
filters.forEach(k=>$(k).oninput=()=>{limit=24;draw()})
$('more').onclick=()=>{limit+=24;draw()}
$('clear').onclick=reset
function show(title,html){
 $('body').innerHTML=`<h2 id="heading">${esc(title)}</h2>`+html
 dialog.showModal();dialog.scrollTop=0
}
document.onclick=e=>{
 const b=e.target.closest('button');if(!b)return
 const {tab:t,save,detail}=b.dataset
 if(t){tab=t;reset()}
 if(save){
 const url=jobs[save].url
 if(saved.has(url))saved.delete(url);else saved.add(url)
 try{localStorage.setItem('lab.saved',JSON.stringify([...saved]))}catch{$('status').textContent='Favoritos disponíveis somente nesta sessão.'}
 draw();document.querySelector('[data-save="'+save+'"]')?.focus()
 }
 if(detail){
 const j=jobs[detail]
 show(j.title,`<b>${esc(j.name)} · ${cats[j.cat]} · ${esc(j.area)}</b>
 <p>${esc(j.pay||'Valor não divulgado')}${j.pool?' · Cadastro sem garantia de tarefas':''}</p>
 <b>Atividade e requisitos</b><p>${esc(j.note)}</p>
 <b>Como começar</b><p>${['Prepare seu currículo e exemplos de trabalho que possa compartilhar. Confira os testes técnicos e o contrato.','Confira o guia de qualidade e faça o teste de qualificação na plataforma. Verifique a unidade de pagamento antes de trabalhar.','Confira os modelos de celular aceitos e peça as regras de aprovação. Faça um teste em um ambiente sem pessoas, documentos ou telas expostas.'][j.cat]}</p>
 <p>${j.area==='Brasil'?'Brasil indicado na fonte.':'Confirme se aceitam residentes no Brasil e o idioma exigido.'} ${esc(j.loc)} ${j.end?'Prazo '+date(j.end)+' (Brasília)':''}</p>
 <p>${stale(j)?'Dados desatualizados. Revalide na fonte. ':''}Consulta em ${date(j.checked)} (Brasília).</p>
 <a class="cta" href="${esc(j.url)}" target="_blank" rel="noopener noreferrer">${j.pool?'Ver cadastro':'Ver anúncio e candidatura'} ↗</a>`)
 }
}
$('sources').onclick=()=>show('Fontes e coleta',`<p>${data.sources.reduce((n,s)=>n+(s.error?0:s.total),0).toLocaleString('pt-BR')} registros lidos na última coleta automática. As contagens abaixo mostram anúncios filtrados e totais por painel. Horário de Brasília.</p>`+
data.sources.map(s=>`<div class="line"><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)} ↗</a> ${s.kept} / ${s.total} · ${s.error?'Falha · cache ':''}${date(s.checked)}</div>`).join('')+
`<h3>Pesquisa complementar</h3><p>${esc([...new Set(jobs.filter(j=>!data.sources.some(s=>s.name===j.name)).map(j=>j.name))].join(', '))}. Confira a data e o link de cada registro nos detalhes.</p><p>Na seleção entram até quatro vagas técnicas, duas digitais e duas domésticas com Brasil indicado. Cadastros, falhas e consultas com mais de 48 horas ficam fora. A coleta não comprova disponibilidade de tarefas nem cobre todo o mercado. Os textos automáticos podem aparecer no idioma original.</p>`)
draw()
