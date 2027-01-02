#!/usr/bin/env node
/* ship.js <design-system project> <plugin dir> : the same system as a Claude skill and Claude Code plugin.
   Everything a page needs is inside the folder, so it works in any repository or chat. */
const fs=require('fs'),path=require('path'),[src,out]=process.argv.slice(2);if(!src||!out){console.log('node ship.js <project> <out>');process.exit(1)}
const SK=path.join(out,'skills/frontier-design'),rd=f=>fs.readFileSync(path.join(src,f),'utf8'),wr=(f,t)=>{f=path.join(out,f);fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,t)},cp=(a,b)=>{b=path.join(SK,b);fs.mkdirSync(path.dirname(b),{recursive:true});fs.copyFileSync(a,b)};
const VERSION='1.0.0',about='발표, 분석, 소식, 행사 자료를 게임 방송과 게임 화면의 문법으로 만드는 디자인 시스템. 화면 69종, 파워포인트와 클로드 슬라이드와 웹으로 냅니다. 비공식.';
wr('.claude-plugin/plugin.json',JSON.stringify({name:'frontier-design',version:VERSION,description:about,author:{name:'Korrieau'},keywords:['design-system','slides','pptx','presentation']},null,1)+'\n');
for(const f of ['components/bundle.js','tokens.json','fonts/noto-sans-kr.woff2','fonts/noto-serif-kr.woff2','fonts/outfit.woff2','assets/icons/icons.json','tools/make.js','tools/example.json'])cp(path.join(src,f),f);
for(const f of fs.readdirSync(path.join(src,'assets/photos')))cp(path.join(src,'assets/photos',f),'assets/photos/'+f);
for(const f of ['OFL-noto.txt','OFL-outfit.txt'])cp(path.join(__dirname,'../fonts',f),'fonts/'+f);
// one short sheet per screen: what it is for, how long each text may be, a working example
const cut=(t,a,b)=>{const i=t.indexOf(a);if(i<0)return'';const j=b?t.indexOf(b,i+a.length):-1;return t.slice(i,j<0?undefined:j)},rows=[];
for(const d of fs.readdirSync(path.join(src,'components')).sort()){const f=`components/${d}/README.md`;if(!fs.existsSync(path.join(src,f)))continue;const t=rd(f),id=(/\*\*번호\*\* (\S+)/.exec(t)||[])[1];if(!id){console.log('skip',d);continue}
 const key=(/screen="(\w+)"/.exec(t)||[])[1],js=(/`content` 예시:\s*```json\s*([\s\S]*?)```/.exec(t)||[])[1];if(!js)throw Error('no example: '+d);JSON.parse(js);rows.push([id,key]);
 wr(`skills/frontier-design/screens/${id}.md`,`# ${id}\n\n${cut(t,'','## 색').trim()}\n\n${cut(t,'## 바꿔 넣는 글자','\n## ').trim()}\n\n${cut(t,'## 그림','\n## ').trim()}\n\n## 내용 예시\n\`deck.json\`의 한 장에 그대로 넣고 값을 바꿉니다. 안 쓰는 항목은 지웁니다.\n\n\`\`\`json\n{"id":"page-1","screen":"${id}","content":${js.trim()}}\n\`\`\`\n`);
 cp(path.join(__dirname,'../studio/thumbs',key+'.webp'),`screens/${id}.webp`)}
let g=rd('README.md');const drop=(a,b)=>{const i=g.indexOf(a),j=g.indexOf(b,i+3);if(i<0||j<0)throw Error('guide changed: '+a);g=g.slice(0,i)+g.slice(j)};
drop('### 대표색별 화면 색','## 글자');g=g.replace(/^- 화면마다 색 이름이 다릅니다\.[^\n]*\n/m,'');drop('## 빈 바탕','## 하지 않는 것');g=g.slice(0,g.indexOf('## 이 시스템을 가져다 쓰는 법'));
g=g.replace(/5\. 화면의 `slide\.html`을[^\n]*/,'5. `tools/make.js`로 만듭니다. 순서는 `SKILL.md`에 있습니다.').replace(/폴더는 `components\/<폴더>\/`입니다\.[^\n]*/,'화면마다 `screens/<번호>.md`(글자 길이와 내용 예시)와 `screens/<번호>.webp`(생김새)가 있습니다.').replace(/\*\*새 판을 그리지 말고[^\n]*?\*\*/,'**새 판을 그리지 말고 `tools/make.js`가 그린 것을 씁니다.**').replace(/^(\|.*)\| `(?:CV|SB|NW|EX|CM|DT|FL|ED)\d\d\w*` \|$/gm,'$1|').replace(/^(\| 번호 .*)\| 폴더 \|\n\|---\|---\|---\|---\|---\|/gm,'$1|\n|---|---|---|---|');
wr('skills/frontier-design/guide.md',g.trim()+'\n');
wr('skills/frontier-design/SKILL.md',fs.readFileSync(path.join(__dirname,'skill.md'),'utf8'));
wr('README.md',fs.readFileSync(path.join(__dirname,'plugin-readme.md'),'utf8'));
const left=/slide\.html|assets\/plates|assets\/grounds|components\/</.exec(g);console.log('screens',rows.length,left?'STALE '+g.slice(left.index-60,left.index+60):'guide ok')
