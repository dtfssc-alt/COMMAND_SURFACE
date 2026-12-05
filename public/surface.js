"use strict";
const $=id=>document.getElementById(id);
const {initial,extra,categories}=window.SURFACE_CATALOG;
const builtin=[...initial,...extra], commands=[...builtin], byId=new Map(commands.map(c=>[c.id,c]));
const CATALOG_KEY="command-surface.catalog.v1";
const LOGIC_KEY="command-surface.logic-tsv.v1", STATE_KEY="command-surface.state.v2";
const baseCategoryCount=categories.length;
let logicText="",logicRows=[],logicError="",archivedRows=[];
function installLogic(text,archive=[]){
 const next=text?LogicCatalog.parse(text):[];
 const active=new Set(next.map(c=>c.id));
 const retired=new Map(archive.filter(c=>!active.has(c.id)).map(c=>[c.id,c]));
 for(const c of [...next,...retired.values()]){
 const old=byId.get(c.id);if(old){old.key=active.has(c.id)?c.key:"";old.touchBar=active.has(c.id)?c.touchBar:"";old.retired=!active.has(c.id);continue}
 const name="Logic："+c.category;let category=categories.indexOf(name);if(category<0){category=categories.length;categories.push(name)}
 const entry={...c,category,color:"gray",hostId:null,repeatable:false,logic:true,retired:!active.has(c.id)};
 if(entry.retired){entry.key="";entry.touchBar=""}
 commands.push(entry);byId.set(entry.id,entry)}
 for(const c of commands)if(c.logic&&!active.has(c.id)){c.retired=true;c.key="";c.touchBar=""}
 logicText=text;logicRows=next;archivedRows=[...retired.values()];
}
let state=null, recoveryLocked=false;
try{
 const raw=localStorage.getItem(STATE_KEY);
 if(raw){state=JSON.parse(raw);if(!state||state.version!==2)throw Error("保存形式が不正");LogicCatalog.validateArchive(state.archive||[]);installLogic(state.logicTSV||"",state.archive||[])}
 else {const text=localStorage.getItem(LOGIC_KEY);if(text)installLogic(text)}
}catch(e){state=null;recoveryLocked=true;logicError="保存データの復元不可（上書き停止）："+e.message}
function snapshot(nextTiles=tiles,text=logicText,archive=archivedRows,local=commands.filter(c=>c.local).map(({label,category})=>({label,category}))){
 return {version:2,tiles:nextTiles,logicTSV:text,archive,local};
}
function persist(data, recovery=false){if(recoveryLocked&&!recovery)throw Error("復元エラー：バックアップを読み込んでください");localStorage.setItem(STATE_KEY,JSON.stringify(data))}
function importLogic(text){
 const next=LogicCatalog.parse(text), active=new Set(next.map(c=>c.id));
 const referenced=new Set(tiles.filter(Boolean).map(t=>t.id));
 const archive=[...logicRows,...archivedRows].filter(c=>!active.has(c.id)&&referenced.has(c.id)).map(c=>({...c,key:"",touchBar:""}));
 persist(snapshot(tiles,text,archive));installLogic(text,archive);
}
function mergeCatalog(entries){let count=0;for(const e of entries){if(!e||typeof e.label!=="string"||!e.label.trim()||e.label.length>400||!Number.isInteger(e.category)||e.category<0||e.category>=categories.length)continue;const label=e.label.trim();const same=commands.find(c=>c.label===label&&c.category===e.category);if(same)continue;const id="local:"+e.category+":"+label;const c={id,label,category:e.category,color:"gray",hostId:null,repeatable:false,local:true};if(!byId.has(id)){commands.push(c);byId.set(id,c);count++}}return count}
try{const saved=state?state.local:JSON.parse(localStorage.getItem(CATALOG_KEY)||"[]");if(Array.isArray(saved))mergeCatalog(saved.slice(0,10000))}catch(e){console.warn(e)}
function parseCatalog(text,defaultCategory){const out=[];let cat=defaultCategory;for(const raw of text.split(/\r?\n/)){const line=raw.trim();if(!line)continue;if(/^\[\d+\]$/.test(line)){const k=Number(line.slice(1,-1));if(k>=0&&k<baseCategoryCount){cat=k;continue}}if(categories.slice(0,baseCategoryCount).includes(line)){cat=categories.indexOf(line);continue}out.push({label:line,category:cat})}return out}

const palette={red:"#ff3b30",yellow:"#ffcc00",green:"#30c557",cyan:"#55c5ec",blue:"#007aff",purple:"#af52de",gray:"#929297"};
const KEY="command-surface.layout.v1", VERSION="β0.0.7-dry-run";
let editing=false, selected=null, category=null, drag=null, toastTimer, pointers=new Set(), multi=false;
const defaults=()=>initial.map(({id,color})=>({id,color}));
function validate(x){if(!x||x.version!==1||!Array.isArray(x.tiles)||x.tiles.length!==24)throw Error("配置形式が違います");return x.tiles.map(t=>{if(t===null)return null;if(!t||!byId.has(t.id)||!Object.hasOwn(palette,t.color))throw Error("未対応のコマンドまたは色");return {id:t.id,color:t.color}})}
let tiles=defaults();
try{const raw=localStorage.getItem(KEY);if(state)tiles=validate({version:1,tiles:state.tiles});else if(raw)tiles=validate(JSON.parse(raw))}catch(e){recoveryLocked=true;logicError="盤面の復元不可（上書き停止）："+e.message}
function changeTiles(next){try{persist(snapshot(next));tiles=next;return true}catch(e){notify("自動保存不可：変更を取り消しました");return false}}
function notify(s){clearTimeout(toastTimer);$("toast").textContent=s;$("toast").hidden=false;toastTimer=setTimeout(()=>$("toast").hidden=true,1400)}
const hostAdapter=(()=>{
  let token="", generation=0, busy=false;
  const local=location.protocol==="http:"&&location.hostname==="127.0.0.1";
  async function request(path,options={}){
    const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),1500);
    try{
      const response=await fetch(path,{...options,signal:controller.signal,cache:"no-store",redirect:"error",credentials:"omit"});
      return {status:response.status,data:await response.json()};
    }finally{clearTimeout(timer)}
  }
  function disconnect(){generation++;token="";busy=false}
  return {
    get connected(){return !!token}, local,
    disconnect,
    async connect(value){
      disconnect();const g=generation;
      if(!local||typeof value!=="string"||!/^[-_A-Za-z0-9]{43}$/.test(value))return false;
      try{
        const r=await request("/api/status");
        if(g!==generation||r.status!==200||r.data.mode!=="dry-run"||r.data.execution!==false||r.data.protocol!==1)return false;
        token=value;return true; // Token validation occurs on first command.
      }catch(e){return false}
    },
    async execute(id){
      if(!token)return {ok:false,reason:"未接続"};
      if(busy)return {ok:false,silent:true};
      busy=true;const g=generation;
      try{
        const r=await request("/api/command",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+token},body:JSON.stringify({id})});
        if(g!==generation)return {ok:false,silent:true};
        if(r.status===422)return {ok:false,reason:"試験対象外"};
        if(r.status!==200||r.data.ok!==true||r.data.executed!==false||r.data.mode!=="dry-run"||r.data.id!==id){disconnect();return {ok:false,reason:"認証または通信エラー・切断"}}
        return {ok:true,dryRun:true};
      }catch(e){if(g===generation)disconnect();return {ok:false,reason:"通信失敗・切断（再送なし）"}}
      finally{if(g===generation)busy=false}
    }
  };
})();
// Exact category + label only. These are dry-run aliases, NOT Apple internal IDs.
const DRY_RUN_GLOBAL={"再生":"play","停止":"stop","再生または停止":"play-stop","サイクルモードを切り替え":"cycle","ロケータ/ループのおおよその位置をリージョン/イベント/マーキーで設定してサイクル/ループを有効にする":"locators","早戻し":"rewind","早送り":"forward","録音":"record","選択した項目から再生":"play-selection","保存":"save"};
function dryRunId(id){const c=byId.get(id);if(!c?.logic)return id;const pair=JSON.parse(id.slice(6));return pair[0]==="グローバルコマンド"&&Object.hasOwn(DRY_RUN_GLOBAL,pair[1])?DRY_RUN_GLOBAL[pair[1]]:id;}
async function execute(id,node){if(!id)return;if(recoveryLocked){notify("復元異常・実行停止");return}if(byId.get(id)?.retired){notify("旧一覧の命令・再割当が必要");return}if(node){node.classList.add("flash");clearTimeout(node._flashTimer);node._flashTimer=setTimeout(()=>node.classList.remove("flash"),150)}const result=await hostAdapter.execute(dryRunId(id));if(result.dryRun)notify("試験受信・未実行："+(byId.get(id)?.label||id));else if(!result.ok&&!result.silent)notify(result.reason+"："+(byId.get(id)?.label||id))}
function render(){for(const [root,offset,count] of [[$("tiles"),0,18],[$("fixed"),18,6]]){root.replaceChildren();for(let i=offset;i<offset+count;i++){const t=tiles[i],b=document.createElement("button");b.className="tile"+(!t?" empty":"");b.dataset.i=i;b.dataset.color=t?.color||"gray";b.textContent=t?(byId.get(t.id).retired?"⚠ ":"")+byId.get(t.id).label:"";b.setAttribute("aria-label",t?byId.get(t.id).label:"空のセル "+(i+1));b.addEventListener("click",e=>{if(e.detail!==0)return;if(editing)openTile(i);else execute(t?.id,b)});root.append(b)}}}
function setEdit(v){closePop();editing=v;$("bar").hidden=v;$("editbar").hidden=!v;render()}
function row(label,fn,opt={}){const b=document.createElement("button");b.className="row"+(opt.class?" "+opt.class:"");b.textContent=label;b.disabled=!!opt.disabled;if(opt.chev){const s=document.createElement("span");s.className="chev";s.textContent="›";b.append(s)}if(fn)b.onclick=fn;return b}
function closePop(){$("popover").hidden=true;$("shade").hidden=true;selected=null;category=null}
function position(anchor,menu=false){const p=$("popover"),a=anchor.getBoundingClientRect(),w=p.offsetWidth,h=p.offsetHeight;const leftSide=a.right+w+16>innerWidth&&a.left>w+12;let x=menu?innerWidth-w-12:leftSide?a.left-w-12:a.right+12;let y=menu?a.bottom+4:a.top+a.height/2-h/2;x=Math.max(8,Math.min(x,innerWidth-w-8));y=Math.max(8,Math.min(y,innerHeight-h-8));p.style.left=x+"px";p.style.top=y+"px";p.style.setProperty("--arrow",Math.max(14,Math.min(h-22,a.top+a.height/2-y-9))+"px");p.classList.toggle("left",leftSide);p.classList.toggle("menu",menu)}
function showPop(anchor,menu=false){$("shade").hidden=false;$("popover").hidden=false;position(anchor,menu)}
function openTile(i){selected=i;category=null;const p=$("popover");p.replaceChildren();const search=document.createElement("div");search.className="search";const input=document.createElement("input");input.type="search";input.placeholder="検索";input.setAttribute("aria-label","キーコマンドを検索");search.append(input);p.append(search);const del=row("キーコマンドを削除",()=>{const next=tiles.slice();next[i]=null;if(changeTiles(next)){closePop();render()}},{class:"delete",disabled:!tiles[i]});p.append(del);const gap=document.createElement("div");gap.className="sectiongap";p.append(gap);const rows=document.createElement("div");rows.className="rows";p.append(rows);
function fill(){rows.replaceChildren();const q=input.value.normalize("NFKC").trim().toLocaleLowerCase();if(!q&&category===null){categories.forEach((name,k)=>{if(!logicRows.length||k>=baseCategoryCount||commands.some(c=>c.local&&c.category===k))rows.append(row(name.replace(/^Logic：/,""),()=>{category=k;fill()},{chev:true}))});return}if(category!==null&&!q)rows.append(row("‹ カテゴリー",()=>{category=null;fill()},{class:"back"}));const list=commands.filter(c=>!c.retired&&(!logicRows.length||c.logic||c.local)&&(q?q.split(/\s+/).every(word=>c.label.normalize("NFKC").toLocaleLowerCase().includes(word)):c.category===category));if(!list.length){const note=document.createElement("div");note.className="muted";note.textContent="試作カタログに該当項目なし";rows.append(note)}for(const c of list){const b=row(c.label,()=>{const next=tiles.slice();next[i]={id:c.id,color:tiles[i]?.color||c.color};if(changeTiles(next)){closePop();render()}});if(tiles[i]?.id===c.id){const mark=document.createElement("span");mark.className="chosen";mark.textContent="✓";b.append(mark)}rows.append(b)}}
input.oninput=fill;fill();const pal=document.createElement("div");pal.className="palette";for(const [name,color] of Object.entries(palette)){const b=document.createElement("button");b.className="swatch"+(tiles[i]?.color===name?" selected":"");b.style.background=color;b.style.color=color;b.setAttribute("aria-label",name);b.disabled=!tiles[i];b.onclick=()=>{const next=tiles.slice();next[i]={...tiles[i],color:name};if(changeTiles(next)){render();openTile(i)}};pal.append(b)}p.append(pal);showPop(document.querySelector('[data-i="'+i+'"]'))}
function menu(){const p=$("popover");p.replaceChildren();const rows=document.createElement("div");rows.className="rows";rows.append(row("キーコマンドを編集",()=>setEdit(true)),row("Logicキーコマンド一覧を読み込む",()=>{closePop();$("logicfile").click()}),row("コマンド一覧を追加",catalogMenu),row("配置を書き出す",exportLayout),row("配置を読み込む",()=>{closePop();$("file").click()}),row("参考配置に戻す",()=>{if(confirm("現在の配置を参考配置に置き換えますか？")){if(changeTiles(defaults()))render()}closePop()}));if(hostAdapter.local)rows.append(row(hostAdapter.connected?"通信試験を切断":"通信試験に接続",async()=>{closePop();if(hostAdapter.connected){hostAdapter.disconnect();notify("切断しました");return}const token=prompt("Macに表示された試験トークン（Logicは操作しません）");if(token===null)return;notify(await hostAdapter.connect(token.trim())?"試験接続・命令は実行しません":"試験接続不可")}));const note=document.createElement("div");note.className="muted";note.textContent="COMMAND SURFACE "+VERSION+" · GUI試作 / Logic未接続 · "+(logicRows.length?logicRows.length+"件（Logic一覧）":commands.length+"件（暫定）");rows.append(note);p.append(rows);showPop($("settings"),true)}
function catalogMenu(){const p=$("popover");p.replaceChildren();const panel=document.createElement("div");panel.className="catalog-panel";const label=document.createElement("div");label.textContent="コマンド名の追加（ローカル保存）";panel.append(label);const select=document.createElement("select");categories.slice(0,baseCategoryCount).forEach((name,i)=>{const o=document.createElement("option");o.value=i;o.textContent=name;select.append(o)});panel.append(select);const area=document.createElement("textarea");area.placeholder="1行につき1コマンド名。\n分類名の行、または [0]〜[10] で分類を変更できます。";area.rows=8;panel.append(area);const note=document.createElement("div");note.className="muted";note.textContent="名称リスト専用。Logicの生のコピー形式はまだ未検証。実行IDは登録されません。";panel.append(note);panel.append(row("追加する",()=>{const entries=parseCatalog(area.value,Number(select.value));if(!entries.length){notify("コマンド名を入力してください");return}if(entries.length>10000||entries.some(e=>e.label.length>400)){notify("件数または文字数が上限を超えています");return}if(!confirm(entries.length+"行を追加しますか？"))return;const local=snapshot().local;const seen=new Set(commands.map(c=>JSON.stringify([c.category,c.label])));const fresh=[];for(const e of entries){const label=e.label.trim(),k=JSON.stringify([e.category,label]);if(!seen.has(k)){seen.add(k);fresh.push({label,category:e.category})}}try{persist(snapshot(tiles,logicText,archivedRows,[...local,...fresh]))}catch(e){notify("一覧を保存できません");return}const count=mergeCatalog(fresh);closePop();notify(count+"件追加しました")}),row("戻る",menu,{class:"back"}));p.append(panel);showPop($("settings"),true)}
$("logicfile").onchange=async e=>{try{const file=e.target.files[0];if(!file)return;if(file.size>2000000)throw Error("一覧サイズ超過");const text=await file.text();const next=LogicCatalog.parse(text);if(!confirm(next.length+"件のLogic一覧を読み込み、自動保存しますか？"))return;importLogic(text);render();notify(next.length+"件を自動保存しました")}catch(e){notify("一覧読み込み不可："+e.message)}finally{e.target.value=""}};
function exportLayout(){if(recoveryLocked){notify("復元異常のため現在の盤面を書き出せません");return}const url=URL.createObjectURL(new Blob([JSON.stringify(snapshot(),null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="command-surface-layout.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);closePop()}
$("file").onchange=async e=>{try{
 const f=e.target.files[0];if(!f)return;if(f.size>8000000)throw Error("バックアップサイズ超過");const data=JSON.parse(await f.text());
 if(!data||![1,2].includes(data.version)||!Array.isArray(data.tiles)||data.tiles.length!==24)throw Error("配置形式が違います");
 const text=data.logicTSV||"",next=text?LogicCatalog.parse(text):[],archive=LogicCatalog.validateArchive(data.archive||[]);
 const local=data.version===2?data.local:(data.catalog||[]);
 if(!Array.isArray(local)||local.length>10000)throw Error("追加一覧形式が不正");
 // Local legacy entries use numeric categories. Rebuild categories in TSV order;
 // refuse ambiguous legacy categories rather than silently assign a different command.
 const categoryNames=[...categories.slice(0,baseCategoryCount)];
 for(const c of [...next,...archive]){const name="Logic："+c.category;if(!categoryNames.includes(name))categoryNames.push(name)}
 const known=new Set(builtin.map(c=>c.id));for(const c of [...next,...archive])known.add(c.id);
 for(const c of local){if(!c||typeof c.label!=="string"||!c.label.trim()||c.label.length>400||!Number.isInteger(c.category)||c.category<0||c.category>=baseCategoryCount)throw Error("追加一覧の分類が不正");known.add("local:"+c.category+":"+c.label.trim())}
 for(const t of data.tiles){if(t!==null&&(!t||!known.has(t.id)||!Object.hasOwn(palette,t.color)))throw Error("未対応のコマンドまたは色")}
 if(!confirm("現在の配置と一覧をバックアップに置き換えますか？"))return;
 persist(snapshot(data.tiles,text,archive,local),true);location.reload();
}catch(e){notify("読み込み不可："+e.message)}finally{e.target.value=""}};
$("settings").onclick=menu;$("done").onclick=()=>setEdit(false);$("shade").onclick=closePop;$("views").onclick=()=>notify("キーコマンド表示のみ");document.querySelectorAll("[data-cmd]").forEach(b=>b.onclick=()=>execute(b.dataset.cmd,b));window.addEventListener("resize",closePop);document.addEventListener("keydown",e=>{if(e.key==="Escape")closePop()});
function endDrag(){if(!drag)return;clearTimeout(drag.timer);clearInterval(drag.repeat);document.querySelectorAll(".dragging,.target").forEach(n=>n.classList.remove("dragging","target"));drag=null}
function tileAt(x,y){return document.elementFromPoint(x,y)?.closest(".tile")}
let chord=null;
function resetGesture(){endDrag();pointers.clear();multi=false;chord=null}
$("surface").addEventListener("pointerdown",e=>{const b=e.target.closest(".tile");if(!b||e.button!==0)return;e.preventDefault();const i=Number(b.dataset.i);pointers.add(e.pointerId);b.setPointerCapture(e.pointerId);if(pointers.size>1){const d=drag;multi=true;if(pointers.size===2&&editing&&d&&!d.held&&!d.cancel&&d.i===i&&e.pointerType==="touch"){chord={i,started:performance.now(),positions:new Map([[d.id,[d.x,d.y]],[e.pointerId,[e.clientX,e.clientY]]]),valid:true}}else if(chord)chord.valid=false;endDrag();return}drag={id:e.pointerId,i,b,x:e.clientX,y:e.clientY,held:false};const cmd=byId.get(tiles[i]?.id);if(editing&&cmd){drag.timer=setTimeout(()=>{if(drag){drag.held=true;b.classList.add("dragging")}},330)}else if(!editing&&cmd?.repeatable){drag.timer=setTimeout(()=>{if(drag&&!drag.cancel){drag.held=true;execute(cmd.id,b);drag.repeat=setInterval(()=>execute(cmd.id,b),160)}},380)}});
$("surface").addEventListener("pointermove",e=>{if(chord){const pos=chord.positions.get(e.pointerId);if(pos&&Math.hypot(e.clientX-pos[0],e.clientY-pos[1])>15)chord.valid=false}if(!drag||e.pointerId!==drag.id)return;if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>12&&!drag.held){clearTimeout(drag.timer);drag.cancel=true}if(!editing&&drag.held&&tileAt(e.clientX,e.clientY)!==drag.b){endDrag();return}if(editing&&drag.held){document.querySelectorAll(".target").forEach(n=>n.classList.remove("target"));tileAt(e.clientX,e.clientY)?.classList.add("target")}});
function up(e,cancel=false){pointers.delete(e.pointerId);if(multi){if(chord){if(cancel||Number(tileAt(e.clientX,e.clientY)?.dataset.i)!==chord.i)chord.valid=false;if(!pointers.size&&chord.valid&&performance.now()-chord.started<500)execute(tiles[chord.i]?.id,document.querySelector('[data-i="'+chord.i+'"]'))}if(!pointers.size){multi=false;chord=null}endDrag();return}if(!drag||drag.id!==e.pointerId)return;const d=drag;const target=tileAt(e.clientX,e.clientY);endDrag();if(cancel)return;if(editing&&d.held){if(target){const j=Number(target.dataset.i);if(j!==d.i){const next=tiles.slice();[next[d.i],next[j]]=[next[j],next[d.i]];if(changeTiles(next))render()}}return}if(d.held||d.cancel||!target||Number(target.dataset.i)!==d.i)return;if(editing)openTile(d.i);else execute(tiles[d.i]?.id,d.b)}
$("surface").addEventListener("pointerup",e=>up(e));$("surface").addEventListener("pointercancel",e=>up(e,true));$("surface").addEventListener("lostpointercapture",e=>{if(pointers.has(e.pointerId))resetGesture()});window.addEventListener("blur",resetGesture);document.addEventListener("visibilitychange",()=>{if(document.hidden)resetGesture()});$("surface").addEventListener("contextmenu",e=>{if(e.target.closest(".tile"))e.preventDefault()});
render();
if(logicError){notify(logicError);const n=document.createElement("div");n.setAttribute("role","alert");n.textContent=logicError;n.style.cssText="position:fixed;bottom:0;left:0;right:0;background:#8b2424;color:white;padding:8px;text-align:center;z-index:20;pointer-events:none";document.body.append(n)}
