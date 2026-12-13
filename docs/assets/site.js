'use strict';
(() => {
const {base,mode,robot} = document.body.dataset;
const all = window.REM;
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const icon = (id,size=18) => `<svg width="${size}" height="${size}" aria-hidden="true"><use href="${base}assets/icons.svg#${id}"/></svg>`;
const repo = 'https://github.com/chenxuh-autobot/REM-Robot_Embodiment_World';
const ext = (url,html) => `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${html}</a>`;
const read = (key,def) => { try { return JSON.parse(localStorage.getItem('rem.'+key)) ?? def; } catch { return def; } };
const store = (key,val) => { try { localStorage.setItem('rem.'+key, JSON.stringify(val)); } catch {} };
const url = new URL(location.href);
const params = url.searchParams;
const get = key => params.get(key) || '';
if(get('maker') && !all.some(r=>r.maker[0]===get('maker'))) params.delete('maker');
if(!['5','10','20','35','50','75','100'].includes(get('maxkg'))) params.delete('maxkg');
function update(key,val) {
  if (val) params.set(key,val); else params.delete(key);
  history.replaceState(null,'',url);
}
let lang = get('lang') ? Number(get('lang')==='zh') : Number(read('lang',0)===1);
if (get('lang')) store('lang',lang);
const t = (en,zh) => lang ? zh : en;
const label = pair => esc(pair[lang]);
const main = $('#main');
const ids = new Map(all.map(r=>[r.id,r]));
const models = new Map(all.flatMap(r=>r.models.map(m=>[r.id+':'+m.id,{r,m}])));
const keyOf = (r,m) => r.id+':'+m.id;
const href = (r,m) => base+'robots/'+r.id+'/?model='+m.id;
const photo = (r,cls='',eager=false) => `<img class="${cls}" src="${base}assets/media/${r.id==='unitree-g1' && cls==='cover'?'g1-catalog.png':r.photo}" alt="${label(r.name)}" loading="${eager?'eager':'lazy'}" decoding="async">`;
const saved = new Set(read('saved',[]).filter(id=>ids.has(id)));
const selection = get('models') ? get('models').split(',') : read('compare',[]);
let compared = [...new Set(selection.filter(k=>models.has(k)))].slice(0,4);
const comparisonUrl = () => base+'compare/'+(compared.length?'?models='+encodeURIComponent(compared.join(',')):'');
let timer;
function toast(text) {
  $('#toast').textContent=text;
  $('#toast').classList.add('visible');
  clearTimeout(timer);
  timer=setTimeout(()=>$('#toast').classList.remove('visible'),2200);
}
const categories = {
  '':['All categories','全部形态','layout-grid'],
  compact:['Compact humanoids','半尺寸人形','bot'],
  humanoid:['Full-size humanoids','全尺寸人形','person-standing'],
  'wheeled-humanoid':['Wheeled humanoids','轮式人形','accessibility'],
  arm:['Single arms','单臂机械臂','workflow'],
  bimanual:['Bimanual systems','双臂机械臂','component'],
  quadruped:['Quadrupeds','四足机器人','dog'],
  wheeled:['Wheel-legged','轮足机器人','bike']
};
const kinds = {SDK:['SDK','SDK'],仿真:['Simulation','仿真'],驱动:['Drivers','驱动'],文档:['Documentation','文档'],数据:['Datasets','数据'],论文:['Papers','论文'],硬件:['Hardware','硬件']};
const fields = {
  height:['Height','高度'],weight:['Mass','重量'],joint_dof:['Degrees of freedom','自由度'],dof:['Degrees of freedom','自由度'],
  dimensions:['Dimensions','尺寸'],arm_payload:['Arm payload','单臂负载'],dual:['Combined arm load','双臂合计负载'],lift:['Lifting capacity','举升能力'],
  body_payload:['Body payload','整机负载'],reach:['Reach / workspace','臂展与工作空间'],work_height:['Working height','作业高度'],repeatability:['Repeatability','重复定位精度'],
  walk_speed:['Travel speed','移动速度'],tool_speed:['Arm speed','机械臂速度'],endurance:['Runtime / power','续航与供电'],max_torque:['Joint torque','关节扭矩'],
  end_effector:['End effector','末端执行器'],base_drive:['Base drive','底盘驱动'],terrain:['Terrain limits','通过能力'],wheel_diameter:['Wheels','轮径与轮胎'],wheel_torque:['Wheel torque','轮端扭矩'],protection:['Ingress protection','防护等级'],
  compute:['Compute platform','计算平台'],ai_power:['AI performance','AI 算力'],sensors:['Sensors','传感器'],bus:['Communication','通信接口'],
  sdk:['SDK access','SDK 权限'],ros2:['ROS 2','ROS 2'],torque_control:['Torque control','力矩控制'],policy_deploy:['Policy deployment','策略部署'],urdf:['URDF','URDF'],isaac_lab:['Isaac Lab','Isaac Lab'],mujoco:['MuJoCo','MuJoCo'],rl_training:['RL training','强化学习训练'],teleop_data:['Teleoperation & data','遥操作与数采'],
  use:['Applications','应用场景'],price:['Published pricing','公开售价'],production:['Availability','供货情况']
};
const groups = [
  [['Mechanics & motion','机械与运动'],'height weight joint_dof dimensions arm_payload dual lift body_payload reach work_height repeatability walk_speed tool_speed endurance max_torque end_effector base_drive terrain wheel_diameter wheel_torque protection'],
  [['Hardware & perception','硬件与感知'],'compute ai_power sensors bus'],
  [['Development & simulation','开发与仿真'],'sdk ros2 torque_control policy_deploy urdf isaac_lab mujoco rl_training teleop_data']
];
const keys = groups.flatMap(g=>g[1].split(' '));
function facts(r,m) {
  const f = {...r.common,...m.fields};
  if (r.category==='arm' && f.walk_speed) { f.tool_speed=f.walk_speed; delete f.walk_speed; }
  if (['galbot-s1','ubtech-walker-s2','booster-t2'].includes(r.id)) {
    f.dual=f.body_payload || f.arm_payload;
    delete f.arm_payload; delete f.body_payload;
  }
  if (r.id==='toddlerbot' && f.arm_payload?.[1].includes('整机搬举')) {
    f.lift=f.arm_payload; delete f.arm_payload;
  }
  return f;
}
function header() {
  document.documentElement.lang=t('en','zh-CN');
  $('.skip').textContent=t('Skip to content','跳到主要内容');
  const link=(id,path,ico,name) => `<a href="${path}" ${mode===id?'aria-current="page"':''}>${icon(ico)}${name}</a>`;
  $('.nav').innerHTML=`<div class="wrap bar"><a class="brand" href="${base}"><img src="${base}assets/rem.svg" alt="" width="32" height="32">REM</a>
    <nav>${link('catalog',base,'layout-grid',t('Catalog','本体目录'))}
    ${link('compare',comparisonUrl(),'git-compare-arrows',t('Compare','型号对比')+'<b id="count">'+compared.length+'</b>')}
    ${link('guide',base+'about/','book-open',t('Reading guide','查阅指南'))}</nav>
    <div class="utility"><a class="saved" href="${base}catalog/?saved=1" aria-label="${t('Saved platforms','我的收藏')}">${icon('bookmark')}<span>${t('Saved','我的收藏')}</span></a>
    <button data-action="lang" lang="${t('zh-CN','en')}">${icon('globe')}${t('中文','English')}</button>
    ${ext(repo,icon('github',20)+'<span class="sr">GitHub</span>')}</div></div>`;
  $('footer').innerHTML=`<div class="wrap">${t('REM · Robot Embodiment World','REM · 机器人本体世界')}<a href="${base}about/#media">${t('Image credits','图像来源')}</a>${ext(repo,'GitHub ↗')}</div>`;
}
const downloadButton = () => `<button class="outline" data-action="export">${icon('download',16)}${t('Export CSV','导出 CSV')}</button>`;
const saveButton = r => `<button class="save" aria-label="${t('Save ','收藏 ')}${label(r.name)}" data-save="${r.id}" aria-pressed="${saved.has(r.id)}">${icon('bookmark',19)}</button>`;
const addButton = (r,m) => {
  const k=keyOf(r,m), active=compared.includes(k);
  return `<button class="add" data-add="${k}" aria-pressed="${active}">${icon(active?'check':'plus',16)}${active?t('Added','已加入'):t('Compare','对比')}</button>`;
};
function ref(r,f) {
  return `<a class="ref" href="#ref-${f[2]}" title="${esc(r.sources[f[2]-1])}">[${f[2]}]</a>`;
}
function select(name,options,current,attrs='') {
  return `<select aria-label="${name}" ${attrs}>${options.map(([v,str])=>`<option value="${esc(v)}" ${v===current?'selected':''}>${str}</option>`).join('')}</select>`;
}
const chooseModel=(r,m,attr)=>select(t('Configuration','选择型号'),r.models.map(item=>[item.id,label(item.name)]),m.id,attr);
const normalize = s=>s.normalize('NFKC').toLowerCase().replace(/[\s_‐‑–-]/g,'');
let results=[], chosen=new Map(), drawer=false, visible=12;
function mass(r,m) {
  const value=facts(r,m).weight?.[1];
  if (!value || /kg[+／]|非整套|巡检载荷/.test(value)) return NaN;
  const match=value.match(/^(?:机械臂|净重)?[ 约≈≤]*(\d+(?:\.\d+)?)(?: ±(\d+(?:\.\d+)?))? kg/);
  return match ? Number(match[1])+Number(match[2]||0) : NaN;
}
function comparisonBar() {
  $('#selection')?.remove();
  if (!compared.length || !['catalog','detail'].includes(mode)) return;
  main.insertAdjacentHTML('beforeend', `<div id="selection">
    <a href="${comparisonUrl()}">${icon('git-compare-arrows')}${t('Compare models','查看对比')} (${compared.length}/4) ${icon('arrow-right',16)}</a>
    <button data-action="empty" aria-label="${t('Clear comparison','清空对比')}">${icon('x',16)}</button></div>`);
}
const metricLabel = key=> key==='joint_dof'?t('DoF','自由度'):key==='reach'?t('Reach','臂展'):label(fields[key]);
function brief(key,text) {
  if (key==='weight') {
    if (/非整套|kg／臂|巡检载荷/.test(text)) return;
    return text.match(/[≤≈约]?[ ]*\d+(?:\.\d+)?(?: ±\d+(?:\.\d+)?)? kg[+]?/)?.[0].trim().replace('约','≈');
  }
  if (key==='joint_dof') {
    const found=text.match(/^(?:机身 |全身|共 |约 )?(\d+(?:[–＋+]\d+)?)(?![\d.])/);
    if (found && !/^(?:\d+ 条|\d+ 个腿|\d+ 个旋转轴 \+|\d+ 个上身)/.test(text)) return found[1];
    return text.match(/共 (\d+) 轴/)?.[1];
  }
  const unit={height:'cm|mm|m',weight:'kg',reach:'mm|m',arm_payload:'kg|g',body_payload:'kg',endurance:'h',walk_speed:'m/s|km/h',max_torque:'N·m',ai_power:'TOPS|TFLOPS',repeatability:'mm'}[key];
  if (!unit || /不适用|未单列|未给|示范|演示|展示|测试|控制箱|每臂约|每条|示教|配置另计/.test(text)) return;
  const match=text.match(new RegExp('([±≈约<>≤≥]?\\s*\\d+(?:[.]\\d+)?(?:[–~]\\d+(?:[.]\\d+)?)?)\\s*('+unit+')(?![a-z])','i'));
  if (match) return match[1].trim().replace('约','≈').replace(/ +/g,'')+' '+match[2];
}
function stats(r,m) {
  const f=facts(r,m);
  const order= r.category==='arm' ? ['joint_dof','reach','arm_payload','weight','repeatability'] :
    ['quadruped','wheeled'].includes(r.category) ? ['weight','walk_speed','body_payload','max_torque','endurance','height'] :
    ['height','weight','joint_dof','arm_payload','walk_speed','endurance','max_torque','ai_power'];
  const list=[];
  for (const k of order) {
    if (!f[k]) continue;
    const v=brief(k,f[k][1]);
    if (v) list.push(`<div title="${label(f[k])}"><dt>${metricLabel(k)}</dt><dd>${esc(v)}</dd></div>`);
    if (list.length===3) break;
  }
  if (list.length<2) list.push(`<div><dt>${t('Sources','资料来源')}</dt><dd>${r.sources.length}</dd></div>`);
  if (list.length<2) list.push(`<div><dt>${t('Year','记录年份')}</dt><dd>${r.date.slice(0,4)}</dd></div>`);
  return list.join('');
}
function card({r,m},i) {
  return `<article class="card" data-card="${r.id}">
    <div class="stage"><span class="kind">${label(categories[r.category])}</span>${saveButton(r)}
      <a href="${href(r,m)}" tabindex="-1" aria-hidden="true">${photo(r,'cover',i<6)}</a></div>
    <div class="meta"><h3><a href="${href(r,m)}">${label(r.name)}${icon('arrow-up-right',17)}</a></h3>
    <p>${label(r.maker)}</p></div><dl class="stats">${stats(r,m)}</dl>
    <div class="cardfoot">${r.models.length>1?chooseModel(r,m,'data-pick="'+r.id+'"'):'<span>'+label(m.name)+'</span>'}${addButton(r,m)}</div>
   </article>`;
}
function catalog() {
  const category = Object.hasOwn(categories,get('category'))?get('category'):'';
  const makers = new Map(all.map(r=>[r.maker[0],label(r.maker)]));
  const tools = ['sdk','sim','data','paper'];
  main.innerHTML=`<section class="hero" data-enter><div class="wrap">
    <div class="intro"><h1>${t('Robot Embodiment Catalog','机器人本体目录')}</h1>
    <div class="totals">${icon('box')}${all.length} ${t('platforms','个本体')}<i></i>${icon('layers')}${models.size} ${t('configurations','种型号配置')}<i></i>${icon('building-2')}${makers.size} ${t('makers & labs','家厂商及实验室')}</div>
    <label class="search">${icon('search',21)}<input type="search" id="query" value="${esc(get('q'))}" aria-label="${t('Search catalog','检索目录')}" placeholder="${t('Search models, makers or specs…','搜索本体、厂商、参数或数据集…')}" autocomplete="off"><kbd>/</kbd></label></div>
    <div class="illustration" data-visual aria-hidden="true"><div class="blueprint"></div><i></i><i></i>
    ${['deep-x30','agibot-x2','ur5e'].map(id=>photo(ids.get(id),id,true)).join('')}</div>
    </div></section>
    <div class="wrap workspace">
    <button class="shade" data-action="filters" aria-label="${t('Close','关闭')}" hidden></button>
    <aside><div class="filtertop"><h2>${icon('sliders-horizontal')}${t('Filters','筛选')}</h2><button class="link" data-action="reset">${t('Reset','重置')}</button><button class="mobile" data-action="filters" aria-label="${t('Close','关闭')}">${icon('x')}</button></div>
    <h3>${t('Embodiment','本体形态')}</h3>
    ${Object.entries(categories).map(([id,c])=>`<button class="cat" data-cat="${id}" aria-pressed="${id===category}">${icon(c[2],17)}${label(c)}<small>${all.filter(r=>!id||r.category===id).length}</small></button>`).join('')}
    <div class="filtergroup"><h3><label for="maker">${t('Manufacturer / Lab','厂商与实验室')}</label></h3>
    ${select(t('Manufacturer','厂商'),[['',t('All manufacturers','全部厂商')],...[...makers].sort((a,b)=>a[0].localeCompare(b[0]))],get('maker'),'id="maker" data-param="maker"')}</div>
    <div class="filtergroup"><h3><label for="maxkg">${t('Mass limit','重量上限')}</label></h3>
    ${select(t('Mass limit','重量上限'),[['',t('Any mass','不限重量')],...['5','10','20','35','50','75','100'].map(v=>[v,'≤ '+v+' kg'])],get('maxkg'),'id="maxkg" data-param="maxkg"')}</div>
    <div class="filtergroup"><h3>${t('Resources','资料类型')}</h3>
    ${['SDK','仿真','数据','论文'].map((k,i)=>`<label><input type="checkbox" data-param="${tools[i]}" ${get(tools[i])==='1'?'checked':''}>${label(kinds[k])}</label>`).join('')}</div>
    <div class="filtergroup"><label><input type="checkbox" data-param="saved" ${get('saved')==='1'?'checked':''}>${t('Saved only','仅看收藏')}</label></div>
    <button class="mobile primary" data-action="filters">${t('Show results','查看结果')}</button></aside>
    <div class="results"><div class="toolbar"><button class="mobile outline" data-action="filters">${icon('sliders-horizontal',16)}${t('Filters','筛选')}</button>
    <h2 id="hits" aria-live="polite"></h2>
    <div class="tools"><label class="sortlabel" for="sort">${t('Sort by','排序')}</label>${select(t('Sort','排序'),[['',t('Featured','精选排序')],['new',t('Newest event','最近公开')],['name',t('Name A–Z','名称 A–Z')],['models',t('Most models','型号最多')]],get('sort'),'id="sort" data-param="sort"')}
    ${downloadButton()}<div class="switch">${['layout-grid','list'].map((ico,i)=>`<button data-view="${i?'list':'grid'}" aria-label="${i?t('List','列表'):t('Grid','网格')}" aria-pressed="${(get('view')==='list')===Boolean(i)}">${icon(ico,17)}</button>`).join('')}</div></div></div>
    <div id="chips"></div><div id="grid"></div></div></div>`;
  $('#query').oninput=e=>{update('q',e.target.value);renderResults();};
  renderResults();
}
function renderResults(more=false) {
  if (!more) visible=12;
  const words=get('q').trim().split(/\s+/).map(normalize);
  const cat=$('.cat[aria-pressed=true]').dataset.cat;
  results=[];
  for (const r of all) {
    if (cat && r.category!==cat || get('saved')==='1' && !saved.has(r.id) || get('maker') && r.maker[0]!==get('maker')) continue;
    if (['SDK','仿真','数据','论文'].some((k,i)=>get(['sdk','sim','data','paper'][i])==='1' && !r.resources.some(s=>s.kind===k))) continue;
    const names=normalize([...r.name,...r.maker,...r.tags,...categories[r.category],...r.maker.flatMap(a=>r.name.map(b=>a+b))].join('|'));
    const extra=normalize([r.summary,r.resources.map(s=>s.title),r.notes].join('|'));
    const matches=r.models.filter(m=>!get('maxkg')||mass(r,m)<=Number(get('maxkg'))).map(m=>{
      const title=normalize(m.name.join('|'));
      const specs=normalize(Object.values(facts(r,m)).map(f=>f.slice(0,2)).join('|'));
      let score=0;
      for (const w of words) {
        if (!w) continue;
        if (title.includes(w)) score+=4;
        else if (names.includes(w)) score+=3;
        else if (specs.includes(w)) score+=2;
        else if (extra.includes(w)) score++;
        else return {m,score:-1};
      }
      return {m,score};
    }).sort((a,b)=>b.score-a.score);
    if (!matches.length || matches[0].score<0) continue;
    const picked=matches.find(x=>x.m.id===chosen.get(r.id)&&x.score>=0);
    results.push({r,...(picked || matches[0])});
  }
  results.sort((a,b)=>get('sort')==='new'?b.r.date.localeCompare(a.r.date):get('sort')==='name'?a.r.name[lang].localeCompare(b.r.name[lang]):get('sort')==='models'?b.r.models.length-a.r.models.length:b.score-a.score);
  $('#hits').innerHTML=`${get('saved')==='1'?t('Saved','我的收藏'):cat?label(categories[cat]):t('All platforms','全部本体')} <span>${results.length}</span>`;
  $('#grid').className=get('view')==='list'?'rows':'cards';
  $('#grid').innerHTML=results.length?results.slice(0,visible).map(card).join(''):`<div class="empty"><h3>${t('No matching platforms','未找到匹配本体')}</h3><button class="outline" data-action="reset">${t('Clear filters','清除筛选')}</button></div>`;
  $('#more')?.remove();
  if(results.length>visible) $('#grid').insertAdjacentHTML('afterend',`<button id="more" class="outline" data-action="more">${t('Show more','显示更多')} · ${visible} / ${results.length} ${icon('chevron-down',15)}</button>`);
  $('[data-action=export]').disabled=!results.length;
  $('#chips').innerHTML=$$('[data-param]').filter(el=>el.dataset.param!=='sort'&&(el.checked||el.tagName==='SELECT'&&el.value)).map(el=>`<button data-clear="${el.dataset.param}">${esc(el.checked?el.parentNode.textContent:el.selectedOptions[0].textContent)}${icon('x',14)}</button>`).join('');
}
function detail() {
  const r=ids.get(robot);
  const m=r.models.find(x=>x.id===get('model'))||r.models[0];
  const f=facts(r,m), prior=r.models.find(x=>x.id===m.prior);
  const linked = item=>label(item)+' '+ref(r,item);
  const citation = (u,i)=>{
    const link=new URL(u);
    const title=r.official.find(o=>o[2]===i+1)||r.resources.find(o=>o.ref===i+1)?.title;
    const titleText=title?label(title):i+1===r.event[2]?t('Event record','事件记录'):esc(link.pathname.slice(1)||link.hostname);
    return `<li id="ref-${i+1}">${ext(u,titleText+' ↗')} <small>${esc(link.hostname)}</small></li>`;
  };
  const scope=Object.keys(r.overview).filter(k=>!['height','weight','dof'].includes(k)||r.models.length>1);
  const modelDelta = prior?`<div class="delta"><strong>${t('Changes from ','相较于 ')}${label(prior.name)}</strong><p>${label(m.change)}</p>
    <a href="${base}compare/?models=${encodeURIComponent([prior,m].map(x=>keyOf(r,x)).join(','))}&diff=1">${t('Compare both versions','查看两版差异')} →</a></div>`:'';
  document.title=`${r.maker[lang]} · ${m.name[lang]} | REM`;
  main.innerHTML=`<div class="wrap detail">
    <div class="crumb"><a href="${base}">${t('Catalog','本体目录')}</a> / <a href="${base}catalog/?category=${r.category}">${label(categories[r.category])}</a> / ${label(r.name)}</div>
    <section class="profile"><div class="portrait">${photo(r,'',true)}${saveButton(r)}</div>
    <div><p class="eyeline">${label(r.maker)} · ${label(r.country)}</p><h1>${label(r.name)}</h1><p>${label(r.summary)}</p>
    <div class="event">${r.date} · ${linked(r.event)}</div>
    <div class="variant"><label for="model">${t('Configuration','型号配置')}</label>${chooseModel(r,m,'id="model"')}</div>
    <div class="actions">${addButton(r,m)}${downloadButton()}${ext(r.sources[r.product-1],t('Product page ↗','产品页面 ↗'))}</div>
    </div></section>${modelDelta}
    <div class="sections"><a href="#specifications">${t('Specifications','本体参数')}</a><a href="#resources">${t('Resources','开发资源')}</a><a href="#notes">${t('Notes','使用说明')}</a><a href="#sources">${t('Sources','信息来源')}</a></div>
    <section id="specifications"><h2>${label(m.name)}</h2>
    ${groups.map(([title,group])=>{
      const present=group.split(' ').filter(k=>f[k]);
      if (!present.length) return '';
      return `<h3>${label(title)}</h3><dl class="facts">${present.map(k=>`<div><dt>${label(fields[k])}</dt><dd>${linked(f[k])}</dd></div>`).join('')}</dl>`;
    }).join('')}
    <details><summary>${t('Family overview & availability','系列概览与供货情况')}</summary><p>${t('The following figures may cover other configurations. Use the model table above for comparison.','以下信息可能涉及其他版本。型号对比请引用上方参数表。')}</p>
    <dl class="facts">${scope.map(k=>`<div><dt>${label(fields[k])}</dt><dd>${linked(r.overview[k])}</dd></div>`).join('')}</dl></details>
    </section>
    <section id="resources"><h2>${t('Research & development resources','研究与开发资源')}</h2>
    <p>${t('Check each resource for the supported hardware revision and access requirements.','请按下方适用范围核对硬件版本和访问权限。')}</p>
    <dl class="facts">${r.resources.map(s=>`<div><dt>${label(kinds[s.kind])}</dt><dd>${ext(r.sources[s.ref-1],label(s.title)+' ↗')} ${ref(r,[null,null,s.ref])}<p>${label(s.scope)}</p></dd></div>`).join('')}</dl></section>
    <section id="notes"><h2>${t('Integration notes','使用说明')}</h2><ul>${r.notes.map(n=>`<li>${label(n)}</li>`).join('')}</ul></section>
    <section id="sources"><h2>${t('Sources','信息来源')} <span>${r.sources.length}</span></h2>
    <ol>${r.sources.map(citation).join('')}</ol>
    <p>${ext(r.imageUrl,t('Product image','产品图像')+' ↗')} · ${lang?esc(r.credit):label(r.maker)}</p></section>
    </div>`;
  results=[{r,m}];
}
function compare() {
  const entries=compared.map(k=>models.get(k));
  results=entries;
  const values=entries.map(({r,m})=>facts(r,m));
  const diff=get('diff')==='1';
  const rowKeys=keys.filter(k=>values.some(f=>f[k])&&(!diff||new Set(values.map(f=>f[k]?.[1])).size>1));
  const choices=[['',t('Add a configuration…','添加型号…')],...[...models].filter(([id])=>!compared.includes(id)).map(([id,{r,m}])=>[id,label(r.maker)+' · '+label(r.name)+' / '+label(m.name)]).sort((a,b)=>a[1].localeCompare(b[1]))];
  main.innerHTML=`<div class="wrap detail comparison">
    <h1>${t('Compare models','型号对比')}</h1>
    <p>${t('Choose up to four configurations. Follow a value to its source before comparing test conditions.','最多选择四个配置。点击参数可查阅原始资料并确认测试条件。')}</p>
    <div class="actions">${entries.length<4?select(t('Add a configuration','添加型号'),choices,'','id="append"'):''}
    ${entries.length?downloadButton()+`<button class="outline" data-action="share">${icon('link-2')}${t('Copy link','复制链接')}</button><button class="link" data-action="empty">${t('Clear all','清空')}</button>`:''}</div>
    ${entries.length>1?`<label><input type="checkbox" data-param="diff" ${diff?'checked':''}>${t('Show differences only','只看差异')}</label>`:''}
    ${entries.length?`<div class="scroller"><table><thead><tr><th>${t('Configuration','型号配置')}</th>${entries.map(({r,m},i)=>`<th>
    <button class="remove" aria-label="${t('Remove','移除')} ${label(m.name)}" data-add="${keyOf(r,m)}">${icon('x')}</button>
    <a href="${href(r,m)}">${photo(r)}${label(r.maker)} · ${label(r.name)}</a>
    ${chooseModel(r,m,'data-column="'+i+'"')}</th>`).join('')}</tr></thead>
    <tbody>${rowKeys.map(k=>`<tr><th scope="row">${label(fields[k])}</th>${entries.map(({r},i)=>{
      const fact=values[i][k];
      return `<td>${fact?ext(r.sources[fact[2]-1],label(fact)+' ↗'):`<span class="muted">${t('No comparable value','无同类可比值')}</span>`}</td>`;
    }).join('')}</tr>`).join('')}</tbody></table></div>${rowKeys.length?'':t('No differences in the recorded fields.','记录参数没有差异。')}`:
    `<div class="empty"><h2>${t('Choose your first model','选择第一个型号')}</h2><a href="${base}">${t('Browse the catalog','浏览目录')} →</a></div>`}
    </div>`;
}
function guide() {
  const topics=[
    [t('Find a specific configuration','如何查找具体型号'),t('Search in English or Chinese by maker, model, task or tool. Try “G1 EDU” or “MuJoCo”. Each card shows one configuration. Change it at the bottom of the card before adding it to a comparison.','可输入中英文厂商、型号、任务或工具，例如“宇树 G1 EDU”或“MuJoCo”。每张卡片显示一个配置，在卡片底部切换型号后即可加入对比。')],
    [t('Read the measurements','如何看懂参数'),t('DoF counts may include hands, grippers or a mobile base. Check which joints the source counts. An arm’s rated load, the combined load of two arms and a quadruped’s standing load describe different tests. Peak values depend on posture.','自由度可能包括手指、夹爪或移动底盘，请核对关节范围。单臂额定负载、双臂合计负载和四足站立负载对应不同测试。峰值还会受到姿态影响。')],
    [t('Check model changes','如何区分升级款'),t('A configuration uses documented family specifications unless it has a model-specific value. The family overview may include ranges. When comparing versions, check the source for changes in hardware, tools and test methods.','同系列共用参数沿用有依据的资料，型号专属数值优先。系列概览可能展示范围。查看升级差异时，请同时核对硬件、末端工具和测试方法。')],
    [t('Interpret dates and gaps','如何理解日期与缺项'),t('Dates refer to the event named on the page, such as a launch, demonstration, paper or public filing. The table lists documented fields. The mass filter uses the reported configuration mass and excludes unknown or open-ended values. “No comparable value” means the metric is missing or inapplicable. It does not establish zero performance or lack of support.','每个日期对应条目中注明的事件，例如官宣、演示、论文发表或文件公开。参数表列出有资料的字段。重量筛选采用对应配置的公开重量，排除重量未注明或仅有下限的记录。对比时“无同类可比值”表示该项缺少可靠记录或不适用，不能据此判断性能为零或功能不受支持。')],
    [t('Check software compatibility','如何确认开发与仿真支持'),t('Resource filters find entries with relevant links. Check the configuration, firmware and permissions separately. A community model may represent a different gripper or joint arrangement. A simulation file alone cannot confirm hardware access.','资源筛选按系列是否收录相关链接查询。实机权限需按具体配置和固件核对。社区模型可能采用不同夹爪或关节排列，仿真文件本身不能证明实机开放控制权限。')],
    [t('Cite and share','如何引用与分享'),t('Numbered references point to the source list at the end of each entry. Cite the original specification, configuration, test conditions and access date. CSV exports contain one row per recorded field for the selected configuration of each result. Saved items stay in this browser.','参数旁的编号对应条目末尾的来源清单。引用请列出原始资料、具体配置、测试条件和访问日期。CSV 按每条结果当前选择的配置导出，每行包含一个参数和对应网址。收藏保存在当前浏览器。')],
  ];
  main.innerHTML=`<div class="wrap detail guide"><h1>${t('Reading guide','查阅指南')}</h1><p>${t('REM indexes robot hardware for research and engineering. Data comes from manufacturers, technical manuals, publications and community repositories. English translations are machine-assisted. For exact wording, consult the original source.','REM 为研究与工程选型整理机器人本体资料，来源包括厂商产品页、技术手册、论文和社区仓库。英文采用机器辅助翻译，精确表述请以原始资料为准。')}</p>
    ${topics.map(([h,p])=>`<section><h2>${h}</h2><p>${p}</p></section>`).join('')}
    <p>${ext(repo+'/tree/main/data',t('View source data ↗','查看原始数据 ↗'))} · ${ext(repo+'/issues',t('Suggest a correction ↗','反馈修订建议 ↗'))}</p>
    <section id="media"><h2>${t('Image credits','图像来源')}</h2>
    <p>${t('Product images belong to their respective rights holders. A family image may illustrate a different configuration.','图像权利归原权利人。系列配图可能与具体选配不同。')}</p>
    <ul>${all.map(r=>`<li>${ext(r.imageUrl,label(r.name)+' ↗')} · ${lang?esc(r.credit):label(r.maker)}</li>`).join('')}
    <li>${ext('https://www.unitree.com/images/fb1eee1cce424ca0893a3d426a55e004_428x404.png','Unitree G1 ↗')}</li></ul></section></div>`;
}
function exportData() {
  const lines=[t(['Maker','Platform','Model','Field','Value','Source','Model URL'],['厂商','本体','型号','参数','数值','来源','型号链接'])];
  for (const {r,m} of results) {
    const f=facts(r,m);
    for (const k of keys) if (f[k]) lines.push([r.maker[lang],r.name[lang],m.name[lang],fields[k][lang],f[k][lang],r.sources[f[k][2]-1],new URL(href(r,m),location.href).href]);
  }
  const cell=x=>'"'+(/^[=+@\t\r-]/.test(x)?"'":'')+x.replaceAll('"','""')+'"';
  const file=new Blob(['\ufeff'+lines.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(file);
  a.download='REM-'+mode+'-'+t('en','zh')+'.csv';
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function render() {
  header();
  if(mode==='catalog') catalog();
  if(mode==='detail') detail();
  if(mode==='guide') guide();
  if(mode==='compare') compare();
  if(mode==='error') main.innerHTML=`<div class="empty"><h1>404</h1><a href="${base}">${t('Return to catalog','返回目录')}</a></div>`;
  comparisonBar();
  if(mode!=='detail') document.title=($('h1')?.textContent||'REM')+' | REM';
}
function syncSelection() {
  store('compare',compared);
  if(mode==='compare'){
    update('models',compared.join(','));
    if(compared.length<2)update('diff','');
    compare();
  }
  comparisonBar();
  $('#count').textContent=compared.length;
  $('#count').closest('a').href=comparisonUrl();
  for (const el of $$('[data-add].add')) {
    const {r,m}=models.get(el.dataset.add);
    const wasFocused=document.activeElement===el;
    el.outerHTML=addButton(r,m);
    if(wasFocused) $(`[data-add="${keyOf(r,m)}"]`).focus({preventScroll:true});
  }
}
function toggleDrawer(open) {
  drawer=open;
  document.body.classList.toggle('open',open);
  for(const el of $$('.nav,.hero,.results,footer,#selection'))el.inert=open;
  $('.shade').hidden=!open;
  if(open) $('aside .mobile').focus(); else $('.toolbar .mobile')?.focus();
}
document.addEventListener('click',async e=>{
  const b=e.target.closest('button');
  if(!b) return;
  const {action,cat,view,save,add,clear}=b.dataset;
  if(action==='lang') {
    lang=1-lang;store('lang',lang);update('lang',lang?'zh':'en');
    if(drawer) toggleDrawer(false);
    render();
    $('[data-action=lang]').focus({preventScroll:true});
  }
  if(action==='filters') toggleDrawer(!drawer);
  if(action==='more'){visible+=12;renderResults(true);}
  if(action==='export') exportData();
  if(action==='reset'){
    for(const k of ['category','maker','q','sort','sdk','sim','data','paper','saved','maxkg'])update(k,'');
    chosen.clear();if(drawer)toggleDrawer(false);catalog();comparisonBar();
  }
  if(action==='share'){
    update('models',compared.join(','));
    try {await navigator.clipboard.writeText(location.href);toast(t('Link copied','链接已复制'));} catch {prompt(t('Copy this link','复制链接'),location.href);}
  }
  if(action==='empty'){compared=[];syncSelection();}
  if(cat!==undefined || view) {
    const key=view?'view':'cat';
    update(view?'view':'category',view||cat);
    for(const el of $$('[data-'+key+']'))el.setAttribute('aria-pressed',String(b===el));
    renderResults();
  }
  if(clear){update(clear,'');catalog();comparisonBar();}
  if(save) {
    saved.has(save)?saved.delete(save):saved.add(save);
    store('saved',[...saved]);b.setAttribute('aria-pressed',String(saved.has(save)));
    if(mode==='catalog'&&get('saved'))renderResults();
    toast(saved.has(save)?t('Saved in this browser','已收藏到当前浏览器'):t('Removed from saved','已取消收藏'));
  }
  if(add) {
    if(compared.includes(add)) compared=compared.filter(k=>k!==add);
    else if(compared.length<4)compared.push(add);
    else return toast(t('Remove a model before adding a fifth.','最多可对比四个型号，请先移除一个。'));
    syncSelection();
    if(mode!=='compare')toast(compared.includes(add)?t('Added to comparison','已加入对比'):t('Removed from comparison','已移出对比'));
  }
});
document.addEventListener('change',e=>{
  const el=e.target,{param,pick,column}=el.dataset;
  if(param) {
    update(param,el.type==='checkbox'?(el.checked?'1':''):el.value);
    if(mode==='compare')compare();else renderResults();
  }
  if(pick) {
    if(get('maxkg') && !(mass(ids.get(pick),models.get(pick+':'+el.value).m)<=Number(get('maxkg')))){
      el.value=results.find(x=>x.r.id===pick).m.id;
      return toast(t('Outside the mass filter or mass unknown.','该型号超出重量筛选范围或重量未核实。'));
    }
    chosen.set(pick,el.value);
    const item=results.find(x=>x.r.id===pick);
    item.m=ids.get(pick).models.find(m=>m.id===el.value);
    el.closest('article').outerHTML=card(item,0);
    $(`[data-pick="${pick}"]`).focus({preventScroll:true});
  }
  if(el.id==='model'){update('model',el.value);detail();comparisonBar();$('#model').focus({preventScroll:true});}
  if(el.id==='append'&&models.has(el.value)&&compared.length<4){compared.push(el.value);syncSelection();}
  if(column!==undefined){
    const k=keyOf(results[Number(column)].r,{id:el.value});
    if(compared.includes(k)){compare();toast(t('Already selected','该配置已在对比中'));return;}
    compared[Number(column)]=k;syncSelection();
  }
});
document.addEventListener('keydown',e=>{
  if(drawer&&e.key==='Escape') toggleDrawer(false);
  if(e.key==='/'&&$('#query')&&!drawer&&!e.ctrlKey&&!e.metaKey&&!/INPUT|SELECT/.test(e.target.tagName)){
    e.preventDefault();$('#query').focus();
  }
});
window.addEventListener('resize',()=>{if(drawer && innerWidth>900)toggleDrawer(false);});
window.addEventListener('pageshow',e=>{
  if(!e.persisted) return;
  lang=Number(read('lang',0)===1);
  saved.clear();
  for (const id of read('saved',[])) if(ids.has(id)) saved.add(id);
  if(mode!=='compare')compared=read('compare',[]).filter(k=>models.has(k));
  const previous=visible;
  render();
  if(mode==='catalog' && previous>12){visible=previous;renderResults(true);}
});
window.addEventListener('hashchange',()=>{url.hash=location.hash;});
render();
if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView();
})();
