(()=>{
const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
const songs=all('[data-song]'),audio=$('.record audio'),single=$('.listen audio');
let current=0;
function update(){
 songs.forEach((b,i)=>{
   b.classList.toggle('playing',current===i&&!audio.paused);
   b.setAttribute('aria-pressed',current===i?'true':'false');
   b.setAttribute('aria-label',(current===i&&!audio.paused?'Pause ':'Play ')+b.children[1].textContent);
 });
}
function play(i){
 if(i===current&&!audio.paused){audio.pause();return}
 if(i!==current){current=i;audio.src=songs[i].dataset.song}
 audio.play().catch(update);
 update();
}
songs.forEach((b,i)=>b.onclick=()=>play(i));
audio.onended=()=>{if(current+1<songs.length)play(current+1);else update()};
audio.onplay=()=>{single.pause();update()};
single.onplay=()=>audio.pause();audio.onpause=update;update();
const cards=all('.photo'),dlg=$('dialog'),photo=$('dialog img'),legend=$('.legend');
let at=0,start;
function view(i){
 at=(i+cards.length)%cards.length;let c=cards[at];photo.src=c.href;photo.alt=c.firstElementChild.alt;
 legend.textContent=(at+1)+' / '+cards.length+(c.closest('.guitar-photos')?'':'   '+photo.alt);
}
cards.forEach((a,i)=>a.addEventListener('click',e=>{
 if(e.metaKey||e.ctrlKey||e.shiftKey||!dlg.showModal)return;
 e.preventDefault();view(i);dlg.showModal();
}));
$('.close').onclick=()=>dlg.close();$('.previous').onclick=()=>view(at-1);$('dialog .next').onclick=()=>view(at+1);
dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
dlg.onkeydown=e=>{if(e.key==='ArrowLeft')view(at-1);if(e.key==='ArrowRight')view(at+1)};
dlg.ontouchstart=e=>{start=e.touches.length===1?e.touches[0].clientX:null};
dlg.ontouchend=e=>{if(start==null)return;let delta=e.changedTouches[0].clientX-start;if(Math.abs(delta)>55)view(at+(delta>0?-1:1));start=null};
})();
