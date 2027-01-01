import os, sys, subprocess, webbrowser, secrets, threading, json, hashlib, io, datetime, traceback
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
register_heif_opener()
base=Path(__file__).resolve().parent
cache=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'PlacesPhotoCache'
cache.mkdir(exist_ok=True)
token=secrets.token_urlsafe(24)
state=dict(folder='',busy=False,count=0,errors=0,message='',version=0)
items={}
lock=threading.Lock()
workers=threading.Semaphore(2)

def gps(ex):
    try:
        g=ex.get_ifd(34853)
        def coord(i,refs,limit):
            ref=g[i-1]
            if isinstance(ref,bytes): ref=ref.decode().strip('\0')
            a,b,c=map(float,g[i])
            v=a+b/60+c/3600
            if ref not in list(refs) or not (0<=v<=limit and 0<=b<60 and 0<=c<60): raise ValueError
            return round(v if ref==refs[0] else -v,7)
        p=[coord(2,'NS',90),coord(4,'EW',180)]
        return p if any(p) else None
    except Exception: return None

def read(path,root):
    s=path.stat()
    key=hashlib.sha256(os.fsencode(str(path))+str((s.st_size,s.st_mtime_ns)).encode()).hexdigest()
    meta=cache/(key+'.json')
    try: d=json.loads(meta.read_text())
    except Exception:
        with Image.open(path) as im:
            ex=im.getexif()
            try: date=datetime.datetime.strptime(ex.get_ifd(34665).get(36867) or ex.get(306),'%Y:%m:%d %H:%M:%S').isoformat()
            except Exception: date=''
            d=dict(id=key,date=date,gps=gps(ex),camera=str(ex.get(272) or ''),size=' × '.join(map(str,im.size)))
        meta.write_text(json.dumps(d))
    return dict(d,name=path.name,album=str(path.parent.relative_to(root)),path=str(path))

def scan(root,deep):
    result={}
    def error(e): state['errors']+=1
    if not root.is_dir(): raise ValueError('Folder unavailable')
    state.update(count=0,errors=0,message='Reading photos…')
    for folder,dirs,files in os.walk(root,onerror=error):
        dirs[:]=[d for d in dirs if deep and not (Path(folder)/d).is_symlink() and not getattr(os.path,'isjunction',lambda p:False)(Path(folder)/d)]
        for f in files:
            p=Path(folder)/f
            if p.suffix.lower() not in ('.heic','.heif','.jpg','.jpeg','.png','.webp','.avif','.tif','.tiff','.bmp') or p.is_symlink(): continue
            try:
                d=read(p,root)
                result[d['id']]=d
                state['count']=len(result)
            except Exception as e: error(e)
    global items
    items=result
    state.update(folder=str(root),deep=deep,version=state['version']+1,message='')

def choose(refresh,deep):
    try:
        if refresh: folder=state['folder']
        else:
            code="""import tkinter as tk
from tkinter import filedialog
import sys
w=tk.Tk()
w.withdraw()
w.attributes('-topmost',True)
p=filedialog.askdirectory(parent=w,title='Choose a photo folder',mustexist=True)
sys.stdout.buffer.write(p.encode('utf8'))
w.destroy()"""
            folder=subprocess.check_output([sys.executable,'-c',code]).decode()
        if folder: scan(Path(folder),deep)
    except Exception:
        traceback.print_exc()
        state['message']='Cannot open folder. Check access and Python Tcl/Tk installation.'
    finally:
        state['busy']=False
        lock.release()

def preview(d,small):
    dest=cache/(d['id']+'.jpg')
    if small and dest.exists(): return dest.read_bytes()
    with workers, Image.open(d['path']) as photo:
        n=380 if small else 3200
        photo.thumbnail((n,n))
        img=ImageOps.exif_transpose(photo).convert('RGB')
        data=io.BytesIO()
        img.save(data,'JPEG',quality=85 if small else 94)
        b=data.getvalue()
        if small:
            tmp=dest.with_suffix('.'+secrets.token_hex(6))
            tmp.write_bytes(b)
            tmp.replace(dest)
        return b

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def reply(self,data,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def route(self):
        if self.headers.get('Host')!=self.server.address or not self.path.startswith('/'+token+'/'): return ''
        return self.path.split('/',2)[2]
    def do_POST(self):
        r=self.route()
        if r not in ['choose','refresh'] or self.headers.get('Origin')!='http://'+self.server.address: return self.send_error(403)
        if lock.acquire(False):
            state.update(busy=True,message='')
            threading.Thread(target=choose,args=(r=='refresh',self.headers.get('Deep')=='1'),daemon=True).start()
        self.reply(b'{}')
    def do_GET(self):
        r=self.route()
        try:
            if r=='index.html': return self.reply((base/r).read_bytes(),'text/html;charset=utf-8')
            if r in ('leaflet.js','leaflet.css'): return self.reply((base/r).read_bytes(),'text/javascript' if r.endswith('js') else 'text/css')
            if r=='status': return self.reply(json.dumps(state).encode())
            if r=='photos': return self.reply(json.dumps([{k:v for k,v in d.items() if k!='path'} for d in items.values()]).encode())
            if r.startswith(('thumb/','view/')):
                return self.reply(preview(items[r.split('/')[1]],r.startswith('thumb/')),'image/jpeg')
            self.send_error(404)
        except (BrokenPipeError,ConnectionResetError): pass
        except Exception: self.send_error(404)

def launch():
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    server.address='127.0.0.1:'+str(server.server_port)
    url='http://'+server.address+'/'+token+'/index.html'
    print('Places is running. Keep this window open. Press Ctrl+C to exit.\n'+url,flush=True)
    webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
if __name__=='__main__': launch()
