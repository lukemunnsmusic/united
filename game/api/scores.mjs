// Only the function sees the private store. Preview games have their own standings.
import { get, head, put, BlobNotFoundError, BlobPreconditionFailedError } from '@vercel/blob';
import { createHmac, randomUUID, timingSafeEqual } from 'node:crypto';

const realm = process.env.VERCEL_ENV === 'production' ? 'live' : 'preview';
const path = 'tour/v1/' + realm + '.json';
const lifetime = 24 * 3600000;
const offset = 10 * 3600000; // Brisbane is UTC+10 year round.
function season(now) {
  const dt = new Date(now + offset);
  const month = dt.toISOString().slice(0,7);
  const reset = Date.UTC(dt.getUTCFullYear(), dt.getUTCMonth()+1, 1) - offset;
  return {now, month, reset};
}
const valid = (n, max, min=0) => Number.isSafeInteger(n) && n >= min && n <= max;
function checkName(s) {
  if (typeof s !== 'string' || !/^[A-Z0-9!?' -]{1,8}$/.test(s) || s !== s.trim() || !/[A-Z0-9]/.test(s)) return false;
  const normal = s.replace(/[0123456789!]/g,c=>'OIZEASGTBGI'['0123456789!'.indexOf(c)]);
  return ![s,normal,normal.replace(/I/g,'L'),s.replace(/[^A-Z0-9]/g,'').replace(/0/g,'O').replace(/1/g,'I').replace(/5/g,'S')].some(t=>{
    const letters=t.replace(/[^A-Z]/g,'');
    if(/^(ASS|BOOBS?|TURD|CRAP)$/.test(letters)) return true;
    const word=letters.replace(/(.)\1+/g,'$1');
    return /F[UVO]C?K|FCK|SH[IY]T|BITCH|CUNT|WANK|DICK|COCK|PENIS|PUSY|TITS|TITY|PORN|SLUT|WHORE|BLOWJOB|DILDO|SEX|NIG[AE]|NIGR|FAG|RETARD|K[IY]KE|CHINK|NAZI|HITLER|AS[HO]+LE|BASTARD|^KYS$/.test(word);
  });
}
// Signed checkpoint receipts bind player, totals, order and server time to a run.
function mac(s) {
  return createHmac('sha256',process.env.BLOB_READ_WRITE_TOKEN).update('soundcheck/'+realm+'/v1/'+s).digest();
}
function sign(run) {
  const s=Buffer.from(JSON.stringify(run)).toString('base64url');
  return s+'.'+mac(s).toString('base64url');
}
function verify(ticket, now) {
  if(typeof ticket !== 'string' || ticket.length>600) return;
  const [s,signature,...tail]=ticket.split('.');
  if(!signature || tail.length) return;
  const buf=Buffer.from(signature,'base64url');
  if(buf.length!==32 || !timingSafeEqual(mac(s),buf)) return;
  const run=JSON.parse(Buffer.from(s,'base64url').toString());
  if(now>=run.at && now-run.start<lifetime) return run;
}
// Level limits for notes, fans, photographers, imps, cymbals and hearts.
const limits=[[97,4,2,3,3,1],[125,9,4,8,6,1],[128,9,5,8,6,2]];
function advance(r,b,now) {
  const i=r.stage;
  if(i>=3 || b.stage!==i || b.gear!==i+1 || !Array.isArray(b.counts) || b.counts.length!==6 ||
     !limits[i].every((m,j)=>valid(b.counts[j],m))) return false;
  const [notes,fans,press,imps,cymbals,hearts]=b.counts;
  const milestones=Math.floor((notes+r.notes)/25)-Math.floor(r.notes/25);
  const maxHP=(r.player===1?5:4)+(i===0?1:0);
  // Runs begun before the door moved still award the bonus at Castle Towers.
  const bonusStage=r.bonusStage===0?0:1;
  if(!valid(b.hp,maxHP,1) || !valid(b.bonus,i===bonusStage?[16000,95000,95000,75000][r.player]:0) ||
     !valid(b.cinema,i===1?65000:0) || b.bonus%5 || b.cinema%50) return false;
  // Older clients omit peak. Bound a single race by the maximum values for
  // passes, notes, streaks, ramps, checkpoints, finish and time bonuses.
  const peak=b.peak===undefined?0:b.peak;
  const raceLimit=26*250+90*50+18*100+4*200+2*500+1000+43*50;
  if(!valid(peak,i===1?raceLimit:0) || peak%50) return false;
  // Older tours may omit sets. Only the current stage can score its set.
  const youth=b.youth===undefined?0:b.youth;
  const meal=b.meal===undefined?0:b.meal;
  const backstage=b.backstage===undefined?0:b.backstage;
  if(!valid(youth,i===0?3:0)||!valid(meal,i===1?3:0)||!valid(backstage,i===2?3:0))return false;
  // One optional encounter per stage with Webby, Peter or Karen.
  const signOff=b.signOff===undefined?0:b.signOff;
  if(!valid(signOff,1))return false;
  // Older clients omit the optional Studio 1 encounter.
  const goldHeart=b.goldHeart===undefined?0:b.goldHeart;
  if(!valid(goldHeart,i===2?1:0))return false;
  // A first solo in the Hills District garage is optional, including on older clients.
  const solo=b.solo===undefined?0:b.solo;
  if(!valid(solo,i===0?1:0))return false;
  const globe=b.globe===undefined?0:b.globe;
  if(!valid(globe,i===1?1:0))return false;
  const ride=b.ride===undefined?0:b.ride;
  if(!valid(ride,i===1?1:0))return false;
  // Older clients have no rehearsal room. Each reward is available once at Castle Towers.
  const {ableTV=0,ableTape=0,pizza=0}=b;
  if(![ableTV,ableTape,pizza].every(n=>valid(n,i===1?1:0)))return false;
  // Optional backstage railway. Each pickup and the piano reward count once per tour.
  const {minePicks=0,goldPick=0,goldGuitar=0,mineSuits=0,mineLoss=0,pickSpider=0}=b;
  // Before the separate spider bonus, the tunnel had two more collectible picks.
  const oldMine=b.pickSpider===undefined;
  if(!valid(pickSpider,i===2?1:0)||(!oldMine&&(goldPick||goldGuitar>pickSpider)))return false;
  // Older builds have the golden pick. Newer builds award the spider's guitar instead.
  if(!valid(goldGuitar,i===2?1:0)||goldGuitar&&goldPick)return false;
  // Each of the four suits can deduct up to 100 points once per tour.
  if(!valid(mineLoss,i===2?400:0))return false;
  if(!valid(minePicks,i===2?(oldMine?14:12):0)||!valid(goldPick,i===2?1:0)||!valid(mineSuits,i===2?4:0))return false;
  const minePoints=minePicks*50+pickSpider*1000+goldPick*500+goldGuitar*1000+mineSuits*250-mineLoss;
  const {cartNotes=0,goldenNote=0}=b;
  if(!valid(cartNotes,i===2?(b.storeGear===undefined?46:53):0)||!valid(goldenNote,i===2?1:0))return false;
  // Batteries, gaffer, microphones, cassettes, tambourines and master reel.
  // Earlier builds only reported notes.
  let storePoints=0;
  if(b.storeGear!==undefined){
    const limits=[2,3,3,3,2,1],prices=[100,200,300,500,1000,2000];
    if(i!==2||!Array.isArray(b.storeGear)||b.storeGear.length!==limits.length)return false;
    for(const [k,n] of b.storeGear.entries()){
      if(!valid(n,limits[k]))return false;
      storePoints+=n*prices[k];
    }
  }
  const roomPoints=ableTV*2000+ableTape*3000+ableTV*ableTape*5000+pizza*500;
  const collected=youth+meal+backstage;
  if(collected>0&&cymbals>2)return false;
  const comboPoints=collected*250+(collected===3?1000:0);
  const minimum=[8500,10500,35500][i]+(b.bonus+b.cinema+peak)/5;
  if(now-r.at<minimum) return false;
  const base=r.points+notes*10+fans*250+press*150+imps*200+cymbals*100+hearts*50+
    cartNotes*50+storePoints+minePoints+goldenNote*5000+roomPoints+solo*3000+ride*500+globe*4000+goldHeart*5000+signOff*250+comboPoints+500+500+b.hp*100+b.bonus+b.cinema+peak+(i===2?2000:0);
  if(!valid(b.points,base+250*milestones,base) || (b.points-base)%250!==0) return false;
  Object.assign(r,{at:now,stage:i+1,points:b.points,notes:r.notes+notes});
  return true;
}
async function read(forUpdate=false) {
  // Get the storage version before the uncached read. A concurrent change
  // after this point will fail the conditional write and force a fresh read.
  let version;
  if(forUpdate){
    try { version=(await head(path)).etag }
    catch(e){ if(!(e instanceof BlobNotFoundError)) throw e }
  }
  const blob=await get(path,{access:'private',useCache:false});
  if(!blob) return {state:{months:{},all:[],used:{}}};
  if(!blob.blob.etag || !blob.stream) throw Error('Incomplete standings');
  const state=await new Response(blob.stream).json();
  state.used??={};
  return {state,etag:forUpdate?version:blob.blob.etag};
}
function standings(state,now,id) {
  const info=season(now), monthly=state.months[info.month]||[];
  const show=rows=>rows.map(({player,name,points})=>({player,name,points}));
  return {...info,monthly:show(monthly),all:show(state.all),
    ranks:[monthly,state.all].map(rows=>rows.findIndex(row=>row.id===id))};
}
function place(rows,entry) {
  // Stable sort preserves the first player to achieve a tied score.
  return [...rows,entry].sort((a,b)=>b.points-a.points).slice(0,10);
}
// Re-read on every retry. A dropped response can mean the write succeeded.
async function record(r,name) {
  const started=Date.now();
  for(let attempt=0;attempt<5;attempt++) {
   try {
    const {state,etag}=await read(true), now=Date.now(), {month}=season(now);
    if(now-r.start>=lifetime) return {error:'run'};
    if(state.used[r.id] || state.all.some(row=>row.id===r.id) ||
       state.months[month]?.some(row=>row.id===r.id)) return standings(state,now,r.id);
    const row={id:r.id,player:r.player,name,points:r.points};
    state.months[month]=place(state.months[month]||[],row);
    state.all=place(state.all,row);
    const result=standings(state,now,r.id);
    if(result.ranks.every(i=>i<0)) return result;
    for(const [id,until] of Object.entries(state.used)) if(now>=until) delete state.used[id];
    state.used[r.id]=r.start+lifetime;
    await put(path,JSON.stringify(state),{access:'private',contentType:'application/json',
      addRandomSuffix:false,allowOverwrite:!!etag,...(etag?{ifMatch:etag}:{})});
    return result;
   } catch(e) {
    const conflict=e instanceof BlobPreconditionFailedError || e?.statusCode===412;
    if(attempt>=(conflict?4:2)||Date.now()-started>6000)throw e;
    await new Promise(done=>setTimeout(done,(conflict?60:200)*(attempt+1)+Math.random()*90));
   }
  }
  throw Error('Scores busy');
}
export default async function handler(req,res) {
  res.setHeader('Cache-Control','private, no-store');
  const reject=(error,status=400)=>res.status(status).json({error});
  try {
    if(req.method==='GET') return res.json(standings((await read()).state,Date.now()));
    if(req.method!=='POST') return reject('method',405);
    if(req.headers['sec-fetch-site']==='cross-site' || !/^application\/json\b/i.test(req.headers['content-type']||'') ||
       Number(req.headers['content-length'])>2048) return reject('request');
    const b=req.body,now=Date.now();
    if(!b || JSON.stringify(b).length>2048) return reject('request');
    if(b.action==='start' && valid(b.player,3)){
      return res.json({ticket:sign({id:randomUUID(),player:b.player,bonusStage:b.bonusStage===0?0:1,start:now,at:now,stage:0,points:0,notes:0})});
    }
    const run=verify(b.ticket,now);
    if(!run) return reject('run');
    if(b.action==='stage' && advance(run,b,now)) return res.json({ticket:sign(run)});
    if(b.action==='save' && run.stage===3) {
      if(!checkName(b.name)) return reject('name');
      const result=await record(run,b.name);
      return result.error?reject(result.error):res.json(result);
    }
    return reject('run');
  } catch(e) {
    // Log only the operation and error type. Keep names and receipts private.
    const action=['start','stage','save'].includes(req.body?.action)?req.body.action:'read';
    console.error('Leaderboard unavailable',action,e?.constructor?.name,e?.statusCode);
    return reject('offline',503)
  }
}
