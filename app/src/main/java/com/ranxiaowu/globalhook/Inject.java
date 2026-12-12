package com.ranxiaowu.globalhook;

import android.webkit.WebView;

/** 真正把 JS 推进页面里的地方，两条路线共用。 */
public final class Inject {

    public static void into(WebView wv) {
        if (wv == null) return;
        wv.post(new Runnable() {
            @Override
            public void run() {
                try {
                    wv.evaluateJavascript(Panel.JS, null);
                } catch (Throwable ignored) {
                }
            }
        });
    }

    /** 页面里常有异步渲染，隔一段再补一刀。 */
    public static void repeated(final WebView wv, final int times, final long gap) {
        if (wv == null) return;
        wv.postDelayed(new Runnable() {
            int left = times;

            @Override
            public void run() {
                into(wv);
                if (--left > 0) wv.postDelayed(this, gap);
            }
        }, gap);
    }

    private Inject() {}
}
