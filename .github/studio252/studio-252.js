/* STUDIO 252 / Progressive UI only. ES5: compatible with legacy Android WebView.
 * No mutation of ledger records, sync state, IndexedDB or localStorage. */
(function () {
  'use strict';
  function id(x){return document.getElementById(x);}
  function addListSearch(name) {
    var list=id(name);
    if(!list || list.getAttribute('data-ql-local-search')==='true' || list.getAttribute('data-studio-search')==='true')return;
    list.setAttribute('data-studio-search','true');
    var bar=document.createElement('label');bar.className='ql-local-search studio-list-search';
    var ico=document.createElement('span');ico.setAttribute('aria-hidden','true');ico.textContent='⌕';bar.appendChild(ico);
    var input=document.createElement('input');input.type='search';input.placeholder='Search this list…';input.autocomplete='off';input.setAttribute('aria-label','Search '+name.replace(/List|Body|Results/,'')+' entries');bar.appendChild(input);
    var count=document.createElement('span');count.className='ql-search-count';bar.appendChild(count);
    if(list.parentNode)list.parentNode.insertBefore(bar,list);
    function update(){
      var text=String(input.value||'').toLowerCase().replace(/^\s+|\s+$/g,'');
      var rows=list.children,seen=0,total=0;
      for(var i=0;i<rows.length;i++){
        if(rows[i].nodeType!==1)continue;
        var matches= !text || String(rows[i].textContent||'').toLowerCase().indexOf(text)!==-1;
        rows[i].classList.toggle('ql-filtered-out',!matches);
        total++;if(matches)seen++;
      }
      count.textContent=text?(seen+'/'+total):String(total);
      bar.style.display=(total<7&&!text)?'none':'flex';
    }
    input.addEventListener('input',update);
    if(window.MutationObserver){var o=new MutationObserver(function(){update();});o.observe(list,{childList:true});}
    update();
  }
  function init(){
    ['recentList','repairCenterBody','inventoryCountHistoryBody','inventoryInsightsBody','purchaseReminderList','mobileTradingList','stickerTemplateList'].forEach(addListSearch);
    // Sync text and title remain managed by main.js; no artificial success states.
    var more=id('moreMenuDialog');
    if(more){more.addEventListener('click',function(e){if(e.target===more)more.close();});}
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();