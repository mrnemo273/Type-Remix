"""Brief 06: the home page told scene by scene instead of one long scroll.
Scenes: headline -> body copy (one or two lines at a time) -> the remixes -> the originals -> footer.
Builds three explorations (mild, middle, wild) from the current home page into
explorations/home/brief-06-*/index.html. Run after build_specimen.py so the home page is current."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
home = open(os.path.join(ROOT, 'index.html')).read()

# ---------------------------------------------------------------- shared
SHARED_CSS = """
.sc-back{position:fixed;left:var(--gut);top:clamp(10px,1.6vw,22px);z-index:80;font:600 13px/1 'IS',system-ui,sans-serif;padding:11px 16px;border-radius:999px;border:2px solid #1d1d1f;color:#1d1d1f;background:rgba(251,251,249,.9);text-decoration:none}
.sc-tag{position:fixed;left:50%;transform:translateX(-50%);top:clamp(22px,2.6vw,36px);z-index:80;font:500 11px/1 'IS',system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#86868b;white-space:nowrap}
@media (max-width:700px){.sc-tag{top:auto;bottom:14px}}
.sc-reveal>*{opacity:0;transform:translateY(28px);transition:opacity .7s ease,transform .8s cubic-bezier(.2,.7,.2,1)}
.sc-reveal.in>*{opacity:1;transform:none}
.sc-reveal.in>*:nth-child(2){transition-delay:.12s}.sc-reveal.in>*:nth-child(3){transition-delay:.24s}
ol.fonts.sc-reveal li{opacity:0;transform:translateY(24px);transition:opacity .6s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
ol.fonts.sc-reveal.in li{opacity:1;transform:none}
ol.fonts.sc-reveal.in li:nth-child(2){transition-delay:.1s}ol.fonts.sc-reveal.in li:nth-child(3){transition-delay:.2s}ol.fonts.sc-reveal.in li:nth-child(4){transition-delay:.3s}
@media (prefers-reduced-motion:reduce){.sc-reveal>*,ol.fonts.sc-reveal li{opacity:1!important;transform:none!important;transition:none!important}}
"""

SHARED_JS = r"""
const $$=id=>document.getElementById(id),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const escH=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
/* split text into chunks of `per` lines, as the lines actually wrap inside `box` */
const lineChunks=(paras,box,per)=>{const out=[];paras.forEach(t=>{box.innerHTML=t.split(/\s+/).map(w=>`<span style="white-space:nowrap">${escH(w)}</span>`).join(' ');
  const lines=[];let top=null;[...box.children].forEach(s=>{if(s.offsetTop!==top){lines.push([]);top=s.offsetTop}lines[lines.length-1].push(s.textContent)});
  for(let i=0;i<lines.length;i+=per)out.push(lines.slice(i,i+per).map(l=>l.join(' ')).join(' '))});box.innerHTML='';return out};
/* fade sections up as they come into view */
const reveal=els=>{els.forEach(el=>el.classList.add('sc-reveal'));if(!('IntersectionObserver'in window)||still){els.forEach(el=>el.classList.add('in'));return}
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.2});els.forEach(el=>io.observe(el))};
const ready=fn=>{const go=()=>document.fonts.ready.then(()=>requestAnimationFrame(fn));document.readyState==='complete'?go():addEventListener('load',go)};
/* hyphenated words stay whole so the measured lines match the shown ones */
const INTRO=[...$$('intro').querySelectorAll('p')].map(p=>p.textContent.replace(/(\w)-(\w)/g,'$1\u2011$2'));
"""

# ---------------------------------------------------------------- mild
# Snap scenes: every scene fills the screen and the page settles on each one.
# The body copy stays in its column and lights up two lines at a time as you scroll.
MILD_CSS = """
html{scroll-snap-type:y proximity}
.hero.sc-head{min-height:100svh;display:flex;flex-direction:column;justify-content:center;scroll-snap-align:start;padding-top:0}
.sc-intro{position:relative}
.sc-intro .sc-pin{position:sticky;top:0;min-height:100svh;display:flex;align-items:center}
.sc-intro .sc-pin .lede{width:100%;margin:0;border:0}
.sc-intro .snap{position:absolute;left:0;width:1px;height:1px;scroll-snap-align:start}
.sc-intro .intro .ch{transition:opacity .45s ease,color .45s ease}
.sc-intro .intro .ch.next{opacity:.1}
.sc-intro .intro .ch.now{color:var(--ink)}
.sc-intro .intro .ch.past{opacity:.38}
.sc-full{min-height:100svh;display:flex;flex-direction:column;justify-content:center;scroll-snap-align:start}
.jf{scroll-snap-align:end}
"""
MILD_JS = r"""
ready(()=>{
  const hero=document.querySelector('.hero'),lede=hero.querySelector('.lede'),intro=$$('intro');
  hero.classList.add('sc-head');
  const s2=document.createElement('section');s2.className='sc-intro';s2.innerHTML='<div class="sc-pin"></div>';hero.after(s2);s2.firstChild.appendChild(lede);
  let chunks=[],spans=[];
  const build=()=>{intro.innerHTML='<p></p>';const box=intro.firstChild;chunks=lineChunks(INTRO,box,2);
    /* keep the two paragraphs: chunks are rebuilt into their paragraphs with each chunk as its own span */
    const per=INTRO.map(t=>lineChunks([t],box,2));intro.innerHTML=per.map(cs=>`<p>${cs.map(c=>`<span class="ch">${escH(c)} </span>`).join('')}</p>`).join('');
    spans=[...intro.querySelectorAll('.ch')];
    const step=55;s2.style.height=`calc(100svh + ${spans.length*step}vh)`;
    s2.querySelectorAll('.snap').forEach(n=>n.remove());spans.forEach((_,i)=>s2.insertAdjacentHTML('beforeend',`<i class="snap" style="top:${i*step}vh"></i>`));tick()};
  const tick=()=>{const r=s2.getBoundingClientRect(),p=clamp(-r.top/Math.max(1,r.height-innerHeight),0,1),k=Math.min(spans.length-1,Math.floor(p*spans.length*.999+.0001));
    spans.forEach((s,i)=>{s.className='ch '+(still?'now':i<k?'past':i===k?'now':'next')})};
  build();addEventListener('scroll',tick,{passive:true});let rw=innerWidth;addEventListener('resize',()=>{if(innerWidth!==rw){rw=innerWidth;build()}});
  const secs=[...document.querySelectorAll('main.wrap>section')].filter(s=>s!==hero&&s!==s2);secs.forEach(s=>s.classList.add('sc-full'));
  reveal([...secs.map(s=>s.querySelector('.sh')),$$('list'),document.querySelector('.opengrid')].filter(Boolean));
});
"""

# ---------------------------------------------------------------- middle
# Stacked scenes: each scene is a full-screen sheet of paper that slides up over the last one,
# which sinks back and dims. The body copy plays as captions, two lines at a time.
MIDDLE_CSS = """
main.wrap{display:none}
.stk{position:relative}
.pn{position:sticky;top:0;min-height:100svh;background:#fbfbf9 url('assets/paper.jpg') repeat 0 0/627px 627px fixed;box-shadow:0 -24px 60px rgba(30,25,15,.10);display:flex;flex-direction:column}
.pn:first-child{box-shadow:none}
.pn>.wrap{flex:1;display:flex;flex-direction:column;justify-content:center;width:100%;box-sizing:border-box;transform-origin:50% 0;will-change:transform,opacity}
.pn .hero{padding:0}
.pn-spacer{height:0}
.cap-stage{position:relative;min-height:60svh;display:flex;align-items:center}
.cap{position:absolute;left:0;right:0;margin:0;font-size:clamp(26px,calc(3.3*var(--vw)),48px);line-height:1.22;letter-spacing:-.02em;max-width:24em;color:var(--ink);
  opacity:0;transform:translateY(40px);transition:opacity .55s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
.cap.now{opacity:1;transform:none}
.cap.past{opacity:0;transform:translateY(-40px)}
.cap.cap-meas{visibility:hidden;opacity:0}
.cap-count{font:500 11px/1 'IS',system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--mid);margin-top:28px}
.cap-bar{height:2px;background:var(--light);margin-top:12px;max-width:24em;position:relative;overflow:hidden}
.cap-bar i{position:absolute;left:0;top:0;bottom:0;background:var(--ink);transition:width .4s ease}
"""
MIDDLE_JS = r"""
ready(()=>{
  const main=document.querySelector('main.wrap'),hero=main.querySelector('.hero'),secs=[...main.children].filter(s=>s.tagName==='SECTION'&&s!==hero);
  const stk=document.createElement('div');stk.className='stk';main.after(stk);
  const panel=nodes=>{const p=document.createElement('section');p.className='pn';const w=document.createElement('div');w.className='wrap';nodes.forEach(n=>w.appendChild(n));p.appendChild(w);stk.appendChild(p);return p};
  const title=hero.querySelector('h1').parentElement;
  const heroWrap=document.createElement('div');heroWrap.className='hero';heroWrap.appendChild(title);
  const p1=panel([heroWrap]);
  const capBox=document.createElement('div');capBox.innerHTML='<div class="cap-stage"><p class="cap cap-meas" aria-hidden="true"></p></div><div class="cap-count"></div><div class="cap-bar"><i></i></div>';
  const p2=panel([capBox]);const spacer=document.createElement('div');spacer.className='pn-spacer';stk.appendChild(spacer);
  const rest=secs.map(s=>panel([s]));
  const panels=[...stk.querySelectorAll('.pn')];panels.forEach((p,i)=>p.style.zIndex=i+1);
  const stage=capBox.querySelector('.cap-stage'),meas=stage.querySelector('.cap-meas');let caps=[];
  const build=()=>{stage.querySelectorAll('.cap:not(.cap-meas)').forEach(n=>n.remove());const chunks=lineChunks(INTRO,meas,2);
    caps=chunks.map(t=>{const p=document.createElement('p');p.className='cap';p.textContent=t;stage.appendChild(p);return p});
    stage.style.minHeight=Math.max(...caps.map(c=>c.offsetHeight),200)+'px';spacer.style.height=(caps.length*55)+'vh';fitTops();tick()};
  const fitTops=()=>panels.forEach(p=>{p.style.top=Math.min(0,innerHeight-p.offsetHeight)+'px'});
  const tick=()=>{
    /* captions: progress through the spacer that sits under the pinned caption sheet */
    const r=spacer.getBoundingClientRect(),p=clamp((innerHeight-r.top)/Math.max(1,r.height),0,1),n=caps.length,k=Math.min(n-1,Math.floor(p*n*.999));
    caps.forEach((c,i)=>c.className='cap '+(still||i===k?'now':i<k?'past':''));
    capBox.querySelector('.cap-count').textContent=`${String(k+1).padStart(2,'0')} / ${String(n).padStart(2,'0')}`;capBox.querySelector('.cap-bar i').style.width=((k+1)/n*100)+'%';
    /* the sheet underneath sinks back and dims as the next one slides over it */
    panels.forEach((pn,i)=>{const nx=panels[i+1],w=pn.firstChild;if(!nx||still){w.style.transform='';w.style.opacity='';return}
      const t=clamp(1-nx.getBoundingClientRect().top/innerHeight,0,1);w.style.transform=t?`scale(${1-.06*t})`:'';w.style.opacity=t?1-.55*t:''})};
  build();addEventListener('scroll',tick,{passive:true});let rw=innerWidth;addEventListener('resize',()=>{fitTops();if(innerWidth!==rw){rw=innerWidth;build()}});
  dispatchEvent(new Event('resize'));
  reveal([...rest.map(p=>p.querySelector('.sh')),$$('list'),document.querySelector('.opengrid')].filter(Boolean));
});
"""

# ---------------------------------------------------------------- wild
# One stage: the page pins and plays like a title sequence. The headline shrinks to a masthead,
# the copy rolls through two lines at a time, then each remix takes the whole screen in its own
# font, its axes sweeping as you scroll. The stage then lets go for the originals and the footer.
WILD_CSS = """
main.wrap>section{min-height:100svh;display:flex;flex-direction:column;justify-content:center}
main.wrap>section.hero,main.wrap>section.sc-gone{display:none}
.trk{position:relative}
.stg{position:sticky;top:0;height:100svh;overflow:hidden}
.stg .ttl{position:absolute;left:var(--gut);top:50%;margin:0;font-weight:400;letter-spacing:-.055em;line-height:.9;white-space:nowrap;transform-origin:0 0;color:var(--ink);will-change:transform}
.stg .layer{position:absolute;inset:0;padding:0 var(--gut);display:flex;flex-direction:column;justify-content:center;pointer-events:none}
.stg .cap{position:absolute;left:var(--gut);right:var(--gut);margin:0;font-size:clamp(28px,calc(4.2*var(--vw)),60px);line-height:1.15;letter-spacing:-.025em;max-width:20em;color:var(--ink);opacity:0;will-change:transform,opacity}
.stg .cap.cap-meas{visibility:hidden}
.stg .slide{position:absolute;left:var(--gut);right:var(--gut);top:50%;opacity:0;will-change:transform,opacity;color:inherit;text-decoration:none}
.stg .slide.on{pointer-events:auto}
.stg .slide .no{font:500 12px/1 'IS',system-ui,sans-serif;letter-spacing:.12em;color:var(--mid)}
.stg .slide .nm{display:inline-block;line-height:.95;white-space:nowrap;margin:.12em 0 .14em -.04em}
.stg .slide .tg{font-size:clamp(18px,calc(1.8*var(--vw)),26px);color:var(--ink);max-width:30em}
.stg .slide .mt{margin-top:10px;font:500 12px/1.5 'IS',system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--mid)}
.stg .slide .go{display:inline-block;margin-top:22px;font:600 13px/1 'IS',system-ui,sans-serif;padding:11px 16px;border-radius:999px;border:2px solid var(--ink)}
.stg .hint{position:absolute;left:50%;bottom:28px;transform:translateX(-50%);font:500 11px/1 'IS',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--mid);transition:opacity .4s}
"""
WILD_JS = r"""
ready(()=>{
  const main=document.querySelector('main.wrap'),title=$$('title').textContent;
  $$('list').closest('section').classList.add('sc-gone'); /* the remix slides take the list's place */
  const trk=document.createElement('div');trk.className='trk';main.before(trk);
  trk.innerHTML=`<div class="stg"><h1 class="ttl">${escH(title)}</h1><div class="layer caps"><p class="cap cap-meas" aria-hidden="true"></p></div><div class="layer slides"></div><div class="hint">Scroll</div></div>`;
  const stg=trk.firstChild,ttl=stg.querySelector('.ttl'),capL=stg.querySelector('.caps'),meas=capL.querySelector('.cap-meas'),slL=stg.querySelector('.slides'),hint=stg.querySelector('.hint');
  /* one slide per remix, set in its own font */
  const slides=CAT.map((f,i)=>{const a=document.createElement('a');a.className='slide';a.href=`${f.slug}/index.html`;
    a.innerHTML=`<div class="no">${String(i+1).padStart(2,'0')} / ${String(CAT.length).padStart(2,'0')}</div><span class="nm" style="font-family:'cat${i}',Georgia,serif">${escH(f.name)}</span><div class="tg">${escH(f.tagline||'')}</div><div class="mt">${f.base&&f.base.name?`Original: ${escH(f.base.name)}`:''}${f.remix&&f.remix.ingredient?` · Added: ${escH(f.remix.ingredient.toLowerCase())}`:''}</div><span class="go">Open specimen →</span>`;
    slL.appendChild(a);return a});
  let caps=[],seg=[],ttlFs=0;
  const UNIT=.7; /* screen-heights of scroll per beat */
  const build=()=>{capL.querySelectorAll('.cap:not(.cap-meas)').forEach(n=>n.remove());
    caps=lineChunks(INTRO,meas,2).map(t=>{const p=document.createElement('p');p.className='cap';p.textContent=t;capL.appendChild(p);return p});
    /* fit the headline across the width, then each remix name to the same width */
    const W=stg.clientWidth-2*parseFloat(getComputedStyle(ttl).left);ttl.style.fontSize='100px';ttlFs=100*W/ttl.getBoundingClientRect().width*.995;ttl.style.fontSize=ttlFs+'px';
    slides.forEach((s,i)=>{const nm=s.querySelector('.nm');nm.style.fontSize='100px';nm.style.fontSize=Math.min(100*W/nm.getBoundingClientRect().width*.96,innerHeight*.42)+'px'});
    /* the timeline: headline beat, one beat per caption, one and a half per remix */
    seg=[{k:'ttl',u:1.2},...caps.map((c,i)=>({k:'cap',i,u:1})),...slides.map((s,i)=>({k:'sl',i,u:1.5}))];
    trk.style.height=`calc(100svh + ${seg.reduce((a,s)=>a+s.u,0)*UNIT*100}svh)`;tick()};
  const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
  const tick=()=>{const r=trk.getBoundingClientRect(),y=clamp(-r.top/(innerHeight*UNIT),0,1e9);let acc=0;
    hint.style.opacity=y>.15?0:1;
    /* headline: full width and centred, then shrinks into a masthead in the top left */
    const tp=clamp(y/seg[0].u,0,1),e=ease(tp),h=ttl.getBoundingClientRect().height/(ttl._s||1),sc=1-(1-56/Math.max(56,ttlFs))*e;
    ttl._s=sc;ttl.style.transform=`translate(0,${(-h/2)*(1-e)+(-innerHeight/2+84)*e}px) scale(${sc})`;
    seg.forEach((s,idx)=>{const lp=(y-acc)/s.u;acc+=s.u;
      if(s.k==='cap'){const c=caps[s.i],v=lp<0?0:lp<.25?lp/.25:lp<.75?1:lp<1?(1-lp)/.25:0;
        c.style.opacity=still?(lp>=0&&lp<1?1:0):v;c.style.transform=`translateY(calc(-50% + ${(lp<.5?(1-Math.min(1,lp/.25))*60:-(Math.max(0,lp-.75)/.25)*60)}px))`;c.style.top='50%'}
      if(s.k==='sl'){const el=slides[s.i],f=CAT[s.i],nm=el.querySelector('.nm');
        const v=lp<0?0:lp<.2?lp/.2:lp<.8?1:lp<1?(1-lp)/.2:0;el.style.opacity=v;el.classList.toggle('on',v>.5);
        el.style.transform=`translateY(calc(-50% + ${(lp<.5?(1-Math.min(1,lp/.2))*80:-(Math.max(0,lp-.8)/.2)*80)}px))`;
        /* the remix's axes sweep from light and clean to heavy and fully remixed across its beat */
        const q=clamp(lp,0,1);nm.style.fontVariationSettings=(f.axes||[]).map(a=>`'${a.tag}' ${(a.min+(a.tag==='wght'?Math.min(a.max,800)-a.min:a.max-a.min)*q).toFixed(1)}`).join(', ')||'normal'}})};
  build();addEventListener('scroll',tick,{passive:true});let rw=innerWidth;addEventListener('resize',()=>{if(innerWidth!==rw){rw=innerWidth;build()}else tick()});
  reveal([...[...main.children].map(s=>s.querySelector('.sh')),$$('list'),document.querySelector('.opengrid')].filter(Boolean));
});
"""


# ---------------------------------------------------------------- chosen: Stack, revised
# From the Middle (Stack) version, revised after review:
# - the copy plays one full sentence at a time, never broken mid-sentence
# - every sheet carries its own copy of the paper texture (it moves with the sheet), so they read as separate pieces of paper
# - the black footer from the specimen pages waits underneath, revealed as the originals sheet slides away
STACK_CSS = MIDDLE_CSS.replace(
  ".pn{position:sticky;top:0;min-height:100svh;background:#fbfbf9 url('assets/paper.jpg') repeat 0 0/627px 627px fixed;",
  ".pn{position:sticky;top:0;min-height:100svh;background:#fbfbf9 url('assets/paper.jpg') repeat var(--px,0) var(--py,0)/627px 627px;") + """
.pn::after{content:'';position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 115% 100% at 50% 45%,transparent 60%,rgba(58,50,38,.035) 82%,rgba(40,33,24,.07) 100%)}
.pn>.wrap{position:relative;z-index:1}
.stk{z-index:2;background:transparent}
.stk .pn{box-shadow:0 -14px 36px rgba(30,25,15,.06)}
.stk .pn:first-child{box-shadow:none}
.stk .pn:last-child{box-shadow:0 -14px 36px rgba(30,25,15,.06),0 20px 44px rgba(0,0,0,.22)}
body .jf,body .jf.rp-clip{position:sticky;bottom:0;z-index:0;margin-top:0}
.cap{max-width:22em}

.pn.pn-color{background-color:var(--bg);background-blend-mode:multiply}  /* the hero's own paper texture, multiplied into the colour */
.fx{display:flex;flex-direction:column;justify-content:center;min-height:calc(100svh - 120px);color:#1d1d1f;text-decoration:none;padding:72px 0 48px}
.fx-top{display:flex;justify-content:space-between;font:500 12px/1 'IS',system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;border-top:1px solid #1d1d1f;padding-top:14px}
.fx-nm{white-space:nowrap;width:max-content;line-height:1;margin:auto 0 .12em -.03em}
.fx-info{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 40px;margin-bottom:auto}
.fx-t{margin:0;font-size:clamp(20px,calc(2*var(--vw)),30px);line-height:1.25;letter-spacing:-.01em;max-width:22em;flex:1 1 360px}
.fx-m{margin:0;font-size:14px;line-height:1.5;opacity:.75;flex:1 1 260px}
.fx-go{font:600 13px/1 'IS',system-ui,sans-serif;padding:12px 18px;border-radius:999px;border:2px solid #1d1d1f;transition:background .25s,color .25s}
.fx:hover .fx-go{background:#1d1d1f;color:var(--bg,#fff)}
.fx.sc-reveal>*{transition-delay:0s}
"""
STACK_JS = MIDDLE_JS.replace(
  "const chunks=lineChunks(INTRO,meas,2);",
  "/* one sentence per caption */const chunks=INTRO.flatMap(t=>t.match(/[^.!?]+[.!?]+[\"”’]?(\\s+|$)|[^.!?]+$/g)||[t]).map(x=>x.trim()).filter(Boolean);").replace(
  "const panels=[...stk.querySelectorAll('.pn')];panels.forEach((p,i)=>p.style.zIndex=i+1);",
  "const panels=[...stk.querySelectorAll('.pn')];panels.forEach((p,i)=>{p.style.zIndex=i+1;p.style.setProperty('--px',(i*211)%627+'px');p.style.setProperty('--py',(i*367)%627+'px')});").replace(
  "const rest=secs.map(s=>panel([s]));",
  """/* each remix gets its own sheet, in its own colour */
  const listSec=$$('list').closest('section'),COLORS=['#ffe500','#ff48b0','#15a85b','#ff7a3d','#7aa7ff'];
  const fontPanels=[...$$('list').children].map((li,i)=>{const a=li.querySelector('a'),nm=li.querySelector('.nm'),t=li.querySelector('.info .t'),m=li.querySelector('.info .m');
    const d=document.createElement('a');d.className='fx';d.href=a.getAttribute('href');
    d.innerHTML=`<div class="fx-top"><span>The remixes</span><span>${String(i+1).padStart(2,'0')} / ${String($$('list').children.length).padStart(2,'0')}</span></div>
      <div class="fx-nm" style="${nm.getAttribute('style')}">${nm.innerHTML}</div>
      <div class="fx-info"><p class="fx-t">${t?t.innerHTML:''}</p><p class="fx-m">${m?m.innerHTML:''}</p><span class="fx-go">Open specimen →</span></div>`;
    const p=panel([d]);p.classList.add('pn-color');p.style.setProperty('--bg',COLORS[i%COLORS.length]);return p});
  const rest=[...fontPanels,...secs.filter(s=>s!==listSec).map(s=>panel([s]))];
  const fitNames=()=>stk.querySelectorAll('.fx-nm').forEach(n=>{n.style.fontSize='100px';const w=n.parentElement.clientWidth;n.style.fontSize=Math.min(100*w/n.getBoundingClientRect().width*.98,innerHeight*.34)+'px'});
  /* the remix fonts load lazily: refit the names once each one arrives */
  document.fonts.addEventListener('loadingdone',()=>fitTops());Promise.all([...stk.querySelectorAll('.fx-nm')].map(n=>document.fonts.load(`100px ${getComputedStyle(n).fontFamily}`,n.textContent).catch(()=>{}))).then(()=>fitTops());""").replace(
  "const fitTops=()=>panels.forEach(",
  "const fitTops=()=>{fitNames();return panels.forEach(").replace(
  "p.style.top=Math.min(0,innerHeight-p.offsetHeight)+'px'});",
  "p.style.top=Math.min(0,innerHeight-p.offsetHeight)+'px'})};").replace(
  "reveal([...rest.map(p=>p.querySelector('.sh')),$$('list'),document.querySelector('.opengrid')].filter(Boolean));",
  "reveal([...rest.map(p=>p.querySelector('.sh')),...fontPanels.map(p=>p.querySelector('.fx')),document.querySelector('.opengrid')].filter(Boolean));").replace("w.style.transform=t?`scale(${1-.06*t})`:'';w.style.opacity=t?1-.55*t:''","w.style.transform=t?`scale(${1-.035*t})`:'';w.style.opacity=t?1-.28*t:''")

LABEL = {'mild': 'Mild', 'middle': 'Middle', 'wild': 'Wild', 'chosen': 'Chosen: Stack'}
PARTS = {'mild': (MILD_CSS, MILD_JS), 'middle': (MIDDLE_CSS, MIDDLE_JS), 'wild': (WILD_CSS, WILD_JS), 'chosen': (STACK_CSS, STACK_JS)}

for mode, (css, js) in PARTS.items():
    s = home.replace('<head>', '<head>\n<base href="../../../">', 1)
    if mode == 'chosen':
        assert "paper:'page'" in s
        s = s.replace("paper:'page'", "paper:'sections'", 1)  # black footer, as on the specimen pages
    s = s.replace('</head>', f'<style>{SHARED_CSS}{css}</style>\n</head>', 1)
    i = s.index('<body'); i = s.index('>', i) + 1
    s = s[:i] + f'\n<a class="sc-back" href="explorations/index.html">&larr; Explorations</a><span class="sc-tag">Brief 06 &middot; {LABEL[mode]}</span>' + s[i:]
    k = s.rindex('</body>')
    s = s[:k] + f'<script>(()=>{{{SHARED_JS}{js}}})();</script>\n' + s[k:]
    s = re.sub(r'<title>[^<]*</title>', f'<title>Brief 06 · {LABEL[mode]} · Type-Remix</title>', s, count=1)
    out = os.path.join(ROOT, 'explorations', 'home', f'brief-06-{mode}')
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w').write(s)
    print('wrote', os.path.relpath(out, ROOT))
