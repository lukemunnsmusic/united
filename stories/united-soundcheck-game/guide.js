(() => {
const modal=document.querySelector('dialog'), screenImg=modal.querySelector('img');
for(const button of document.querySelectorAll('.zoom'))button.addEventListener('click',()=>{
 const src=button.querySelector('img');
 screenImg.src=src.src;screenImg.alt=src.alt;screenImg.className=src.className;
 modal.querySelector('p').textContent=button.nextElementSibling?.textContent||src.alt;modal.showModal()
});
modal.addEventListener('click',()=>modal.close());
const links=[...document.querySelectorAll('.rail nav a')],sections=[...document.querySelectorAll('.guide section')];
function update(){const current=sections.filter(item=>item.getBoundingClientRect().top<=Math.max(135,window.innerHeight*.32)).pop()||sections[0];
for(let l of links){if(l.hash==='#'+current.id)l.setAttribute('aria-current','location');else l.removeAttribute('aria-current')}}
update();window.addEventListener('scroll',update,{passive:true});
})();
