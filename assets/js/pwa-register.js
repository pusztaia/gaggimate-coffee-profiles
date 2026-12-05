"use strict";
/* Registers sw.js and shows a small "update available" banner instead of
 * silently reloading — a half-filled form (e.g. the profile send dialog) losing
 * input on an unannounced reload would be a bad surprise. */
function showUpdateBanner(registration){
  if(document.getElementById("swUpdateBanner"))return;
  const bar=document.createElement("div");
  bar.id="swUpdateBanner";
  bar.innerHTML='<span>Új verzió érhető el.</span><button type="button" id="swUpdateBtn" class="btn primary">Frissítés most</button>';
  document.body.appendChild(bar);
  document.getElementById("swUpdateBtn").addEventListener("click",()=>{
    registration.waiting?.postMessage({type:"SKIP_WAITING"});
  });
}
if("serviceWorker" in navigator){
  window.addEventListener("load",()=>{
    navigator.serviceWorker.register("sw.js").then(registration=>{
      if(registration.waiting&&navigator.serviceWorker.controller)showUpdateBanner(registration);
      registration.addEventListener("updatefound",()=>{
        const newWorker=registration.installing;
        if(!newWorker)return;
        newWorker.addEventListener("statechange",()=>{
          if(newWorker.state==="installed"&&navigator.serviceWorker.controller){
            showUpdateBanner(registration);
          }
        });
      });
    }).catch(()=>{/* PWA install is an enhancement, not a hard requirement — fail silently */});
  });
  let reloaded=false;
  navigator.serviceWorker.addEventListener("controllerchange",()=>{
    if(reloaded)return;
    reloaded=true;
    location.reload();
  });
}
