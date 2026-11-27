'use strict';
/* No science scene is embedded in the atlas shell. Approved entries are loaded only from catalog.json. */
const langButtons={ru:document.getElementById('lang-ru'),en:document.getElementById('lang-en')};
const translations={ru:{ready:'Опубликованы утверждённые материалы',waiting:'Материалы готовятся',element:'Элемент',assembly:'Сборка',transition:'Переход'},en:{ready:'Approved material available',waiting:'In preparation',element:'Element',assembly:'Assembly',transition:'Transition'}};
let currentLang='ru', catalog=[], verifiedOnly=false;
function applyLanguage(lang){
  currentLang=lang;
  document.documentElement.lang=lang;
  for(const el of document.querySelectorAll('[data-ru][data-en]')) el.textContent=el.dataset[lang];
  for(const [key,button] of Object.entries(langButtons)){button.classList.toggle('is-current',key===lang);button.setAttribute('aria-pressed',String(key===lang));}
  try{localStorage.setItem('honc-atlas-language',lang);}catch(_){}
  renderCatalog();
}
function safeText(value){return typeof value==='string'?value:'';}
function renderCatalog(){
  document.querySelectorAll('.chapter[data-section]').forEach(section=>{
    const list=section.querySelector('.chapter-figures');list.replaceChildren();
    const figures=catalog.filter(item=>item.section===section.dataset.section);
    const visible=figures.filter(item=>!verifiedOnly || ['[К]','[Д]'].includes(item.assembly_status));
    const state=section.querySelector('.chapter-state');
    state.textContent=figures.length?translations[currentLang].ready:translations[currentLang].waiting;
    section.classList.toggle('has-figures',visible.length>0);
    for(const figure of visible){
      const link=document.createElement('a');link.className='figure-link';link.href=figure.href;
      const title=document.createElement('span');title.textContent=safeText(figure.title?.[currentLang])||safeText(figure.id);
      const details=document.createElement('span');details.className='figure-status';
      details.textContent=`${translations[currentLang].element}: ${safeText(figure.element_status)} · ${translations[currentLang].assembly}: ${safeText(figure.assembly_status)} · ${translations[currentLang].transition}: ${safeText(figure.transition_status)}`;
      link.append(title,details);list.append(link);
    }
  });
}
for(const [lang,button] of Object.entries(langButtons))button.addEventListener('click',()=>applyLanguage(lang));
document.getElementById('verified-filter').addEventListener('change',e=>{verifiedOnly=e.target.checked;renderCatalog();});
(async()=>{
  try{const response=await fetch('./catalog.json',{cache:'no-store'});if(response.ok){const data=await response.json();if(Array.isArray(data.figures)) catalog=data.figures.filter(x=>x&&typeof x.section==='string'&&typeof x.href==='string'&&/^\.\/figures\/[a-z0-9-]+\.html$/.test(x.href));}}
  catch(_){/* Local file preview: shell remains fully usable even if catalog cannot be fetched. */}
  let preferred='ru';try{if(localStorage.getItem('honc-atlas-language')==='en')preferred='en';}catch(_){}
  applyLanguage(preferred);
})();
