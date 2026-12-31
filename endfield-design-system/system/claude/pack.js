/* node claude/pack.js <builddir> : everything around the recipes. README, tokens, component pages, bundle, grounds, icons, cover, index */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),S=path.resolve(__dirname,'..');process.env.EF_OPEN='1';
const R=require('../render.js'),open=require('../open.js'),out=path.resolve(process.argv[2]),P=out+'/project',W=(f,t)=>{fs.mkdirSync(path.dirname(P+'/'+f),{recursive:true});fs.writeFileSync(P+'/'+f,t)};
const {cat,fam,sets,hues}=JSON.parse(fs.readFileSync(out+'/cat.json')),items=cat.flatMap(g=>g.items),E=Object.fromEntries(items.map(e=>[e.k,e])),meta=(e,t)=>{const m=JSON.parse(fs.readFileSync(`${out}/meta/${e.id}-${t}.json`));m.tn=m.tn.replace(/ \([^)]*\)/,'');return m};
const comp=e=>e.id.replace('-','')+e.k[0].toUpperCase()+e.k.slice(1),esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),TITLE='프런티어 디자인 시스템';
const AVOID={live:'차분하게 따지는 근거 자료에는 쓰지 않습니다.',game:'고르거나 배치하는 내용이 없으면 쓰지 않습니다.',data:'숫자나 비교 기준이 없으면 쓰지 않습니다.',event:'심각한 소식이나 손실 보고에는 쓰지 않습니다.',hero:'보여 줄 그림이 없으면 쓰지 않습니다.'};
const RULE={live:['코발트나 고른 색은 제목 띠와 큰 영문이 맡습니다. 본문 판은 흰색으로 둡니다.','큰 영문은 뜻을 전하지 않는 배경입니다. 6~10자 영어 한 낱말만 넣습니다.'],game:['색은 고른 것 하나와 지금 할 일에만 씁니다.','빈 칸과 잠긴 칸도 지우지 말고 둡니다. 비어 있다는 것도 정보입니다.'],data:['말하려는 대상 하나만 색을 갖습니다. 견주는 것은 검정과 회색으로 둡니다.','제목 아래 한 줄에 결론을 적습니다. 숫자는 그 결론을 증명하는 것만 남깁니다.'],event:['그림이 화면의 절반 이상을 차지합니다.','날짜는 한 번만, 크게 적습니다.'],hero:['인물이나 물건의 그림 하나가 주인공입니다. 배경이 투명한 그림을 넣습니다.','설명은 세 줄을 넘기지 않습니다.']};
const len=s=>[...s.replace(/[*\n]/g,'')].length,cell=s=>String(s).replace(/\|/g,'/').replace(/\n/g,' / ');
const HEX=/#[0-9a-f]{3,8}\b|rgba?\([^)]*\)/gi,tidy=h=>{const m={};let n=0;return h.replace(/\be(\d+_\d+)\b/g,(x,q)=>m[q]||(m[q]='g'+(++n)))};
const groups=e=>{const G=[];for(const t of e.tones){const x=meta(e,t),h=tidy(x.html),sk=h.replaceAll(`${e.id}-${t}.webp`,'@').replace(HEX,'~'),col=h.match(HEX)||[];const g=G.find(g=>g.sk===sk&&(()=>{const m={};return g.col.every((c,i)=>(m[c]=m[c]||col[i])===col[i])})());if(g)g.tones.push([t,Object.fromEntries(g.col.map((c,i)=>[c,col[i]]).filter(([a,b])=>a!==b))]);else G.push({sk,col,first:t,html:h,tones:[[t,{}]]})}return G};
(async()=>{let nslide=0;
for(const g of cat)for(const e of g.items){const C=comp(e),M=e.tones.map(t=>[t,meta(e,t)]),m=M[0][1],near=g.items.filter(x=>x!==e).slice(0,9);
 const G=groups(e),file=(g,i)=>i?`slide-${g.first}.html`:'slide.html',at=t=>{const i=G.findIndex(g=>g.tones.some(q=>q[0]===t));return[file(G[i],i),G[i].tones.find(q=>q[0]===t)[1],G[i]]};
 G.forEach((g,i)=>{nslide++;W(`components/${C}/${file(g,i)}`,`<!-- ${e.id} ${e.n}, ${g.first}. One 1920x1080 slide: replace words and pictures, keep every box where it is. -->\n<section id="${e.id.toLowerCase()}" lang="ko" style="background-color:#ffffff">\n${g.html}\n</section>\n`)});
 const pics=m.pics.length?m.pics.map((p,i)=>`| ${i+1} | \`assets/photos/${p.f}\` | ${p.w} × ${p.h} | ${p.cut?'배경이 투명한 그림(PNG, WebP)':'사진'} |`).join('\n'):'';
 W(`components/${C}/README.md`,`${e.n}: ${e.use}.

- **번호** ${e.id} · **갈래** ${g.n} · **계열** ${fam[e.fam].n}(${fam[e.fam].d})
- **쓸 때** ${g.d}. ${AVOID[e.fam]}
- **같은 갈래의 다른 화면** ${near.map(x=>`${x.id} ${x.n}(${x.use})`).join(', ')}

## 색
| 색 | 슬라이드 원본 | 판 그림 | 글자색 바꾸기 |
|---|---|---|---|
${M.map(([t,x])=>{const [f,m,g]=at(t),q=Object.entries(m);return`| ${x.tn} (\`${t}\`) | \`components/${C}/${f}\` | \`assets/plates/${e.id}-${t}.webp\` | ${g.first===t?'그대로':q.length?q.map(([a,b])=>`\`${a}\` → \`${b}\``).join(', '):'없음'} |`}).join('\n')}

원본 파일은 표에서 "그대로"인 색으로 적혀 있습니다. 다른 색은 판 그림 이름을 바꾸고, 적힌 글자색만 바꿉니다.

한 자료 안에서는 색을 하나만 고릅니다.

## 바꿔 넣는 글자
| 자리 | 예시 글자 | 크기 | 길이 |
|---|---|---|---|
${m.slots.map(([p,s,z])=>`| \`${p}\` | ${cell(s)} | ${z}px | ${len(s)}자${len(s)>3?` (최대 ${Math.ceil(len(s)*1.25)}자)`:''} |`).join('\n')}

길이를 넘기면 글자를 줄이지 말고 말을 줄입니다. 줄이 바뀌는 글은 \`<br>\`로 직접 나눕니다.
${pics?`\n## 바꿔 넣는 그림\n| 순서 | 예시 그림 | 크기(px) | 종류 |\n|---|---|---|---|\n${pics}\n\n예시 그림은 미국 항공우주국(NASA) 공개 사진입니다. 실제 자료에는 내용을 증명하는 그림을 넣습니다.\n`:'\n## 그림\n넣지 않아도 되는 화면입니다.\n'}
## 지킬 것
${RULE[e.fam].map(x=>'- '+x).join('\n')}
- 판 그림의 순서와 자리는 바꾸지 않습니다. 새 네모나 선을 그려 덧붙이지 않습니다.
- 내용의 개수가 자리 수와 다르면 억지로 채우지 말고 같은 갈래의 다른 화면을 고릅니다.

## 그림이 아니라 코드로 그릴 때
웹 화면에서는 같은 화면을 부품으로 바로 그립니다. 개수가 달라지면 판도 함께 다시 그려집니다.

\`\`\`jsx
<Frontier.Screen screen="${e.k}" tone="${e.tones[0]}" content={{…}} />
\`\`\`

\`content\` 예시:

\`\`\`json
${JSON.stringify(m.raw)}
\`\`\`
`);
 const PV={};for(const [t] of M){const [,m,g]=at(t);PV[t]=[G.indexOf(g),m,g.first]}
 W(`components/${C}/preview.html`,`<!-- @dsCard group="${g.code} ${g.n}" height=600 width=960 subtitle="${esc(e.id+' '+e.n+' · '+e.use)}" -->
<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>${esc(e.n)}</title><style>
body{margin:0;background:#fff;color:#141416;font:500 14px/1.4 "Noto Sans KR",sans-serif}#p{position:relative;width:960px;height:540px;overflow:hidden;background:#ececf0}.b{display:flex;align-items:center;gap:8px;height:60px;padding:0 4px;box-sizing:border-box}.b b{font:800 15px Outfit,sans-serif;margin-right:4px}.b span{margin-right:auto;font-weight:700}
button{font:inherit;font-size:13px;min-height:32px;border:1px solid #6c6c76;background:#fff;color:#141416;padding:0 12px;cursor:pointer}button[aria-pressed=true]{background:#141416;color:#fff;border-color:#141416}button:focus-visible{outline:3px solid #1c4df0;outline-offset:2px}
</style></head><body><div id="p"></div><div hidden>${[...new Set(M.map(([t])=>`assets/plates/${e.id}-${t}.webp`).concat(...G.map(g=>[...g.html.matchAll(/src="project\/ds\/frontier\/(assets\/photos\/[^"]+)"/g)].map(q=>q[1]))))].map(u=>`<img loading="lazy" alt="" data-n="../../${u}" src="../../${u}">`).join('')}</div><div class="b"><b>${e.id}</b><span>${esc(e.n)}</span>${M.map(([t,x],i)=>`<button type="button" data-t="${t}" aria-pressed="${!i}">${esc(x.tn)}</button>`).join('')}</div>
<script>(function(){var H=${JSON.stringify(G.map(g=>g.html.replace(/ src="project\/ds\/frontier\//g,' data-p="'))).replace(/<\/script/gi,'<\\/script')},V=${JSON.stringify(PV)},show=function(t){var v=V[t],h=H[v[0]].split('${e.id}-'+v[2]+'.webp').join('${e.id}-'+t+'.webp');h=h.replace(/#[0-9a-f]{3,8}\\b|rgba?\\([^)]*\\)/gi,function(c){return v[1][c]||c});Frontier.slide(document.getElementById('p'),h)};document.querySelectorAll('button').forEach(function(b){b.onclick=function(){document.querySelectorAll('button').forEach(function(q){q.setAttribute('aria-pressed',q===b)});show(b.dataset.t)}});show('${e.tones[0]}')})()</script></body></html>
`)}
/* tokens */
const H=Object.entries(hues),T=[];const c=(name,value,usage)=>T.push({name,value:{light:value},usage});
c('ground','#ffffff','기본 바탕. 흰색은 정말 희게 둔다.');c('ground-grey','#e9e9ee','판을 얹는 옅은 바탕. 화면 전체를 회색으로 덮지 않는다.');c('panel-dark','#141416','제목 띠, 고정 정보 판.');c('night','#08080a','어두운 화면의 바탕.');c('ink','#141416','ground, ground-grey 위의 본문.');c('ink-muted','#55555c','ground 위의 보조 글자.');c('on-dark','#ffffff','panel-dark, night 위의 글자.');c('on-dark-muted','#b9b9c0','panel-dark, night 위의 보조 글자.');c('line','#c3c3cb','판의 가는 선, 그림자 색.');c('loss','#d9150b','줄거나 잃은 값에만. 장식이나 강조에 쓰지 않는다.');
const nm={yellow:'노랑',amber:'호박',cobalt:'파랑',red:'빨강',orange:'주황',jade:'초록'};for(const [k,v] of H){c(k,v[1],`${v[0]||nm[k]}. 한 자료에 하나만 고르는 대표색. 고른 것, 새로 생긴 것, 결론 숫자에만 쓴다.`);c(k+'-deep',v[2],`${k} 판이 어두워지는 쪽. ${k}와 짝으로만.`);c('on-'+k,v[3],`${k} 위의 글자.${k==='red'||k==='orange'?' 대비가 4:1 안팎이라 24px 이상 굵은 글자에만.':''}`)}
const st=(name,fontSize,lineHeight,fontWeight,letterSpacing)=>({name,fontSize:fontSize+'px',lineHeight,fontWeight,...(letterSpacing?{letterSpacing}:{})});
W('tokens.json',JSON.stringify({name:TITLE,version:1,color:{themes:[{id:'light',name:'기본'}],tokens:T},type:{fonts:[{family:'Noto Sans KR',file:'fonts/noto-sans-kr.woff2',weight:'100 900'},{family:'Noto Serif KR',file:'fonts/noto-serif-kr.woff2',weight:'200 900'},{family:'Outfit',file:'fonts/outfit.woff2',weight:'100 900'}],families:{sans:'"Noto Sans KR", Arial, sans-serif',latin:'Outfit, "Noto Sans KR", Arial, sans-serif',serif:'"Noto Serif KR", serif'},groups:[{name:'큰 제목',family:'sans',styles:[st('cover',96,1.2,900,'-0.05em'),st('headline',64,1.25,900,'-0.05em'),st('title',36,1.4,800,'-0.04em')]},{name:'본문',family:'sans',styles:[st('lead',30,1.45,700,'-0.03em'),st('body',26,1.5,500,'-0.03em'),st('label',24,1.4,700,'-0.03em'),st('note',20,1.4,400,'-0.02em')]},{name:'숫자와 영문',family:'latin',styles:[st('figure',120,1,800,'-0.04em'),st('number',60,1.1,800,'-0.03em'),st('backdrop',330,1,800,'-0.045em')]},{name:'초대와 이야기',family:'serif',styles:[st('story',72,1.25,900,'-0.04em')]}]},
spacing:{tokens:[['space-1',8,'아이콘과 글자 사이.'],['space-2',16,'판 안의 줄 사이.'],['space-3',24,'판 안쪽 여백.'],['space-4',40,'판과 판 사이.'],['space-5',64,'화면 왼쪽과 오른쪽 여백.']].map(([name,v,usage])=>({name,value:v+'px',usage}))},radius:{tokens:[{name:'radius-none',value:'0px',usage:'모든 판, 단추, 사진. 모서리는 둥글리지 않는다.'},{name:'radius-chip',value:'4px',usage:'아주 작은 표시 칸에만.'}]},shadow:{tokens:[{name:'shadow-plate',value:'4px 4px 0 #c3c3cb',usage:'흰 판 뒤로 밀려 나온 판 한 장.'},{name:'shadow-lift',value:'0 14px 34px rgba(8,8,10,0.28)',usage:'바탕에서 떠 있는 판과 그림.'}]}},null,1));
/* files */
for(const f of fs.readdirSync(S+'/fonts'))W('fonts/'+f,fs.readFileSync(S+'/fonts/'+f));W('tools/make.js',fs.readFileSync(__dirname+'/tools/make.js'));W('tools/example.json',fs.readFileSync(__dirname+'/tools/example.json'));
W('components/bundle.js',`/* @ds-bundle: ${JSON.stringify({format:4,namespace:'Frontier',components:[{name:'Screen'}]})} */\n`+(open.engine()+fs.readFileSync(__dirname+'/bundle-tail.js','utf8')).replace(/<\/script/gi,'<\\/script').replace(/<!--/g,'<\\!--'));
W('components/bundle.css','.frontier-screen{display:block;width:100%;aspect-ratio:16/9;overflow:hidden;background:var(--ground)}\n.frontier-screen svg{display:block;width:100%;height:100%}\n');
W('components/index.d.ts',`/** 화면 하나를 그리는 부품. 69개 화면을 모두 이 부품으로 부릅니다. */\nexport interface ScreenProps {\n  /** 화면 이름(title) 또는 번호(CV-01) */\n  screen: ${items.map(e=>`"${e.k}"`).join(' | ')} | string;\n  /** 색. 화면마다 쓸 수 있는 값은 각 README의 색 표에 있습니다. */\n  tone?: string;\n  /** 글자와 그림. 빠뜨린 자리는 예시 내용으로 채워집니다. */\n  content?: Record<string, unknown>;\n  /** 그림 읽어 주는 말 */\n  label?: string;\n  /** assets 폴더 앞에 붙일 주소 */\n  base?: string;\n  style?: Record<string, string | number>;\n}\nexport function Screen(props: ScreenProps): JSX.Element;\n/** React 없이 요소 안에 그립니다. */\nexport function mount(el: HTMLElement, props: ScreenProps): Promise<{ warnings: string[]; width: number; height: number }>;\nexport const screens: Array<{ code: string; n: string; items: Array<{ id: string; k: string; n: string; use: string; tones: string[] }> }>;\nexport const sets: Array<{ k: string; n: string; d: string; hue: string; pages: string[] }>;\n`);
W('components/Screen/README.md',`화면 69개를 코드로 그리는 부품입니다.

웹 화면, 디자인 캔버스에서 씁니다. 슬라이드에는 각 화면의 \`slide.html\`을 씁니다.

\`\`\`jsx
<Frontier.Screen screen="purse" tone="cobalt" content={{title:"하루 전력"}} />
\`\`\`

- \`screen\`은 이름(\`purse\`)이나 번호(\`EX-07\`)입니다.
- \`content\`의 자리 이름은 각 화면 README의 "바꿔 넣는 글자" 표에 있습니다. 빠뜨린 자리는 예시 내용이 나오므로, 완성본에는 모두 채웁니다.
- 배열의 개수를 바꾸면 판도 함께 다시 그려집니다.
- 너비를 부모에 맞추고 16:9를 지킵니다.
`);
W('components/Screen/preview.html',`<!-- @dsCard group="부품" height=540 width=960 subtitle="코드로 그리는 화면" -->
<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>Screen</title><style>body{margin:0;background:#fff}#a{width:960px;height:540px}</style></head><body><div id="a"></div><script>Frontier.mount(document.getElementById('a'),{screen:'purse',tone:'cobalt',base:'../../'})</script></body></html>
`);
for(const f of fs.readdirSync(S+'/free').filter(f=>f.endsWith('.webp'))){fs.mkdirSync(P+'/assets/photos',{recursive:true});fs.copyFileSync(S+'/free/'+f,P+'/assets/photos/'+f)}
const ic=open.icons();W('assets/icons/icons.json',JSON.stringify(Object.fromEntries(Object.entries(ic).filter(([k])=>!k.startsWith('ef-'))),null,0).replace(/","/g,'",\n"'));
/* grounds */
const b=await chromium.launch(),p=await R.page(b);const G=await p.evaluate(()=>EF.lookOrder.map(k=>({...EF.lookEntry[k],tones:Object.entries(EF.looks[k].tones).map(([t,v])=>[t,v.n||t])})));
for(const g of G){const f=`assets/grounds/${g.id}.webp`;if(fs.existsSync(P+'/'+f))continue;const r=await p.evaluate(async([k,T])=>{const ps=[];let W,H;for(const t of T){const c=EF.make({look:k,form:'quote',tone:t,content:{title:'가',brand:' ',word:' '}}),f=ns=>ns.flatMap(n=>n.kids?[{...n,kids:f(n.kids)}]:n.k==='text'||n.k==='para'?[]:[n]);const q=await EF.rasterRaw(EF.svg(c,f(c.kids.slice(0,c.groundN))),c.W,c.H,1);W=c.W;H=c.H;ps.push({bytes:new Uint8Array(await(await new Promise(r=>q.v.toBlob(r,'image/webp',.94))).arrayBuffer())})}const u=await EF.stackPlates({W,H,plates:ps},.84);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},[g.k,g.tones.map(t=>t[0])]);W(f,Buffer.from(r,'base64'))}
const TF=await p.evaluate(()=>Object.fromEntries(EF.catalog.flatMap(g=>g.items).map(e=>[e.k,Object.fromEntries(Object.keys(EF.hues).map(h=>[h,EF.toneFor(e.k,h)]))])));await b.close();
fs.writeFileSync(out+'/grounds.json',JSON.stringify(G));
W('assets/icons/README.md','`icons.json`은 `이름: 선` 목록입니다. `<svg viewBox="0 0 24 24"><g fill="#141416">선</g></svg>`처럼 감싸서 씁니다. Material Design Icons(Apache 2.0) 가운데 고른 것입니다. 24×24, 한 색입니다. 검은 네모나 육각형 판 위에 흰색으로 얹거나, 본문 앞에 `ink`로 씁니다. 그림 대신 크게 늘리지 않습니다.\n');
W('assets/photos/README.md',fs.readFileSync(S+'/free/README.md','utf8').replace(/^#[^\n]*\n+/,''));
W('assets/plates/README.md','화면마다, 색마다 한 장입니다. 바탕부터 맨 위 판까지 위에서 아래로 이어 붙인 긴 그림이고, 한 칸은 1920×1080입니다. 슬라이드는 같은 그림을 여러 번 겹쳐 놓고 `data-crop`으로 한 칸씩 보여 줍니다. 사진은 그 사이에 끼웁니다.\n');
W('assets/grounds/README.md','글자와 판이 없는 바탕입니다. 전체 화면 그림이나 영상 앞뒤, 간단한 한 문장 화면에만 씁니다. 판이 필요한 내용은 화면 69개 가운데서 고릅니다.\n');
/* brand book */
const table=cat.map(g=>`### ${g.code} ${g.n}\n${g.d}.\n\n| 번호 | 이름 | 하는 일 | 계열 | 폴더 |\n|---|---|---|---|---|\n${g.items.map(e=>`| ${e.id} | ${e.n} | ${e.use} | ${fam[e.fam].n} | \`${comp(e)}\` |`).join('\n')}`).join('\n\n');
const HK=Object.keys(hues),tones=`| 화면 | ${HK.map(h=>'`'+h+'`').join(' | ')} |\n|---|${HK.map(()=>'---').join('|')}|\n${items.map(e=>`| ${e.id} | ${HK.map(h=>TF[e.k][h]).join(' | ')} |`).join('\n')}`;let R0=fs.readFileSync(__dirname+'/readme.md','utf8').replace('{{TONES}}',tones).replace('{{TABLE}}',table).replace('{{FAMILIES}}',Object.values(fam).map(f=>`| ${f.n} | ${f.d} |`).join('\n')).replace('{{SETS}}',sets.map(s=>`| ${s.n} | ${s.d} | \`${s.hue}\` | ${s.pages.map(k=>E[k].id).join(' → ')} |`).join('\n')).replace('{{GROUNDS}}',G.map(g=>`| ${g.id} | ${g.n} | ${g.use} | ${g.tones.map(([t],i)=>'`'+t+'` '+(g.tones.length>1?Math.round(i/(g.tones.length-1)*1000)/10:0)+'%').join(', ')} |`).join('\n'));W('README.md',R0);
W('components/Cover/preview.html',fs.readFileSync(__dirname+'/cover.html','utf8'));
const now=new Date().toISOString();W('design-system.json',JSON.stringify({v:3,layout:'files',createdOnFiles:{v:1,at:now},title:TITLE,namespace:'Frontier',libraries:[{name:'react',version:'18'},{name:'react-dom',version:'18'}],sections:{},groups:[],assetGroups:{},blobs:{},docs:{readme:'project/README.md',sections:[]},lastChange:{by:'Claude',at:now,via:'Claude Code',note:'첫 버전'}},null,1));
let nf=0,sz=0;(function w(d){for(const f of fs.readdirSync(d)){const q=d+'/'+f,s=fs.statSync(q);if(s.isDirectory())w(q);else{nf++;sz+=s.size}}})(P);console.log('slides',nslide,'files',nf,(sz/1e6).toFixed(1)+'MB','readme',R0.length,'bundle',fs.statSync(P+'/components/bundle.js').size>>10)})()
