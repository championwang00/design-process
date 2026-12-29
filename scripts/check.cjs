#!/usr/bin/env node
// 用真的浏览器把页面过一遍：图有没有载入、链接通不通、电脑和手机宽度会不会撑出去、有没有报错，并各截一张图。
//   node check.cjs <index.html 或单文件.html> [截图目录]
// 需要 playwright（或 playwright-core 加本机 Chrome）。找不到时用 PLAYWRIGHT=模块路径 指定。
const fs=require('fs'),path=require('path'),{pathToFileURL,fileURLToPath}=require('url');
let pw;for(const m of [process.env.PLAYWRIGHT,'playwright','playwright-core',path.join(process.cwd(),'node_modules/playwright')])if(m&&!pw)try{pw=require(m)}catch(e){}
if(!pw){console.error('没找到 playwright。装一个：npm i playwright && npx playwright install chromium');process.exit(2)}
const file=path.resolve(process.argv[2]||'index.html'),out=process.argv[3];
(async()=>{let b;try{b=await pw.chromium.launch()}catch(e){b=await pw.chromium.launch({channel:'chrome'})}
const kill=setTimeout(()=>b.close(),55000);let bad=0;const say=(ok,t)=>{if(!ok)bad++;console.log((ok?'✓ ':'✗ ')+t)};
try{await Promise.all([['电脑',1280,860],['手机',390,844]].map(async([n,w,h])=>{const p=await b.newPage({viewport:{width:w,height:h}}),er=[];p.on('pageerror',e=>er.push(e.message));p.on('console',m=>{if(m.type()==='error')er.push(m.text())});
await p.goto(pathToFileURL(file).href);await p.evaluate(()=>document.fonts&&document.fonts.ready);
const r=await p.evaluate(async()=>{const im=[...document.querySelectorAll('.nd img')];im.forEach(i=>i.loading='eager');await Promise.all(im.map(i=>i.decode().catch(()=>0)));return{steps:document.querySelectorAll('.nd').length,img:im.length,broken:im.filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src').slice(0,80)),over:document.documentElement.scrollWidth-innerWidth,rail:document.querySelectorAll('#rail circle').length,links:[...new Set([...document.querySelectorAll('.nd a[href]')].map(a=>a.href))]}});
say(r.steps>0&&r.rail>=r.steps,`${n}：${r.steps} 步，左侧线画出来了`);say(!r.broken.length,`${n}：${r.img} 张图都载入 ${r.broken.join(' ')}`);say(r.over<=0,`${n}：没有左右撑出去（多出 ${r.over}px）`);
if(w>1000){const lost=r.links.filter(u=>u.startsWith('file:')&&!fs.existsSync(fileURLToPath(u.split(/[?#]/)[0])));say(!lost.length,`链接指向的文件都在 ${lost.join(' ')}`);
const t=await p.evaluate(async()=>{const o={},z=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('#main').click();await z(80);o.only=[...document.querySelectorAll('.nd')].every(e=>/s-(stop|keep)/.test(e.className)===!e.offsetParent);document.querySelector('#main').click();const a=document.querySelector('a.im');if(a){a.click();await z(80);o.zoom=document.querySelector('#zoom').open;document.querySelector('#zx').click()}else o.zoom=true;return o});say(t.only,'「只看留下来的」收起了停掉和备用的');say(t.zoom,'点图能看大图')}
say(!er.length,`${n}：没有报错 ${er.join(' ')}`);if(out){fs.mkdirSync(out,{recursive:true});await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:path.join(out,n+'.png')})}}))}catch(e){say(false,e.message)}finally{clearTimeout(kill);await b.close()}
console.log(bad?`${bad} 项没过`:'全部通过');process.exit(bad?1:0)})();
