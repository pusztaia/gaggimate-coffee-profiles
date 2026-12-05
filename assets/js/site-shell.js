"use strict";
/* The same app bar on every page: the main links (desktop), the Menu dialog (tablet), the bottom bar
 * (phone) and the theme choice. The links live only here. Include it right after </header>. The first
 * theme is set by the small snippet in each page's <head>, before the styles apply; keep both in step. */
(function(){
  const ROOT=new URL("../../",document.currentScript.src);
  const KEY="gm-theme";
  const icon=paths=>`<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
  const LINKS=[
    {label:"Profilkatalógus",short:"Katalógus",file:"index.html",icon:'<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>'},
    {label:"Profilkereső",short:"Kereső",file:"finder.html",icon:'<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>'},
    {label:"Összehasonlítás",short:"Összehasonlítás",file:"compare.html",icon:'<path d="M7 4v16M17 4v16M4 8h6M14 14h6"/>'},
    {label:"Kávévíz",file:"water.html"},
    {label:"Dokumentáció",file:"documents.html"},
    {label:"Tudásbázis",short:"Tudásbázis",file:"knowledge.html",icon:'<path d="M12 6.5c-1.7-1-4-1.3-7-1v12c3-.3 5.3 0 7 1 1.7-1 4-1.3 7-1v-12c-3-.3-5.3 0-7 1Zm0 0v12"/>'},
    {label:"Új profil",file:"add-profile.html"}
  ];
  const root=document.documentElement;
  const media=window.matchMedia("(prefers-color-scheme: light)");

  /* --- theme: "system" is the absence of the stored value --- */
  const stored=()=>{try{const v=localStorage.getItem(KEY);return v==="light"||v==="dark"?v:null;}catch(e){return null;}};
  let chosen=stored()||"system";
  function apply(){
    const theme=chosen==="system"?(media.matches?"light":"dark"):chosen;
    root.dataset.theme=theme;
    const meta=document.querySelector('meta[name="theme-color"]');
    if(meta)meta.content=getComputedStyle(root).getPropertyValue("--gm-bg").trim();
    document.dispatchEvent(new CustomEvent("gm-theme-changed",{detail:theme}));
  }
  window.gmTheme={
    get:()=>chosen,
    set(mode){
      chosen=mode;
      try{if(mode==="system")localStorage.removeItem(KEY);else localStorage.setItem(KEY,mode);}catch(e){/* private mode: for this page only */}
      apply();
    }
  };
  media.addEventListener("change",()=>{if(chosen==="system")apply();});
  apply();

  const inner=document.querySelector(".topbar-inner");
  if(!inner)return;
  const page=new URL(location.href).pathname;
  const link=(l,text)=>{const url=new URL(l.file,ROOT),here=url.pathname===page||(l.file==="index.html"&&page===ROOT.pathname);
    return `<a href="${url.href}"${here?' aria-current="page"':""}>${text}</a>`;};
  const element=(tag,attributes,html)=>{const e=document.createElement(tag);for(const [k,v] of Object.entries(attributes))e.setAttribute(k,v);e.innerHTML=html;return e;};

  /* --- a dialog that a button opens; closing gives the focus back --- */
  function dialog(id,title,body){
    const d=element("dialog",{id,class:"site-menu","aria-label":title},`<div class="site-menu-head"><strong>${title}</strong><button type="button" class="icon-btn site-menu-close" aria-label="Bezárás">×</button></div>${body}`);
    document.body.append(d);
    let opener=null;
    d.addEventListener("click",event=>{if(event.target===d||event.target.closest(".site-menu-close,a"))d.close();});
    d.addEventListener("close",()=>{opener?.setAttribute("aria-expanded","false");opener?.focus();});
    return {element:d,open(button){opener=button;button.setAttribute("aria-expanded","true");d.showModal();}};
  }
  const menu=dialog("siteMenu","Menü",`<nav class="site-menu-links" aria-label="Fő navigáció">${LINKS.map(l=>link(l,l.label)).join("")}</nav>`);
  const themes=dialog("themeMenu","Téma",`<div class="theme-menu">${[["light","Világos"],["dark","Sötét"],["system","Rendszer"]].map(([m,l])=>`<button type="button" class="btn" data-mode="${m}">${l}</button>`).join("")}</div>`);
  const mark=()=>themes.element.querySelectorAll("[data-mode]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.mode===chosen)));
  themes.element.addEventListener("click",event=>{
    const b=event.target.closest("[data-mode]");if(!b)return;
    window.gmTheme.set(b.dataset.mode);themes.element.close();
  });

  const button=(attributes,html)=>element("button",{type:"button","aria-haspopup":"dialog","aria-expanded":"false",...attributes},html);
  const nav=element("nav",{class:"site-nav","aria-label":"Fő navigáció"},LINKS.map(l=>link(l,l.label)).join(""));
  (inner.querySelector(".home-link")||inner.querySelector(".brand")).after(nav);  // brew keeps its back link beside the brand

  let end=inner.querySelector(".topbar-end");
  if(!end){end=element("div",{class:"topbar-end"},"");inner.append(end);}
  const themeBtn=button({id:"themeBtn",class:"icon-btn","aria-label":"Téma",title:"Téma","aria-controls":"themeMenu"},icon('<circle cx="12" cy="12" r="8"/><path d="M12 4v16a8 8 0 0 0 0-16Z" fill="currentColor"/>'));
  const menuBtn=button({class:"icon-btn site-menu-btn","aria-label":"Menü megnyitása",title:"Menü","aria-controls":"siteMenu"},icon('<path d="M4 7h16M4 12h16M4 17h16"/>'));
  end.append(themeBtn,menuBtn);
  themeBtn.addEventListener("click",()=>{mark();themes.open(themeBtn);});
  menuBtn.addEventListener("click",()=>menu.open(menuBtn));

  /* --- phone: a bottom bar (in <body>: inside the blurred header it could not be fixed to the screen) --- */
  const tabs=element("nav",{class:"site-tabs","aria-label":"Gyors navigáció"},LINKS.filter(l=>l.short).map(l=>link(l,`${icon(l.icon)}<span>${l.short}</span>`)).join(""));
  const more=button({"aria-controls":"siteMenu"},`${icon('<path d="M4 7h16M4 12h16M4 17h16"/>')}<span>Menü</span>`);
  tabs.append(more);
  more.addEventListener("click",()=>menu.open(more));
  document.body.append(tabs);
})();
