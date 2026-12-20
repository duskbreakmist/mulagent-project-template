const $=s=>document.querySelector(s)
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const states={todo:'待办',in_progress:'进行中',blocked:'阻塞',review:'待验收',done:'完成',cancelled:'已取消'}
const tabs=['模块进度','任务看板','任务树','最近更新','负责人','项目概览','经验与反馈']
let data={projects:[]}, selected='', tab=5, pending, loading=false
function pick(){return data.projects.filter(p=>!selected||p.path===selected)}
function button(label,cmd,on=false,cls=''){
 return `<button data-cmd="${cmd}" class="${on?'on ':''}${cls}">${esc(label)}</button>`
}
function group(rows,fn){
 const map=new Map()
 for(const t of rows){const k=fn(t);if(!map.has(k))map.set(k,[]);map.get(k).push(t)}
 return [...map]
}
function card(t){
 return `<details><summary><em class="${t.status}">${states[t.status]}</em> ${esc(t.priority)} ${esc(t.title||t.id)}
 <small>${esc(t.project)} · ${esc(t.owner||'未分配')} · ${esc(t.updated)}</small></summary>
 ${esc(t.id)} · ${esc(t.module||'未分类')}<p>${esc(t.summary)}</p><p class="warn">${esc(t.blocker)}</p><small>${esc(t.file)}</small></details>`
}
function tree(rows){
 const ids=new Set(rows.map(t=>t.id))
 const children=new Map(group(rows,t=>ids.has(t.parent)?t.parent:''))
 // 非递归遍历，异常父链也不会无限展开。
 const seen=new Set(), stack=(children.get('')||[]).map(t=>[t,0]).reverse()
 let html=''
 while(stack.length){
  const [t,level]=stack.pop()
  if(seen.has(t.id))continue
  seen.add(t.id)
  html+=`<div style="margin-left:${Math.min(level*18,110)}px">${card(t)}</div>`
  for(const sub of [...(children.get(t.id)||[])].reverse())stack.push([sub,level+1])
 }
 return html+rows.filter(t=>!seen.has(t.id)).map(card).join('')
}
function render(){
 const projects=pick(), q=$('#q').value.trim().toLowerCase()
 const match=o=>Object.values(o).join(' ').toLowerCase().includes(q)
 const all=projects.flatMap(p=>p.tasks.map(t=>({...t,project:p.name,root:p.path})))
 const rows=all.filter(match)
 $('#heading').textContent=selected?projects[0]?.name||'项目不可用':'项目总览'
 $('#list').innerHTML=button('▦　全部项目','all',!selected)+data.projects.map(p=>button(p.name,'pick:'+p.index,selected===p.path)).join('')
 $('#tabs').innerHTML=[5,0,1,2,3,4,6].map(i=>button(tabs[i],'tab:'+i,i===tab)).join('')
 const sum=k=>projects.reduce((n,p)=>n+(p[k]||0),0)
 $('#stats').innerHTML=[['项目',projects.length],['模块',sumModules()],['已完成 / 叶任务',sum('total')?sum('done')+' / '+sum('total'):'—'],['阻塞任务',all.filter(t=>t.status==='blocked').length]].map(([a,b])=>`<article><small>${a}</small><b>${b}</b></article>`).join('')
 function sumModules(){return projects.reduce((n,p)=>n+p.modules.length,0)}
 const warnings=projects.flatMap(p=>p.errors.map(e=>`<p class="warn">${esc(p.name)} · ${esc(e)}</p>`)).join('')
 let html=''
 if(tab===5){
  for(const p of projects){
   if(q&&!match({name:p.name,path:p.path})&&!p.modules.some(match)&&!p.tasks.some(match))continue
   const blocked=p.tasks.filter(t=>t.status==='blocked')
   const estimates=p.modules.filter(m=>!m.auto)
   const avg=estimates.length?Math.round(estimates.reduce((sum,m)=>sum+m.progress,0)/estimates.length):null
   const recent=[...p.modules,...p.tasks].map(t=>String(t.updated||'')).sort().pop()
   html+=`<section class="panel"><div class="line"><strong>${esc(p.name)}</strong>${button('查看模块 →','pick:'+p.index,false,'link')}</div>
   <small>${esc(p.path)}</small><div class="line"><p>叶任务完成　<b>${p.total?p.done+' / '+p.total:'暂无记录'}</b></p>
   <p>模块估算均值　${avg===null?'—':`<progress max="100" value="${avg}" style="--bar:#109782"></progress> ${avg}%`}</p>
   ${button('阻塞 '+blocked.length,'board:'+p.index,false,blocked.length?'warn':'link')}
   <small>最近更新　${esc(recent||'—')}</small></div>
   ${blocked.map(t=>`<div class="warn">${esc(t.title)}　${esc(t.blocker)}</div>`).join('')}</section>`
  }
 } else if(tab===6){
  const hub=data.hub||{environments:[],playbooks:[],lessons:[],feedbacks:[],signals:[]}
  for(const issue of hub.errors||[]) html+=`<div class="warn">${esc(issue)}</div>`
  const selNames=new Set(projects.map(p=>p.name))
  const byProj=list=>list.filter(x=>(!selected||selNames.has(x.project))&&match(x))
  const envs=hub.environments.filter(match), plays=hub.playbooks.filter(match)
  const lessons=byProj(hub.lessons), fbs=byProj(hub.feedbacks), sigs=byProj(hub.signals)
  const noteCard=(n,tag)=>`<details><summary><em>${esc(tag)}</em> <strong>${esc(n.title)}</strong> <small>${esc(n.scope||n.project||'')} · ${esc(n.updated||'')}</small></summary><p>${esc(n.summary||'暂无摘要')}</p>${n.headings?.length?`<small>章节：${esc(n.headings.join(' / '))}</small>`:''}<small>${esc(n.file)}</small></details>`
  html+=`<div class="cards"><section class="panel"><h2>系统与环境档案（本机私有） · ${envs.length}</h2><small>记录机器、OS、SSH/WSL 与本机工具路径，不混入工程经验</small>${envs.map(e=>noteCard(e,'环境')).join('')||'<p><small>暂无档案。可执行 mulagent_template memory init env &lt;名称&gt;</small></p>'}</section>`+
   `<section class="panel"><h2>跨工程领域手册（技术规律） · ${plays.length}</h2><small>仅沉淀「失败 → 根因 → 已验证解法」的可跨项目复用经验</small>${plays.map(p=>noteCard(p,'领域')).join('')||'<p><small>暂无手册。可执行 mulagent_template memory init playbook &lt;领域&gt;</small></p>'}</section></div>`+
   `<section class="panel"><h2>单工程经验索引（业务 docs/lessons.md） · ${lessons.length}</h2>${lessons.map(l=>noteCard(l,l.project)).join('')||'<small>已选工程暂无 docs/lessons.md。</small>'}</section>`+
   `<section class="panel"><div class="line"><h2>跨工程协议反馈与踩坑线索 · ${fbs.length+sigs.length}</h2><small>执行 mulagent_template digest 导出 config/feedback-digest.md 供母模板归纳</small></div>`+
   fbs.map(f=>`<details><summary><em>正式反馈</em> <strong>${esc(f.title)}</strong> <small>${esc(f.project)} · ${esc(f.author||'')} · ${esc(f.date||'')}</small></summary><p>问题：${esc(f.problem||'—')}</p><p>建议：${esc(f.suggestion||'—')}</p><small>${esc(f.file)}</small></details>`).join('')+
   sigs.map(s=>`<details><summary><em>${s.kind==='template_note'?'模板备注':'任务 Problems'}</em> <strong>${esc(s.task)}</strong> <small>${esc(s.project)} · ${esc(s.updated||'')}</small></summary><p>${esc(s.summary)}</p><small>${esc(s.file)}</small></details>`).join('')+
   (fbs.length||sigs.length?'':'<small>暂无跨工程反馈或非空任务 Problems／模板备注。</small>')+`</section>`
 } else if(tab===0){
  for(const p of projects){
   const mods=p.modules.map((m,i)=>({...m,i})).filter(m=>match(m)||(m.stats&&match(m.stats))||match({name:p.name}))
   if(q&&!mods.length)continue
   html+=`<div class="panel"><div class="line"><div><strong>${esc(p.name)}</strong>　<em>${p.total?`${p.done}/${p.total} 叶任务完成`:'暂无任务记录'}</em></div>
   <div>${p.external?'<small>工程 progress.json 只读</small>':button('＋ 本地模块','edit:'+p.index)}
   ${selected&&!p.builtin?button('移除登记','remove:'+p.index,false,'link'):''}</div></div>
   <p><small>${esc(p.path)}</small></p>`
   if(mods.length)html+=`<div class="scroll"><table><thead><tr><th>模块</th><th>进度</th><th>当前情况</th><th>来源</th><th>更新</th><th></th></tr></thead><tbody>`+mods.map(m=>{
    const v=m.progress, s=m.stats
    const counts=s?'<div><small>任务完成 '+s.done+' / '+s.total+' · '+s.progress+'%　'+esc(s.updated)+'</small></div>':''
    const note=s&&!m.auto&&s.summary?'<div>'+esc(s.summary)+'</div>':''
    return `<tr><td>${esc(m.name)} ${esc(m.priority)}</td><td><progress aria-label="${esc(m.name)}" value="${v}" max="100" style="--bar:${v>=80?'#109782':v>=40?'#dd9827':'#db6554'}"></progress>　${v}%</td><td>${esc(m.summary)}${note}${counts}</td><td><em>${m.auto?'任务统计':p.external?'工程估算':'本地估算'}</em></td><td><small>${esc(m.updated||'—')}</small></td><td>${m.auto?button('任务树','tree:'+p.index,false,'link'):p.external?'':button('编辑',`edit:${p.index}:${m.i}`,false,'link')}</td></tr>`
   }).join('')+'</tbody></table></div>'
   else html+='<small>添加本地模块，或在 .agents/tasks 中登记任务。</small>'
   html+='</div>'
  }
 }else if(rows.length){
  if(tab===1)html='<div class="board">'+Object.entries(states).map(([k,label])=>{
   const list=rows.filter(t=>t.status===k)
   return k==='cancelled'&&!list.length?'':`<div class="lane"><b class="${k}">${label} · ${list.length}</b>${list.map(card).join('')}</div>`
  }).join('')+'</div>'
  if(tab===2)html=group(rows,t=>t.root).map(([,ts])=>`<h2>${esc(ts[0].project)}</h2>${tree(ts)}`).join('')
  if(tab===3)html=rows.sort((a,b)=>b.updated.localeCompare(a.updated)).map(card).join('')
  if(tab===4)html='<div class="cards">'+group(rows,t=>t.owner||'未分配').map(([owner,ts])=>`<div><h2>${esc(owner)} · ${ts.length}</h2>${ts.map(card).join('')}</div>`).join('')+'</div>'
 }
 $('#view').innerHTML=warnings+(html||`<div class="panel">${q?'没有匹配项':!projects.length?'请先登记项目':'暂无正式任务。维护工程读取 docs/maintenance/tasks，业务工程读取 .agents/tasks。'}</div>`)
}
async function refresh(){
 if(loading)return
 loading=true
 try{
  const response=await fetch('/api'), next=await response.json()
  if(!response.ok)throw Error(next.error)
  if(JSON.stringify(next)!==JSON.stringify(data)){
   data=next
   if(!pick().length)selected=''
   render()
  }
  $('#sync').textContent='● 每 3 秒同步 · '+new Date().toLocaleTimeString()
 }catch(e){$('#sync').textContent='同步失败 · '+e.message}
 finally{loading=false}
}
const dialog=$('dialog')
function edit(action,index,j){
 const p=data.projects[index], m=p?.modules[j]
 pending={action,index,version:data.version}
 $('dialog h2').textContent=action==='add'?'登记项目':action==='remove'?'移除登记':m?'编辑本地估算':'新增本地模块'
 const field=(label,key,value='',extra='')=>`<label>${label}<input name="${key}" value="${esc(value)}" ${extra}></label>`
 $('#fields').innerHTML=action==='add'?field('项目名称（可选）','name')+field('含 .agents 的工程绝对路径','path','','required'):
 action==='remove'?`将删除「${esc(p.name)}」的登记和本地估算，工程文件保留。`:
 field('模块名称','name',m?.name,m?'readonly':'required')+field('进度 %','progress',m?.progress,'type="number" min="0" max="100" required')+field('当前情况','summary',m?.summary)+field('优先级（可选）','priority',m?.priority)
 $('[role=alert]').textContent=''
 dialog.showModal()
}
document.addEventListener('click',e=>{
 const cmd=e.target.dataset.cmd
 if(!cmd)return
 const [action,i,j]=cmd.split(':')
 if(action==='edit'||action==='remove')return edit(action,+i,j)
 if(action==='tab')tab=+i
 else{selected=action==='all'?'':data.projects[i].path;tab=action==='tree'?2:action==='board'?1:action==='all'?5:0;$('#q').value=''}
 render()
})
$('#add').onclick=()=>edit('add')
$('#cancel').onclick=()=>dialog.close()
$('#q').oninput=render
$('#form').onsubmit=async e=>{
 e.preventDefault()
 const body={...pending,...Object.fromEntries(new FormData(e.target))}
 if(body.action==='edit')body.progress=Number(body.progress)
 try{
  const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  if(!r.ok)throw Error((await r.json()).error)
  dialog.close()
  if(body.action!=='edit'){selected='';tab=0}
  $('#q').value=''
  await refresh()
  render()
 }catch(err){$('[role=alert]').textContent=err.message}
}
refresh()
setInterval(refresh,3000)
