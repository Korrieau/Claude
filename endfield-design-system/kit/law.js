/* Laws that hold for a whole deck. They are applied on every draw call, so a slide cannot break them by accident.
   1 eight type sizes   2 one short palette per look; near colours are pulled onto it   3 one rule length under titles */
const SIZE=[20,24,28,34,44,62,92,150,210];
const PAL={
 character:['#ffffff','#fbfdfa','#eef7ea','#d5efca','#a9dc97','#8be36a','#1f8f2c','#123b1b','#0a130d','#141415','#33513a','#4c6b52','#ffe800'],
 red:['#ffffff','#fdfbfa','#ffd9da','#f0808a','#c2182b','#4a0713','#141415','#5b4f4c'],
 gold:['#ffffff','#fff6da','#ffd93b','#d99a00','#4a3300','#1c1404','#141415','#e8d6a4'],
 ui:['#ffffff','#f6f5f6','#e2e1e2','#c6c4c7','#6a696d','#444446','#2a2a2d','#1b1b1d','#111112','#ffe800','#ff6a00','#8a4bf0','#3a9af0','#f0a01c','#e5442a','#3aa94a'],
 live:['#ffffff','#f6f5f6','#e2e1e2','#6a696d','#444446','#29282b','#17171a','#ffe800','#1f5fe0','#e62b34','#141415'],
 myth:['#ffffff','#f3f3f8','#dfe1ea','#a9b8ff','#1b2fa8','#1026d8','#060a1e','#2a3052','#c3caf0'],
 blueprint:['#ffffff','#f6eedd','#e6d9c2','#d3c09c','#8f7a56','#5a4a36','#2a2017','#1a120b','#ffc21a','#b77d00'],
 trailer:['#ffffff','#c9ced6','#3b434c','#14181d','#07090c','#ffd91c','#ff4a2a','#10b7a4','#141415']};
const lab=h=>{const n=parseInt(h.slice(1,7),16),f=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4},[r,g,b]=[n>>16,(n>>8)&255,n&255].map(f),q=t=>t>.008856?Math.cbrt(t):7.787*t+16/116,X=q((.4124*r+.3576*g+.1805*b)/.9505),V=q(.2126*r+.7152*g+.0722*b),Z=q((.0193*r+.1192*g+.9505*b)/1.089);return[116*V-16,500*(X-V),200*(V-Z)]};
const snapC=(p,c)=>{if(typeof c!=='string'||!/^#[0-9a-f]{6}([0-9a-f]{2})?$/i.test(c))return/^#[0-9a-f]{3}$/i.test(c||'')?snapC(p,'#'+[...c.slice(1)].map(z=>z+z).join('')):c;if(/^#0{6}/.test(c))return c;const a=lab(c);let b=c,m=24;for(const q of p){const z=lab(q),e=Math.hypot(a[0]-z[0],a[1]-z[1],a[2]-z[2]);if(e<m){m=e;b=q}}return b.slice(0,7)+c.slice(7)};
const snapS=s=>{let b=SIZE[0];for(const z of SIZE)if(z<=s*1.08)b=z;return b};
module.exports=(k,look)=>{const p=PAL[look]||PAL.live,c=x=>snapC(p,x),o2=o=>({...o,...(o.c?{c:c(o.c)}:{}),...(o.line?{line:c(o.line)}:{})}),h=k.head,n=k.num,r=k.rect,g=k.poly,d=k.dot;
 k.head=(x,y,t,o={})=>{const s=snapS(o.s||38);return h(x,y+((o.lh||0)?0:((o.s||38)-s)/2),t,{...o2(o),s})};
 const ti=k.title,bo=k.body;
 k.title=(t,o={})=>{const s0=o.s||88,s=snapS(s0);return ti(t,{...o2(o),s,lh:o.lh?o.lh*s/s0:undefined,y:(o.y||0)+(s0-s)*.65})};
 k.body=(x,y,t,o={})=>{const s0=o.s||28,s=snapS(s0);return bo(x,y+(s0-s)*.7,t,{...o2(o),s})};
 k.num=(x,y,t,z,o={})=>{const s=snapS(z);return n(x,y+(z-s)/2,t,s,o2(o))};
 k.rect=(x,y,w,H,f,o={})=>{if(o.n==='KEY'&&H<=10&&w>150){w=520;H=7}return r(x,y,w,H,c(f),o2(o))};k.poly=(q,f,o={})=>g(q,c(f),o2(o));k.dot=(x,y,R,f,o={})=>d(x,y,R,c(f),o2(o));return k};
Object.assign(module.exports,{SIZE,PAL});
