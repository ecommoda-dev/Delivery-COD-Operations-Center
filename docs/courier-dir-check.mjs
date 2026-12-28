// فحص متصفح: الاسم العربي وإخفاء غير النشطين في الصفحتين
import { chromium } from 'playwright';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const ROOT=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..'), SHOTS=process.env.SHOTS||'';
const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.css')?'text/css':'text/html; charset=utf-8'});r.end(d);});}).listen(0);
const base=`http://127.0.0.1:${srv.address().port}`;
const names=['Shady Mostafa','Mahmoud Samy','Kareem','Bosta','Showroom'];
const prof=[{name:'Shady Mostafa',nameAr:'شادي مصطفى',active:true},{name:'Kareem',nameAr:'كريم',active:false}];
const b=await chromium.launch(process.env.PW_CHROMIUM?{executablePath:process.env.PW_CHROMIUM,args:['--no-sandbox']}:{}); let fail=0; const ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m); if(!c)fail++;};
for (const page of ['Order-Status-Updater.html','COD-Payment-Center.html']) {
  const ctx=await b.newContext({viewport:{width:1400,height:900}}); const p=await ctx.newPage(); const errs=[];
  p.on('pageerror',e=>errs.push(e.message));
  await ctx.addInitScript(()=>{sessionStorage.setItem('dco_session',JSON.stringify({v:1,username:'Ali',displayName:'Ali',loginAt:new Date().toISOString()}));localStorage.setItem('delivery_cod_ops_worker_secret','x');});
  await p.route(/workers\.dev/,route=>{const u=new URL(route.request().url());let body={};try{body=JSON.parse(route.request().postData()||'{}')}catch{}
    const a=u.searchParams.get('action')||body.action; const J=o=>route.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(o)});
    if(a==='get_courier_profiles')return J({ok:true,profiles:prof});
    if(a==='courier_values'||a==='getCourierValues')return J({success:true,ok:true,values:names});
    if(a==='get_config')return J({ok:true,version:'99.0.0'});
    if(a==='getReadyForCollection')return J({success:true,orders:[{id:'1',orderName:'#1',courier:'Kareem',amount:'100',createdAt:'2026-12-01T00:00:00Z'},{id:'2',orderName:'#2',courier:'Shady Mostafa',amount:'50',createdAt:'2026-12-01T00:00:00Z'}],byCourier:{Kareem:{count:1},'Shady Mostafa':{count:1}}});
    return J({ok:true,success:true,orders:[],entries:[],values:[],employees:[],count:0});});
  await p.goto(`${base}/${page}`); await p.waitForTimeout(1200);
  if(page.startsWith('COD')){
    let t=await p.locator('#courierChips').innerText();
    ok(t.includes('شادي مصطفى')&&!t.includes('Shady'),'COD: الاسم العربي'); ok(!t.includes('كريم\n'),'COD: غير النشط مخفي'); ok(t.includes('غير النشطين (1)'),'COD: الزرار');
    if (SHOTS) await p.screenshot({path:`${SHOTS}/cod-chips.png`});
    await p.locator('#courierChips [data-eco-inactive]').click(); t=await p.locator('#courierChips').innerText(); ok(t.includes('كريم'),'COD: ظهر بعد الزرار');
    ok(await p.locator('#courierChips [data-courier="Kareem"]').count()===1,'COD: القيمة إنجليزي');
    await p.locator('#courierChips [data-eco-inactive]').click();
    await p.evaluate(()=>switchMainTab('ready')); await p.waitForTimeout(800);
    let r=await p.locator('#rdyCouriers').innerText(); ok(r.includes('شادي مصطفى')&&!/كريم\n/.test(r),'COD: كارت غير النشط مخفي');
    {const bt=await p.locator('#rdyBody').innerText(); ok(bt.includes('كريم')&&bt.includes('غير نشط'),'COD: صف غير النشط ظاهر بعلامة');}
    if (SHOTS) await p.screenshot({path:`${SHOTS}/cod-ready.png`});
    await p.locator('#rdyCouriers [data-eco-inactive]').click(); ok((await p.locator('#rdyCouriers').innerText()).includes('كريم'),'COD: الكارت ظهر بعد الزرار');
  } else {
    await p.evaluate(()=>selectTargetLabel('Shipped')); await p.evaluate(()=>toggleAltSearch()); await p.waitForTimeout(600);
    let t=await p.locator('#altCourierGrid').innerText();
    ok(t.includes('شادي مصطفى')&&!t.includes('Shady'),'OSU: الاسم العربي'); ok(!/كريم\n/.test(t)&&t.includes('غير النشطين (1)'),'OSU: غير النشط مخفي + زرار');
    await p.locator('#altCourierGrid [data-eco-inactive]').click(); await p.waitForTimeout(300);
    ok((await p.locator('#altCourierGrid').innerText()).includes('كريم'),'OSU: ظهر بعد الزرار');
    if (SHOTS) await p.screenshot({path:`${SHOTS}/osu-grid.png`,fullPage:true});
  }
  ok(!errs.length,page+': صفر أخطاء JS '+errs.join(' | '));
  await ctx.close();
}
await b.close(); srv.close(); process.exit(fail?1:0);
