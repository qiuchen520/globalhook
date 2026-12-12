package com.ranxiaowu.globalhook;

import android.app.Application;
import android.content.Context;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.XposedHelpers;
import de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam;

/**
 * LSPatch / LSPosed 路线的入口（assets/xposed_init 指向这里）。
 * 免 root 由 LSPatch 提供，不依赖 root。
 */
public class HookEntry implements IXposedHookLoadPackage {

    public static final String TAG = "GlobalHook";
    public static volatile Context appCtx;

    @Override
    public void handleLoadPackage(final LoadPackageParam lpparam) throws Throwable {
        if (lpparam == null || lpparam.packageName == null) return;
        final String pkg = lpparam.packageName;
        if ("com.ranxiaowu.globalhook".equals(pkg)) return;
        if ("android".equals(pkg)) return;

        try {
            XposedHelpers.findAndHookMethod(Application.class, "attachBaseContext",
                    Context.class, new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                appCtx = ((Application) param.thisObject).getApplicationContext();
                                XposedBridge.log(TAG + " attach -> " + pkg);
                            } catch (Throwable ignored) {
                            }
                        }
                    });
        } catch (Throwable t) {
            XposedBridge.log(TAG + " attach hook failed: " + t);
        }

        // 1) 任何一次 loadUrl 之后都补一刀
        try {
            XposedBridge.hookAllMethods(WebView.class, "loadUrl", new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    if (param.thisObject instanceof WebView) {
                        Inject.into((WebView) param.thisObject);
                    }
                }
            });
        } catch (Throwable t) {
            XposedBridge.log(t);
        }

        // 2) 页面渲染完成再补三刀（单页应用、异步路由都能罩住）
        try {
            XposedBridge.hookAllMethods(WebViewClient.class, "onPageFinished", new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    if (param.args.length > 0 && param.args[0] instanceof WebView) {
                        Inject.repeated((WebView) param.args[0], 3, 600L);
                    }
                }
            });
        } catch (Throwable t) {
            XposedBridge.log(t);
        }
    }
}
