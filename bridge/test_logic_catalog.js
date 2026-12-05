const assert=require("node:assert/strict");require("../public/logic-catalog.js");
const head="\tコマンド\tキー\tTouch Bar\n";
const text=head+"- A\n\t再生\tR\t\n\t停止\t\t\n- B\n\t再生\t\t1\n";
const rows=LogicCatalog.parse(text);assert.equal(rows.length,3);assert.equal(rows[1].key,"");assert.notEqual(rows[0].id,rows[2].id);
assert.equal(LogicCatalog.parse(text.replaceAll("\n","\r\n"))[0].id,rows[0].id);
assert.equal(LogicCatalog.parse(text.replace("\tR\t","\tP\t"))[0].id,rows[0].id);
assert.throws(()=>LogicCatalog.parse("pbpaste"));assert.throws(()=>LogicCatalog.parse(text+"\t再生\tX\t\n"));assert.throws(()=>LogicCatalog.parse(head+"- A\n\t壊れた行\n"));
console.log("parser assertions passed");
