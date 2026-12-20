// Builds the THE DOTX world-map image: a dotted, glowing world map on deep blue, with
// straight text above and the web address under the light line.
// Usage: node build.js <out.png> [width]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const D = __dirname;
const read = p => fs.readFileSync(path.join(D, 'node_modules', p), 'utf8');
const font = fs.readFileSync(path.join(D, 'node_modules/@fontsource/montserrat/files/montserrat-latin-700-normal.woff2')).toString('base64');
const out = process.argv[2] || path.join(D, 'thedotx-world-map.png');
const W = parseInt(process.argv[3] || '2400', 10), H = Math.round(W * 294 / 406);

// Major cities: [longitude, latitude, weight]. Lights gather where people do.
const CITIES = [
  // North America
  [-74.0,40.7,1.0],[-77.0,38.9,.7],[-71.1,42.4,.6],[-75.2,39.9,.6],[-87.6,41.9,.9],[-83.0,42.3,.6],[-79.4,43.7,.7],[-73.6,45.5,.6],
  [-84.4,33.7,.7],[-80.2,25.8,.7],[-81.4,28.5,.5],[-90.1,29.9,.4],[-95.4,29.8,.8],[-96.8,32.8,.8],[-97.7,30.3,.5],[-98.5,29.4,.4],
  [-104.9,39.7,.5],[-112.1,33.4,.6],[-115.1,36.2,.5],[-118.2,34.1,1.0],[-117.2,32.7,.6],[-122.4,37.8,.8],[-121.5,38.6,.5],[-122.3,47.6,.6],
  [-123.1,49.3,.5],[-93.3,44.9,.5],[-90.2,38.6,.4],[-86.2,39.8,.4],[-81.7,41.5,.4],[-80.0,40.4,.4],[-114.1,51.0,.3],[-113.5,53.5,.3],
  [-99.1,19.4,1.0],[-103.3,20.7,.6],[-100.3,25.7,.6],[-82.4,23.1,.4],[-69.9,18.5,.4],[-66.1,18.4,.3],[-90.5,14.6,.4],[-84.1,9.9,.3],[-79.5,9.0,.3],
  // South America
  [-74.1,4.7,.7],[-75.6,6.2,.4],[-66.9,10.5,.5],[-78.5,-0.2,.4],[-79.9,-2.2,.4],[-77.0,-12.0,.7],[-68.1,-16.5,.3],[-70.7,-33.4,.6],
  [-58.4,-34.6,.9],[-56.2,-34.9,.4],[-46.6,-23.5,1.0],[-43.2,-22.9,.9],[-43.9,-19.9,.5],[-47.9,-15.8,.4],[-38.5,-12.9,.5],[-34.9,-8.0,.5],
  [-38.5,-3.7,.4],[-51.2,-30.0,.4],[-49.3,-25.4,.4],[-60.0,-3.1,.3],[-57.6,-25.3,.3],
  // Europe
  [-0.1,51.5,1.0],[-2.2,53.5,.5],[-1.9,52.5,.5],[-3.2,55.9,.4],[-6.3,53.3,.4],[2.3,48.9,1.0],[4.4,50.8,.6],[4.9,52.4,.7],[6.9,51.0,.7],
  [8.7,50.1,.6],[13.4,52.5,.8],[10.0,53.6,.5],[11.6,48.1,.6],[9.2,48.8,.4],[16.4,48.2,.6],[14.4,50.1,.5],[19.0,47.5,.5],[21.0,52.2,.6],
  [8.5,47.4,.5],[9.2,45.5,.8],[12.5,41.9,.8],[14.3,40.9,.5],[7.7,45.1,.4],[-3.7,40.4,.8],[2.2,41.4,.7],[-9.1,38.7,.5],[-0.4,39.5,.4],
  [23.7,38.0,.5],[28.9,41.0,1.0],[32.9,39.9,.5],[26.1,44.4,.5],[23.3,42.7,.4],[20.5,44.8,.4],[12.6,55.7,.5],[18.1,59.3,.5],[10.8,59.9,.4],
  [24.9,60.2,.4],[30.3,59.9,.7],[37.6,55.8,1.0],[30.5,50.5,.6],[27.6,53.9,.4],[44.0,56.3,.3],[49.1,55.8,.3],[60.6,56.8,.4],[82.9,55.0,.4],
  // Middle East & Africa
  [31.2,30.0,1.0],[29.9,31.2,.5],[35.2,31.8,.5],[34.8,32.1,.5],[35.5,33.9,.4],[36.3,33.5,.4],[44.4,33.3,.6],[51.4,35.7,.8],[46.7,24.7,.6],
  [39.2,21.5,.5],[55.3,25.3,.7],[54.4,24.5,.4],[51.5,25.3,.4],[47.9,29.4,.4],[58.4,23.6,.3],[-7.6,33.6,.5],[3.1,36.8,.5],[10.2,36.8,.4],[13.2,32.9,.4],
  [3.4,6.5,1.0],[7.5,9.1,.4],[8.5,12.0,.4],[-0.2,5.6,.5],[-4.0,5.3,.5],[-17.4,14.7,.4],[-13.2,8.5,.2],[38.7,9.0,.6],[36.8,-1.3,.6],
  [39.3,-6.8,.5],[32.6,0.3,.4],[30.1,-1.9,.3],[15.3,-4.3,.6],[13.2,-8.8,.5],[28.3,-15.4,.3],[31.0,-17.8,.3],[28.0,-26.2,.8],[18.4,-33.9,.6],
  [31.0,-29.9,.5],[32.6,-25.9,.3],[47.5,-18.9,.3],[32.5,15.6,.5],
  // South & Central Asia
  [77.2,28.6,1.0],[72.9,19.1,1.0],[77.6,13.0,.8],[80.3,13.1,.7],[78.5,17.4,.7],[88.4,22.6,.8],[72.6,23.0,.6],[73.9,18.5,.5],[75.8,26.9,.4],
  [80.9,26.8,.5],[85.1,25.6,.4],[76.3,10.0,.4],[67.0,24.9,.8],[74.3,31.5,.7],[73.1,33.7,.4],[90.4,23.8,.9],[85.3,27.7,.4],[79.9,6.9,.4],
  [69.2,41.3,.4],[76.9,43.2,.4],[69.2,34.5,.4],
  // East & Southeast Asia
  [116.4,39.9,1.0],[117.2,39.1,.6],[121.5,31.2,1.0],[120.2,30.3,.6],[118.8,32.1,.6],[114.3,30.6,.7],[113.3,23.1,.9],[114.1,22.5,.9],[114.2,22.3,.7],
  [104.1,30.7,.7],[106.5,29.6,.7],[108.9,34.3,.6],[113.7,34.8,.5],[117.0,36.7,.5],[120.4,36.1,.5],[123.4,41.8,.5],[126.6,45.8,.4],[125.3,43.9,.4],
  [102.7,25.0,.4],[87.6,43.8,.3],[121.6,25.0,.7],[127.0,37.6,1.0],[129.1,35.2,.5],[125.8,39.0,.4],[139.7,35.7,1.0],[135.5,34.7,.8],[136.9,35.2,.6],
  [130.4,33.6,.5],[141.4,43.1,.4],[106.9,47.9,.3],[100.5,13.8,.8],[105.8,21.0,.6],[106.7,10.8,.7],[104.9,11.6,.4],[96.2,16.8,.5],[101.7,3.1,.7],
  [103.8,1.4,.8],[106.8,-6.2,1.0],[112.8,-7.3,.6],[107.6,-6.9,.5],[98.7,3.6,.4],[115.2,-8.7,.3],[121.0,14.6,.9],[123.9,10.3,.4],[125.6,7.1,.3],
  // Oceania
  [151.2,-33.9,.8],[144.9,-37.8,.8],[153.0,-27.5,.6],[115.9,-31.9,.5],[138.6,-34.9,.4],[149.1,-35.3,.3],[174.8,-36.8,.5],[174.8,-41.3,.3],[172.6,-43.5,.3],
];

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:"Montserrat";font-weight:700;src:url(data:font/woff2;base64,${font}) format("woff2")}
html,body{margin:0;background:#020817}canvas{display:block}
</style></head><body><canvas id="c" width="${W}" height="${H}"></canvas>
<script>${read('d3-array/dist/d3-array.min.js')}</script>
<script>${read('d3-geo/dist/d3-geo.min.js')}</script>
<script>${read('topojson-client/dist/topojson-client.min.js')}</script>
<script>
const W=${W}, H=${H}, world=${read('world-atlas/land-50m.json')}, CITIES=${JSON.stringify(CITIES)};
const LINE1="THE DOTX", LINE2="THE DOT COM EXPERIENCE \\u2014 EXPERIENCE THE EXPERIENCE", URL="www.thedotx.com";
// small repeatable random-number generator, so every build gives the same picture
let seed=20261217; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0; return seed/4294967296;};

async function draw(){
  await document.fonts.load('700 40px Montserrat'); await document.fonts.ready;
  const c=document.getElementById('c'), g=c.getContext('2d');

  // ---- background: deep navy with a soft blue glow behind the map, darker at the edges
  let bg=g.createRadialGradient(W/2,H*0.50,0,W/2,H*0.50,W*0.72);
  bg.addColorStop(0,'#0c2f6b'); bg.addColorStop(0.35,'#08214f'); bg.addColorStop(0.7,'#041230'); bg.addColorStop(1,'#020817');
  g.fillStyle=bg; g.fillRect(0,0,W,H);

  // ---- text sizes first, because the map sits in the space the text leaves
  const fit=(txt,maxW)=>{ let fs=100; g.font='700 '+fs+'px Montserrat'; g.letterSpacing=(fs*0.045)+'px'; const w=g.measureText(txt).width; return fs*maxW/w; };
  const FS=fit(LINE2, W*0.865);                       // all three lines share this size
  const y1=H*0.093, y2=y1+FS*1.62;
  const mapT=y2+FS*1.25, mapB=H*0.805, mapL=W*0.040, mapR=W*0.960;
  const flareY=H*0.853, urlY=H*0.932;

  // ---- land, without Antarctica
  const land=topojson.feature(world, world.objects.land);
  const polys=(land.features?land.features.flatMap(f=>f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates]):
               (land.geometry.type==='MultiPolygon'?land.geometry.coordinates:[land.geometry.coordinates]))
               .filter(p=>d3.max(p[0],q=>q[1])>-60);
  const geo={type:'MultiPolygon',coordinates:polys};
  const proj=d3.geoNaturalEarth1().fitExtent([[mapL,mapT],[mapR,mapB]],geo);
  const m=document.createElement('canvas'); m.width=W; m.height=H; const mg=m.getContext('2d',{willReadFrequently:true});
  mg.fillStyle='#fff'; mg.beginPath(); d3.geoPath(proj,mg)(geo); mg.fill();
  const mask=mg.getImageData(0,0,W,H).data;
  const onLand=(x,y)=>{ x=Math.round(x); y=Math.round(y); return x>=0&&y>=0&&x<W&&y<H&&mask[(y*W+x)*4+3]>110; };

  // ---- how bright each place is: closeness to big cities
  const pts=CITIES.map(([lo,la,w])=>{const p=proj([lo,la]); return {x:p[0],y:p[1],w};});
  const S=W/128;                                       // spacing of the dot lattice
  const light=(x,y)=>{ let L=0; for(const p of pts){ const dx=x-p.x, dy=y-p.y, r=S*(1.15+1.75*p.w); L+=0.62*p.w*Math.exp(-(dx*dx+dy*dy)/(2*r*r)); } return L; };

  // ---- the dots: a diamond lattice of small rounded diamonds
  const dots=[];
  for(let j=0, y=mapT-S; y<mapB+S; j++, y+=S/2){
    for(let x=mapL-S+(j%2?S/2:0); x<mapR+S; x+=S){
      if(!onLand(x,y)) continue;
      dots.push({x,y,L:light(x,y),n:rnd()});
    }
  }
  const diamond=(x,y,r)=>{ g.beginPath(); g.moveTo(x,y-r); g.lineTo(x+r,y); g.lineTo(x,y+r); g.lineTo(x-r,y); g.closePath(); g.fill(); };
  const mix=(a,b,t)=>a.map((v,i)=>Math.round(v+(b[i]-v)*t));
  const BASE=[38,78,196], MID=[58,128,246], HOT=[120,214,255];
  for(const d of dots){
    const t=Math.min(1,d.L*0.95);
    const col=t<0.5?mix(BASE,MID,t*2):mix(MID,HOT,(t-0.5)*2);
    const a=0.40+0.28*d.n+0.32*t;
    g.fillStyle='rgba('+col.join(',')+','+Math.min(1,a).toFixed(3)+')';
    diamond(d.x,d.y,S*(0.235+0.05*d.n+0.04*t));
  }

  // ---- lights: bright points with a soft halo, more of them where it is brighter
  g.globalCompositeOperation='lighter';
  const halo=(x,y,r,a,rgb)=>{ const h=g.createRadialGradient(x,y,0,x,y,r); h.addColorStop(0,'rgba('+rgb+','+a+')'); h.addColorStop(0.35,'rgba('+rgb+','+(a*0.35)+')'); h.addColorStop(1,'rgba('+rgb+',0)'); g.fillStyle=h; g.beginPath(); g.arc(x,y,r,0,7); g.fill(); };
  for(const p of pts) halo(p.x,p.y,S*(1.6+3.2*p.w),0.045+0.075*p.w,'70,170,255');
  for(const d of dots){
    const chance=Math.min(0.62,0.012+d.L*0.30);
    if(rnd()<chance){
      const k=0.45+0.55*rnd(), r=S*(0.13+0.09*k)*(0.8+Math.min(1,d.L)*0.45);
      halo(d.x,d.y,r*4.6,0.26*k,'90,200,255');
      g.fillStyle='rgba(205,246,255,'+(0.75*k+0.2).toFixed(3)+')'; g.beginPath(); g.arc(d.x,d.y,r,0,7); g.fill();
    }
  }
  for(const p of pts){ if(p.w>=0.9){ halo(p.x,p.y,S*1.5,0.42,'150,225,255'); g.fillStyle='rgba(235,252,255,.95)'; g.beginPath(); g.arc(p.x,p.y,S*0.20,0,7); g.fill(); } }

  // ---- the light line under the map
  const streak=(cx,cy,rx,ry,stops)=>{ g.save(); g.translate(cx,cy); g.scale(1,ry/rx); const h=g.createRadialGradient(0,0,0,0,0,rx); for(const [o,cl] of stops) h.addColorStop(o,cl); g.fillStyle=h; g.beginPath(); g.arc(0,0,rx,0,7); g.fill(); g.restore(); };
  streak(W/2,flareY,W*0.30,H*0.060,[[0,'rgba(40,120,255,.22)'],[1,'rgba(40,120,255,0)']]);
  streak(W/2,flareY,W*0.19,H*0.0052,[[0,'rgba(170,225,255,.95)'],[0.35,'rgba(80,170,255,.65)'],[1,'rgba(60,150,255,0)']]);
  streak(W/2,flareY,W*0.045,H*0.013,[[0,'rgba(220,245,255,.85)'],[1,'rgba(120,200,255,0)']]);
  g.globalCompositeOperation='source-over';

  // ---- darker edges
  const v=g.createRadialGradient(W/2,H/2,W*0.36,W/2,H/2,W*0.80); v.addColorStop(0,'rgba(2,8,23,0)'); v.addColorStop(1,'rgba(2,8,23,.72)');
  g.fillStyle=v; g.fillRect(0,0,W,H);

  // ---- the three lines of text: same font, same size, straight
  g.font='700 '+FS+'px Montserrat'; g.letterSpacing=(FS*0.045)+'px'; g.textAlign='center'; g.textBaseline='alphabetic';
  g.fillStyle='#ffffff'; g.shadowColor='rgba(90,160,255,.45)'; g.shadowBlur=FS*0.5;
  const put=(t,y)=>g.fillText(t,W/2+FS*0.0225,y);       // half a letter-space right, so it looks centred
  put(LINE1,y1+FS*0.36); put(LINE2,y2+FS*0.36); put(URL,urlY+FS*0.36);
  g.shadowBlur=0;
  window.__info={FS:+FS.toFixed(1), dots:dots.length, w2:+g.measureText(LINE2).width.toFixed(0), W, H, mapT:+mapT.toFixed(0), mapB:+mapB.toFixed(0), font:document.fonts.check('700 40px Montserrat')};
  window.__done=true;
}
draw();
</script></body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await p.setContent(html);
  await p.waitForFunction('window.__done === true', null, { timeout: 120000 });
  console.log(JSON.stringify(await p.evaluate('window.__info')));
  await (await p.$('#c')).screenshot({ path: out, type: 'png' });
  await b.close();
  console.log('saved', out, Math.round(fs.statSync(out).size / 1024) + ' KB');
})();
