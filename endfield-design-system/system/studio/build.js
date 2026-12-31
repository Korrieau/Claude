/* node build.js <outdir> [links.json]
   outdir/site/                    the studio as a folder (claude.ai artifact or any web server)
   outdir/frontier-studio.html     the same thing in one file, opens by double click
   Nothing from the broadcast or the game goes in: engine, icons and photos are the free parts only. */
const fs=require('fs'),path=require('path'),D=__dirname,S=path.join(D,'..'),open=require(S+'/open.js');
const out=path.resolve(process.argv[2]),links=process.argv[3]?JSON.parse(fs.readFileSync(process.argv[3])):{};
const JS=['base','store','canvas','panel','library','export','claude','app'],rd=f=>fs.readFileSync(f,'utf8');
const app=JS.map(f=>rd(`${D}/${f}.js`)).join('\n;\n'),css=rd(D+'/studio.css'),eng=open.engine()+'\n;'+(fs.existsSync(S+'/slides.js')&&!/EF\.layers=/.test(open.engine())?rd(S+'/slides.js'):''),fam={'Noto Sans KR':'noto-sans-kr','Noto Serif KR':'noto-serif-kr',Outfit:'outfit'};
const face=u=>Object.entries(fam).map(([n,f])=>`@font-face{font-family:"${n}";src:url("${u(f)}") format("woff2");font-weight:100 900;font-display:swap}`).join('');
const cp=(a,b)=>{fs.mkdirSync(path.dirname(b),{recursive:true});fs.copyFileSync(a,b)},pics=[...fs.readdirSync(S+'/free').filter(f=>/webp$/.test(f)).map(f=>'free/'+f),...fs.readdirSync(D+'/thumbs').map(f=>'thumbs/'+f),...fs.readdirSync(D+'/base').map(f=>'base/'+f)];
const from=p=>/^(thumbs|base)\//.test(p)?D+'/'+p:S+'/'+p,safe=s=>s.replace(/<\/script/gi,'<\\/script').replace(/<!--/g,'<\\!--');
const google='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300..900&family=Noto+Serif+KR:wght@400..900&family=Outfit:wght@300..900&display=swap">';
const site=out+'/site',ff=u=>`EF.fontFiles=${JSON.stringify(Object.fromEntries(Object.entries(fam).map(([n,f])=>[n,u(f)])))};window.FS_LINKS=${JSON.stringify(links)};`;
fs.mkdirSync(site,{recursive:true});fs.writeFileSync(site+'/engine.js',eng);fs.writeFileSync(site+'/studio.js',ff(f=>`fonts/${f}.woff2`)+'\n'+app);fs.writeFileSync(site+'/studio.css',css);for(const f of Object.values(fam))cp(`${S}/fonts/${f}.woff2`,`${site}/fonts/${f}.woff2`);for(const f of ['OFL-noto.txt','OFL-outfit.txt'])cp(`${S}/fonts/${f}`,`${site}/fonts/${f}`);for(const p of pics)cp(from(p),`${site}/${p}`);
fs.writeFileSync(site+'/index.html',rd(D+'/index.html').replace('<!--FONTS-->',google).replace('<!--CSS-->','<link rel="stylesheet" href="studio.css">').replace('<!--JS-->','<script src="engine.js"></script><script src="studio.js"></script>'));
const mt={webp:'image/webp',jpg:'image/jpeg',woff2:'font/woff2'},uri=f=>`data:${mt[f.split('.').pop()]};base64,${fs.readFileSync(f).toString('base64')}`;
const one=rd(D+'/index.html').replace('<!--FONTS-->',()=>`<style>${face(f=>uri(`${S}/fonts/${f}.woff2`))}</style>`).replace('<!--CSS-->',()=>`<style>${css}</style>`).replace('<!--JS-->',()=>`<script>window.FS_FILES=${JSON.stringify(Object.fromEntries(pics.map(p=>[p,uri(from(p))])))}</script><script>${safe(eng)}</script><script>EF.fontFiles={};for(const f of ${JSON.stringify(Object.entries(fam))}){const m=[...document.querySelectorAll('style')].map(s=>s.textContent).join('').match(new RegExp('"'+f[0]+'";src:url\\\\("([^"]+)"'));if(m)EF.fontFiles[f[0]]=m[1]}window.FS_LINKS={};</script><script>${safe(app)}</script>`);
fs.writeFileSync(out+'/frontier-studio.html',one);console.log('site',fs.readdirSync(site).length,'one file',(one.length/1048576).toFixed(1)+'MB');
