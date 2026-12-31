# TaiwanLex MCP server (stdio, no dependencies). Wraps the TaiwanLex API.
import json, os, sys, urllib.parse, urllib.request
BASE=os.environ.get('TAIWANLEX_API_URL','https://taiwanlex-api.danielpanda19960118.workers.dev').rstrip('/')
def S(p,r=None): return {'type':'object','properties':p,'required':r or []}
TOOLS=[
{'name':'taiwanlex_health','description':'Check TaiwanLex API health and dataset counts. Use first to verify the API is reachable before lookup, search, or audit calls. Takes no arguments. Example: {}.','inputSchema':S({})},
{'name':'taiwanlex_lookup','description':'Look up one Taiwan Mandarin word or idiom and return its zhuyin (Bopomofo), pinyin, register, and usage notes. Use when you already know the exact headword; use taiwanlex_search instead for partial or exploratory queries. Example: {"word":"捷運"}.','inputSchema':S({'word':{'type':'string','description':'Exact Taiwan Mandarin headword to look up, in Traditional Chinese characters, e.g. 捷運 or 軟體.'}},['word'])},
{'name':'taiwanlex_search','description':'Search TaiwanLex headwords by prefix or substring to discover candidate entries. Use when the exact headword is unknown or you want related terms, then call taiwanlex_lookup for full details of a chosen entry. Example: {"q":"捷","limit":10}.','inputSchema':S({'q':{'type':'string','description':'Search text matched against headwords by prefix or substring, e.g. 捷 or 電腦.'},'limit':{'type':'number','description':'Maximum number of matching headwords to return. Defaults to 20.'}},['q'])},
{'name':'taiwanlex_audit','description':'Audit a passage of Chinese text for mainlandisms (mainland-variant terms) and Taiwan Mandarin acceptance flags, with suggested Taiwan equivalents. Use to check or localize text for a Taiwan audience before publishing. Example: {"text":"這個軟件很好用"}.','inputSchema':S({'text':{'type':'string','description':'Chinese text passage to audit for mainland-variant terms, e.g. a sentence or paragraph intended for Taiwan readers.'}},['text'])}]
def api(path,data=None):
 req=urllib.request.Request(BASE+path,data=data,headers={'content-type':'application/json'})
 with urllib.request.urlopen(req,timeout=30) as r: return r.read().decode()
def call(name,a):
 a=a or {}
 if name=='taiwanlex_health': return api('/health')
 if name=='taiwanlex_lookup': return api('/lookup?word='+urllib.parse.quote(a.get('word','')))
 if name=='taiwanlex_search': return api('/search?q='+urllib.parse.quote(a.get('q',''))+'&limit='+str(a.get('limit',20)))
 if name=='taiwanlex_audit': return api('/audit',json.dumps({'text':a.get('text','')}).encode())
 raise ValueError('Unknown tool: '+name)
def send(o): sys.stdout.write(json.dumps(o)+'\n'); sys.stdout.flush()
def main():
 for line in sys.stdin:
  if not line.strip(): continue
  try: m=json.loads(line)
  except Exception: continue
  mid,method,params=m.get('id'),m.get('method'),m.get('params') or {}
  try:
   if method=='initialize': send({'jsonrpc':'2.0','id':mid,'result':{'protocolVersion':params.get('protocolVersion','2024-11-05'),'capabilities':{'tools':{}},'serverInfo':{'name':'taiwanlex-mcp','version':'1.0.0'}}})
   elif method=='tools/list': send({'jsonrpc':'2.0','id':mid,'result':{'tools':TOOLS}})
   elif method=='tools/call': send({'jsonrpc':'2.0','id':mid,'result':{'content':[{'type':'text','text':call(params.get('name'),params.get('arguments'))}]}})
   elif method=='ping': send({'jsonrpc':'2.0','id':mid,'result':{}})
   elif mid is not None: send({'jsonrpc':'2.0','id':mid,'error':{'code':-32601,'message':'Method not found: '+str(method)}})
  except Exception as e:
   if mid is not None: send({'jsonrpc':'2.0','id':mid,'result':{'content':[{'type':'text','text':str(e)}],'isError':True}})
if __name__=='__main__': main()
