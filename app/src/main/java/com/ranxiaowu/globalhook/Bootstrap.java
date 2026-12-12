package com.ranxiaowu.globalhook;

import android.app.Activity;
import android.app.Application;
import android.content.Context;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebView;

/**
 * 纯 smali 注入路线（不装 LSPatch）的入口。
 * inject.py 把 Loader.smali 插进目标 APK 的 Application.onCreate，
 * 它反射加载 payload.dex 后调的就是这里的 start()。
 * 没有 Xposed，所以靠 View 树轮询找 WebView。
 */
public final class Bootstrap {

    private static volatile boolean started;
    private static final Handler H = new Handler(Looper.getMainLooper());

    public static void start(Context ctx) {
        if (started) return;
        started = true;
        try {
            if (ctx instanceof Application) {
                watch((Application) ctx);
            } else {
                Context app = ctx.getApplicationContext();
                if (app instanceof Application) watch((Application) app);
            }
        } catch (Throwable ignored) {
        }
        tick();
    }

    private static void watch(Application app) {
        app.registerActivityLifecycleCallbacks(new Application.ActivityLifecycleCallbacks() {
            @Override public void onActivityCreated(Activity a, Bundle b) {}
            @Override public void onActivityStarted(Activity a) {}
            @Override public void onActivityResumed(Activity a) { scan(a); }
            @Override public void onActivityPaused(Activity a) {}
            @Override public void onActivityStopped(Activity a) {}
            @Override public void onActivitySaveInstanceState(Activity a, Bundle b) {}
            @Override public void onActivityDestroyed(Activity a) {}
        });
    }

    /** 兜底轮询：有些 app 不给回调，就直接定时扫顶层窗口。 */
    private static void tick() {
        H.postDelayed(new Runnable() {
            @Override
            public void run() {
                try {
                    scan(null);
                } catch (Throwable ignored) {
                }
                H.postDelayed(this, 900L);
            }
        }, 900L);
    }

    private static void scan(Activity act) {
        View root = null;
        if (act != null) {
            root = act.getWindow() == null ? null : act.getWindow().getDecorView();
        }
        if (root == null) return;
        walk(root, 0);
    }

    private static void walk(View v, int depth) {
        if (v == null || depth > 24) return;
        if (v instanceof WebView) {
            Inject.into((WebView) v);
            return;
        }
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) walk(g.getChildAt(i), depth + 1);
        }
    }

    private Bootstrap() {}
}
