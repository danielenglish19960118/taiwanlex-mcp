#!/usr/bin/env node
// TaiwanLex MCP server (stdio, no dependencies). Wraps the TaiwanLex API.
import readline from "node:readline";
const BASE=(process.env.TAIWANLEX_API_URL||"https://taiwanlex-api.danielpanda19960118.workers.dev").replace(/\/$/,"");
const S=(p,r)=>({type:"object",properties:p,required:r||[]});
const tools=[
{name:"taiwanlex_health",description:"Check TaiwanLex API health and dataset counts. Use first to verify the API is reachable before lookup, search, or audit calls. Takes no arguments. Example: {}.",inputSchema:S({})},
{name:"taiwanlex_lookup",description:"Look up one Taiwan Mandarin word or idiom and return its zhuyin (Bopomofo), pinyin, register, and usage notes. Use when you already know the exact headword; use taiwanlex_search instead for partial or exploratory queries. Example: {\"word\":\"捷運\"}.",inputSchema:S({word:{type:"string",description:"Exact Taiwan Mandarin headword to look up, in Traditional Chinese characters, e.g. 捷運 or 軟體."}},["word"])},
{name:"taiwanlex_search",description:"Search TaiwanLex headwords by prefix or substring to discover candidate entries. Use when the exact headword is unknown or you want related terms, then call taiwanlex_lookup for full details of a chosen entry. Example: {\"q\":\"捷\",\"limit\":10}.",inputSchema:S({q:{type:"string",description:"Search text matched against headwords by prefix or substring, e.g. 捷 or 電腦."},limit:{type:"number",description:"Maximum number of matching headwords to return. Defaults to 20."}},["q"])},
{name:"taiwanlex_audit",description:"Audit a passage of Chinese text for mainlandisms (mainland-variant terms) and Taiwan Mandarin acceptance flags, with suggested Taiwan equivalents. Use to check or localize text for a Taiwan audience before publishing. Example: {\"text\":\"這個軟件很好用\"}.",inputSchema:S({text:{type:"string",description:"Chinese text passage to audit for mainland-variant terms, e.g. a sentence or paragraph intended for Taiwan readers."}},["text"])}];
async function api(path,opts){const r=await fetch(BASE+path,opts);const t=await r.text();if(!r.ok)throw new Error("TaiwanLex API "+r.status+": "+t);return t;}
async function call(name,a={}){
if(name==="taiwanlex_health")return api("/health");
if(name==="taiwanlex_lookup")return api("/lookup?word="+encodeURIComponent(a.word||""));
if(name==="taiwanlex_search")return api("/search?q="+encodeURIComponent(a.q||"")+"&limit="+(a.limit||20));
if(name==="taiwanlex_audit")return api("/audit",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({text:a.text||""})});
throw new Error("Unknown tool: "+name);}
const send=o=>process.stdout.write(JSON.stringify(o)+"\n");
const rl=readline.createInterface({input:process.stdin});
rl.on("line",async line=>{if(!line.trim())return;let m;try{m=JSON.parse(line)}catch{return}
const{id,method,params}=m;
try{
if(method==="initialize")send({jsonrpc:"2.0",id,result:{protocolVersion:params?.protocolVersion||"2024-11-05",capabilities:{tools:{}},serverInfo:{name:"taiwanlex-mcp",version:"1.0.0"}}});
else if(method==="tools/list")send({jsonrpc:"2.0",id,result:{tools}});
else if(method==="tools/call"){const text=await call(params.name,params.arguments);send({jsonrpc:"2.0",id,result:{content:[{type:"text",text}]}});}
else if(method==="ping")send({jsonrpc:"2.0",id,result:{}});
else if(id!==undefined)send({jsonrpc:"2.0",id,error:{code:-32601,message:"Method not found: "+method}});
}catch(e){if(id!==undefined)send({jsonrpc:"2.0",id,result:{content:[{type:"text",text:String(e.message||e)}],isError:true}});}});
