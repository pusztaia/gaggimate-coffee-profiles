"use strict";
/* The in-page Markdown reader (recipes, changelogs, documents, knowledge base) shared by
 * index.html, documents.html and knowledge.html. Builds its own modal markup; needs esc,
 * fetchText, renderMarkdown and resolveRelativePath (profile-common.js, or index.html's
 * inline copy). Links between .md files open inside the same reader. */
let mdDocBase="",mdOpener=null;
function ensureMarkdownModal(){
  let dialog=document.getElementById("mdDialog");
  if(dialog)return dialog;
  dialog=document.createElement("dialog");
  dialog.id="mdDialog";
  dialog.className="modal";
  dialog.setAttribute("aria-labelledby","modalTitle");
  dialog.innerHTML='<header class="modal-head"><h2 id="modalTitle">Dokumentum</h2><button type="button" class="modal-close" id="modalClose" aria-label="Bezárás" autofocus>×</button></header><div class="modal-body" id="modalBody"></div>';
  document.body.append(dialog);
  // the backdrop belongs to the dialog element itself: a click whose target is the dialog was outside its content
  dialog.addEventListener("click",event=>{if(event.target===dialog||event.target.closest("#modalClose"))closeModal();});
  dialog.addEventListener("close",()=>{document.body.style.overflow="";mdOpener?.focus();mdOpener=null;});  // Escape closes natively
  return dialog;
}
async function openMarkdown(file,title){
  const dialog=ensureMarkdownModal(),body=document.getElementById("modalBody");
  document.getElementById("modalTitle").textContent=title||file;
  body.innerHTML="<p>Betöltés…</p>";
  if(!dialog.open){mdOpener=document.activeElement;dialog.showModal();document.body.style.overflow="hidden";}
  dialog.scrollTop=0;
  try{
    body.innerHTML=renderMarkdown(await fetchText(file));mdDocBase=file;
    // images and plain links in the document are relative to the .md file, not to this page
    const relative=url=>url&&!/^([a-z]+:|\/|#)/i.test(url);
    body.querySelectorAll("img[src]").forEach(img=>{const src=img.getAttribute("src");if(relative(src))img.setAttribute("src",resolveRelativePath(file,src));});
    body.querySelectorAll("a[href]:not(.nested-md)").forEach(a=>{const href=a.getAttribute("href");if(relative(href))a.setAttribute("href",resolveRelativePath(file,href));});
  }
  catch(error){body.innerHTML=`<blockquote><strong>Nem sikerült betölteni.</strong><br>${esc(error.message)}<br><code>${esc(file)}</code></blockquote>`;}
}
function closeModal(){document.getElementById("mdDialog")?.close();}
document.addEventListener("click",event=>{
  const nested=event.target.closest(".nested-md");
  if(nested){event.preventDefault();openMarkdown(resolveRelativePath(mdDocBase,nested.dataset.file),nested.textContent.trim());}
});
