/* Job Radar PWA shim: window.claude.use("db") from static JSON + localStorage. */
(function(){
  if(window.claude) return;
  window.__JR_PWA = true;
  var P = "jr_pwa_";
  function lsGet(k){ try{ return JSON.parse(localStorage.getItem(P+k)||"null"); }catch(e){ return null; } }
  function lsSet(k,v){ try{ localStorage.setItem(P+k, JSON.stringify(v)); }catch(e){} }
  var STATIC = {jobs:"jobs.json", watch:"watch.json", news:"news.json", companies:"companies.json"};
  var LOCAL = {status:1, tr:1, tests:1};          // per-user collections kept in localStorage
  var cache = {};
  function load(name){
    if(cache[name]) return cache[name];
    return cache[name] = fetch("data/"+name+".json", {cache:"no-cache"}).then(function(r){ if(!r.ok) throw new Error(name+" "+r.status); return r.json(); })
      .catch(function(e){ delete cache[name]; throw e; });
  }
  function mkDoc(id, data){ return {id:id, exists:true, data:function(){ return JSON.parse(JSON.stringify(data)); }}; }
  function snap(docs){ return {docs:docs, empty:!docs.length, size:docs.length, metadata:{fromCache:false}}; }
  function docsOf(name){
    if(STATIC[name]) return load(STATIC[name].replace(".json","")).then(function(a){ return a.map(function(x){ var d=Object.assign({},x); delete d.id; return mkDoc(x.id,d); }); });
    if(name==="meta") return load("meta").then(function(m){ return [mkDoc("collect", m||{})]; });
    if(name==="tests"){ var m3=lsGet("c_tests")||{};   // public CBT list (data/tests.json) + anything saved on this phone
      return load("tests").catch(function(){ return []; }).then(function(a){ var out={}; (a||[]).forEach(function(x){ var d=Object.assign({},x); delete d.id; out[x.id]=d; });
        Object.keys(m3).forEach(function(k){ out[k]=m3[k]; }); return Object.keys(out).map(function(k){ return mkDoc(k,out[k]); }); }); }
    if(LOCAL[name]){ var m2=lsGet("c_"+name)||{}; return Promise.resolve(Object.keys(m2).map(function(k){ return mkDoc(k,m2[k]); })); }
    return Promise.resolve([]);   // jobpacks, watchpacks, bodypacks, trpacks: not used in the PWA
  }
  var subs = [];
  function notify(){ subs.slice().forEach(function(f){ f(); }); }
  function collection(name){
    return { onSnapshot:function(ok, err){
      var live = true;
      function run(){ docsOf(name).then(function(d){ if(live) ok(snap(d)); }, function(e){ if(live&&err) err({code:"unavailable", message:String(e)}); }); }
      run(); return function(){ live=false; };
    } };
  }
  function doc(path){
    var parts = path.split("/"), col = parts[0], id = parts.slice(1).join("/");
    return {
      onSnapshot:function(ok, err){
        var live = true, f = function(){
          if(!live) return;
          if(col==="profile"){ var p=lsGet("profile"); ok(p?Object.assign(mkDoc(id,p),{metadata:{fromCache:false}}):{id:id,exists:false,data:function(){return undefined;},metadata:{fromCache:false}}); }
          else ok({id:id,exists:false,data:function(){return undefined;},metadata:{fromCache:false}});
        };
        f(); if(col==="profile") subs.push(f); return function(){ live=false; var i=subs.indexOf(f); if(i>=0) subs.splice(i,1); };
      },
      set:function(data){ return w(function(){
        if(col==="profile"){ lsSet("profile", data); lsSet("profile_at", Date.now()); }
        else if(LOCAL[col]){ var m=lsGet("c_"+col)||{}; m[id]=Object.assign({}, data, {at:Date.now()}); lsSet("c_"+col, m); var tb=lsGet("tomb_"+col)||{}; delete tb[id]; lsSet("tomb_"+col, tb); }
        JR.later();
      }); },
      delete:function(){ return w(function(){ if(LOCAL[col]){ var m=lsGet("c_"+col)||{}; delete m[id]; lsSet("c_"+col, m); var tb=lsGet("tomb_"+col)||{}; tb[id]=Date.now(); lsSet("tomb_"+col, tb); JR.later(); } }); }
    };
  }
  function w(fn){ try{ fn(); return Promise.resolve(); }catch(e){ return Promise.reject(e); } }
  var db = { collection:collection, doc:doc };
  // the profile is stored under localStorage jr_pwa_profile. It arrives automatically from data/profile.enc
  // (AES-GCM, written daily by the Claude job); the key comes once via the link #k=<base64url> and stays on this phone.
  // "스펙 가져오기" in 내 스펙 remains as a manual fallback.
  // iPhone: a home-screen app has its own storage and "홈 화면에 추가" saves the CURRENT URL, so in a normal Safari
  // tab the key stays in the URL (#k=… shows the home screen) and is stripped only inside the installed app.
  function specKey(){ try{ return localStorage.getItem("jr_spec_key")||""; }catch(e){ return ""; } }
  function standalone(){ try{ return matchMedia("(display-mode: standalone)").matches || navigator.standalone===true; }catch(e){ return false; } }
  (function(){ var h=location.hash||"", m=h.match(/(?:^#|&)k=([A-Za-z0-9_-]{40,})/);
    if(m){ try{ localStorage.setItem("jr_spec_key", m[1]); }catch(e){}
      if(standalone()){ try{ history.replaceState(null,"",location.pathname+location.search+"#home"); }catch(e){} } }
    // browser tab: whenever the home screen is shown, put the key back in the URL so adding to the home screen keeps it
    function keep(){ var k=specKey(); if(!k||standalone()) return; var hh=location.hash||"";
      if(hh===""||hh==="#"||hh==="#home"){ try{ history.replaceState(null,"",location.pathname+location.search+"#k="+k); }catch(e){} } }
    keep(); window.addEventListener("hashchange", function(){ setTimeout(keep,0); }); })();
  function b64u(s){ s=s.replace(/-/g,"+").replace(/_/g,"/"); while(s.length%4) s+="="; var b=atob(s), u=new Uint8Array(b.length); for(var i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }
  function loadSpec(forceAll){
    var k=specKey(); if(!k||!(window.crypto&&crypto.subtle)) return Promise.resolve(false);
    return fetch("data/profile.enc",{cache:"no-cache"}).then(function(r){ if(!r.ok) throw new Error("profile.enc "+r.status); return r.json(); }).then(function(e){
      var at=e.at||0, cur=lsGet("profile_at")||0, loc=lsGet("profile");
      return crypto.subtle.importKey("raw", b64u(k), {name:"AES-GCM"}, false, ["decrypt"]).then(function(key){
        return crypto.subtle.decrypt({name:"AES-GCM", iv:b64u(e.iv)}, key, b64u(e.ct)); }).then(function(buf){
        var p=JSON.parse(new TextDecoder().decode(buf)), force=!!forceAll||(!!p._restore&&lsGet("restore_done")!==p._restore), more=mergeStatus(p._status, forceAll?("f"+Date.now()):p._restore); delete p._status; delete p._restore;
        if(force){ // restore: the app DB spec wins; keep a phone value only where the DB has nothing
          var mg=Object.assign({}, p); if(loc) Object.keys(loc).forEach(function(f){ var v=p[f]; if(v==null||v===""||(Array.isArray(v)&&!v.length)||(typeof v==="object"&&!Array.isArray(v)&&!Object.keys(v).length)) mg[f]=loc[f]; });
          ["hidden_cos","hidden_jobs"].forEach(function(f){ ((loc&&loc[f])||[]).forEach(function(x){ mg[f]=mg[f]||[]; if(mg[f].indexOf(x)<0) mg[f].push(x); }); });
          lsSet("profile", mg); lsSet("profile_at", Math.max(at, cur+1)); notify();
          try{ if(!sessionStorage.getItem("jr_st_re")){ sessionStorage.setItem("jr_st_re","1"); setTimeout(function(){ location.reload(); },300); } }catch(_){}
          return true; }
        if(more){ try{ if(!sessionStorage.getItem("jr_st_re")){ sessionStorage.setItem("jr_st_re","1"); setTimeout(function(){ location.reload(); },300); } }catch(_){} }
        if(loc&&cur>=at){
          // the phone copy is newer: keep it, but never lose hidden companies/postings that the app DB has
          var add=false; ["hidden_cos","hidden_jobs"].forEach(function(f){ var a=loc[f]||[], b=p[f]||[]; b.forEach(function(x){ if(a.indexOf(x)<0){ a.push(x); add=true; } }); loc[f]=a; });
          if(!add) return false; lsSet("profile", loc); notify(); return true; }
        if(loc) ["hidden_cos","hidden_jobs"].forEach(function(f){ (loc[f]||[]).forEach(function(x){ p[f]=p[f]||[]; if(p[f].indexOf(x)<0) p[f].push(x); }); });
        lsSet("profile", p); lsSet("profile_at", at); notify(); return true; });
    }).catch(function(err){ try{ console.warn("spec:", String(err)); }catch(_){} return false; });
  }
  // saved posts from the app DB (profile.enc "_status"): add the ones this phone lacks; a newer local removal wins
  // restore (profile.enc "_restore" id, applied once per id): bring every DB saved post back even if this phone removed it
  function mergeStatus(ds, restore){ if(!ds) return false; var st=lsGet("c_status")||{}, tb=lsGet("tomb_status")||{}, add=false;
    var force=!!restore&&lsGet("restore_done")!==restore;
    Object.keys(ds).forEach(function(k){ var v=ds[k]||{}, t=Date.parse(v.updated||"")||0; if(st[k]||!v.status) return; if(!force&&tb[k]&&tb[k]>=t) return;
      st[k]={status:v.status, updated:v.updated, at:force?Date.now():t}; delete tb[k]; add=true; });
    if(force) lsSet("restore_done", restore);
    if(add){ lsSet("c_status", st); lsSet("tomb_status", tb); } return add; }
  window.JRSPEC={load:loadSpec, has:function(){ return !!specKey(); }};
  loadSpec();

  /* ---------- GitHub: sync (private repo job-radar-sync) + "지금 수집" ---------- */
  var OWNER="Korrieau", SYNC_REPO="job-radar-sync", APP_REPO="Claude";
  function tok(){ try{ return localStorage.getItem("jr_gh_token")||""; }catch(e){ return ""; } }
  function gh(path, opt){ opt=opt||{}; return fetch("https://api.github.com/"+path, {method:opt.method||"GET", cache:"no-store",
    headers:Object.assign({"Authorization":"Bearer "+tok(), "Accept":"application/vnd.github+json"}, opt.body?{"Content-Type":"application/json"}:{}),
    body:opt.body?JSON.stringify(opt.body):undefined}); }
  function b64e(str){ return btoa(unescape(encodeURIComponent(str))); }
  function b64d(b){ return decodeURIComponent(escape(atob(b.replace(/\n/g,"")))); }
  function tsOf(v){ return (v&&v.at) || (v&&v.updated?Date.parse(v.updated)||0:0); }
  function localState(){
    var st=lsGet("c_status")||{}, tb=lsGet("tomb_status")||{}, status={};
    Object.keys(st).forEach(function(k){ status[k]={status:st[k].status, updated:st[k].updated, at:tsOf(st[k])}; });
    Object.keys(tb).forEach(function(k){ if(!status[k]||tb[k]>status[k].at) status[k]={deleted:true, at:tb[k]}; });
    var read={}; try{ JSON.parse(localStorage.getItem("jr_read")||"[]").forEach(function(k){ read[k]=1; }); }catch(e){}
    var p=lsGet("profile");
    return {v:1, status:status, read:read, profile:p?{data:p, at:lsGet("profile_at")||0}:null};
  }
  function merge(a,b){
    var out={v:1, status:{}, read:{}, profile:null};
    [a,b].forEach(function(s){ s=s||{};
      Object.keys(s.status||{}).forEach(function(k){ var v=s.status[k]; if(!out.status[k]||tsOf(v)>tsOf(out.status[k])) out.status[k]=v; });
      Object.keys(s.read||{}).forEach(function(k){ out.read[k]=1; });
      if(s.profile&&(!out.profile||(s.profile.at||0)>(out.profile.at||0))) out.profile=s.profile;
    });
    return out;
  }
  function applyLocal(m){
    var st={}, tb={};
    Object.keys(m.status).forEach(function(k){ var v=m.status[k]; if(v.deleted) tb[k]=v.at; else st[k]={status:v.status, updated:v.updated, at:tsOf(v)}; });
    lsSet("c_status", st); lsSet("tomb_status", tb);
    try{ localStorage.setItem("jr_read", JSON.stringify(Object.keys(m.read).slice(-4000))); }catch(e){}
    if(m.profile){ lsSet("profile", m.profile.data); lsSet("profile_at", m.profile.at||0); }
  }
  var busy=false, timer=null;
  var JR = window.JRPWA = {
    msg: lsGet("sync_msg")||"",
    later: function(){ if(!tok()) return; clearTimeout(timer); timer=setTimeout(function(){ JR.sync(false); }, 4000); },
    note: function(t){ JR.msg=t; lsSet("sync_msg", t); var el=document.getElementById("jrSyncMsg"); if(el) el.textContent=t; },
    sync: function(manual){
      if(!tok()){ if(manual) JR.note("GitHub 토큰을 먼저 저장하세요"); return Promise.resolve(); }
      if(busy) return Promise.resolve(); busy=true;
      var before=JSON.stringify(localState()), sha=null, remote=null;
      return gh("repos/"+OWNER+"/"+SYNC_REPO+"/contents/state.json").then(function(r){
        if(r.status===404) return gh("repos/"+OWNER+"/"+SYNC_REPO).then(function(r2){ if(r2.status===404) throw new Error("norepo"); return null; });
        if(r.status===401||r.status===403) throw new Error("auth");
        if(!r.ok) throw new Error("http "+r.status);
        return r.json().then(function(j){ sha=j.sha; remote=JSON.parse(b64d(j.content)); });
      }).then(function(){
        var m=merge(remote, JSON.parse(before)), txt=JSON.stringify(m);
        applyLocal(m);
        var put = (remote&&JSON.stringify(merge(remote,null))===txt) ? Promise.resolve() :
          gh("repos/"+OWNER+"/"+SYNC_REPO+"/contents/state.json", {method:"PUT", body:Object.assign({message:"sync from phone", content:b64e(JSON.stringify(m,null,0))}, sha?{sha:sha}:{})})
            .then(function(r){ if(!r.ok) throw new Error(r.status===409||r.status===422?"conflict":"http "+r.status); });
        return put.then(function(){
          var d=new Date(); JR.note("마지막 동기화 "+(d.getMonth()+1)+"/"+d.getDate()+" "+String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0"));
          if(JSON.stringify(localState())!==before){ try{ sessionStorage.setItem("jr_synced","1"); }catch(e){} location.reload(); }
        });
      }).catch(function(e){
        var m=String(e&&e.message||e);
        JR.note(m==="norepo"?"동기화 저장소가 없습니다. GitHub에 비공개 저장소 job-radar-sync를 만드세요 (지금은 이 폰에만 저장됨)":
                m==="auth"?"토큰 권한이 없습니다. job-radar-sync의 Contents 읽기·쓰기 권한을 확인하세요":
                m==="conflict"?"다른 기기와 동시에 저장됐습니다. 다시 동기화를 눌러 주세요":"동기화 실패 ("+m+"). 인터넷 연결을 확인하세요");
      }).then(function(){ busy=false; });
    },
    collect: function(){
      if(!tok()){ window.open("https://github.com/"+OWNER+"/"+APP_REPO+"/actions/workflows/job-radar-collect.yml", "_blank"); return Promise.resolve("GitHub에서 Run workflow를 누르면 수집이 시작됩니다"); }
      return gh("repos/"+OWNER+"/"+APP_REPO+"/actions/workflows/job-radar-collect.yml/dispatches", {method:"POST", body:{ref:"main"}})
        .then(function(r){ return r.status===204?"수집을 시작했습니다. 10~20분 뒤 새로고침하세요":r.status===401||r.status===403||r.status===404?"토큰에 Claude 저장소 Actions 쓰기 권한이 없습니다":"요청 실패 ("+r.status+")"; },
              function(){ return "요청 실패. 인터넷 연결을 확인하세요"; });
    },
    settingsHtml: function(){
      var has=!!tok();
      return '<details'+(has?' open':'')+'><summary class="gh" style="cursor:pointer;list-style:none"><b class="w">SYNC</b><span>// 선택 · 폰↔Claude 동기화</span></summary>'+
        '<p class="note">토큰 없이도 앱은 그대로 쓸 수 있습니다 (저장은 이 폰에만). 폰과 Claude 버전을 맞추고 싶을 때만 설정하세요.</p>'+
        '<label class="note" for="jrTok">GitHub 토큰 (이 폰에만 저장). 권한: job-radar-sync는 Contents 읽기·쓰기, Claude는 Actions 읽기·쓰기.</label>'+
        '<input id="jrTok" type="password" autocomplete="off" placeholder="'+(has?"저장됨 · 바꾸려면 새로 붙여넣기":"github_pat_...")+'" style="width:100%;height:40px;margin-top:8px;padding:0 10px;border:1px solid var(--line);border-radius:2px;background:var(--paper);color:var(--ink);font:500 13px/1 var(--mono)">'+
        '<div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn" id="jrTokSave">토큰 저장</button><button class="btn" id="jrSyncNow">지금 동기화</button>'+(has?'<button class="btn ghost" id="jrTokDel">토큰 지우기</button>':'')+'</div>'+
        '<p class="note" id="jrSyncMsg">'+(JR.msg||(has?"아직 동기화하지 않았습니다":"토큰이 없으면 이 폰에만 저장됩니다"))+'</p>'+'</details>';
    }
  };
  document.addEventListener("click", function(e){
    var b=e.target.closest&&e.target.closest("button"); if(!b) return;
    if(b.id==="jrTokSave"){ var v=(document.getElementById("jrTok").value||"").trim(); if(!v){ JR.note("토큰을 붙여넣어 주세요"); return; } try{ localStorage.setItem("jr_gh_token", v); }catch(_){} document.getElementById("jrTok").value=""; JR.note("토큰을 저장했습니다. 동기화 중…"); JR.sync(true); }
    if(b.id==="jrTokDel"){ try{ localStorage.removeItem("jr_gh_token"); }catch(_){} JR.note("토큰을 지웠습니다"); }
    if(b.id==="jrSyncNow"){ JR.note("동기화 중…"); JR.sync(true); }
  });
  document.addEventListener("visibilitychange", function(){ if(document.visibilityState==="hidden") JR.sync(false); });
  addEventListener("load", function(){ var again=false; try{ again=sessionStorage.getItem("jr_synced"); sessionStorage.removeItem("jr_synced"); }catch(e){} if(!again) setTimeout(function(){ JR.sync(false); }, 1500); });
  window.claude = { use:function(name){ return Promise.resolve(name==="db" ? db : null); } };
})();
