(function(){
'use strict';
var DATA=window.FLOW,M=DATA.meta,F=DATA.chapters,T=M.text,L=window.LOG||[],$=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))};
var ST=T.status,all=[],by={},one=function(s){return Array.from(String(s))[0]||''},FACE={u:one(M.me),c:one(M.partner)};
F.forEach(function(c){c.nodes.sort(function(a,b){return a.n-b.n}).forEach(function(n){all.push(n);by[n.id]=n})});
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var url=function(p){return /^(https?:|data:)/.test(p)?p:M.root+encodeURI(p)};
document.documentElement.style.setProperty('--c1',M.colors[0]);document.documentElement.style.setProperty('--c2',M.colors[1]);
var SHOW=/[?&]show\b/.test(location.search);document.body.classList.toggle('show',SHOW||!L.length);
var two=function(n){return n<10?'0'+n:''+n},ABC='abcdefghijklmnop';
var ARR='<svg viewBox="0 0 20 20"><path d="M6 14 14 6M7.5 6H14v6.5"/></svg>';

/* 从上往下的列表 */
var wrap=$('#rows');
wrap.innerHTML=F.map(function(c,i){
  return'<div class="ch" id="ch'+i+'"><h2>'+esc(c.t)+'<i></i></h2><p><b>'+esc(c.when)+'</b>　'+esc(c.sum)+'</p></div>'+c.nodes.map(function(n){
    var t=n.at.split(' '),pics=n.img.map(function(m,k){var tl=n.tiles[k],v=!tl,cls=v?' v':tl[3]==='phone'?' ph':tl[3]==='contain'?' mk':'';
      return'<figure class="shot'+cls+'" data-k="'+n.id+'/'+k+'">'+(v?'<div class="im"><video src="'+url(m[0])+'" controls muted loop playsinline preload="metadata"></video></div>':'<a class="im" href="'+url(m[0])+'" aria-label="'+T.enlarge+' '+esc(n.t+(m[1]?T.comma+m[1]:''))+'"><img src="'+tl[0]+'" width="'+tl[1]+'" height="'+tl[2]+'" alt="" loading="lazy"></a>')+(n.img.length>1||m[1]?'<figcaption><b class="no">'+two(n.n)+ABC[k]+'</b>'+esc(m[1])+'</figcaption>':'')+'<button class="ck" aria-label="'+T.pickImage+'"></button></figure>'}).join('');
    return'<article class="nd s-'+n.s+'" id="n-'+n.id+'" data-id="'+n.id+'"><div class="tx"><h3><span class="no">'+two(n.n)+'</span>'+esc(n.t)+'<button class="ck" aria-label="'+T.pickStep+'"></button></h3>'
    +'<div class="meta">'+ST[n.s]+(n.score?'<span>· '+T.score+' '+esc(n.score)+'</span>':'')+'<span>· '+t[0].replace('-','.')+' '+t[1]+'</span></div><p class="sum">'+esc(n.sum)+'</p>'
    +(n.y.length?'<div class="who"><i>'+esc(FACE.u)+'</i>'+esc(M.me)+'</div>'+n.y.map(function(q){return'<div class="bb">'+esc(q)+'</div>'}).join(''):'')+(n.c.length?'<div class="who c"><i>'+esc(FACE.c)+'</i>'+esc(M.partner)+'</div>'+n.c.map(function(q){return'<div class="bb c">'+esc(q)+'</div>'}).join(''):'')
    +(n.open.length?'<div class="ops">'+n.open.map(function(o){return'<a href="'+url(o[1])+'" target="_blank" rel="noopener">'+esc(o[0])+ARR+'</a>'}).join('')+'</div>':'')
    +(n.fr.length?'<p class="from">'+T.from+' '+n.fr.map(function(f){return'<a href="#'+f+'">'+two(by[f].n)+' '+esc(by[f].t)+'</a>'}).join(T.sep)+'</p>':'')+(L.length&&!SHOW?'<button class="lk" data-at="'+n.at+'">'+T.openLog+'</button>':'')
    +'</div>'+(n.img.length?'<div class="pics'+' n'+n.img.length+'">'+pics+'</div>':'<div class="say">'+esc(n.y.length?T.quote[0]+n.y[n.y.length-1]+T.quote[1]:n.sum)+'</div>')+'</article>'}).join('')}).join('');
F.forEach(function(c,i){if(!c.nodes.some(function(n){return n.s!=='stop'&&n.s!=='keep'}))$('#ch'+i).classList.add('void')});
$('#chaps').innerHTML=F.map(function(c,i){return'<a href="#ch'+i+'">'+esc(c.t)+'</a>'}).join('');
var said=L.filter(function(m){return m[1]==='u'}).length;
var bold=function(v){return'<b>'+esc(v)+'</b>'};
$('#lead').innerHTML=T.lead.replace('{from}',bold(M.from)).replace('{to}',bold(M.to))+(said?T.leadSaid.replace('{n}',bold(said)):'')+T.leadSteps.replace('{n}',bold(all.length)).replace('{s}',bold(all.filter(function(n){return n.s==='stop'}).length))+'<br>'+esc(T.leadTail);
/* 固定文字、名字、标志 */
document.documentElement.lang=M.lang;document.title=M.title+' · '+T.page;
$$('[data-t]').forEach(function(e){if(!e.closest('#msgs'))e.textContent=T[e.dataset.t]});$$('[data-name]').forEach(function(e){e.textContent=M.title});$$('[data-l]').forEach(function(e){e.setAttribute('aria-label',T[e.dataset.l])});
$('#q').placeholder=T.search;$('#main').dataset.short=T.onlyShort;$('#foot').textContent=M.foot||T.foot;
$$('[data-mark]').forEach(function(e){if(M.mark)e.src=url(M.mark);else e.remove()});
$('.key').innerHTML=['use','base','keep','stop','ref'].map(function(k){return'<li><i class="k '+k+'"></i>'+esc(ST[k])+'</li>'}).join('');

/* 左侧分支线：实线是一路走到现在的，点线是岔出去的 */
function rail(){
  if($('#flow').hidden)return;
  var svg=$('#rail'),H=$('#list').getBoundingClientRect(),W=parseFloat(getComputedStyle(wrap).paddingLeft),step=Math.min(27,(W-16)/3.6),X=function(l){return 7+l*step},P={},lines='',dots='',only=document.body.classList.contains('only');
  all.forEach(function(n){var e=$('#n-'+n.id);if(!e.offsetParent)return;P[n.id]={x:X(n.lane),y:e.getBoundingClientRect().top-H.top+parseFloat(getComputedStyle(e).paddingTop)+16}});
  var up=function(id){while(id&&!P[id])id=by[id].fr[0];return id};
  all.forEach(function(n){var c=P[n.id];if(!c)return;var f=up(n.fr[0]);if(f){var p=P[f],off=n.s==='stop'||n.s==='keep'||n.s==='ref',pl=by[f].lane>1||by[f].s==='stop'&&off,r=Math.min(26,Math.abs(c.x-p.x)+6),d1,d2='';
      if(p.x===c.x)d1='M'+p.x+' '+p.y+'V'+c.y;else{d1='M'+p.x+' '+p.y+'V'+(c.y-r);d2='M'+p.x+' '+(c.y-r)+'C'+p.x+' '+c.y+' '+p.x+' '+c.y+' '+c.x+' '+c.y}
      if(p.x===c.x)lines=off?'<path class="d" d="'+d1+'"/>'+lines:lines+'<path d="'+d1+'"/>';
      else{lines=(pl||off)?'<path class="d" d="'+d1+'"/>'+lines:lines+'<path d="'+d1+'"/>';lines+='<path'+(off?' class="d"':'')+' d="'+d2+'"/>'}}
    dots+='<circle cx="'+c.x+'" cy="'+c.y+'" r="9" fill="#fff"/>'+(n.s==='ref'?'<rect x="'+(c.x-4.5)+'" y="'+(c.y-4.5)+'" width="9" height="9" rx="2" fill="#fff" stroke="#949494" stroke-width="1.5"/>':'<circle cx="'+c.x+'" cy="'+c.y+'" r="'+(n.s==='stop'?4.6:5.5)+'" '+(n.s==='use'?'fill="url(#ug)"':n.s==='base'?'fill="#111"':n.s==='keep'?'fill="#b4b4b4"':'fill="#fff" stroke="#949494" stroke-width="1.5"')+'/>')});
  svg.setAttribute('width',W);svg.setAttribute('height',H.height);svg.innerHTML='<defs><linearGradient id="ug" x2="1" y2="1"><stop stop-color="'+M.colors[0]+'"/><stop offset="1" stop-color="'+M.colors[1]+'"/></linearGradient></defs>'+lines+dots}
var rz;new ResizeObserver(function(){cancelAnimationFrame(rz);rz=requestAnimationFrame(rail)}).observe(wrap);

/* 章节高亮 */
var links=$$('#chaps a');
function spy(){if($('#flow').hidden)return;var k=0;F.forEach(function(_,i){if($('#ch'+i).getBoundingClientRect().top<240)k=i});links.forEach(function(a,i){if(a.classList.toggle('on',i===k)&&spy.k!==k){a.parentNode.scrollTo({left:a.offsetLeft-120,behavior:'smooth'})}});spy.k=k}
addEventListener('scroll',spy,{passive:true});

/* 挑选 */
var sel={};try{sel=JSON.parse(localStorage.getItem('design-process:'+M.title)||'{}')}catch(e){}
var store=function(){try{localStorage.setItem('design-process:'+M.title,JSON.stringify(sel))}catch(e){}};
function label(k){var a=k.split('/'),n=by[a[0]];if(!n)return null;if(a[1]==null)return{no:two(n.n),t:n.t,p:(n.open[0]||n.img[0]||[])[1]&&n.open[0]?n.open[0][1]:(n.img[0]||[''])[0]};var i=+a[1],m=n.img[i];return m?{no:two(n.n)+ABC[i],t:n.t+(m[1]?T.comma+m[1]:''),p:m[0]}:null}
function picks(){return Object.keys(sel).filter(label).sort(function(a,b){return label(a).no<label(b).no?-1:1})}
function paint(){var on=document.body.classList.contains('picking'),k=picks();$$('.nd').forEach(function(e){e.classList.toggle('sel',on&&!!sel[e.dataset.id])});$$('.shot').forEach(function(e){e.classList.toggle('sel',on&&!!sel[e.dataset.k])});
  $('#tray').hidden=!on;$('#tn').textContent=k.length?T.picked.replace('{n}',k.length):T.pickHint;$('#tl').textContent=k.map(function(x){return label(x).no+' '+label(x).t}).join('　');$('#copy').disabled=!k.length;$('#copy').style.opacity=k.length?1:.35;$('#clr').hidden=!k.length}
function flip(k){if(sel[k])delete sel[k];else sel[k]=1;store();paint()}
$('#pick').onclick=function(){var on=document.body.classList.toggle('picking');this.setAttribute('aria-pressed',on);paint()};
$('#clr').onclick=function(){sel={};store();paint()};
$('#copy').onclick=function(){var t=T.copyHead+'\n'+picks().map(function(k){var l=label(k);return'- '+l.no+' '+l.t+(l.p?' ('+l.p+')':'')}).join('\n'),b=this;
  var ok=function(){b.textContent=T.copied;setTimeout(function(){b.textContent=T.copy},1600)},old=function(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();var r=document.execCommand('copy');a.remove();if(r)ok();else prompt(T.copyManual,t)};
  if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok,old);else old()};
$('#main').onclick=function(){var top=$$('.nd').filter(function(e){return e.offsetParent&&e.getBoundingClientRect().bottom>120&&!/s-(stop|keep)/.test(e.className)})[0],y=top&&top.getBoundingClientRect().top,on=document.body.classList.toggle('only');this.setAttribute('aria-pressed',on);rail();if(top&&scrollY>200)scrollBy({top:top.getBoundingClientRect().top-Math.min(y,300),behavior:'instant'});spy()};

/* 点图看大图，点「来自」跳到那一步 */
var zm=$('#zoom');
wrap.onclick=function(e){var c=e.target.closest('.ck'),a=e.target.closest('a.im'),k=e.target.closest('.lk');
  if(c){var s=c.closest('.shot');flip(s?s.dataset.k:c.closest('.nd').dataset.id)}
  else if(a&&!e.metaKey&&!e.ctrlKey){e.preventDefault();$('#zi').innerHTML='<img src="'+a.getAttribute('href')+'" alt="">';zm.showModal()}
  else if(k)view('log',k.dataset.at)};
$('#zx').onclick=function(){zm.close()};$('#zi').onclick=function(e){if(e.target.id==='zi')zm.close()};
function route(){var h=location.hash.slice(1);if(by[h]){view('flow');var e=$('#n-'+h);if(!e.offsetParent)$('#main').click();e.scrollIntoView({block:'start',behavior:'instant'});e.classList.remove('lit');void e.offsetWidth;e.classList.add('lit')}else if($('#flow').hidden&&h!=='log')view('flow')}
addEventListener('hashchange',route);
/* 视频滚到眼前才播 */
var vo=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!matchMedia('(prefers-reduced-motion:reduce)').matches)e.target.play().catch(function(){});else e.target.pause()})},{threshold:.5});$$('video').forEach(function(v){vo.observe(v)});

/* 全部对话 */
function md(s){var o=[],ls=esc(s).split('\n'),i=0,inl=function(t){return t.replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\[([^\]]+)\]\(([^)]*)\)/g,function(_,a,u){return u?'<a href="'+u+'" target="_blank" rel="noopener">'+a+'</a>':a}).replace(/(^|[\s（：])(https?:\/\/[^\s<）)，。]+)/g,'$1<a href="$2" target="_blank" rel="noopener">$2</a>')};
  while(i<ls.length){var l=ls[i];if(!l.trim()){i++;continue}
    if(/^\s*\|/.test(l)){var r=[];while(i<ls.length&&/^\s*\|/.test(ls[i]))r.push(ls[i++]);o.push('<table>'+r.filter(function(x){return!/^[\s|:-]+$/.test(x)}).map(function(x,k){var c=k?'td':'th';return'<tr>'+x.trim().replace(/^\||\|$/g,'').split('|').map(function(y){return'<'+c+'>'+inl(y.trim())+'</'+c+'>'}).join('')+'</tr>'}).join('')+'</table>');continue}
    var m=l.match(/^\s*([-*]|\d+[.、])\s+(.*)/);if(m){var tg=/\d/.test(m[1])?'ol':'ul',it=[],st=parseInt(m[1])||1;while(i<ls.length&&(m=ls[i].match(/^\s*([-*]|\d+[.、])\s+(.*)/))){it.push('<li>'+inl(m[2])+'</li>');i++}o.push('<'+tg+(tg==='ol'?' start="'+st+'"':'')+'>'+it.join('')+'</'+tg+'>');continue}
    o.push('<p>'+inl(l.replace(/^#+\s*/,''))+'</p>');i++}return o.join('')}
var built=false;
function build(){if(built)return;built=true;var d='',h='';L.forEach(function(m,i){var t=m[0].split(' ');if(t[0]!==d){d=t[0];h+='<h2 class="day">'+d.replace('-','.')+'</h2>'}
    h+='<div class="m" data-t="'+m[0]+'" data-i="'+i+'"><div class="who '+(m[1]==='c'?'c':'')+'"><i>'+esc(FACE[m[1]])+'</i>'+esc(m[1]==='c'?M.partner:M.me)+'<time>'+t[1].slice(0,5)+'</time></div><div class="bb '+m[1]+(m[2].length>420?' long':'')+'">'+md(m[2])+'</div>'+(m[2].length>420?'<button class="more">'+T.more+'</button>':'')+'</div>'});
  $('#msgs').innerHTML=h;$('#msgs').onclick=function(e){if(e.target.className==='more'){var b=e.target.previousElementSibling;e.target.textContent=b.classList.toggle('open')?T.less:T.more}};count()}
function count(){var q=$('#q').value.trim().toLowerCase(),n=0;$$('#msgs .m').forEach(function(e){var ok=!q||L[e.dataset.i][2].toLowerCase().indexOf(q)>=0;e.hidden=!ok;n+=ok});$$('.day').forEach(function(d){d.hidden=!!q});$('#cnt').textContent=T.count.replace('{n}',n)}
$('#q').oninput=count;
function view(v,at){var f=v==='flow';$('#flow').hidden=!f;$('#log').hidden=f;$('#chaps').hidden=!f;$('#main').hidden=!f;$('#pick').hidden=!f;$$('.views button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.view===v)});
  if(!f){build();if(document.body.classList.contains('picking'))$('#pick').click();history.replaceState(null,'','#log');if(at){$('#q').value='';count();var sec=function(s){var a=s.match(/\d+/g).map(Number);return(((a[0]*31+a[1])*24+a[2])*60+a[3])*60+(a[4]||30)},e=$$('#msgs .m').reduce(function(b,x){return Math.abs(sec(x.dataset.t)-sec(at))<Math.abs(sec(b.dataset.t)-sec(at))?x:b});$$('.m.hit').forEach(function(x){x.classList.remove('hit')});e.classList.add('hit');e.scrollIntoView({block:'start',behavior:'instant'})}else scrollTo(0,0)}
  else{if(location.hash==='#log')history.replaceState(null,'',location.pathname+location.search);rail();spy()}}
$$('.views button').forEach(function(b){b.onclick=function(){view(b.dataset.view)}});
$('.logo').onclick=function(e){e.preventDefault();view('flow');history.replaceState(null,'',location.pathname+location.search);scrollTo({top:0})};
rail();spy();if(location.hash==='#log'&&!SHOW&&L.length)view('log');else{route();var at0=scrollY,again=function(){if(Math.abs(scrollY-at0)<4&&by[location.hash.slice(1)]){route();at0=scrollY}};if(document.fonts)document.fonts.ready.then(again);addEventListener('load',function(){again();setTimeout(again,300)})}
})();
