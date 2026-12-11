package org.skoda3d;

import android.app.Activity;
import android.content.ClipData;
import android.content.Intent;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.view.KeyEvent;
import android.view.View;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.widget.Toast;

/** WebView yardimcisi: dosya secici (onShowFileChooser), geri tusu, tam ekran. */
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
}
