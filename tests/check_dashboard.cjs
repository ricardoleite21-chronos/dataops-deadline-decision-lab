const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { runInNewContext } = require("node:vm");
const assert = require("node:assert/strict");
const html = readFileSync(join(__dirname,"..","dashboard.html"),"utf8");
const payload = html.match(/id="dataset">([^]*?)<\/script>/)[1];
const js = html.match(/<script>([^]*?)<\/script>/)[1];
class Node {
  constructor(){ this.children=[]; this.style={}; this.events={}; this.textContent=""; }
  appendChild(c){this.children.push(c);}
  replaceChildren(){this.children=[];}
  addEventListener(type,fn){this.events[type]=fn;}
  setAttribute(name,value){this[name]=value;}
}
const nodes = new Map;
const get = k => {if(!nodes.has(k))nodes.set(k,new Node);return nodes.get(k)};
get("dataset").textContent=payload;
get("scenario").value="handoff";
get("budget").valueAsNumber=400;
runInNewContext(js,{document:{getElementById:get,createElement:()=>new Node},Intl});
assert.equal(get("winner").textContent,"Earlier warning");
assert.equal(get("rows").children.length,4);
assert.match(get("blocked").textContent,/03:20.*04:05.*04:56/);
function budget(x){get("budget").valueAsNumber=x;get("budget").events.input();}
function scenario(x){get("scenario").value=x;get("scenario").events.change();}
budget(290);assert.equal(get("winner").textContent,"Targeted retries");
budget(400);scenario("transient");assert.equal(get("winner").textContent,"Targeted retries");
scenario("shared-source");assert.equal(get("winner").textContent,"Upstream fix");
budget(200);assert.equal(get("winner").textContent,"No change");
budget(NaN);assert.equal(get("winner").textContent,"No change");
assert.doesNotMatch(html, /<script[^>]+src=|<link[^>]+href=/i);
console.log("Dashboard logic: six paths, blocked-demo timeline, table and self-contained loading verified in Node DOM harness.");
