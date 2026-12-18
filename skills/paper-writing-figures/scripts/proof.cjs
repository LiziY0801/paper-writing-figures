'use strict';
// Called by proof.py on renderer output. No user scripts or remote assets.
const fs = require('fs');
const path = require('path');
const stem = path.join(process.argv[2], 'figure');

async function proof() {
  let chromium;
  try { ({chromium} = require('playwright')); }
  catch {
    const bundled = path.join(require('os').homedir(), '.cache', 'codex-runtimes',
      'codex-primary-runtime','dependencies','node','node_modules','playwright');
    try { ({chromium} = require(bundled)); }
    catch { throw Error('Proofs need Node Playwright and Chromium. Install playwright beside the skill, or set NODE_PATH.'); }
  }
  const local = process.env.CHROME_PATH || [
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/chromium', '/usr/bin/google-chrome'
  ].find(x=>fs.existsSync(x));
  const browser = await chromium.launch({headless:true,...(local?{executablePath:local}:{})});
  try {
    const page = await browser.newPage({deviceScaleFactor:3});
    await page.route('**/*',route=>route.abort());
    const xml = fs.readFileSync(stem+'.svg','utf8');
    const svg = xml.slice(xml.indexOf('<svg'));
    const opening = svg.slice(0,svg.indexOf('>'));
    const size = key => Number(opening.match(new RegExp(' '+key+'="([0-9.]+)pt"'))?.[1]);
    const sw=size('width'), sh=size('height'), w=process.argv[3]?Number(process.argv[3]):sw, h=sh*w/sw;
    if(!(w>0&&h>0&&w<=1500&&h<=2000))throw Error('Expected a figure size in PDF points.');
    await page.setViewportSize({width:Math.ceil(w*4/3),height:Math.ceil(h*4/3)});
    await page.setContent(`<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
    <style>@page{size:${w}pt ${h}pt;margin:0}body{padding:0;margin:0;background:white}svg{display:block;width:${w}pt;height:${h}pt}*{-webkit-print-color-adjust:exact}</style>${svg}`);
    const report=await page.evaluate(async()=>{
      await document.fonts.ready;
      const root=document.querySelector('svg'), bounds=root.getBoundingClientRect();
      const warnings=[], lum=v=>v.map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4)
         .reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
      const color=style=>style.startsWith('rgb(')?style.match(/[0-9.]+/g).slice(0,3).map(Number):null;
      const text=[],marks=[];
      let order=0;
      for(const el of root.querySelectorAll('rect,circle,ellipse,text,polygon,polyline,line,path')){
        if(el.closest('defs,clipPath,mask,marker,symbol'))continue;
        const b=el.getBoundingClientRect(),css=getComputedStyle(el);
        if(css.display==='none'||css.visibility==='hidden'||!+css.opacity||(!b.width&&!b.height))continue;
        const fg=color(css.fill),scale=el.getScreenCTM(),factor=Math.hypot(scale.c,scale.d);
        order++;
        if(el.tagName!=='text'){
          const stroke=css.stroke!=='none'&&+css.strokeOpacity>0 ? parseFloat(css.strokeWidth)*factor : 0;
          const fill=css.fill!=='none'&&+css.fillOpacity>0&&el.tagName!=='line';
          if(!stroke&&!fill)continue;
          const name=el.id||el.closest('g[id]')?.id||el.localName;
          const box={l:b.left-stroke/2,r:b.right+stroke/2,t:b.top-stroke/2,d:b.bottom+stroke/2};
          // Skip subpixel joins and deliberately clipped paths in this bounds test.
          if(!css.clipPath.startsWith('url(')&&
            Math.max(bounds.left-box.l,box.r-bounds.right,bounds.top-box.t,box.d-bounds.bottom)>.95)
            warnings.push({type:'mark-bounds',mark:name});
          marks.push({el,order,fill,fg,stroke,name,box,inv:scale.inverse()});
          continue;
        }
        const size=parseFloat(css.fontSize)*factor*.75;
        const halo=css.paintOrder.startsWith('stroke')&&css.stroke==='rgb(255, 255, 255)'&&
          +css.strokeOpacity===1&&parseFloat(css.strokeWidth)*factor>=1;
        const title=el.textContent.trim().replace(/\s+/g,' '), item={b,title,size,fg,order,halo};
        if(size<6.98)warnings.push({type:'small-type',title,pt:+size.toFixed(2)});
        if(b.left<bounds.left-.5||b.top<bounds.top-.5||b.right>bounds.right+.5||b.bottom>bounds.bottom+.5)
          warnings.push({type:'text-bounds',title});
        for(const other of text){
          const a=other.b,dx=Math.min(a.right,b.right)-Math.max(a.left,b.left),dy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
          if(dx>.7 && dy>1.6)warnings.push({type:'text-overlap',labels:[other.title,title],pt:[dx,dy].map(x=>+(x*.75).toFixed(2))});
        }
        text.push(item);
      }
      // Scan the inner text band, including the ends of the label. A centre-only
      // test misses column spills. Test the visible shape, not its bounding box:
      // axes can have zero width, bars can be wide strokes and arrows can be curves.
      for(const {b,title,fg,order,halo} of text){
        const x=(b.left+b.right)/2,y=(b.top+b.bottom)/2;
        const dx=Math.min(.6,b.width*.08),dy=b.height*.20;
        const l=b.left+dx,r=b.right-dx,t=b.top+dy,d=b.bottom-dy;
        let bg=[255,255,255];
        // A solid enclosing node hides previously painted lines.
        for(let index=marks.length-1;index>=0;index--){
          const m=marks[index];
          const {el,box,inv}=m;
          const left=Math.max(l,box.l),right=Math.min(r,box.r),
            top=Math.max(t,box.t),bottom=Math.min(d,box.d);
          if(right<=left||bottom<=top)continue;
          const point=(a,b)=>new DOMPoint(a,b).matrixTransform(inv);
          const inside=(a,b)=>el.isPointInFill(point(a,b));
          const under=m.order<order;
          // White halos protect value labels against thin dashed grid lines only.
          if(under&&halo&&!m.fill&&m.stroke<=1&&getComputedStyle(el).strokeDasharray!=='none')continue;
          // Labels inside filled nodes, heat-map cells and opaque callouts are intentional.
          if(under && m.fill && inside(x,y)){
            if(m.fg)bg=m.fg;
            if(inside(l,t)&&inside(r,t)&&inside(l,d)&&inside(r,d)){
              if(+getComputedStyle(el).fillOpacity===1&&m.fg)break;
              continue;
            }
          }
          const nx=Math.max(1,Math.ceil((right-left)/.34)),ny=Math.max(1,Math.ceil((bottom-top)/.34));
          let hits=0;
          scan:for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
            const p=point(left+(i+.5)*(right-left)/nx,top+(j+.5)*(bottom-top)/ny);
            if((m.fill&&el.isPointInFill(p))||(m.stroke&&el.isPointInStroke(p))){
              if(++hits===3)break scan;
            }
          }
          if(hits>=3)warnings.push({type:'text-mark-overlap',title,mark:m.name,shape:el.localName});
        }
        if(fg){
          const a=lum(fg),v=lum(bg),ratio=(Math.max(a,v)+.05)/(Math.min(a,v)+.05);
          if(ratio<4.45)warnings.push({type:'check-contrast',title,ratio:+ratio.toFixed(2)});
        }
      }
      if(!text.length)warnings.push({type:'no-live-text'});
      return {text_count:text.length,min_pt:text.length?+Math.min(...text.map(x=>x.size)).toFixed(2):null,warnings};
    });
    await page.pdf({path:stem+'.pdf',printBackground:true,preferCSSPageSize:true,tagged:false});
    for(const variant of ['','.gray']){
      if(variant)await page.addStyleTag({content:'svg{filter:grayscale(1)}'});
      await page.screenshot({path:stem+variant+'.png',clip:{x:0,y:0,width:w*4/3,height:h*4/3}});
    }
    fs.writeFileSync(stem+'.qa.json',JSON.stringify({source_width_pt:sw,width_pt:w,height_pt:h,...report},null,2)+'\n');
  } finally { await browser.close(); }
}
proof().catch(error=>{console.error(error.message);process.exitCode=1});
