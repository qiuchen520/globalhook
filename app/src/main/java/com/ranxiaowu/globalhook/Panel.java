package com.ranxiaowu.globalhook;

/**
 * 注入到网页里的面板脚本。
 * 拆成行是为了编译期就拼好，运行期不碰 IO，不依赖模块自己的 assets 路径。
 */
public final class Panel {

    private static final String[] L = {
        "(function(){",
        "if(window.__gh)return;window.__gh=1;",
        "var W=window,z=2147483647;",
        "var ball=document.createElement('div');",
        "ball.textContent='GH';",
        "ball.style.cssText='position:fixed;right:14px;bottom:84px;width:42px;height:42px;border-radius:50%;"
            + "background:rgba(18,18,22,.86);border:1px solid rgba(255,255,255,.16);color:#e9e9ec;"
            + "font:11px monospace;display:flex;align-items:center;justify-content:center;z-index:'+z+';"
            + "box-shadow:0 4px 12px rgba(0,0,0,.35);-webkit-tap-highlight-color:transparent';",
        "var box=document.createElement('div');",
        "box.style.cssText='position:fixed;right:12px;bottom:134px;width:min(320px,78vw);padding:12px;"
            + "border-radius:16px;background:rgba(18,18,22,.94);border:1px solid rgba(255,255,255,.12);"
            + "color:#e9e9ec;font:12px/1.6 monospace;z-index:'+z+';display:none;box-shadow:0 4px 12px rgba(0,0,0,.4)';",
        "box.innerHTML='<div style=\"opacity:.6;margin-bottom:8px\">globalhook 已就位</div>';",
        "var ta=document.createElement('textarea');",
        "ta.placeholder='在这里写 JS，回车执行';",
        "ta.style.cssText='width:100%;height:64px;margin:8px 0;border-radius:10px;background:#0e0e12;"
            + "color:#e9e9ec;border:1px solid rgba(255,255,255,.14);padding:8px;font:12px monospace;box-sizing:border-box';",
        "var run=document.createElement('button');",
        "run.textContent='执行';",
        "run.style.cssText='width:100%;padding:8px;border-radius:10px;border:none;background:#3a6df0;"
            + "color:#fff;font:12px monospace';",
        "run.onclick=function(){try{var r=(0,eval)(ta.value);ta.value=String(r);}catch(e){ta.value='错误: '+e;}};",
        "box.appendChild(ta);box.appendChild(run);",
        "ball.onclick=function(){box.style.display=box.style.display==='none'?'block':'none';};",
        "function mount(){if(!document.body){return setTimeout(mount,200);}",
        "document.body.appendChild(ball);document.body.appendChild(box);}",
        "mount();",
        "})();"
    };

    public static final String JS = join();

    private static String join() {
        StringBuilder sb = new StringBuilder(2048);
        for (String s : L) sb.append(s);
        return sb.toString();
    }

    private Panel() {}
}
