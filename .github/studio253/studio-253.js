/* YAMAN STUDIO 253: read-only navigation/action-sheet enhancement.
   No localStorage, IndexedDB, ledger, sync queue, or network writes. ES5 only. */
(function(){
  'use strict';
  function closest(el,sel){ return el&&el.closest?el.closest(sel):null; }
  function ensurePartySheet(){
    var sheet=document.getElementById('qlPartyActionSheet');
    if(sheet)return sheet;
    sheet=document.createElement('dialog');sheet.id='qlPartyActionSheet';sheet.className='ql-party-action-sheet';
    var head=document.createElement('div');head.className='ql-party-sheet-head';
    var title=document.createElement('h2');title.id='qlPartyActionTitle';title.textContent='Account actions';head.appendChild(title);
    var close=document.createElement('button');close.type='button';close.className='ql-party-sheet-close';close.textContent='×';close.setAttribute('aria-label','Close actions');close.onclick=function(){sheet.close();};head.appendChild(close);
    var body=document.createElement('div');body.id='qlPartySheetButtons';body.className='ql-party-sheet-grid';
    sheet.appendChild(head);sheet.appendChild(body);document.body.appendChild(sheet);
    sheet.addEventListener('click',function(e){if(e.target===sheet)sheet.close();});
    return sheet;
  }
  document.addEventListener('click',function(e){
    var trigger=closest(e.target,'[data-party-actions]');if(!trigger)return;
    e.preventDefault();e.stopPropagation();
    var card=closest(trigger,'.supplier-card');if(!card)return;
    var src=card.querySelector('.ql-party-hidden-actions');if(!src)return;
    var sheet=ensurePartySheet(),body=document.getElementById('qlPartySheetButtons'),name=card.querySelector('.supplier-main h3');
    document.getElementById('qlPartyActionTitle').textContent=(name?name.textContent:'Account')+' · Actions';
    while(body.firstChild)body.removeChild(body.firstChild);
    var actions=src.querySelectorAll('button');
    for(var i=0;i<actions.length;i++){
      (function(source){
        var option=document.createElement('button');option.type='button';option.textContent=source.textContent;option.disabled=Boolean(source.disabled);
        if(/adjust|return|refund|reverse|trash/i.test(option.textContent))option.className='ql-party-caution';
        option.onclick=function(){sheet.close();source.click();};body.appendChild(option);
      })(actions[i]);
    }
    if(!body.children.length)return;
    if(sheet.showModal)sheet.showModal();else sheet.setAttribute('open','');
  },true);
})();