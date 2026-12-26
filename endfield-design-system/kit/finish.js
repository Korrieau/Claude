/* Finish: the page is staged in depth. far (graded, out of focus) > print (words, colour blocks multiplied) > subject (sharp) > glass (type) > near (smeared).
   Recipes run in src/finish.py and are cached by content. */
const fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto'),R=path.join(__dirname,'..'),C=path.join(R,'local','cache');fs.mkdirSync(C,{recursive:true});
const run=(op,src,w,h,o={})=>{const s=src&&(path.isAbsolute(src)?src:path.join(R,src)),j={op,w:Math.round(w),h:Math.round(h),...o,...(s?{src:s}:{})},v=crypto.createHash('md5').update(JSON.stringify(j)+fs.statSync(R+'/src/finish.py').mtimeMs+(s?fs.statSync(s).size:'')).digest('hex').slice(0,14),out=path.join(C,v+(op==='grade'?'.jpg':'.png'));if(!fs.existsSync(out))cp.execFileSync('python3',[R+'/src/finish.py'],{input:JSON.stringify({...j,out}),maxBuffer:1<<26});return`data:image/${op==='grade'?'jpeg':'png'};base64,`+fs.readFileSync(out).toString('base64')};
module.exports=k=>{if(!k.d){require('./core.js')(k);require('./depth.js')(k)}const{S,art,tex,rect,poly,d}=k,T=d.T,f={k,run},sf=require('./surface.js')(k);f.sf=sf;let id=0;
 /* 'dune@.3,.6,2' = photo name, horizontal and vertical focus, zoom */
 /* soft: feather straight photo edges */
 f.soft=(a='7%',b='93%')=>`mask-image:linear-gradient(90deg,transparent,#000 ${a} ${b},transparent)`;
 const PH=path.join(R,'examples','photos');f.ph=q=>{if(!q)return['',{}];const[n,v]=String(q).split('@'),[fx,fy,zoom]=(v||'').split(',').map(z=>z===''||z==null?undefined:+z),o={};if(fx!=null)o.fx=fx;if(fy!=null)o.fy=fy;if(zoom)o.zoom=zoom;return[/[/.]/.test(n)?n:[n+'.webp',n+'.jpg'].map(z=>path.join(PH,z)).find(z=>fs.existsSync(z))||(()=>{throw Error('no photo '+n)})(),o]};
 f.img=(op,q,x,y,w,h,o={},st='')=>{const[src,v]=f.ph(q),z=w<420?2:1;return art(x,y,w,h,`background:url(${run(op,src,w*z,h*z,{...o,...v})}) 0 0/100% 100%;${st}`)};
 f.sh=(a=.55,b=20)=>`text-shadow:0 4px ${b}px rgba(0,0,0,${a})`;
 /* type: one line, two weights. *stars* mark the heavy half */
 f.type=(x,y,t,s,o={})=>k.title(t,{y,s,lh:s*1.3,w:o.w||500,c:o.c||'#fff',ls:-.045,a:o.a,st:(o.st||'')+(o.flat?'':';'+f.sh(o.sh??.5,s*.28))}).replace(/left:96px/,`left:${x}px`).replace(/right:1824px/,`right:${1920-x}px`);
 f.line=(x,y,t,s,o={})=>k.body(x,y,t,{s,lh:o.lh||s*1.4,w:o.w||400,c:o.c||'#fff',ls:-.02,a:o.a,st:o.flat?'':f.sh(.5,14)});
 /* glass plate: the place shows through; a word is punched out of its upper edge; the lower band is denser and runs on */
 f.glass=(x,y,w,h,o={})=>{const i='gl'+(++id),c=o.c||'#161617',t=h*.52;return art(x,y,w,h,`box-shadow:0 18px 60px #0005`)+S(x,y,w+(o.run||0),h,`<defs><mask id=${i}><rect width=${w} height=${t+1} fill="#fff"/>${o.word&&h>120?T(w*(o.wx??.05),h*.115,o.word,h*.62,{w:900,f:'#000'}):''}</mask><linearGradient id=${i}g><stop stop-color="${c}" stop-opacity=.94 /><stop offset=1 stop-color="${c}" stop-opacity=.80 /></linearGradient><linearGradient id=${i}r><stop stop-color="${c}" stop-opacity=.72 /><stop offset=1 stop-color="${c}" stop-opacity=0 /></linearGradient></defs><rect width=${w} height=${t+1} fill="url(#${i}g)" mask="url(#${i})"/>${o.run?`<rect x=${w} y=${t+h*.07} width=${o.run} height=${h*.41} fill="url(#${i}r)"/>`:''}`)
  +rect(x,y+t,w,h-t,null,{g:[[0,c,96],[100,c,84]],ga:0,n:'GLASS'})+sf.dark(x,y,w,h,{pat:o.pat,sd:Math.round(x+y)%50+3,sign:o.sign,strip:o.strip??(o.word&&h>120?0:1),floor:o.floor,code:o.code})};
 /* overline: letters taller than their bar, so they stand out of it on both sides */
 f.over=(x,y,t,s,c,o={})=>{const w=o.w||k.len(t,s)+s*1.2;return rect(x,o.open?y+s*.36:y-s*.04,w,o.open?s*.74:s*1.5,null,{g:[[0,c],[72,c],[100,c,o.end??100]],ga:0,n:'OVERLINE'})+f.line(x+s*.5,y,t,s,{c:o.c||'#fff',w:600,flat:o.flat})};
 /* date line: heavy only where the eye must land */
 f.when=(x,y,a,t,s,c,o={})=>{const wa=k.len(a,s)+s*1.1,wb=o.w||k.len(t.replace(/\*/g,''),s*1.12)+s*1.6;return rect(x,y,wa,s*1.75,c,{n:'WHEN'})+rect(x+wa,y,wb,s*1.75,null,{g:[[0,o.f||'#0c0c0d',88],[70,o.f||'#0c0c0d',70],[100,o.f||'#0c0c0d',0]],ga:0,n:'WHEN VALUE'})+art(x,y,wa,s*1.75,`background:radial-gradient(#0003 1.4px,transparent 1.6px) 0 0/6px 6px;mask-image:linear-gradient(90deg,#000,transparent 60%)`)+k.cap(x+wa/2,y+s*.16,a,{a:'c',s,lh:s*1.4,w:600,c:o.ca||'#fff'})+f.line(x+wa+s*.6,y+s*.08,t,s*1.12,{c:o.cb||'#fff',w:400,flat:1})};
 /* giant print word with a soft tone change and a fine screen */
 f.word=(x,base,t,z,a,b,o={})=>d.word(x,base,t,z,{fill:o.fill||'dots',c:a,c2:b,dot:o.dot||'#ffffff40',v:o.v,w:o.w||t.length*z*.74,st:o.st});
 f.mul=(x,y,w,h,c,m='multiply')=>art(x,y,w,h,`background:${c};mix-blend-mode:${m}`);
 f.fine=(c='#000',op=.05)=>art(0,0,1920,1080,`background:repeating-linear-gradient(135deg,${c} 0 1.3px,transparent 1.3px 4.6px);opacity:${op}`);
 return f};
