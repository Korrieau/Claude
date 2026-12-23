/* Colour from one decision. Rules measured on the originals, in OKLCH (perceived lightness, chroma, hue):
   - one vivid hue rules the screen; a second one, if any, sits about 150-180 degrees away (clash) or about 60 (neighbour)
   - the second hue covers a fraction of the first and differs clearly in lightness
   - darkness carries the main hue, never plain black; a pale tint of the main hue joins vivid and neutral */
const hex=(L,C,H)=>{const f=c=>{const a=c*Math.cos(H*Math.PI/180),b=c*Math.sin(H*Math.PI/180),l=(L+.3963*a+.2158*b)**3,m=(L-.1056*a-.0639*b)**3,s=(L-.0895*a-1.2915*b)**3;return[4.0767*l-3.3077*m+.231*s,-1.2685*l+2.6098*m-.3413*s,-.0042*l-.7034*m+1.7076*s]};let c=C,v=f(c);while(c>0&&v.some(q=>q<-.002||q>1.002))v=f(c-=.004);return'#'+v.map(q=>{q=Math.min(1,Math.max(0,q));q=q<=.0031?q*12.92:1.055*q**(1/2.4)-.055;return Math.round(q*255).toString(16).padStart(2,'0')}).join('')};
const NAT={red:[25,.60,.22],orange:[45,.70,.19],gold:[82,.82,.13],yellow:[106,.93,.19],lime:[118,.78,.18],green:[145,.62,.17],teal:[180,.72,.12],cyan:[205,.76,.13],blue:[258,.52,.20],violet:[290,.50,.22],pink:[345,.68,.19]};
module.exports=(main,o={})=>{const[H,L,C]=typeof main==='string'?NAT[main]:main,rel=o.with||'clash',H2=rel==='near'?H+(o.dir||-1)*58:H+(o.turn||172),L2=L>.68?.47:.80,C2=rel==='near'?.17:L>.68?.22:.13;
 return{H,main:hex(L,C,H),deep:hex(L*.62,C*.85,H),shade:hex(.19,Math.min(.055,C*.35),H),night:hex(.13,.022,H),tint:hex(.90,.045,H),mist:hex(.96,.014,H),mid:hex(.76,.085,H),glow:hex(Math.min(.97,L+.2),C*.75,H+8),
  second:hex(L2,C2,H2),secondDeep:hex(L2*.6,C2*.8,H2),secondTint:hex(.86,.07,H2),ink:hex(.22,.02,H),hex}};
module.exports.hex=hex;
