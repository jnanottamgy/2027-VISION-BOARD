// node texshot.js name w h [name w h ...]
const {chromium}=require('playwright'),path=require('path');
(async()=>{const a=process.argv.slice(2);const b=await chromium.launch();
for(let i=0;i<a.length;i+=3){const [n,w,h]=[a[i],+a[i+1],+a[i+2]];const [file,hash]=n.split('#');
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});p.on('pageerror',e=>console.log(n,'pageerror',e.message));
await p.goto('file://'+path.resolve('tex',file+'.html')+(hash?'#'+hash:''));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
await p.screenshot({path:`tex/${file}${hash?'-'+hash:''}.png`,omitBackground:true});await p.close();console.log(n)}
await b.close()})()
