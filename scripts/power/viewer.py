"""Create a self-contained offline view of the reviewed power register."""

import os, json
from pathlib import Path
from contracts import A, read
from domains import validate

rows = read(A / "POWER_DOMAIN_REGISTER.csv")
validate(rows)
html = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>ORION-X64 | Power explorer</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#edf3f6;color:#123446;font:14px/1.4 system-ui,sans-serif;--teal:#006c5f;--blue:#16599a;--orange:#965319}
header,.controls,footer,.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
header{padding:13px 20px;background:#0f3044;color:white;border-top:5px solid #25b699}
header b,.tag,.label{font-size:11px;font-weight:750;letter-spacing:1.25px;text-transform:uppercase}
header b{color:#82eed2}header span{margin-left:auto;font-size:12px}
.controls,footer{background:white;padding:10px 16px;border-bottom:1px solid #cbdbe1}
select,button,input{border:1px solid #b7ced7;border-radius:5px;background:white;padding:7px 10px;color:inherit;font:inherit;max-width:100%}
button,select,.node{cursor:pointer}
button:hover,.node:hover rect,button:focus{background:#dbf4ef;stroke:#007361}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #288ef9}
main{display:grid;grid-template-columns:1fr 310px;min-height:0}
body{height:100dvh;display:grid;grid-template-rows:auto auto minmax(0,1fr) auto}
#canvas,aside{overflow:auto}#canvas{background:radial-gradient(#cbdae0 .8px,transparent 1px) 0 0/14px 14px;position:relative}
aside{padding:18px;background:white;border-left:1px solid #cadbe2}
h1,h2,p{margin:0}h1{font-size:19px}h2{font-size:24px;line-height:1.3;margin-bottom:5px}.tag{color:var(--teal)}
.label{color:#536c7d;margin:15px 0 3px;font-size:10px}
.bar{gap:5px}aside button{padding:3px 8px;font-weight:600;font-size:12px}
#total{color:var(--teal);font-weight:bold;margin-left:auto}#zoom{min-width:42px;text-align:center}
footer{font-size:12px;gap:16px}
footer b:before{content:"";display:inline-block;width:10px;height:10px;background:currentColor;margin-right:6px}
svg{display:block}.node text{pointer-events:none}.node:focus rect{stroke:#d84a00;stroke-width:3}
#zero{padding:24px}#detail{overflow-wrap:anywhere}
@media(max-width:780px){body{height:auto;display:block}main{display:block}#canvas{height:55vh}header span{margin-left:0}.controls{gap:6px}#search{width:100%}}
</style>
<header><b>ORION-X64 &nbsp; / &nbsp; REV-A</b><h1>Power explorer</h1><span>D01-A &nbsp; · &nbsp; COMMERCIAL 64 GB &nbsp; / &nbsp; Gate 8 FAIL &nbsp; / &nbsp; Gate 9 HOLD</span></header>
<div class="controls">
<input type="search" id="search" aria-label="Find domains" placeholder="Find a domain, load or sheet">
<select id="state" aria-label="Operating window"><option value="">All windows</option></select>
<select id="trace" aria-label="Highlight"><option value="both">Supply paths</option><option value="up">Upstream only</option><option value="down">Downstream only</option><option value="needs">Startup prerequisites</option><option value="all">All branches</option></select>
<div class="bar"><button id="minus" aria-label="Zoom out">−</button><span id="zoom"></span><button id="plus" aria-label="Zoom in">+</button><button id="fit">Fit</button><button id="home">Center</button></div>
<span id="total" role="status"></span>
</div>
<main><div id="canvas"><div id="zero" hidden>No matching domains. Clear the query or change the window.</div><svg id="tree" role="group" aria-label="Candidate energy parents, left to right"></svg></div><aside id="detail"></aside></main>
<footer><b style="color:var(--teal)">Module voltage record</b><b style="color:var(--blue)">Proposed function</b><b style="color:var(--orange)">Conditional or open</b><span>Arrows show candidate sources. MODULE is a control milestone. Windows include transitions. No SV or approved loads.</span></footer>
<script>
"use strict";
const volts=__VOLTS__, rows=__ROWS__, dict=Object.fromEntries(rows.map(r=>[r.id,r])), $=s=>document.getElementById(s);
const svg=$('tree'), canvas=$('canvas'), detail=$('detail'), state=$('state'), search=$('search'), trace=$('trace');
const modes="OFF INPUT STANDBY START RUN SC7 STOP FAULT".split(" ");
modes.forEach(m=>state.add(new Option(m,m)));
let active,xy,sel="MV",scale=.92,width,height;
const kids=id=>active.filter(r=>r.source===id);
const needs=r=>r.requires.split(" ").filter(k=>dict[k]);
function el(tag,parent,attrs={},s=""){
 const e=parent.namespaceURI===svg.namespaceURI?document.createElementNS(svg.namespaceURI,tag):document.createElement(tag);
 for(const [a,v] of Object.entries(attrs))e.setAttribute(a,v);
 e.textContent=s; parent.appendChild(e);return e
}
function inspect(r){
 detail.replaceChildren(); detail.scrollTop=0;
 if(!r){el('p',detail,{},'No domain selected');return}
 el('p',detail,{class:'tag'},r.class.replaceAll('_',' ')+'   /   '+r.stage);
 el('h2',detail,{},r.id+' · '+r.purpose);
 el('p',detail,{},r.sheets);
 function field(label,v){el('p',detail,{class:'label'},label);el('p',detail,{},v.replaceAll('_',' '))}
 function links(label,ids){
  el('p',detail,{class:'label'},label);const group=el('div',detail,{class:'bar'});
  if(!ids.length)group.textContent="—";
  for (const id of ids){
   if(!dict[id]){el('span',group,{},id);continue}
   el('button',group,{},id).onclick=()=>{if(!xy[id])state.value="";choose(id,true)}
  }
 }
 field('Voltage evidence · current',(volts[r.voltage]||r.voltage)+' / '+r.current);
 field('Trace · DS/DG v1.81',r.trace+' · '+(r.trace.startsWith('A05')?'P3737 Concept K sheet':r.trace.startsWith('SUB')?'Project registry only':r.trace.startsWith('DG')?'Design guide, printed page':'Datasheet, printed page'));
 field('Open evidence',r.open_dependency);
 links('Candidate parent',[r.source]);links('Also required for startup',needs(r));links('Branches',rows.filter(n=>n.source===r.id).map(n=>n.id));
 field('Consumer',r.consumer);field('Enable authority',r.enable);field('Shutdown',r.shutdown);
 field('Backfeed risk',r.backfeed);field('Protection',r.protection);field('Monitor',r.monitor);field('Relevant windows',r.states);
}
function center(){if(!xy[sel])return;let [x,y]=xy[sel];canvas.scrollTo((x+98)*scale-canvas.clientWidth/2,(y+25)*scale-canvas.clientHeight/2)}
function zoom(f,focus=true){
 scale=Math.max(.12,Math.min(2.5,f));svg.setAttribute("width",width*scale);svg.setAttribute("height",height*scale);
 $('zoom').textContent=Math.round(scale*100)+'%';if(focus)center()
}
function choose(id,focus){sel=id;search.value="";render(focus)}
function render(focus=true){
 svg.replaceChildren();xy={};width=240;let cursor=18;
 active=rows.filter(r=>!state.value||r.states.split(" ").includes(state.value));
 const ids=new Set(active.map(r=>r.id));
 function place(r,x){
  const ys=kids(r.id).map(t=>place(t,x+232));
  const y=ys.length?ys[Math.floor((ys.length-1)/2)]:cursor;
  if(!ys.length)cursor+=64;
  xy[r.id]=[x,y];width=Math.max(width,x+218);return y
 }
 active.filter(r=>!ids.has(r.source)).forEach(r=>place(r,18));
 height=cursor+5;svg.setAttribute("viewBox",[0,0,width,height].join(' '));
 const q=search.value.trim().toLowerCase();
 let matches=active.filter(r=>[r.id,r.purpose,r.sheets,r.consumer,r.voltage].join(' ').toLowerCase().includes(q));
 if(q||!ids.has(sel))sel=(matches.find(r=>r.id.toLowerCase()===q)||matches[0])?.id;
 $('total').textContent=matches.length+' / '+rows.length;
 $('zero').hidden=!!sel;svg.style.display=sel?'block':'none';
 const lit=new Set(),mode=trace.value;
 function follow(id,up){
  if(!ids.has(id)||lit.has(id))return;
  lit.add(id);const r=dict[id];
  (up?[r.source,...(mode==='needs'?needs(r):[])]:kids(id).map(n=>n.id)).forEach(n=>follow(n,up))
 }
 if(q||mode==='all')matches.forEach(r=>lit.add(r.id));
 else {if(mode!=='down')follow(sel,true);if(mode==='both')lit.delete(sel);if(['both','down'].includes(mode))follow(sel,false)}
 for(const on of [false,true])for(const r of active){
  if(!xy[r.source]||on!==(lit.has(r.id)&&lit.has(r.source)))continue;
  const [x,y]=xy[r.id],[a,b]=xy[r.source],color=on?'#12665e':'#afc5cc';
  el('path',svg,{d:'M'+(a+196)+' '+(b+25)+' H'+(x-18)+' V'+(y+25)+' H'+(x-6),fill:'none',stroke:color,'stroke-width':on?2.4:1.3});
  el('path',svg,{d:'M'+x+' '+(y+25)+' l-8,-4 v8 z',fill:color})
 }
 for(const r of active){
  const id=r.id,[x,y]=xy[id],on=lit.has(id),picked=id===sel;
  const c=r.voltage!=='TBD'?'#006c5f':r.class==='MANDATORY'?'#16599a':'#965319';
  const g=el('g',svg,{class:'node'+(on?' lit':''),id:'n-'+id,transform:'translate('+x+' '+y+')',tabindex:0,role:'button','aria-label':id+' '+r.purpose,'aria-pressed':picked});
  el('rect',g,{width:196,height:50,rx:6,fill:picked?'#103347':'white',stroke:on?c:'#b5c8d1','stroke-width':on?1.8:1});
  el('rect',g,{x:5,y:8,width:4,height:34,fill:picked?'#65ebca':c,rx:2});
  el('text',g,{x:16,y:21,fill:picked?'#85f1d4':on?c:'#526779','font-weight':750,'font-size':14},id);
  const label=el('text',g,{x:16,y:39,fill:picked?'white':'#29465b','font-size':12.5},r.purpose);
  if(label.getComputedTextLength()>172){label.setAttribute('textLength',172);label.setAttribute('lengthAdjust','spacingAndGlyphs')}
  g.onclick=()=>choose(id,false);g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();choose(id,false);$('n-'+id).focus()}}
 }
 inspect(dict[sel]);zoom(scale,focus)
}
search.oninput=()=>render();state.onchange=()=>render();trace.onchange=()=>{search.value="";render(false)};
$('minus').onclick=()=>zoom(scale/1.2);$('plus').onclick=()=>zoom(scale*1.2);$('home').onclick=center;
$('fit').onclick=()=>zoom(Math.min((canvas.clientWidth-2)/width,(canvas.clientHeight-2)/height,1.35));
render(false);
if(canvas.clientWidth<920)center();
</script></html>"""
out = Path(os.environ["O"]) / (os.environ["P"] + "-Power-Tree.html")
volts = {
    r["operating_id"]: r["operating_id"]
    + " · "
    + " / ".join(r[k + "_V"] for k in ["minimum", "typical", "maximum"])
    + " V (min / typ / max)"
    for r in read(A / "MODULE_POWER_REQUIREMENTS.csv")
}
out.write_text(
    html.replace("__VOLTS__", json.dumps(volts)).replace(
        "__ROWS__", json.dumps(rows).replace("<", r"\u003c")
    )
)
