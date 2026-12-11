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
        f(); return function(){ live=false; };
      },
      set:function(data){ return w(function(){
        if(col==="profile") lsSet("profile", data);
        else if(LOCAL[col]){ var m=lsGet("c_"+col)||{}; m[id]=data; lsSet("c_"+col, m); }
      }); },
      delete:function(){ return w(function(){ if(LOCAL[col]){ var m=lsGet("c_"+col)||{}; delete m[id]; lsSet("c_"+col, m); } }); }
    };
  }
  function w(fn){ try{ fn(); return Promise.resolve(); }catch(e){ return Promise.reject(e); } }
  var db = { collection:collection, doc:doc };
  // the profile ("스펙 가져오기") is stored under localStorage jr_pwa_profile
  window.claude = { use:function(name){ return Promise.resolve(name==="db" ? db : null); } };
})();
