// Developer QA only; the deployed application needs no Node or Playwright.
const {chromium,request}=require('playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1400,height:1050}});
 // The Cloud proxy CA is trusted by Node. Replay TLS-verified responses into
 // Chromium, whose temporary profile does not contain that environment CA.
 let transport;
 if(process.env.HTTPS_PROXY){
  const proxy=new URL(process.env.HTTPS_PROXY);
  transport=await request.newContext({proxy:{server:proxy.origin,username:decodeURIComponent(proxy.username),password:decodeURIComponent(proxy.password)}});
  await context.route('https://**/*',async route=>{
   try{const response=await transport.fetch(route.request(),{timeout:180000});await route.fulfill({response});}
   catch(error){console.log('NETWORK',error.message.slice(0,250));await route.abort();}
  });
 }
 const page=await context.newPage(),errors=[],posts=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text().slice(0,250));});
 context.on('request',r=>{if(r.method()==='POST')posts.push(r.url());});
 try{
  await page.goto(process.env.TEST_URL||'http://127.0.0.1:3001/');
  await page.check('#license');await page.click('#setup-button');
  const wait=()=>page.waitForFunction(()=>!document.getElementById('model-ready').hidden||!document.getElementById('error').hidden,{},{timeout:240000});
  await wait();
  if(await page.locator('#error').isVisible())throw Error(await page.locator('#error').textContent());
  await page.fill('#story','Bir varmış, bir yokmuş. Küçük bir çocuk ormanda yaşarmış.');
  await page.click('#generate');
  await page.waitForFunction(()=>!document.getElementById('result').hidden||!document.getElementById('error').hidden,{},{timeout:120000});
  if(await page.locator('#error').isVisible())throw Error(await page.locator('#error').textContent());
  const result=await page.locator('audio').evaluate(async audio=>{
   if(audio.readyState<1)await new Promise((resolve,reject)=>{audio.onloadedmetadata=resolve;audio.onerror=reject;});
   const buffer=await(await fetch(audio.src)).arrayBuffer();
   return {duration:audio.duration,bytes:buffer.byteLength,header:new TextDecoder().decode(new Uint8Array(buffer,0,4))};
  });
  if(result.duration<1||result.header!=='RIFF'||result.bytes<1000)throw Error('Invalid WAV');
  await page.locator('audio').evaluate(a=>a.play());
  await page.waitForFunction(()=>document.querySelector('audio').currentTime>0.1);
  await page.locator('audio').evaluate(a=>a.pause());
  const download=page.waitForEvent('download');await page.click('#download');
  const file=await download;if(!file.suggestedFilename().endsWith('.wav'))throw Error('Missing WAV download');
  await page.screenshot({path:'data/browser-app.png',fullPage:true});
  await page.fill('#story','Bir çocuk ormanın kıyısında yürürken ağaçların arasından gelen yumuşak sesi dinleyip yıldızlarla dolu gökyüzüne bakarak yeni bir hikâyenin başladığını düşünüyordu.');
  await page.click('#generate');
  await page.waitForFunction(()=>document.getElementById('job-message').textContent.includes('Bölüm 1 / 1'));
  await page.click('#cancel');
  await page.waitForFunction(()=>document.getElementById('cancel').hidden,{},{timeout:120000});
  if(!await page.locator('#job-message').textContent().then(x=>x.includes('durduruldu')))throw Error('Cancellation failed');
  if(!await page.locator('#result').isVisible())throw Error('Previous recording unavailable after cancellation');
  await page.setViewportSize({width:390,height:844});
  if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Mobile overflow');
  if(errors.length||posts.length)throw Error(JSON.stringify({errors,posts}));
  console.log(JSON.stringify({ok:true,...result,playback:true,download:true,cancel:true,mobile:true,textUploadRequests:posts.length}));
 }finally{await browser.close();await transport?.dispose();}
})().catch(e=>{console.error(e);process.exitCode=1});
