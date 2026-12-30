'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const {page,assets:root}=document.body.dataset;
  const home=page==='home';
  const cn=document.documentElement.lang==='zh-CN';
  const t=(zh,en)=>cn?zh:en;
  const site=/^https?:$/.test(location.protocol);
  const base = new URL(root,location.href);
  const publicSite=base.origin==='https://nicktry.com' && base.pathname==='/motions/';
  const data=window.NICK_COMPACT ? window.NICK_COMPACT.map(([id,title,outfit,shot,frames,fps,parts])=>({
    id,title,outfit,shot,frames,fps,poster:'posters/'+id+'.webp',clip:'clips/'+id+'.webm',video:'previews/'+id+'.mp4',
    parts:parts.map(([part,label,start,end])=>({id:id+'@'+part,label,start,end}))
  })) : window.NICK_MOTIONS.map(a=>({
    ...a,title:t(a.title,a.titleEn),category:t(a.category,a.categoryEn),outfit:t(a.outfit,a.outfitEn),shot:t(a.shot,a.shotEn),
    keywords:[a.keywords,a.titleEn,a.categoryEn,a.outfitEn,a.shotEn,a.keywordsEn,...a.parts.map(p=>p.labelEn)].join(' '),
    parts:a.parts.map(p=>({...p,labelZh:p.label,label:t(p.label,p.labelEn)}))
  }));
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const net=navigator.connection;
  const firstByte=performance.getEntriesByType('navigation')[0]?.responseStart||0;
  const constrained=site && (net?.saveData || /2g|3g/.test(net?.effectiveType||'') ||
    (net?.downlink>0 && net.downlink<2) || net?.rtt>350 || firstByte>1600);
  const canAutoPlay=()=>!still.matches && !constrained;
  const observeView=(element,fn)=>{
    if(!('IntersectionObserver' in window)){fn(true);return;}
    const watcher=new IntersectionObserver(([entry])=>fn(entry.isIntersecting && entry.intersectionRatio>=0.2),{threshold:[0,0.2]});
    watcher.observe(element);
  };
  const db = new Map();
  for (const a of data) {
    db.set(a.id, {a,id:a.id,label:a.title,start:0,end:a.frames});
    for (const p of a.parts) db.set(p.id,{a,...p});
  }
  const hot = ['DB-R02-3','JM-BONUS04-4','DB-LIFE06-4','DB-LIFE25-4','JM-Q03-3','DB-F01-2'];
  const startOrder = ['DB-IP04-1','DB-LIFE06-4','JM-BONUS04-4','JM-Q04-3','DB-LIFE15-1','DB-LIFE26-1','DB-R02-3','DB-IP01-1','DB-E02-1','DB-F01-2','JM-Q03-3','JM-BONUS01-3','DB-LIFE25-4','DB-LIFE17-3','DB-LIFE18-4'];
  const sources = ['DB-IP04-1','DB-LIFE26-1@01','JM-Q04-3@01'];
  const script=t(['这条口播，一遍就过。','等一下，没按录制？','第 38 遍，开拍！'],['Nailed it. One take.','Wait… No REC?!','Take 38. Action!']);
  function icon(k){
    const nodes = window.NICK_ICONS[k].map(([tag,attrs]) => '<'+tag+' '+Object.entries(attrs).map(([key,val])=>key+'="'+val+'"').join(' ')+'/>').join('');
    return '<svg viewBox="0 0 24 24" aria-hidden="true">'+nodes+'</svg>';
  }
  const close = '<button class="square" data-close aria-label="'+t('关闭','Close')+'">'+icon('X')+'</button>';
  document.body.insertAdjacentHTML('beforeend','<dialog id="detail" aria-labelledby="detail-title"></dialog><dialog id="list" aria-labelledby="list-title"></dialog><dialog id="sample" aria-labelledby="sample-title"></dialog><div id="toast" role="status"></div>');
  all('[data-icon]').forEach(i=>i.outerHTML=icon(i.dataset.icon));
  const list=$('#list'), detail=$('#detail'), sample=$('#sample');
  const params=new URLSearchParams(location.search);
  const key='nicktry-motion.pick.v2';
  let selection=[];
  function read() {
    try {
      const ids=JSON.parse(localStorage.getItem(key));
      if(Array.isArray(ids)) return [...new Set(ids.filter(id=>db.has(id)))];
    } catch {}
    return [];
  }
  const incoming=site ? params.get('pick') : (history.state?.nickPick ?? params.get('pick'));
  selection = incoming == null ? read() : [...new Set(incoming.split(',').filter(id=>db.has(id)))];
  const routes=all('[data-route]').map(el=>[el,new URL(el.href)]);
  function sync() {
    // Keep refresh and back/forward navigation in sync even with file: storage isolation.
    try {history.replaceState({...history.state,nickPick:selection.join(',')},'');} catch {}
    try { localStorage.setItem(key,JSON.stringify(selection)); } catch {}
    // file: storage may be separate for each HTML page, so carry the list across offline links.
    for (const [link,from] of routes) {
      const url=new URL(from);
      if (site) url.pathname=url.pathname.replace(/index\.html$/,'');
      if (link.id==='language' && page==='library') {
        const term=$('#query').value;
        if(term) url.searchParams.set('q',term);
      }
      if (!site) url.searchParams.set('pick',selection.join(','));
      link.href=url.href;
    }
    $('#n').textContent=selection.length;
    $('#tray').classList.toggle('filled',selection.length>0);
    all('[data-toggle]').forEach(btn=>{
      const id=btn.dataset.toggle, yes=selection.includes(id), label=db.get(id).label;
      btn.setAttribute('aria-pressed',yes);
      btn.setAttribute('aria-label',(yes?t("从清单移除","Remove from list"):t("选入清单","Add to list"))+'「'+label+'」');
      btn.title=yes?t("从清单移除","Remove from list"):t("选入清单","Add to list");
      btn.innerHTML=icon(yes?'Check':'Plus')+(btn.classList.contains('square')?'':(yes?t("已选入清单","In list"):t("选入清单","Add to list")));
    });
  }
  function note(message,host){
    const box=host?.querySelector('.notice') || $('#toast');
    clearTimeout(box.timer); box.textContent=message; box.hidden=false;
    box.timer=setTimeout(()=>{box.textContent='';},3000);
  }
  function toggle(id) {
    const i=selection.indexOf(id);
    if(i<0) selection.push(id); else selection.splice(i,1);
    sync();
    note(i<0?t('已选「'+db.get(id).label+'」 · 清单 '+selection.length+' 项','Added to list · '+selection.length):t('已移出清单','Removed from list'),detail.open?detail:null);
  }
  function promptFor(ids,example=false){
    const media = path=>publicSite?new URL(path,base).href:'motions/'+path;
    const lines = [
      example?t('请用尼可动作库做一段 7.5 秒的三镜头短片，每镜 2.5 秒，按下面的台词加字幕和对应透明人物。每镜用给出的 60 帧，优先于编号默认长度。','Use Nicktry Motion to make three 2.5-second shots with these captions. Use the 60-frame ranges below in place of default segment lengths.')
      :t('用尼可动作库给我的视频配动作。按清单顺序找对应的情绪和停顿，动作之间留出空白。','Add Nicktry Motion reactions to my video in this order. Match the dialogue and pauses, leaving gaps between gestures.'),
      t('优先使用已安装的 nicktry-motion Skill 按编号查找。','Look up the IDs with the nicktry-motion skill if installed.'),
      publicSite?t('索引 ','Catalog ')+media('catalog.json')+t('。可直接按下方地址获取所选文件。','. Use the clip links below.')
        :t('也可读取解压目录中的 SKILL.md 和 motions/catalog.json，按以下路径取素材。缺少文件请告诉我。','Alternatively read SKILL.md and motions/catalog.json in the unzipped project. Ask me for any missing files.'),
      t('透明 WebM（VP9 Alpha），24 帧/秒。从 0 计，包含起始帧，不含结束帧。','Transparent VP9 WebM at 24 fps. Zero-based frames, start inclusive, end exclusive.')
    ];
    ids.forEach((id,i)=>{
      const item=db.get(id);
      const end=example?item.start+60:item.end;
      const label=item.label===item.a.title?item.label:item.a.title+' / '+item.label;
      lines.push((i+1)+'. '+(example?'“'+script[i]+'” ':'')+id+' '+label+' ['+item.start+', '+end+'), '+Number(((end-item.start)/item.a.fps).toFixed(3))+t(' 秒。',' s. ')+media(item.a.clip));
    });
    lines.push(example?t('字幕在左，动作在右。背景依次用暖黄、珊瑚粉、薄荷绿。','Captions on the left, character on the right. Use warm yellow, coral and mint backgrounds in order.'):t('避开人脸和字幕，保留原声。先给出台词、时间点、动作和位置的对照。能剪辑时另存预览，保留原片。','Avoid faces and captions. Keep the original audio. List the lines, timecodes, actions and placement. Render a separate preview if editing is available.'));
    lines.push(t('使用 FFmpeg 时，在每个透明输入的 -i 前指定 -c:v libvpx-vp9，先按源帧截取。不能执行时请说明限制。','In FFmpeg put -c:v libvpx-vp9 before each transparent input -i. Trim in source frames first. Explain any limitations.'));
    return lines.join('\n');
  }
  function promptPanel(ids,example=false){
    return '<div class="copyBox"><details '+(example?'open':'')+'><summary>'+t('查看完整提示词','Show full prompt')+'</summary><textarea readonly aria-label="'+t('完整提示词','Full prompt')+'" spellcheck="false">'+promptFor(ids,example)+'</textarea></details><button class="primary copy">'+icon('Copy')+t('复制','Copy ')+(example?t('示例','example '):t('整段','full '))+'' + t('提示词','prompt') + '</button><p class="notice" role="status"></p></div>';
  }
  async function copyFrom(host) {
    const area=host.querySelector('textarea'), box=host.querySelector('details');
    let ok=false;
    try { await navigator.clipboard.writeText(area.value); ok=true; } catch {
      const wasOpen=box.open; box.hidden=false; box.open=true; area.focus(); area.select();
      try {ok=document.execCommand('copy');}catch{}
      if(ok){box.open=wasOpen; if(box.classList.contains('manual'))box.hidden=true;}
    }
    if(!ok){box.hidden=false;box.open=true; area.focus();area.select();}
    note(ok?t("已复制，粘贴给能读取素材的 AI 即可。","Copied. Paste into an AI editor with access to the files."):t("请长按或按 ⌘/Ctrl + C 复制已选文字。","Select and copy the text manually."),host);
  }
  function example(copy) {
    sample.innerHTML='<div class="head"><h2 id="sample-title">'+t('一遍就过？','One take?')+'</h2>'+close+'</div><p class="hint">'+t('3 个动作 · 7.5 秒 · ','3 motions · 7.5 s · ') + (publicSite?t("含透明素材直链","Direct media links included"):t("请让 AI 读取解压后的动作库文件夹","Give your AI access to the unzipped folder"))+'</p>'+promptPanel(sources,true);
    sample.showModal(); if(copy)copyFrom(sample);
  }
  function showList(){
    const rows=selection.map((id,i)=>{
      const {a,label}=db.get(id);
      const action=(k,name,disabled=false)=>'<button class="square" data-op="'+k+'" aria-label="'+name+label+'" '+(disabled?'disabled':'')+'>'+icon(k)+'</button>';
      return '<li data-index="'+i+'"><img alt="" src="'+root+a.poster+'"><div><strong>'+label+'</strong><small>'+id+'</small></div>'+action('ArrowUp',t("上移","Move up "),!i)+action('ArrowDown',t("下移","Move down "),i===selection.length-1)+action('X',t("移除","Remove "))+'</li>';
    }).join('');
    list.innerHTML='<div class="head"><h2 id="list-title">'+t('动作清单 ','Motion list ')+'<small>'+selection.length+'</small></h2>'+close+'</div>'+(rows?
      '<p class="hint">'+t('按出场顺序排列，复制后交给能访问','Order your clips, then give the prompt to an AI with access to ') + (publicSite?t("素材链接","the clip links"):t("动作库目录","the motion folder")) + t('的 AI。','.')+'</p><ol class="rows">'+rows+'</ol>'+promptPanel(selection):
      '<div class="blank">'+icon('ListVideo')+'<h3>'+t('还没有选动作','Your list is empty')+'</h3><p>'+t('点动作旁的加号，就能在这里一起复制。','Use the plus button on a motion to add it here.')+'</p><button class="secondary" id="choose">'+t('去选动作 ','Browse motions ') + icon('ArrowRight')+'</button></div>');
    if(!list.open)list.showModal();
    if(!rows)$('#choose').onclick=()=>{list.close();if(page!=='library')location.href=$('#browse').href;else $('#query').focus();};
  }
  list.addEventListener('click',e=>{
    const b=e.target.closest('[data-op]'); if(!b)return;
    const from=Number(b.closest('li').dataset.index), op=b.dataset.op;
    const to=op==='ArrowUp'?from-1:op==='ArrowDown'?from+1:from;
    const [id]=selection.splice(from,1);
    if(op!=='X')selection.splice(to,0,id);
    const scroll=$('.rows').scrollTop;
    sync(); showList();
    if($('.rows')){
      $('.rows').scrollTop=scroll;
      const row=$('[data-index="'+Math.min(to,selection.length-1)+'"]');
      (row.querySelector('[data-op="'+op+'"]:enabled')||row.querySelector('button:enabled')).focus({preventScroll:true});
      row.scrollIntoView({block:'nearest'});
    }
  });
  $('#tray').onclick=showList;
  document.addEventListener('click',e=>{
    const btn=e.target.closest('button');
    if(btn?.hasAttribute('data-close'))btn.closest('dialog').close();
    if(btn?.matches('.copy'))copyFrom(btn.closest('dialog'));
    if(btn?.dataset.toggle)toggle(btn.dataset.toggle);
    if(btn?.dataset.open)showDetail(btn.dataset.open);
    if(e.target.matches('dialog')) {
      const r=e.target.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();
    }
  });
  function showDetail(id){
    const a=db.get(id).a, options=[db.get(a.id),...a.parts];
    detail.innerHTML='<div class="head"><h2 id="detail-title">'+a.title+'</h2>'+close+'</div><div class="viewer"><video id="clip" muted playsinline controls preload="auto" poster="'+root+a.poster+'" src="'+root+a.video+'"></video></div><div class="parts">'+options.map(p=>'<button data-part="'+p.id+'">'+(p.id===a.id?t("整段","Full clip"):p.label)+' <small>'+Number(((p.end-p.start)/a.fps).toFixed(2))+'s</small></button>').join('')+'</div><div class="hint meta"></div><div class="pair"><button class="secondary add"></button><button class="primary one">'+icon('Copy') + t('复制提示词','Copy prompt')+'</button></div><p class="notice" role="status"></p><details class="manual" hidden><summary>'+t('完整提示词','Full prompt')+'</summary><textarea readonly aria-label="'+t('单条提示词','Motion prompt')+'"></textarea></details>';
    const v=$('#clip');
    let part;
    function play(){
      v.currentTime=part.start/a.fps;
      v.play().catch(()=>{});
    }
    function setPart(code){
      part=db.get(code);
      all('[data-part]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.part===code));
      $('.meta').textContent=code+'  ·  '+a.outfit+'  ·  '+a.shot+'  ·  24 fps';
      $('.add').dataset.toggle=code; $('.manual textarea').value=promptFor([code]); $('.manual').hidden=true;
      $('.one').onclick=async()=>{await copyFrom(detail);$('.manual').hidden=!$('.manual').open;};
      $('.manual').open=false; detail.querySelector('.notice').textContent='';
      sync(); if(v.readyState>=1)play(); else v.onloadedmetadata=play;
    }
    all('[data-part]').forEach(b=>b.onclick=()=>setPart(b.dataset.part));
    v.onended=play;
    v.ontimeupdate=()=>{if(!v.paused && part && (v.currentTime>=part.end/a.fps||v.currentTime<part.start/a.fps-0.05))v.currentTime=part.start/a.fps;};
    v.onerror=()=>note(t("预览未能载入，请检查素材目录。","Preview missing. Check the media folder."),detail);
    detail.onclose=()=>{v.onended=null; v.onloadedmetadata=null; v.pause();};
    detail.showModal();setPart(id);
  }
  const thumbLoader='IntersectionObserver' in window ? new IntersectionObserver(entries=>{
    for (const {target:img,isIntersecting} of entries) if(isIntersecting && img.isConnected){
      thumbLoader.unobserve(img);
      if(!img.hasAttribute('src'))img.src=img.dataset.src;
    }
  },{rootMargin:'110px 0px'}) : null;
  function card(p,i){
    const a=p.a, id=p.id;
    const picture=home?'demo/'+a.id+'-still.webp':a.poster;
    const color=home?'tone'+i:'mint';
    const label=a.title+(a.id!==id?' · '+p.label:'');
    return '<article><button class="stage '+color+'" data-open="'+id+'" aria-label="'+t("预览","Preview ") + label+'"><img data-src="'+root+picture+'" alt="" decoding="async" fetchpriority="low"><span>'+icon('Play')+'</span></button><div class="caption"><button class="name" data-open="'+id+'">'+label+'</button><button data-toggle="'+id+'" class="square pick"></button></div></article>';
  }
  function attach(){
    all('.stage:not([data-bound])').forEach(btn=>{
      btn.dataset.bound='1';
      const img=btn.querySelector('img'), src=img.dataset.src;
      if(thumbLoader)thumbLoader.observe(img);else img.src=src;
      let v=null, timer;
      function preview(){
        if(!btn.isConnected)return;
        const p=db.get(btn.dataset.open);
        if(home&&!constrained){img.src=root+'demo/'+p.a.id+'.webp';return;}
        if(!v){
          v=document.createElement('video');
          v.muted=true; v.loop=true; v.playsInline=true; v.src=root+p.a.video;
          v.onloadedmetadata=()=>{if(v)v.currentTime=p.start/p.a.fps;};
          v.ontimeupdate=()=>{if(v && v.currentTime>=p.end/p.a.fps)v.currentTime=p.start/p.a.fps;};
          v.onplaying=()=>{if(v)v.hidden=false;}; v.hidden=true; btn.append(v);
        }
        v.play().catch(()=>{});
      }
      btn.onpointerenter=e=>{
        if(e.pointerType==='touch'||still.matches||net?.saveData)return;
        timer=setTimeout(preview,constrained?350:180);
      };
      btn.onpointerleave=()=>{
        clearTimeout(timer);
        if(home && img.getAttribute('src')!==src)img.src=src;
        if(v){v.onplaying=v.ontimeupdate=v.onloadedmetadata=null;v.pause();v.removeAttribute('src');v.load();v.remove();v=null;}
      };
    });
    sync();
  }
  if(home){
    $('#cards').innerHTML=hot.map((id,i)=>card(db.get(id),i)).join('');
    $('#quick').onclick=()=>example(true);
    $('#read-example')?.addEventListener('click',()=>example(false));
    const v=$('#story'), control=$('#toggle'), chapters=all('[data-seek]');
    function state() {
      control.setAttribute('aria-label',v.paused?t("播放样片","Play demo"):t("暂停样片","Pause demo"));
      control.innerHTML=icon(v.paused?'Play':'Pause');
    }
    function tick(){
      chapters.forEach(b=>{
        const t=v.currentTime-Number(b.dataset.seek);
        b.setAttribute('aria-pressed',t>=0&&t<2.5);
        b.style.setProperty('--progress',Math.max(0,Math.min(100,t*40))+'%');
      });
    }
    let started=false, visible=false, resume=false;
    const run=()=>{
      if(!v.hasAttribute('src'))v.src=v.dataset.src;
      started=true;
      v.play().catch(()=>{state();});
    };
    control.onclick=v.onclick=()=>{resume=false;v.paused?run():v.pause();};
    v.onpause=v.onplay=state;v.ontimeupdate=tick;
    chapters.forEach(b=>b.onclick=()=>{
      if(!v.hasAttribute('src'))v.src=v.dataset.src;
      v.currentTime=Number(b.dataset.seek);tick();run();
    });
    const pausedByOverlay=()=>{
      if(!visible||$('dialog[open]')||document.hidden) {if(!v.paused){resume=true;v.pause();}}
      else if(resume){resume=false;run();}
      else if(!started&&canAutoPlay())run();
    };
    for(const d of all('dialog'))new MutationObserver(pausedByOverlay).observe(d,{attributes:true,attributeFilter:['open']});
    document.addEventListener('visibilitychange',pausedByOverlay);
    state();tick();
    observeView(v,inView=>{visible=inView;pausedByOverlay();});
  } else if(page==='library') {
    const q=$('#query'), cats=$('#moreCategories');
    let filtered=[], shown=0, active=history.state?.category||t("全部","All");
    const items=[...startOrder.map(id=>db.get(id).a),...data.filter(a=>!startOrder.includes(a.id))];
    const top=[t("全部","All"),t("常用表情","Expressions"),t("口播手势","Gestures"),t("情绪变化","Emotions"),t("屏幕互动","On screen"),t("日常生活","Daily life"),t("工作创作","Creative work")];
    const rest=[...new Set(items.map(a=>a.category))].filter(k=>!top.includes(k));
    function selectCurrent(){
      const visible=innerWidth<370||(!cn&&innerWidth<=750)?2:innerWidth<=750?3:top.length;
      cats.value=top.slice(0,visible).includes(active)?'':active;
      $('#moreLabel').textContent=cats.value||t("更多分类","More");
      $('.select').classList.toggle('active',!!cats.value);
    }
    window.addEventListener('resize',selectCurrent);
    $('#filters').innerHTML=top.map(k=>'<button data-cat="'+k+'">'+k+'</button>').join('');
    cats.innerHTML='<option value="">' + t('更多分类','More') + '</option>'+[...top,...rest].map(k=>'<option>'+k+'</option>').join('');
    function next(){
      const page=filtered.slice(shown,shown+30);
      $('#cards').insertAdjacentHTML('beforeend',page.map(p=>card(p)).join('')); shown+=page.length;
      $('#more').hidden=shown>=filtered.length;
      $('#more').textContent=t('加载更多（','Load more (')+shown+' / '+filtered.length+t('）',')');attach();
    }
    function filter(){
      const query=q.value.trim().normalize('NFKC').toLowerCase();
      const terms=query.split(/[\s,，、]+/).filter(Boolean);
      all('[data-cat]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.cat===active));
      selectCurrent();
      try{history.replaceState({...history.state,term:q.value,category:active},'');}catch{}
      filtered=[];
      if (terms.length && terms.every(t=>db.has(t.toUpperCase()))) {
        filtered=terms.map(t=>db.get(t.toUpperCase())).filter(p=>active===t("全部","All")||p.a.category===active);
      } else for (const a of items) {
        if(active!==t("全部","All")&&active!==a.category)continue;
        const hay=[a.id,a.keywords,...a.parts.map(p=>p.id)].join(' ').toLowerCase();
        if(!terms.every(t=>hay.includes(t)))continue;
        const match=a.parts.find(p=>[p.id,p.label,p.labelEn,p.labelZh].some(v=>v.toLowerCase()===query));
        filtered.push(db.get(match?.id||a.id));
      }
      filtered.sort((x,y)=>Number(y.id.toLowerCase()===query||y.label===query)-Number(x.id.toLowerCase()===query||x.label===query));
      $('#total').textContent=filtered.length+(filtered.some(p=>p.a.id!==p.id)?t(" 个匹配结果"," matches"):t(" 个动作"," motions"));
      $('#reset').hidden=!query&&active===t("全部","All");$('#empty').hidden=!!filtered.length;
      thumbLoader?.disconnect();
      $('#cards').replaceChildren();shown=0;next();
    }
    q.value=history.state?.term??params.get('q')??'';q.oninput=filter;
    all('[data-cat]').forEach(b=>b.onclick=()=>{active=b.dataset.cat;filter();});
    cats.onchange=()=>{active=cats.value||t("全部","All");filter();};
    $('#more').onclick=next;
    $('#reset').onclick=$('#showAll').onclick=()=>{q.value='';active=t("全部","All");filter();q.focus();};
    document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('dialog[open]')&&document.activeElement!==q&&!e.ctrlKey&&!e.metaKey){e.preventDefault();q.focus();}});
    filter();
  }
  attach();
  const movie=$('#recipe');
  if(movie){
    let loaded=false,resume=false;
    function prepare(){
      if(loaded)return;
      loaded=true;movie.poster=movie.dataset.poster;movie.src=movie.dataset.src;
    }
    movie.addEventListener('pointerdown',prepare,{once:true});
    movie.addEventListener('focus',prepare,{once:true});
    observeView(movie,inView=>{
      if(!inView){if(!movie.paused){resume=true;movie.pause();}return;}
      const start=!loaded&&canAutoPlay();
      prepare();
      if(start||resume){resume=false;movie.play().catch(()=>{});}
    });
  }
  all('[data-copy]').forEach(b=>b.onclick=async()=>{
    const target=document.getElementById(b.dataset.copy);
    const value=target.textContent.trim();
    let ok=false;
    try {await navigator.clipboard.writeText(value);ok=true;}catch{
      const sel=window.getSelection(),range=document.createRange();
      range.selectNodeContents(target);sel.removeAllRanges();sel.addRange(range);
      try{ok=document.execCommand('copy');}catch{}
      if(ok)sel.removeAllRanges();
    }
    note(ok?t('已复制','Copied'):t('请手动复制选中的内容','Copy the selected text manually'));
  });
  window.addEventListener('pageshow',e=>{if(e.persisted&&site){selection=read();sync();}});
  window.addEventListener('storage',e=>{if(e.key===key){selection=read();sync();if(list.open)showList();}});
})();
