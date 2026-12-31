# TaiwanLex MCP server (stdio, no dependencies). Wraps the TaiwanLex API.
import json, os, sys, urllib.parse, urllib.request
BASE=os.environ.get('TAIWANLEX_API_URL','https://taiwanlex-api.danielpanda19960118.workers.dev').rstrip('/')
def S(p,r=None): return {'type':'object','properties':p,'required':r or []}
TOOLS=[
 {'name':'taiwanlex_health','description':'Check TaiwanLex API health and dataset counts','inputSchema':S({})},
 {'name':'taiwanlex_lookup','description':'Look up a Taiwan Mandarin word or idiom','inputSchema':S({'word':{'type':'string'}},['word'])},
 {'name':'taiwanlex_search','description':'Search TaiwanLex headwords','inputSchema':S({'q':{'type':'string'},'limit':{'type':'number'}},['q'])},
 {'name':'taiwanlex_audit','description':'Audit text for mainlandisms and Taiwan Mandarin acceptance flags','inputSchema':S({'text':{'type':'string'}},['text'])}]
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
