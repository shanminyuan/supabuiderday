import React, { useEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUpRight, Check, CheckCheck, ChevronDown, ChevronRight, CircleHelp, Clock3, Copy, ExternalLink, FileJson, Inbox, Info, Layers3, Loader2, Menu, MessageCircle, MoreHorizontal, Orbit, RotateCcw, Search, Send, Settings2, ShieldCheck, SkipForward, SlidersHorizontal, Sparkles, Users, X } from 'lucide-react';
import followers from './mock_profiles.json';
import cached from './cached_results.json';
import { defaultProfile, validateResults } from './lib/analysis.js';

const demoResults = validateResults(cached, followers);
const navs=[['queue','优先队列',Layers3],['later','稍后联系',Clock3],['ready','准备发送',Send],['skipped','已跳过',SkipForward]];
const byHandle=new Map(followers.map(p=>[p.handle,p]));
const charCount=s=>[...s].length;
const profileEqual=(a,b)=>['identity','goals','offers'].every(k=>a[k]===b[k]);

function Modal({title,subtitle,onClose,children,wide=false}) {
  const ref=useRef(null);
  useEffect(()=>{
    const previous=document.activeElement;
    ref.current?.focus();
    const oldOverflow=document.body.style.overflow; document.body.style.overflow='hidden';
    const key=e=>{
      if(e.key==='Escape') onClose();
      if(e.key==='Tab') {
        const nodes=[...ref.current.querySelectorAll('button,input,textarea,select,a[href],summary,[tabindex]')].filter(n=>!n.disabled&&n.tabIndex>=0&&n.getClientRects().length>0&&getComputedStyle(n).visibility!=='hidden');
        if(!nodes.length) return;
        if(!nodes.includes(document.activeElement)) {e.preventDefault();(e.shiftKey?nodes.at(-1):nodes[0]).focus();}
        else if(e.shiftKey && document.activeElement===nodes[0]) {e.preventDefault();nodes.at(-1).focus();}
        else if(!e.shiftKey && document.activeElement===nodes.at(-1)) {e.preventDefault();nodes[0].focus();}
      }
    };
    document.addEventListener('keydown',key);
    return()=>{document.body.style.overflow=oldOverflow;document.removeEventListener('keydown',key);previous?.focus();};
  },[onClose]);
  return <div className="modal-backdrop" onClick={e=>{if(e.target===e.currentTarget)onClose();}}><section ref={ref} tabIndex={-1} role="dialog" aria-modal="true" aria-label={title} className={`modal ${wide?'modal-wide':''}`}><div className="modal-heading"><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div><button className="icon-btn" aria-label="关闭" onClick={onClose}><X size={20}/></button></div>{children}</section></div>;
}

export default function App() {
  const [profile,setProfile]=useState({...defaultProfile});
  const [analysisProfile,setAnalysisProfile]=useState({...defaultProfile});
  const [results,setResults]=useState(demoResults);
  const [statuses,setStatuses]=useState({});
  const [drafts,setDrafts]=useState({});
  const [view,setView]=useState('queue');
  const [priority,setPriority]=useState('All');
  const [search,setSearch]=useState('');
  const [modal,setModal]=useState(null);
  const [mobileNav,setMobileNav]=useState(false);
  const [busy,setBusy]=useState(false);
  const [mode,setMode]=useState('demo');
  const [provider,setProvider]=useState('openai');
  const [apiKey,setApiKey]=useState('');
  const [model,setModel]=useState('gpt-4.1-mini');
  const [error,setError]=useState('');
  const [toast,setToast]=useState(null);
  const [lastAction,setLastAction]=useState(null);
  const toastTimer=useRef(null);
  const closeModal=React.useCallback(()=>{setModal(null);setApiKey('');setError('');},[]);

  useEffect(()=>()=>clearTimeout(toastTimer.current),[]);
  const notify=(text)=>{setToast(text);clearTimeout(toastTimer.current);toastTimer.current=setTimeout(()=>setToast(null),4500);};
  const count=status=>results.filter(r=>(statuses[r.handle]||'queue')===status).length;
  const active=results.filter(r=>(statuses[r.handle]||'queue')===view);
  const shown=active.filter(r=>(priority==='All'||r.priority_tag===priority)&&`${byHandle.get(r.handle)?.name} ${r.handle} ${byHandle.get(r.handle)?.role} ${r.reason}`.toLowerCase().includes(search.toLowerCase()));
  const stale=!profileEqual(profile,analysisProfile);

  const changeStatus=(handle,status)=>{
    setLastAction({handle,status:statuses[handle]||'queue'});
    setStatuses(s=>({...s,[handle]:status}));
    notify(status==='later'?'已移到稍后联系':status==='skipped'?'已跳过，可随时恢复':'已移回优先队列');
  };
  const copyText=async(text)=>{
    try {await navigator.clipboard.writeText(text);return true;}
    catch {notify('浏览器未允许复制，请在草稿框中选择文字后手动复制。');return false;}
  };
  const sendDraft=async(r)=>{
    const dm=drafts[r.handle]??r.first_dm;
    if(!dm.trim()||charCount(dm)>280){notify('请把草稿控制在 1–280 字符内。');return;}
    if(await copyText(dm)) {setLastAction({handle:r.handle,status:statuses[r.handle]||'queue'});setStatuses(s=>({...s,[r.handle]:'ready'}));notify('DM 已复制，待你手动发送；没有发送任何消息。');}
  };
  const loadDemo=()=>{
    setResults(demoResults);setMode('demo');setAnalysisProfile({...defaultProfile});setStatuses({});setDrafts({});setView('queue');setPriority('All');setSearch('');setLastAction(null);closeModal();notify('已载入 20 人的预置演示，未调用 AI API。');
  };
  const generateLive=async(e)=>{
    e.preventDefault();
    if((Object.keys(drafts).length||Object.keys(statuses).length) && !window.confirm('重新分析成功后将重置队列操作与编辑过的 DM 草稿。是否继续？')) return;
    setBusy(true);setError('');
    try {
      const response=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile,followers,provider,apiKey,model}),signal:AbortSignal.timeout(120_000)});
      const data=await response.json();if(!response.ok)throw new Error(data.error||'分析失败');
      setResults(validateResults(data.results,followers));setAnalysisProfile({...profile});setStatuses({});setDrafts({});setMode('live');setView('queue');setPriority('All');setLastAction(null);closeModal();notify('已完成实时分析；共调用模型一次。');
    }catch(err){setError(['TimeoutError','AbortError'].includes(err.name)?'分析超时，原队列已保留。可使用预置演示。':err.message);}
    finally{setBusy(false);setApiKey('');}
  };
  const download=()=>{
    const output=results.map(r=>({...r,first_dm:drafts[r.handle]??r.first_dm,queue_status:statuses[r.handle]||'queue'}));
    const url=URL.createObjectURL(new Blob([JSON.stringify({mode,profile:analysisProfile,results:output},null,2)],{type:'application/json'}));
    const link=document.createElement('a');link.href=url;link.download='orbit-outreach-queue.json';link.click();URL.revokeObjectURL(url);notify('队列已导出为 JSON。');
  };

  return <div className="app-shell">
    {mobileNav&&<div className="sidebar-scrim" onClick={()=>setMobileNav(false)}/>}
    <aside className={`sidebar ${mobileNav?'is-open':''}`}>
      <a className="brand" href="#" onClick={e=>{e.preventDefault();setView('queue');}}><span className="brand-icon"><Orbit size={25}/></span><span>orbit<span className="brand-dot">.</span></span></a>
      <div className="workspace"><span className="workspace-avatar">N</span><div><strong>Nova’s workspace</strong><span>让每次连接都有意义</span></div><ChevronDown size={14}/></div>
      <div className="nav-caption">关系工作台</div>
      <nav aria-label="队列导航">{navs.map(([key,label,Icon])=><button key={key} className={`nav-item ${view===key?'active':''}`} onClick={()=>{setView(key);setPriority('All');setSearch('');setMobileNav(false);}}><Icon size={18}/><span>{label}</span><span className="nav-count">{count(key)}</span></button>)}</nav>
      <div className="sidebar-bottom"><div className="demo-note"><span className="tiny-orbit"><Sparkles size={16}/></span><strong>小名单，真连接。</strong><p>不是群发工具。先找到你能帮上忙的地方，再说第一句话。</p><button onClick={()=>setModal('rules')}>看看匹配机制 <ArrowUpRight size={14}/></button></div><a href="https://app.devin.ai/sessions/507b3541dd1544beaf6ad2bffddc3997" target="_blank" rel="noreferrer" className="feedback-link"><CircleHelp size={16}/> 反馈与改进 <ArrowUpRight size={14}/></a><div className="account"><span className="small-avatar">NZ</span><div><strong>Nova Zhang</strong><span>@NovaZhang0102</span></div><ShieldCheck size={16}/></div></div>
    </aside>
    <main className="main-shell">
      <header className="topbar"><div className="breadcrumb"><button className="icon-btn mobile-menu" aria-label="打开菜单" onClick={()=>setMobileNav(true)}><Menu size={20}/></button><Users size={16}/><span>人脉发现</span><ChevronRight size={14}/><strong>{navs.find(n=>n[0]===view)?.[1]}</strong></div><div className="topbar-right"><span className={`mode-indicator ${mode==='live'?'live':''}`}><span/>{mode==='demo'?'演示模式 · 无需密钥':'实时 AI 分析'}</span><button className="text-btn desktop-only" onClick={()=>setModal('rules')}><CircleHelp size={15}/> 匹配规则</button></div></header>
      <div className="page-content">
        <section className="page-heading"><div><div className="eyebrow">LESS BROADCAST. MORE CONNECTION.</div><h1>下一次好对话，从这里开始<span>。</span></h1><p>从「我想认识谁」，变成「我们能为彼此做什么」。</p></div><button className="primary-btn" onClick={()=>setModal('generate')}><Sparkles size={17}/> 生成建联队列 <ArrowRight size={16}/></button></section>
        <div className="demo-banner"><div className="banner-icon"><Info size={17}/></div><p><strong>{mode==='demo'?'你正在体验预置演示':'当前队列来自一次实时模型调用'}</strong><span>{mode==='demo'?'20 个虚构账号 · 人工编写的示例结果 · 不读取真实 X 粉丝':'输入为虚构 profiles；分数仅供排序，不是关系成功率'}</span></p><button onClick={()=>setModal('generate')}>{mode==='demo'?'查看演示设置':'重新分析'} <ArrowUpRight size={14}/></button></div>
        <div className="content-grid">
          <aside className="profile-column"><section className="profile-panel"><div className="section-heading"><span className="section-icon"><SlidersHorizontal size={17}/></span><h2>从你开始</h2><span className="step-number">01</span></div><p className="panel-subtitle">好的匹配，先了解你能带来什么。</p><div className="profile-person"><span className="profile-avatar">NZ</span><div><strong>Nova Zhang</strong><a href="https://x.com/NovaZhang0102" target="_blank" rel="noreferrer">@NovaZhang0102 <ArrowUpRight size={12}/></a></div><span className="editable-label">可编辑画像</span></div><label className="field-label" htmlFor="identity">我是谁<span>身份与背景</span></label><textarea id="identity" value={profile.identity} maxLength={2000} onChange={e=>setProfile(p=>({...p,identity:e.target.value}))}/><label className="field-label" htmlFor="goals">我想要什么<span>这次建联的目标</span></label><textarea id="goals" value={profile.goals} maxLength={2000} onChange={e=>setProfile(p=>({...p,goals:e.target.value}))}/><label className="field-label" htmlFor="offers">我能提供什么<span>具体一点，更容易匹配</span></label><textarea id="offers" value={profile.offers} maxLength={2000} onChange={e=>setProfile(p=>({...p,offers:e.target.value}))}/><div className="profile-footnote"><Info size={14}/><span>默认画像为示例，只有账号由你提供。演示结果不会随画像编辑而变化。</span></div><button className="profile-reset" onClick={()=>{setProfile({...defaultProfile});notify('已恢复示例画像。');}}><RotateCcw size={13}/> 恢复示例画像</button></section><div className="principle-card"><MessageCircle size={21}/><h3>先提供价值，再提出请求。</h3><p>一条具体、有帮助、容易回复的消息，胜过一百句「很高兴认识你」。</p><div className="principle-line"/></div></aside>
          <section className="queue-column" aria-label="Follower outreach queue">
            <div className="queue-overview"><div><span>本次分析</span><strong>20 <small>位 follower</small></strong></div><div><span className="dot-label green-dot">值得现在聊</span><strong>{results.filter(r=>r.priority_tag==='Talk now').length} <small>位高优先级</small></strong></div><div><span>已处理</span><strong>{results.length-count('queue')}<small> / 20 位</small></strong></div></div>
            {stale&&<div className="stale-notice" role="status"><Info size={16}/><span>画像已修改；下面仍是{mode==='demo'?'示例画像的预置':'上次画像的'}结果，不是新分析。</span><button onClick={()=>setModal('generate')}>查看选项</button></div>}
            <div className="queue-toolbar"><div><h2>{navs.find(n=>n[0]===view)?.[1]} <span>{active.length}</span></h2><p>{view==='queue'?'从最有把握提供价值的人开始。':view==='ready'?'草稿已复制，但没有自动发送任何消息。':view==='later'?'现在不是最佳时机，也不必错过。':'跳过也是选择。你可以随时把他们放回队列。'}</p></div><button className="icon-btn export-btn" title="导出队列 JSON" aria-label="导出队列 JSON" onClick={download}><FileJson size={18}/></button></div>
            <div className="filters"><div className="filter-tabs" role="group" aria-label="筛选优先级">{['All','Talk now','Nurture','Skip'].map(p=><button key={p} className={priority===p?'selected':''} onClick={()=>setPriority(p)}>{p==='All'?'全部':p}<span>{active.filter(r=>p==='All'||r.priority_tag===p).length}</span></button>)}</div><div className="sort-label"><ArrowDown size={13}/> 匹配分数</div></div>
            <div className="search-wrap"><Search size={16}/><input aria-label="搜索人脉" placeholder="搜索姓名、账号或匹配理由…" value={search} onChange={e=>setSearch(e.target.value)}/>{search&&<button className="icon-btn" aria-label="清空搜索" onClick={()=>setSearch('')}><X size={14}/></button>}</div>
            <div className="queue-cards">{shown.map((r,index)=>{const person=byHandle.get(r.handle);const dm=drafts[r.handle]??r.first_dm;const length=charCount(dm);const status=statuses[r.handle]||'queue';return <article className="person-card" key={r.handle}>
              <div className="person-top"><span className={`avatar ${person.color}`}>{person.name.split(' ').map(n=>n[0]).slice(0,2).join('')}</span><div className="person-identity"><div><h3>{person.name}</h3><span className={`priority-label ${r.priority_tag==='Talk now'?'talk':r.priority_tag==='Nurture'?'nurture':'skip'}`}>{r.priority_tag==='Talk now'&&<span/>}{r.priority_tag}</span></div><span className="handle">{r.handle}</span></div><div className={`match-score ${r.match_score<40?'low':''}`}><strong>{r.match_score}</strong><span>匹配分</span></div></div>
              <div className="person-meta">{person.role}<span>·</span>{person.location}</div><p className="person-bio">{person.bio}</p>
              <div className="exchange-grid"><div><span><ArrowUpRight size={14}/> 你能带来的价值</span><p>{r.i_can_offer}</p></div><div><span><ArrowDown size={14}/> 你能获得的价值</span><p>{r.they_can_offer}</p></div></div>
              <div className="match-reason"><div className="reason-label"><Sparkles size={14}/> 为什么值得聊</div><p>{r.reason}</p></div>
              <details className="source-posts"><summary>查看简介与最近 3 条帖子 <ChevronDown size={14}/></summary><p className="source-bio"><strong>Bio</strong>{person.bio}</p>{person.posts.map((post,i)=><div className="source-post" key={i}><span>0{i+1}</span><p>{post}</p></div>)}<span className="source-caption">以上均为虚构演示内容，不是实时 X 数据。</span></details>
              <div className="dm-heading"><span><MessageCircle size={15}/> 第一条 DM</span><span className={length>280?'over-limit':''}>{length}<span> / 280</span></span></div><textarea className={`dm-editor ${length>280?'invalid':''}`} aria-label={`发给 ${person.name} 的 DM`} value={dm} readOnly={status==='ready'} onChange={e=>setDrafts(d=>({...d,[r.handle]:e.target.value}))}/>
              <div className="card-actions"><span className="draft-note">{status==='ready'?'已复制 · 放回队列后可编辑':'可编辑 · 英文草稿'}</span><div>{status!=='queue'&&<button className="text-btn return-btn" onClick={()=>changeStatus(r.handle,'queue')}><RotateCcw size={14}/> 放回队列</button>}{status==='queue'&&<><button className="action-btn" onClick={()=>changeStatus(r.handle,'skipped')}><SkipForward size={14}/> Skip</button><button className="action-btn" onClick={()=>changeStatus(r.handle,'later')}><Clock3 size={14}/> Later</button></>}<button className="send-btn" disabled={length>280||!dm.trim()} onClick={()=>sendDraft(r)}><Copy size={14}/>{status==='ready'?'再次复制':'Send'}<ArrowUpRight size={13}/></button></div></div>
            </article>;})}</div>
            {!shown.length&&<div className="empty-state"><Inbox size={35}/><h3>{search||priority!=='All'?'没有找到符合条件的人':'这个队列暂时是空的'}</h3><p>{search||priority!=='All'?'换个搜索词，或者清除筛选试试。':'去优先队列看看，把值得继续的对话留在这里。'}</p><button className="secondary-btn" onClick={()=>{setSearch('');setPriority('All');if(!active.length)setView('queue');}}> {search||priority!=='All'?'清除筛选':'返回优先队列'} <ArrowRight size={14}/></button></div>}
            <footer className="queue-footer"><ShieldCheck size={13}/> 你决定和谁联系。Orbit 不会自动发送任何消息。</footer>
          </section>
        </div>
      </div>
    </main>
    {toast&&<div className="toast" role="status"><Check size={17}/><span>{toast}</span>{lastAction&&<button onClick={()=>{setStatuses(s=>({...s,[lastAction.handle]:lastAction.status}));setLastAction(null);setToast('已撤销上一次队列操作。');}}>撤销</button>}<button className="toast-close" aria-label="关闭提示" onClick={()=>setToast(null)}><X size={15}/></button></div>}
    {modal==='rules'&&<Modal title="一段值得开始的对话" subtitle="先看你能贡献什么，再看对方能带来什么。" onClose={closeModal}><div className="rules-body"><div className="rules-callout"><Orbit size={25}/><p>匹配分是建联优先级，不是成功概率。<br/><strong>演示中的分数和文案都是预置示例。</strong></p></div><h3>我们先问这三个问题</h3><ol><li><strong>你的帮助，是否回应了明确需求？</strong><p>优先考虑对方在简介或帖子里主动提出的问题，而不是身份或粉丝数。</p></li><li><strong>双方是否有具体的交换空间？</strong><p>说清你能提供什么、想学习什么；没有明确交集，就推荐稍后或跳过。</p></li><li><strong>第一句话，是否容易回应？</strong><p>引用一处具体内容，给出一个小帮助，以低门槛问题结尾；不恭维、不编造熟悉感。</p></li></ol><h3>Send 不等于发送</h3><p>Send 只复制草稿并移至「准备发送」。你仍需要自己决定是否发送，以及在哪里发送。</p><div className="roadmap"><span>下一步</span>X 授权导入 · 活动参与者匹配 · Cold email 草稿</div></div></Modal>}
    {modal==='generate'&&<Modal title="让好对话开始" subtitle="现在就能体验演示；不需要任何账号或 API key。" onClose={busy?()=>{}:closeModal}><div className="generate-body"><div className="demo-option"><span className="option-icon"><Layers3 size={22}/></span><div><h3>20 人完整演示</h3><p>虚构名单 + 预置价值交换、理由与 DM。<br/>载入将重置队列操作与草稿，编辑过的画像会保留。</p></div></div>{stale&&<div className="inline-info"><Info size={16}/> 你已编辑画像；预置演示仍基于默认示例画像，并不会重新匹配。</div>}<button className="primary-btn full-width" onClick={loadDemo} disabled={busy}><Sparkles size={16}/> 载入模拟分析结果 <ArrowRight size={16}/></button><div className="divider"><span>可选：真实 LLM 分析</span></div><details className="advanced-settings"><summary><Settings2 size={16}/> 按当前画像调用真实模型 <ChevronDown size={15}/></summary><form onSubmit={generateLive}><p>点击下方按钮后，当前画像与 20 人名单将发送给所选模型服务。密钥仅用于本次请求，不会保存。</p><label className="field-label" htmlFor="provider">模型服务</label><select id="provider" value={provider} disabled={busy} onChange={e=>{setProvider(e.target.value);setModel(e.target.value==='openai'?'gpt-4.1-mini':'claude-sonnet-4-5');}}><option value="openai">OpenAI</option><option value="anthropic">Claude / Anthropic</option></select><label className="field-label" htmlFor="api-key">API key（可选）</label><input id="api-key" type="password" autoComplete="off" value={apiKey} disabled={busy} onChange={e=>setApiKey(e.target.value)} placeholder="留空时使用本地服务端已配置的密钥"/><label className="field-label" htmlFor="model">模型名称</label><input id="model" value={model} disabled={busy} onChange={e=>setModel(e.target.value)}/>{error&&<div className="api-error" role="alert">{error}</div>}<button className="primary-btn full-width" disabled={busy||['identity','goals','offers'].some(k=>!profile[k].trim())} type="submit">{busy?<Loader2 size={17} className="spin"/>:<Sparkles size={17}/>} {busy?'正在一次性分析 20 人，请稍候…':'按当前画像分析 · 1 次 API 调用'}</button></form></details></div></Modal>}
  </div>;
}
