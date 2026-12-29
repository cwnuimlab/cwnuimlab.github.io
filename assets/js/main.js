"use strict";
(()=>{
  const panels=[...document.querySelectorAll("[data-page]")], routes=new Set(panels.map(p=>p.dataset.page));
  const header=document.querySelector(".site-header"), nav=document.querySelector(".main-nav"), menu=document.querySelector(".menu-toggle");
  // One sitewide theme preference, restored before rendering by the small head script.
  const themeToggle=document.querySelector(".theme-toggle"),root=document.documentElement;
  function setTheme(theme,save=false){
    const selected=theme==="light"?"light":"dark";
    root.dataset.theme=selected;
    const action=selected==="dark"?"라이트 모드로 전환":"다크 모드로 전환";
    if(themeToggle){themeToggle.setAttribute("aria-label",action);themeToggle.title=action}
    if(save){try{localStorage.setItem("imlab-theme",selected)}catch{}}
  }
  setTheme(root.dataset.theme);
  themeToggle?.addEventListener("click",()=>setTheme(root.dataset.theme==="dark"?"light":"dark",true));
  addEventListener("storage",event=>{if(event.key==="imlab-theme")setTheme(event.newValue)});
  const reduce=matchMedia("(prefers-reduced-motion: reduce)");
  let active=document.body.dataset.activePage||"home", currentRoute="", frame=0, routeTimer=0;
  history.scrollRestoration="manual";
  const behavior=()=>reduce.matches?"auto":"smooth";
  const aliases={"members/professors":"members/professor","members/members":"members/current","news":"gallery/activities","recruitment":"contact/recruitment"};
  const routeFrom=value=>{
    const key=value.replace(/^[/#]+/,"").replace(/(?:^|\/)index\.html$/,"").replace(/\/+$/,"");
    const canonical=aliases[key]||key||"home";
    const parts=canonical.split("/");
    if(parts.length>2||!routes.has(parts[0]))return null;
    const [page,section=""]=parts;
    const panel=panels.find(p=>p.dataset.page===page);
    if(section&&![...panel.querySelectorAll("[data-section]")].some(x=>x.dataset.section===section))return null;
    return {page,section};
  };
  const validAnchor=(r,hash)=>{
    if(!hash||!/^#[a-zA-Z0-9_-]+$/.test(hash))return "";
    const id=hash.slice(1),node=document.getElementById(id),panel=panels.find(p=>p.dataset.page===r.page);
    return node&&panel?.contains(node)?id:"";
  };
  const getRoute=()=>{
    const legacy=location.hash&&location.hash!=="#"&&routeFrom(location.hash);
    if(legacy)return legacy;
    const r=routeFrom(location.pathname)||{page:"home",section:""};
    const anchor=validAnchor(r,location.hash);
    return anchor?{...r,anchor}:r;
  };
  const routePath=r=>"/"+r.page+(r.section?"/"+r.section:"");
  const routeKey=r=>routePath(r)+(r.anchor?"#"+r.anchor:"");
  function cleanQuery(){
    const query=new URLSearchParams(location.search);
    for(const key of [...query.keys()])if(/^utm_/i.test(key))query.delete(key);
    return query.size?"?"+query.toString():"";
  }
  function normalize(r){
    const hash=location.hash&&!routeFrom(location.hash)?location.hash:"";
    const dest=routePath(r)+cleanQuery()+hash;
    if(location.pathname+location.search+location.hash!==dest)history.replaceState(null,"",dest);
  }
  // One authoritative submenu state: CSS never independently opens a second menu.
  const navItems=[...nav.querySelectorAll(".nav-item")],desktopNav=matchMedia("(min-width: 971px)");
  let openItem=null;
  function setSubmenu(item){
    if(item&&!item.querySelector(".nav-dropdown"))item=null;
    openItem=item;
    navItems.forEach(n=>{
      const opened=n===item;
      n.classList.toggle("open",opened);
      n.querySelector(".nav-expand")?.setAttribute("aria-expanded",String(opened));
    });
  }
  function closeMenu(){
    nav.classList.remove("open");menu.setAttribute("aria-expanded","false");menu.setAttribute("aria-label","메뉴 열기");
    setSubmenu(null);
  }
  menu.addEventListener("click",()=>{
    if(nav.classList.contains("open")){closeMenu();return}
    nav.classList.add("open");menu.setAttribute("aria-expanded","true");menu.setAttribute("aria-label","메뉴 닫기");
  });
  navItems.forEach(n=>{
    const b=n.querySelector(".nav-expand");
    b?.addEventListener("click",e=>{
      e.stopPropagation();
      setSubmenu(openItem===n?null:n);
    });
    n.addEventListener("pointerenter",e=>{
      if(desktopNav.matches&&e.pointerType!=="touch")setSubmenu(n);
    });
    n.addEventListener("pointerleave",e=>{
      if(desktopNav.matches&&e.pointerType!=="touch"&&openItem===n)setSubmenu(null);
    });
    n.addEventListener("focusin",e=>{
      if(desktopNav.matches&&e.target.matches(":focus-visible")&&openItem!==n)setSubmenu(n);
    });
    n.addEventListener("focusout",e=>{
      if(openItem===n&&!n.contains(e.relatedTarget)&&desktopNav.matches)setSubmenu(null);
    });
  });
  desktopNav.addEventListener("change",closeMenu);
  document.addEventListener("pointerdown",e=>{if(!header.contains(e.target))closeMenu()});
  document.addEventListener("keydown",e=>{
    if(e.key!=="Escape")return;
    const trigger=openItem?.querySelector(".nav-expand");
    if(trigger&&desktopNav.matches&&nav.contains(document.activeElement))trigger.focus();
    else if(nav.classList.contains("open")&&nav.contains(document.activeElement))menu.focus();
    closeMenu();
  });
  function activeSection(section){
    const panel=document.querySelector('[data-page="'+active+'"]');
    panel?.querySelectorAll("[data-subnav]").forEach(a=>{
      const selected=a.dataset.subnav===(active==="research"&&section==="interests"?"spatial-ai":section);
      a.classList.toggle("active",selected);
      if(selected)a.setAttribute("aria-current","location");
      else a.removeAttribute("aria-current");
    });
  }
  function updateScroll(){
    frame=0;
    document.body.classList.toggle("home-scrolled",active==="home"&&scrollY>16);
    const back=document.querySelector(".back-top");if(back)back.hidden=scrollY<500;
    const panel=document.querySelector('[data-page="'+active+'"]');
    if(active==="home")return;
    if(!panel)return;
    const sections=[...panel.querySelectorAll("[data-section]:not([hidden])")];
    if(!sections.length)return;
    const top=(header?.offsetHeight||0)+(panel.querySelector(".section-navigation")?.offsetHeight||0)+40;
    let name=sections[0].dataset.section;
    for(const section of sections){if(section.getBoundingClientRect().top<=top)name=section.dataset.section;else break}
    if(innerHeight+scrollY>=document.documentElement.scrollHeight-10)name=sections.at(-1).dataset.section;
    activeSection(name);
  }
  function scheduleScroll(){if(!frame)frame=requestAnimationFrame(updateScroll)}
  addEventListener("scroll",scheduleScroll,{passive:true});
  addEventListener("resize",scheduleScroll,{passive:true});
  function jump(panel,section,smooth,anchor=""){
    let target=anchor?document.getElementById(anchor):null;
    if(target?.classList.contains("pub-item")&&(target.hidden||target.closest(".pub-year")?.hidden||target.closest(".pub-category")?.hidden)){
      const searchInput=document.querySelector("#pub-search"),yearInput=document.querySelector("#pub-year");
      searchInput.value="";yearInput.value="";searchInput.dispatchEvent(new Event("input"));
    }
    if(!target||!panel.contains(target))target=section?document.getElementById(active+"-"+section):null;
    const offset=(header?.offsetHeight||0)+(panel.querySelector(".section-navigation")?.offsetHeight||0)+18;
    scrollTo({top:target?Math.max(0,target.getBoundingClientRect().top+scrollY-offset):0,behavior:smooth?behavior():"instant"});
    if(target)activeSection(target.closest("[data-section]")?.dataset.section||section);else activeSection(panel.querySelector("[data-section]")?.dataset.section||"");
    scheduleScroll();
  }
  const revealObserver="IntersectionObserver" in window&&!reduce.matches?new IntersectionObserver(entries=>{
    for(const entry of entries)if(entry.isIntersecting){entry.target.classList.add("appeared");revealObserver.unobserve(entry.target)}
  },{threshold:.07}):null;
  function show({page,section,anchor=""},smooth=false){
    const panel=panels.find(p=>p.dataset.page===page),switched=active!==page;
    if(!panel)return;
    panels.forEach(p=>p.hidden=p!==panel);
    for(const a of document.querySelectorAll("[data-main-nav]")){
      const yes=a.dataset.mainNav===page;
      a.classList.toggle("active",yes);if(yes)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");
    }
    active=page;document.body.dataset.activePage=page;document.body.classList.toggle("home-scrolled",page==="home"&&scrollY>16);currentRoute=routeKey({page,section,anchor});
    document.title=(page==="home"?"IMLab":panel.getAttribute("aria-label")+" | IMLab")+" · 국립창원대학교";
    const canonical="https://cwnuimlab.github.io/"+page;
    document.querySelector('link[rel="canonical"]')?.setAttribute("href",canonical);
    document.querySelector('meta[property="og:url"]')?.setAttribute("content",canonical);
    closeMenu();
    if(switched&&!reduce.matches){panel.classList.remove("enter");void panel.offsetWidth;panel.classList.add("enter")}
    if(revealObserver)panel.querySelectorAll(".home-section:not(.appeared),.content-section:not(.appeared)").forEach(x=>revealObserver.observe(x));
    clearTimeout(routeTimer);
    // A page switch resets immediately; the in-page navigation is the smooth transition.
    if(switched)scrollTo({top:0,behavior:"instant"});
    requestAnimationFrame(()=>jump(panel,section,smooth&&!switched,anchor));
    if(document.querySelector(".media-dialog")?.open)document.querySelector(".media-dialog").close();
  }
  function navigate(r){
    const dest=routeKey(r);
    if(location.pathname+location.search+location.hash!==dest)history.pushState(null,"",dest);
    show(r,true);
  }
  document.addEventListener("click",e=>{
    const a=e.target.closest("a[href]");if(!a)return;
    if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||a.hasAttribute("download")||(a.target&&a.target!=="_self"))return;
    const href=a.getAttribute("href");
    if(href==="#main")return;
    if(a.matches(".brand,.footer-lab-brand")){
      const selection=window.getSelection();if(selection&&!selection.isCollapsed&&a.contains(selection.anchorNode)){e.preventDefault();return}
    }
    let r=null;
    if(href.startsWith("#"))r=routeFrom(href);
    else if(href.startsWith("/")&&!href.startsWith("//")){
      const target=new URL(href,location.href);
      r=routeFrom(target.pathname);
      if(r){const anchor=validAnchor(r,target.hash);if(anchor)r={...r,anchor}}
    }
    if(!r)return;
    e.preventDefault();
    navigate(r);
  });
  function restoreRoute(){
    const r=getRoute();normalize(r);
    if(routeKey(r)!==currentRoute)show(r,false);
  }
  addEventListener("hashchange",restoreRoute);
  addEventListener("popstate",restoreRoute);
  // Research pages: highlight contextual paths on hover/focus and lock the
  // selected stage on click. Descriptions and all 12 topic cards stay accessible.
  const researchReveal="IntersectionObserver" in window&&!reduce.matches?new IntersectionObserver(entries=>{
    entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add("research-enter");researchReveal.unobserve(entry.target)}});
  },{threshold:.12}):null;
  if(researchReveal)document.querySelectorAll(".research-reveal").forEach(el=>researchReveal.observe(el));
  document.querySelectorAll("[data-research-flow]").forEach(graph=>{
    const field=graph.closest(".research-field"),nodes=[...graph.querySelectorAll("[data-flow-node]")],
      title=graph.querySelector("[data-flow-detail-title]"),copy=graph.querySelector("[data-flow-detail-copy]"),
      link=graph.querySelector("[data-flow-detail-link]"),paths=[...graph.querySelectorAll("[data-flow-path]")],
      cards=[...field.querySelectorAll("[data-research-topic]")];
    let selected=nodes.find(n=>n.getAttribute("aria-pressed")==="true")||nodes[0];
    function display(node){
      const topic=node.dataset.flowTopic;
      nodes.forEach(n=>n.classList.toggle("is-node-active",n===node));
      paths.forEach(p=>p.classList.toggle("is-path-active",p.dataset.flowPath===topic));
      cards.forEach(c=>c.classList.toggle("is-topic-active",c.dataset.researchTopic===topic));
      title.textContent=node.dataset.flowTitle;copy.textContent=node.dataset.flowDetail;
      link.href="/research/"+field.dataset.section+"#research-topic-"+topic;
    }
    function choose(node){
      selected=node;nodes.forEach(n=>n.setAttribute("aria-pressed",String(n===selected)));display(node);
    }
    nodes.forEach((node,i)=>{
      node.addEventListener("pointerenter",e=>{if(e.pointerType!=="touch")display(node)});
      node.addEventListener("pointerleave",()=>display(selected));
      node.addEventListener("focus",()=>display(node));
      node.addEventListener("blur",()=>display(selected));
      node.addEventListener("click",()=>choose(node));
      node.addEventListener("keydown",e=>{
        const move={ArrowRight:1,ArrowLeft:-1,ArrowDown:3,ArrowUp:-3}[e.key];
        if(move===undefined)return;e.preventDefault();nodes[(i+move+nodes.length)%nodes.length].focus();
      });
    });
    choose(selected);
  });
  // Research field showcase: image crossfade, tab/keyboard navigation and deliberate dragging.
  const topics=document.querySelector(".research-showcase");
  const topicTabs=[...topics?.querySelectorAll("[data-topic]")||[]],topicPanels=[...topics?.querySelectorAll("[role=tabpanel]")||[]];
  const topicImages=[...topics?.querySelectorAll("[data-topic-image]")||[]],topicStage=topics?.querySelector("[data-topic-stage]");
  let topicIndex=0,topicDrag=null;
  function chooseTopic(i,focus=false){
    if(!topicTabs.length)return;
    topicIndex=(i+topicTabs.length)%topicTabs.length;
    topicTabs.forEach((t,j)=>{t.setAttribute("aria-selected",String(j===topicIndex));t.tabIndex=j===topicIndex?0:-1});
    topicPanels.forEach((p,j)=>p.hidden=j!==topicIndex);
    topicImages.forEach((img,j)=>img.classList.toggle("is-current",j===topicIndex));
    if(focus)topicTabs[topicIndex].focus();
  }
  topicTabs.forEach((b,i)=>{
    b.addEventListener("click",()=>chooseTopic(i));
    b.addEventListener("keydown",e=>{
      if(!["ArrowDown","ArrowRight","ArrowUp","ArrowLeft","Home","End"].includes(e.key))return;
      e.preventDefault();
      const n=e.key==="Home"?0:e.key==="End"?topicTabs.length-1:i+(e.key==="ArrowRight"||e.key==="ArrowDown"?1:-1);
      chooseTopic(n,true);
    });
  });
  function resetTopicPan(){
    if(!topicStage)return;
    topicStage.style.setProperty("--topic-pan-x","0px");
    topicStage.style.setProperty("--topic-pan-y","0px");
  }
  if(topicStage){
    topicStage.addEventListener("pointerdown",e=>{
      if(!e.isPrimary||e.button!==0||e.target.closest(".topic-copy,a,button"))return;
      topicDrag={id:e.pointerId,x:e.clientX,y:e.clientY};
      topicStage.setPointerCapture(e.pointerId);
      topicStage.classList.add("is-dragging");
    });
    topicStage.addEventListener("pointermove",e=>{
      if(reduce.matches||e.pointerType==="touch")return;
      const rect=topicStage.getBoundingClientRect();
      if(!rect.width||!rect.height)return;
      const x=Math.max(-1,Math.min(1,(e.clientX-rect.left)/rect.width*2-1));
      const y=Math.max(-1,Math.min(1,(e.clientY-rect.top)/rect.height*2-1));
      topicStage.style.setProperty("--topic-pan-x",(-x*10)+"px");
      topicStage.style.setProperty("--topic-pan-y",(-y*8)+"px");
    });
    function finishDrag(e,cancel=false){
      if(!topicDrag||topicDrag.id!==e.pointerId)return;
      const dx=e.clientX-topicDrag.x,dy=e.clientY-topicDrag.y;
      if(!cancel&&Math.abs(dx)>55&&Math.abs(dx)>Math.abs(dy)*1.25)chooseTopic(topicIndex+(dx<0?1:-1));
      topicDrag=null;topicStage.classList.remove("is-dragging");
      if(topicStage.hasPointerCapture(e.pointerId))topicStage.releasePointerCapture(e.pointerId);
      resetTopicPan();
    }
    topicStage.addEventListener("pointerup",e=>finishDrag(e));
    topicStage.addEventListener("pointercancel",e=>finishDrag(e,true));
    topicStage.addEventListener("lostpointercapture",e=>finishDrag(e,true));
    topicStage.addEventListener("pointerleave",()=>{if(!topicDrag)resetTopicPan()});
    topicStage.addEventListener("dragstart",e=>e.preventDefault());
  }
  // Scroll the same chronological activities as Gallery; pause while reading or interacting.
  const carousel=document.querySelector(".activity-carousel"),track=carousel?.querySelector(".carousel-track");
  if(carousel&&track){
    const toggle=carousel.querySelector("[data-carousel-toggle]");
    let paused=reduce.matches,hover=false,focus=false,lastMove=0;
    function setPaused(value){
      paused=value;toggle.setAttribute("aria-pressed",String(paused));
      toggle.setAttribute("aria-label",paused?"자동 스크롤 시작":"자동 스크롤 일시 정지");
      toggle.querySelector("span").textContent=paused?"▶":"Ⅱ";
    }
    function move(direction){
      const card=track.querySelector(".photo-card");
      if(!card)return;
      const max=Math.max(0,track.scrollWidth-track.clientWidth);
      if(max<=1)return;
      const delta=card.getBoundingClientRect().width+parseFloat(getComputedStyle(track).columnGap);
      const current=track.scrollLeft;
      const wrap=direction>0&&current>=max-3||direction<0&&current<=3;
      const next=wrap?(direction>0?0:max):Math.min(max,Math.max(0,current+direction*delta));
      track.scrollTo({left:next,behavior:wrap?"instant":behavior()});lastMove=Date.now();
    }
    setPaused(paused);
    toggle.addEventListener("click",()=>{setPaused(!paused);lastMove=Date.now()});
    carousel.querySelector("[data-carousel-prev]").addEventListener("click",()=>move(-1));
    carousel.querySelector("[data-carousel-next]").addEventListener("click",()=>move(1));
    carousel.addEventListener("pointerenter",()=>hover=true);
    carousel.addEventListener("pointerleave",()=>hover=false);
    carousel.addEventListener("focusin",()=>focus=true);
    carousel.addEventListener("focusout",e=>{if(!carousel.contains(e.relatedTarget))focus=false});
    track.addEventListener("keydown",e=>{if(e.target===track&&["ArrowLeft","ArrowRight"].includes(e.key)){e.preventDefault();move(e.key==="ArrowRight"?1:-1)}});
    track.addEventListener("pointerdown",()=>{lastMove=Date.now()},{passive:true});
    reduce.addEventListener("change",e=>setPaused(e.matches));
    setInterval(()=>{
      const r=track.getBoundingClientRect();
      if(active==="home"&&!paused&&!hover&&!focus&&!document.hidden&&!dialog.open&&Date.now()-lastMove>2800&&r.top<innerHeight&&r.bottom>0)move(1);
    },4200);
  }
  // Photos and videos use one accessible dialog, with no autoplaying third-party frames before a click.
  const dialog=document.querySelector(".media-dialog"),content=dialog.querySelector(".dialog-content");
  let trigger=null;
  function openMedia(button){
    trigger=button;content.replaceChildren();
    if(button.dataset.video&&/^[\w-]{11}$/.test(button.dataset.video)){
      const frame=document.createElement("iframe");frame.src="https://www.youtube-nocookie.com/embed/"+button.dataset.video+"?autoplay=1&rel=0";
      frame.title=button.getAttribute("aria-label")||"Research video";frame.allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";frame.allowFullscreen=true;content.append(frame);
    }else{
      const img=document.createElement("img");img.src=button.dataset.image;img.alt=button.dataset.caption||"IMLab 원본 이미지";
      content.append(img);if(button.dataset.caption){const p=document.createElement("p");p.textContent=button.dataset.caption;content.append(p)}
    }
    if(!dialog.open)dialog.showModal();dialog.querySelector(".dialog-close").focus();
  }
  document.addEventListener("click",e=>{const b=e.target.closest("button[data-image],button[data-video]");if(b)openMedia(b)});
  dialog.querySelector(".dialog-close").addEventListener("click",()=>dialog.close());
  dialog.addEventListener("click",e=>{if(e.target===dialog)dialog.close()});
  dialog.addEventListener("close",()=>{content.replaceChildren();trigger?.focus();trigger=null});
  document.querySelector(".back-top")?.addEventListener("click",()=>scrollTo({top:0,behavior:behavior()}));
  // One publication filter across all categories and years.
  const search=document.querySelector("#pub-search"),year=document.querySelector("#pub-year");
  function filter(){
    const q=search.value.trim().toLocaleLowerCase(),y=year.value;let count=0;
    document.querySelectorAll(".pub-item").forEach(p=>{p.hidden=!(p.textContent.toLocaleLowerCase().includes(q)&&(!y||p.dataset.year===y));if(!p.hidden)count++});
    document.querySelectorAll(".pub-year").forEach(g=>g.hidden=!g.querySelector(".pub-item:not([hidden])"));
    document.querySelectorAll(".pub-category").forEach(g=>g.hidden=!g.querySelector(".pub-item:not([hidden])"));
    // Retain the category headings even if no results, but hide empty lists.
    document.querySelector("#pub-count").textContent=count+"건";
    document.querySelector(".no-results").hidden=count!==0;
    scheduleScroll();
  }
  if(search&&year){search.addEventListener("input",filter);year.addEventListener("change",filter);filter()}
  // Deep links from the old URLs and address-bar hashes open the correct parent page.
  const initialRoute=getRoute();normalize(initialRoute);show(initialRoute,false);
})();
