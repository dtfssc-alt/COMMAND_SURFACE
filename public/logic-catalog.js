"use strict";
(function(root){
function parse(text){
 if(typeof text!=="string"||text.length>2000000)throw Error("一覧サイズ超過");
 const lines=text.replace(/^\uFEFF/,"").split(/\r\n|\n|\r/);
 if(lines.shift()!=="\tコマンド\tキー\tTouch Bar")throw Error("Logicの一覧形式ではありません");
 const rows=[],seen=new Set();let category="";
 for(const line of lines){
  if(!line.trim())continue;
  if(line.startsWith("- ")){category=line.slice(2).trim();if(!category||category.length>400)throw Error("分類名が不正");continue}
  const a=line.split("\t");if(!category||a.length!==4||a[0]||!a[1].trim()||a.slice(1).some(s=>s.length>400))throw Error("一覧の行形式が不正");
  const id="logic:"+JSON.stringify([category,a[1]]);
  if(seen.has(id))throw Error("同じ分類・名称の重複");seen.add(id);
  rows.push({id,category,label:a[1],key:a[2],touchBar:a[3]});
 }
 if(!rows.length||rows.length>10000)throw Error("一覧件数が不正");
 return rows;
}
root.LogicCatalog={parse};
})(typeof window!=="undefined"?window:globalThis);
