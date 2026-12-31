#!/usr/bin/env node
// TaiwanLex MCP server (stdio, no dependencies). Wraps the TaiwanLex API.
import readline from "node:readline";
const BASE=(process.env.TAIWANLEX_API_URL||"https://taiwanlex-api.danielpanda19960118.workers.dev").replace(/\/$/,"");
const S=(p,r)=>({type:"object",properties:p,required:r||[]});
const tools=[
{name:"taiwanlex_health",description:"Check TaiwanLex API health and dataset counts",inputSchema:S({})},
{name:"taiwanlex_lookup",description:"Look up a Taiwan Mandarin word or idiom (zhuyin, pinyin, register, usage)",inputSchema:S({word:{type:"string"}},["word"])},
{name:"taiwanlex_search",description:"Search TaiwanLex headwords by prefix or substring",inputSchema:S({q:{type:"string"},limit:{type:"number"}},["q"])},
{name:"taiwanlex_audit",description:"Audit text for mainlandisms and Taiwan Mandarin acceptance flags",inputSchema:S({text:{type:"string"}},["text"])}];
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
