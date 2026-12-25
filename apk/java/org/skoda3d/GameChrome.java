package org.skoda3d;

import android.app.Activity;
import android.content.ClipData;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.KeyEvent;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.widget.Toast;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;

/** WebView yardimcisi: dosya secici (onShowFileChooser), geri tusu, tam ekran, dosya kaydetme (window.SkodaAndroid). */
public class GameChrome extends WebChromeClient {
    public static final int REQ_FILE = 7331;
    private static ValueCallback<Uri[]> pending;
    private static WebView web;
    private static long lastBack = 0;
    private final Activity act;

    public GameChrome(Activity a) { act = a; }

    public static void install(final Activity a, final WebView w) {
        web = w;
        w.setWebChromeClient(new GameChrome(a));
        // <a download> WebView'de calismaz: yedek JSON ve fotograf PNG bu kopru ile Download/SkodaTrafik'e yazilir
        w.addJavascriptInterface(new Bridge(a), "SkodaAndroid");
        w.setFocusable(true);
        w.setFocusableInTouchMode(true);
        w.setOnKeyListener(new View.OnKeyListener() {
            @Override
            public boolean onKey(View v, int keyCode, KeyEvent e) {
                if (keyCode == KeyEvent.KEYCODE_BACK && e.getAction() == KeyEvent.ACTION_UP) {
                    back(a);
                    return true;
                }
                return keyCode == KeyEvent.KEYCODE_BACK;
            }
        });
        immersive(a);
    }

    /** Gecmis varsa geri git; yoksa 2 sn icinde ikinci basista cik. */
    public static void back(Activity a) {
        if (web != null && web.canGoBack()) { web.goBack(); return; }
        long now = System.currentTimeMillis();
        if (now - lastBack < 2000) { a.finish(); return; }
        lastBack = now;
        Toast.makeText(a, "Çıkmak için geri tuşuna tekrar bas", Toast.LENGTH_SHORT).show();
    }

    @SuppressWarnings("deprecation")
    public static void immersive(Activity a) {
        View d = a.getWindow().getDecorView();
        d.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    @Override
    public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> cb, FileChooserParams params) {
        if (pending != null) pending.onReceiveValue(null);
        pending = cb;
        Intent i = new Intent(Intent.ACTION_GET_CONTENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        boolean multi = params != null && params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE;
        i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, multi);
        try {
            act.startActivityForResult(Intent.createChooser(i, "Dosya seç (.glb / .json)"), REQ_FILE);
        } catch (Exception ex) {
            pending = null;
            return false;
        }
        return true;
    }

    /** PythonActivity onActivityResult -> Python -> buraya. */
    public static void deliver(final int requestCode, final int resultCode, final Intent data) {
        if (requestCode != REQ_FILE) return;
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                if (pending == null) return;
                Uri[] res = null;
                if (resultCode == Activity.RESULT_OK && data != null) {
                    ClipData cd = data.getClipData();
                    if (cd != null && cd.getItemCount() > 0) {
                        res = new Uri[cd.getItemCount()];
                        for (int k = 0; k < cd.getItemCount(); k++) res[k] = cd.getItemAt(k).getUri();
                    } else if (data.getData() != null) {
                        res = new Uri[]{data.getData()};
                    }
                }
                pending.onReceiveValue(res);
                pending = null;
            }
        });
    }

    /** JS koprusu: window.SkodaAndroid.save(ad, mime, base64) -> kaydedilen yol ya da "" (hata). */
    public static class Bridge {
        private final Activity a;

        Bridge(Activity a) { this.a = a; }

        private void toast(final String t) {
            a.runOnUiThread(new Runnable() {
                @Override
                public void run() { Toast.makeText(a, t, Toast.LENGTH_SHORT).show(); }
            });
        }

        private static String writeFile(File d, String name, byte[] data) throws Exception {
            if (d == null) throw new Exception("klasor yok");
            if (!d.isDirectory() && !d.mkdirs()) throw new Exception("mkdirs");
            File f = new File(d, name);
            FileOutputStream fo = new FileOutputStream(f);
            try { fo.write(data); } finally { fo.close(); }
            return f.getAbsolutePath();
        }

        @JavascriptInterface
        public String save(String name, String mime, String b64) {
            byte[] data;
            try {
                data = Base64.decode(b64, Base64.DEFAULT);
            } catch (Throwable t) {
                return "";
            }
            String safe = (name == null ? "skoda" : name).replaceAll("[^A-Za-z0-9._-]", "_");
            if (safe.length() == 0) safe = "skoda";
            String where = null;
            try {
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, safe);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, mime == null ? "application/octet-stream" : mime);
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/SkodaTrafik");
                    ContentResolver cr = a.getContentResolver();
                    Uri u = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (u == null) throw new Exception("insert");
                    OutputStream os = cr.openOutputStream(u);
                    if (os == null) throw new Exception("stream");
                    try { os.write(data); } finally { os.close(); }
                    where = "Download/SkodaTrafik/" + safe;
                } else {
                    where = writeFile(new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), "SkodaTrafik"), safe, data);
                }
            } catch (Throwable t) {
                try {
                    // izin yoksa uygulamanin kendi klasoru (Android/data/<paket>/files/Download)
                    where = writeFile(a.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), safe, data);
                } catch (Throwable t2) {
                    where = null;
                }
            }
            if (where == null) { toast("Kaydedilemedi: " + safe); return ""; }
            toast("Kaydedildi: " + where);
            return where;
        }
    }
}
