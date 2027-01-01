(()=>{try{const f=d=>new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long'}).format(d),
off=d=>{const w=d.getDay(),k=(d.getMonth()+1)*100+d.getDate();return w===0||w===6||k===1225||k===101},add=(d,n)=>{d=new Date(d);d.setDate(d.getDate()+n);return d};
let a=add(new Date(),3);while(a.getDay()!==1||off(a))a=add(a,1);let b=a,n=7;while(n){b=add(b,1);if(!off(b))n--}let c=add(b,1);while(c.getDay()!==1||off(c))c=add(c,1);
const w=document.querySelectorAll('.steps .when[data-t]'),s=[f(a),'By '+f(b),'Week of '+f(c)];w.forEach((e,i)=>e.textContent=s[i]);
const p=document.getElementById('dates');p.textContent=p.dataset.t.replace('{d}',f(a));p.hidden=false;document.querySelectorAll('.steps .dur').forEach(e=>e.hidden=false)}catch(e){}})();
(()=>{const H='https://macbook-air-von-thomas.tail94ea31.ts.net/webhook/cf-deck-track',slug=(location.pathname.split('/').filter(Boolean)[0]||'').toLowerCase();
let q=new URLSearchParams(location.search),int=false;try{if(q.get('cfint')==='1')localStorage.cf_int='1';if(q.get('cfint')==='0')localStorage.removeItem('cf_int');int=localStorage.cf_int==='1'}catch(e){}
const sid=Math.random().toString(36).slice(2,10)+Date.now().toString(36);
document.querySelectorAll('a[href*="calendly.com"]').forEach(a=>{const u=new URL(a.href);u.searchParams.set('utm_source','cf-deck');u.searchParams.set('utm_campaign',slug);u.searchParams.set('utm_content',sid);a.href=u.toString()});
if(!slug||navigator.webdriver||int)return;
const send=(ev,x)=>{const b=JSON.stringify(Object.assign({slug,sid,ev,t:Date.now()},x||{}));try{if(navigator.sendBeacon&&navigator.sendBeacon(H,new Blob([b],{type:'text/plain'})))return}catch(e){}try{fetch(H,{method:'POST',body:b,keepalive:true,mode:'no-cors'})}catch(e){}};
const parts=[...document.querySelectorAll('.sheet>header,.sheet>section')],tot=parts.length,phone=innerWidth<700;
const idx=()=>{try{return Math.max(1,parts.filter(p=>p.getBoundingClientRect().top<innerHeight*.6).length)}catch(e){return 1}};
let max=0,act=0,last=Date.now();
send('open',{ref:document.referrer||'',ua:navigator.userAgent,w:innerWidth,tz:(Intl.DateTimeFormat().resolvedOptions().timeZone||''),lang:navigator.language||'',total:tot,phone});
setInterval(()=>{const n=Date.now();if(document.visibilityState==='visible')act+=n-last;last=n;const i=idx();if(i>max){max=i;if(i>1)send('slide',{max,total:tot})}},1000);
document.addEventListener('click',e=>{if(e.target.closest('a[href*="calendly.com"]'))send('book',{max})},true);
let gone=0;const bye=()=>{if(gone)return;gone=1;send('leave',{secs:Math.round(act/1000),max})};document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')bye();else gone=0});addEventListener('pagehide',bye);
setInterval(()=>{if(document.visibilityState==='visible')send('ping',{secs:Math.round(act/1000),max})},30000);
})();
