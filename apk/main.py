# -*- coding: utf-8 -*-
"""Skoda Trafik Yarisi 3D - Python/Kivy Android kabugu.

Arka planda 127.0.0.1 uzerinde Range destekli bir HTTP sunucusu calistirir ve
oyunu (Skoda_Trafik_Yarisi_3D.html) tam ekran Android WebView icinde acar.
Masaustunde (python apk/main.py) ayni sunucuyu baslatip sistem tarayicisini acar.
"""
import os
import re
import sys
import threading
import mimetypes
import posixpath
import urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

GAME_HTML = 'Skoda_Trafik_Yarisi_3D.html'
HERE = os.path.dirname(os.path.abspath(__file__))
IS_ANDROID = 'ANDROID_ARGUMENT' in os.environ or 'ANDROID_PRIVATE' in os.environ
# Android harici dosya klasörü ana iş parçacığında bir kez okunur (sunucu iş parçacıklarından
# pyjnius çağırmak, JNI'ye bağlanıp ayrılmadan biten iş parçacıkları yüzünden uygulamayı çökertebilir).
EXT_DIR = None
# Sabit port: localStorage (kayıt) ve IndexedDB (içe aktarılan .glb) kaynağa (origin) bağlıdır ve
# port da kaynağın parçasıdır. Rastgele port her açılışta kaydı "kaybettirirdi".
PORTS = (27183, 27184, 27185, 27186, 27187, 27188)

MIME = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'application/javascript',
    '.json': 'application/json',
    '.glb': 'model/gltf-binary',
    '.gltf': 'model/gltf+json',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.wasm': 'application/wasm',
    '.txt': 'text/plain; charset=utf-8',
}


def find_html():
    for d in (HERE, os.path.dirname(HERE)):
        p = os.path.join(d, GAME_HTML)
        if os.path.isfile(p):
            return p
    return None


def glb_dirs():
    """.glb aranacak klasorler (var olanlar)."""
    cands = [HERE, os.path.join(HERE, 'glb'), os.path.dirname(HERE)]
    if IS_ANDROID:
        if EXT_DIR:
            cands += [EXT_DIR, os.path.join(EXT_DIR, 'glb')]
        cands += ['/sdcard/Download/SkodaGLB', '/storage/emulated/0/Download/SkodaGLB']
    out = []
    for d in cands:
        if d and os.path.isdir(d) and d not in out:
            out.append(d)
    return out


def norm_name(n):
    n = n.lower()
    n = re.sub(r'\s*\(\d+\)', '', n)
    n = re.sub(r'\.glb$', '', n)
    return re.sub(r'[^a-z0-9]', '', n)


_GLB_CACHE = {'t': 0, 'idx': {}}


def glb_index():
    import time
    if time.time() - _GLB_CACHE['t'] < 5:
        return _GLB_CACHE['idx']
    idx = {}
    for d in glb_dirs():
        try:
            for fn in os.listdir(d):
                if fn.lower().endswith('.glb'):
                    idx.setdefault(fn, os.path.join(d, fn))
                    idx.setdefault('~' + norm_name(fn), os.path.join(d, fn))
        except OSError:
            pass
    _GLB_CACHE['t'] = time.time()
    _GLB_CACHE['idx'] = idx
    return idx


class GameHandler(BaseHTTPRequestHandler):
    server_version = 'SkodaLocal/1.0'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        if os.environ.get('SKODA_LOG'):
            sys.stderr.write('[sunucu] ' + (fmt % args) + '\n')

    def _resolve(self):
        path = urllib.parse.urlsplit(self.path).path
        path = urllib.parse.unquote(path)
        path = posixpath.normpath(path)
        if path in ('/', '/index.html', '/' + GAME_HTML):
            return find_html()
        if path == '/__skoda':
            return '__ping__'
        if path.startswith('/glb/'):
            name = path[5:].split('/')[-1]
            idx = glb_index()
            return idx.get(name) or idx.get('~' + norm_name(name))
        return None

    def _headers(self, code, ctype, length, extra=None):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(length))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Expose-Headers', 'Content-Length, Content-Range, Accept-Ranges')
        self.send_header('Cache-Control', 'no-cache')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, HEAD, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Range')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_HEAD(self):
        self._serve(head=True)

    def do_GET(self):
        self._serve(head=False)

    def _serve(self, head):
        fp = self._resolve()
        if fp == '__ping__':
            body = b'skoda-local'
            self._headers(200, 'text/plain', len(body))
            if not head:
                self.wfile.write(body)
            return
        if not fp or not os.path.isfile(fp):
            body = b'not found'
            self._headers(404, 'text/plain', len(body))
            if not head:
                self.wfile.write(body)
            return
        size = os.path.getsize(fp)
        ext = os.path.splitext(fp)[1].lower()
        ctype = MIME.get(ext) or mimetypes.guess_type(fp)[0] or 'application/octet-stream'
        start, end, code, extra = 0, size - 1, 200, {}
        rng = self.headers.get('Range')
        if rng:
            m = re.match(r'bytes=(\d*)-(\d*)$', rng.strip())
            if m:
                a, b = m.group(1), m.group(2)
                if a == '' and b != '':
                    start = max(0, size - int(b))
                else:
                    start = int(a or 0)
                    if b != '':
                        end = min(size - 1, int(b))
                if start >= size or start > end:
                    self._headers(416, 'text/plain', 0, {'Content-Range': 'bytes */%d' % size})
                    return
                code = 206
                extra['Content-Range'] = 'bytes %d-%d/%d' % (start, end, size)
        length = end - start + 1
        self._headers(code, ctype, length, extra)
        if head:
            return
        try:
            with open(fp, 'rb') as f:
                f.seek(start)
                left = length
                while left > 0:
                    chunk = f.read(min(262144, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


def _ours(pt):
    """Port, bu uygulamanın (önceki örneğin) sunucusu mu?"""
    import urllib.request
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d/__skoda' % pt, timeout=0.6) as r:
            return r.read(32) == b'skoda-local'
    except Exception:
        return False


class _Reused(object):
    """Aynı süreçte zaten çalışan sunucu yeniden kullanılır (kaynak/origin değişmesin)."""
    def __init__(self, pt):
        self.server_address = ('127.0.0.1', pt)

    def shutdown(self):
        pass


def start_server(port=None):
    srv = None
    for pt in ((port,) if port is not None else PORTS + (0,)):
        try:
            srv = ThreadingHTTPServer(('127.0.0.1', pt), GameHandler)
            break
        except OSError:
            srv = None
            if pt and _ours(pt):
                r = _Reused(pt)
                return r, 'http://127.0.0.1:%d/' % pt
    if srv is None:
        raise OSError('127.0.0.1 üzerinde boş port bulunamadı')
    srv.daemon_threads = True
    th = threading.Thread(target=srv.serve_forever, name='skoda-http', daemon=True)
    th.start()
    return srv, 'http://127.0.0.1:%d/' % srv.server_address[1]


# --------------------------------------------------------------------------
# Android (Kivy + pyjnius WebView)
# --------------------------------------------------------------------------
def run_android():
    from kivy.app import App
    from kivy.uix.widget import Widget
    from kivy.clock import Clock
    from kivy.core.window import Window
    from jnius import autoclass
    from android.runnable import run_on_ui_thread
    from android import activity as android_activity

    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    WebView = autoclass('android.webkit.WebView')
    WebViewClient = autoclass('android.webkit.WebViewClient')
    WebSettings = autoclass('android.webkit.WebSettings')
    LayoutParams = autoclass('android.view.ViewGroup$LayoutParams')
    View = autoclass('android.view.View')
    GameChrome = autoclass('org.skoda3d.GameChrome')

    global EXT_DIR
    try:
        ext = PythonActivity.mActivity.getExternalFilesDir(None)
        if ext is not None:
            EXT_DIR = ext.getAbsolutePath()
            os.makedirs(os.path.join(EXT_DIR, 'glb'), exist_ok=True)
    except Exception:
        EXT_DIR = None

    # Download/SkodaGLB okumak için (Android 6–12). Android 13+ bu izni vermez; uygulama klasörü ve
    # oyun içi içe aktarma izin gerektirmez.
    try:
        from android.permissions import request_permissions, Permission
        request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])
    except Exception:
        pass

    srv, url = start_server()

    class SkodaApp(App):
        wv = None

        def build(self):
            self.title = 'Skoda Trafik Yarisi 3D'
            android_activity.bind(on_activity_result=self.on_result)
            Window.bind(on_keyboard=self.on_key)
            Clock.schedule_once(self.create_webview, 0)
            return Widget()

        @run_on_ui_thread
        def create_webview(self, *args):
            act = PythonActivity.mActivity
            wv = WebView(act)
            s = wv.getSettings()
            s.setJavaScriptEnabled(True)
            s.setDomStorageEnabled(True)
            s.setDatabaseEnabled(True)
            s.setAllowFileAccess(True)
            s.setAllowContentAccess(True)
            s.setMediaPlaybackRequiresUserGesture(False)
            s.setLoadWithOverviewMode(True)
            s.setUseWideViewPort(True)
            s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE)
            s.setCacheMode(WebSettings.LOAD_DEFAULT)
            wv.setLayerType(View.LAYER_TYPE_HARDWARE, None)
            wv.setWebViewClient(WebViewClient())
            GameChrome.install(act, wv)
            act.addContentView(wv, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
            wv.requestFocus()
            wv.loadUrl(url)
            self.wv = wv

        def on_result(self, request_code, result_code, intent):
            GameChrome.deliver(request_code, result_code, intent)

        def on_key(self, window, key, *args):
            if key == 27:
                self.back()
                return True
            return False

        @run_on_ui_thread
        def back(self):
            GameChrome.back(PythonActivity.mActivity)

        @run_on_ui_thread
        def immersive(self):
            GameChrome.immersive(PythonActivity.mActivity)

        @run_on_ui_thread
        def _wv_pause(self, paused):
            # Arka planda WebGL döngüsü, zamanlayıcılar ve WebAudio sesi durur (pil + ses sızıntısı).
            if self.wv is None:
                return
            if paused:
                self.wv.onPause()
                self.wv.pauseTimers()
            else:
                self.wv.onResume()
                self.wv.resumeTimers()

        def on_pause(self):
            self._wv_pause(True)
            return True

        def on_resume(self):
            self._wv_pause(False)
            self.immersive()

        def on_stop(self):
            try:
                srv.shutdown()
            except Exception:
                pass

    SkodaApp().run()


def run_desktop(argv):
    import webbrowser
    import time
    port = None
    for a in argv:
        if a.startswith('--port='):
            port = int(a.split('=', 1)[1])
    if not find_html():
        print('HATA: %s bulunamadi (apk/ ya da depo kokune koyun).' % GAME_HTML)
        return 1
    srv, url = start_server(port)
    print('Skoda Trafik Yarisi 3D yerel sunucu: ' + url)
    print('.glb klasorleri: ' + ', '.join(glb_dirs()))
    if '--no-browser' not in argv:
        webbrowser.open(url)
    print('Durdurmak icin Ctrl+C')
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        srv.shutdown()
    return 0


if __name__ == '__main__':
    if IS_ANDROID:
        run_android()
    else:
        sys.exit(run_desktop(sys.argv[1:]))
