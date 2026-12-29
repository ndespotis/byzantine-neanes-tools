"""Private, windowless Neanes (desktop version, Windows). Set NEANES_DIR if it is not in the usual place."""
import sys, os, json, time, queue, threading, subprocess
B = os.environ.get('NEANES_DIR') or os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'neanes')
B = B.replace('\\', '/').rstrip('/') + '/'
if not os.path.exists(B + 'resources/mcp/stdio-launcher.mjs'):
    raise SystemExit('Neanes not found in ' + B + ' - install the desktop version or set NEANES_DIR')
class Neanes:
    def __init__(s):
        s.p=subprocess.Popen([B+'Neanes.exe',B+'resources/mcp/stdio-launcher.mjs','--mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,'ELECTRON_RUN_AS_NODE':'1'})
        s.q=queue.Queue(); s.n=0; threading.Thread(target=lambda:[s.q.put(l) for l in s.p.stdout],daemon=True).start()
        s.rpc('initialize',dict(protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='check',version='1')))
        s.p.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n'); s.p.stdin.flush()
    def rpc(s,m,a,t=90):
        s.n+=1; s.p.stdin.write((json.dumps(dict(jsonrpc='2.0',id=s.n,method=m,params=a))+'\n').encode()); s.p.stdin.flush(); e=time.time()+t
        while True:
            r=json.loads(s.q.get(timeout=max(.1,e-time.time())))
            if r.get('id')==s.n: return r.get('result',r)
    def tool(s,name,**a):
        r=s.rpc('tools/call',dict(name=name,arguments=a)); return json.loads(r['content'][0]['text']) if 'content' in r else r
    def open(s,f):
        for _ in range(10):
            d=s.tool('open_document',filePath=os.path.abspath(f).replace('/','\\'))
            if d.get('success'): return d['result']
            time.sleep(1)
        raise RuntimeError(f+str(d)[:300])
    def close(s):
        s.p.stdin.close()
        try: s.p.wait(10)
        except Exception: s.p.terminate()
