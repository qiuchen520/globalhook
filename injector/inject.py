#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GlobalHook 注入流水线（免 root，纯 APK 重打包）

用法:
    python3 inject.py 目标.apk payload.dex -o 输出.apk

做的事:
    1. apktool 反编译
    2. 确保 Application 类存在，并在其 attachBaseContext 里插 Loader.load()
    3. 把 Loader.smali 塞进 smali 目录
    4. 把 payload.dex 塞进 assets
    5. 回编译 + zipalign + 重新签名（原签名必然失效，必须重签）
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SMALI_SRC = os.path.join(HERE, "smali")
LOADER_CLASS = "Lcom/ranxiaowu/globalhook/Loader;"
APP_CLASS = "com.ranxiaowu.globalhook.App"


def die(msg):
    print("[x] " + msg, file=sys.stderr)
    sys.exit(1)


def info(msg):
    print("[*] " + msg)


def run(cmd, quiet=True):
    if not quiet:
        info(" ".join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.stdout.write(r.stdout.decode("utf-8", "replace"))
        die("命令失败: " + " ".join(cmd))
    return r.stdout.decode("utf-8", "replace")


def find_apktool():
    for c in ("apktool", "apktool.jar"):
        p = shutil.which(c)
        if p:
            return [p] if p.endswith("apktool") else ["java", "-jar", p]
    for cand in ("apktool.jar", os.path.expanduser("~/apktool.jar")):
        if os.path.exists(cand):
            return ["java", "-jar", cand]
    die("找不到 apktool，先装一个：pkg install apktool（Termux）或下载 apktool.jar")


def pick_smali_dir(work):
    for name in ("smali", "smali_classes2", "smali_classes3"):
        d = os.path.join(work, name)
        if os.path.isdir(d):
            return d
    d = os.path.join(work, "smali")
    os.makedirs(d, exist_ok=True)
    return d


def package_name(manifest):
    m = re.search(r'<manifest[^>]*package="([^"]+)"', manifest)
    if not m:
        die("AndroidManifest 里没有 package 属性，这 APK 结构不常规")
    return m.group(1)


def patch_manifest(work, pkg):
    path = os.path.join(work, "AndroidManifest.xml")
    with open(path, "r", encoding="utf-8") as f:
        xml = f.read()

    m = re.search(r"<application\b[^>]*>", xml, re.S)
    if not m:
        die("找不到 <application> 标签")
    tag = m.group(0)

    nm = re.search(r'android:name="([^"]+)"', tag)
    if nm:
        name = nm.group(1)
        if name.startswith("."):
            name = pkg + name
        elif "." not in name:
            name = pkg + "." + name
        info("沿用原 Application: " + name)
        new_tag = tag
    else:
        name = APP_CLASS
        new_tag = tag[:-1].rstrip() + ' android:name="%s">' % APP_CLASS
        info("原 APK 没有 Application，挂自己的: " + APP_CLASS)

    if new_tag != tag:
        xml = xml.replace(tag, new_tag, 1)

    # 明文流量：目标 app 里有 http 的接口，注入后才能正常加载
    if "usesCleartextTraffic" not in new_tag:
        xml = xml.replace(new_tag, new_tag[:-1].rstrip() + ' android:usesCleartextTraffic="true">', 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)
    return name


def smali_path_of(smali_root, cls):
    return os.path.join(smali_root, *cls.split(".")) + ".smali"


def ensure_loader(work):
    root = pick_smali_dir(work)
    dst = smali_path_of(root, "com.ranxiaowu.globalhook.Loader")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(os.path.join(SMALI_SRC, "Loader.smali"), dst)
    info("Loader 已就位 -> " + os.path.relpath(dst, work))


def ensure_app(work):
    root = pick_smali_dir(work)
    dst = smali_path_of(root, APP_CLASS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(os.path.join(SMALI_SRC, "App.smali"), dst)
    return root


def inject_call(smali_file):
    """在 Application 的 onCreate 里插一行；没有就造一个。"""
    with open(smali_file, "r", encoding="utf-8") as f:
        src = f.read()

    if LOADER_CLASS in src:
        info("已经注入过，跳过")
        return False

    call = "    invoke-static {p0}, %s->load(Landroid/content/Context;)V\n" % LOADER_CLASS

    # 找 onCreate
    m = re.search(r"(\.method[^\n]*\bonCreate\(Landroid/os/Bundle;\)V\n)(.*?)(?=\n\.end method)", src, re.S)
    if m:
        head, body = m.group(1), m.group(2)
        lines = body.split("\n")
        ins = 0
        for i, ln in enumerate(lines):
            if ln.strip().startswith(".locals") or ln.strip().startswith(".registers"):
                ins = i + 1
                break
        lines.insert(ins, call.rstrip("\n"))
        src = src.replace(head + body, head + "\n".join(lines), 1)
        info("onCreate 里插入注入调用")
    else:
        # 没有 onCreate，补一个；顺带补 attachBaseContext 更早
        extra = (
            "\n.method protected onCreate()V\n"
            "    .locals 0\n"
            "    invoke-super {p0}, Landroid/app/Application;->onCreate()V\n"
            + call +
            "    return-void\n"
            ".end method\n"
        )
        src = src.rstrip("\n") + "\n" + extra
        info("补写 onCreate 并插入注入调用")

    with open(smali_file, "w", encoding="utf-8") as f:
        f.write(src)
    return True


def patch_application(work, app_cls):
    root = pick_smali_dir(work)
    f = smali_path_of(root, app_cls)
    if not os.path.exists(f):
        info("Application 类 %s 不在首选 smali 目录，全盘找一下" % app_cls)
        target = os.path.join(*app_cls.split(".")) + ".smali"
        found = None
        for d in os.listdir(work):
            if d.startswith("smali"):
                cand = os.path.join(work, d, target)
                if os.path.exists(cand):
                    found = cand
                    break
        if not found:
            info("找不到 " + app_cls + " 的 smali，直接替换成我们自己的壳")
            # 目标类可能是混淆过的、也可能是 manifest 里写了个不存在的类
            for d in os.listdir(work):
                if d.startswith("smali"):
                    cand = os.path.join(work, d, target)
                    os.makedirs(os.path.dirname(cand), exist_ok=True)
                    shutil.copy(os.path.join(SMALI_SRC, "App.smali"), cand)
                    info("写入壳 Application -> " + os.path.relpath(cand, work))
                    return
            die("没法定位 smali 目录")
        f = found
    inject_call(f)


def put_payload(work, dex):
    assets = os.path.join(work, "assets")
    os.makedirs(assets, exist_ok=True)
    shutil.copy(dex, os.path.join(assets, "payload.dex"))
    info("payload.dex 已入包")


def sign(unsigned, out, ks, alias, pw):
    zipalign = shutil.which("zipalign")
    aligned = unsigned
    if zipalign:
        aligned = unsigned.replace(".apk", "-aligned.apk")
        run([zipalign, "-f", "-p", "4", unsigned, aligned], quiet=False)
        info("zipalign 完成")
    else:
        info("没有 zipalign，跳过对齐（能装，就是启动慢一点）")

    apksigner = shutil.which("apksigner")
    if apksigner:
        run([apksigner, "sign",
             "--ks", ks, "--ks-pass", "pass:" + pw,
             "--key-pass", "pass:" + pw,
             "--ks-key-alias", alias,
             "--out", out, aligned], quiet=False)
        info("apksigner 签名完成")
        return

    for jar in ("uber-apk-signer.jar", os.path.expanduser("~/uber-apk-signer.jar")):
        if os.path.exists(jar):
            run(["java", "-jar", jar, "-a", aligned, "-o", os.path.dirname(out) or "."], quiet=False)
            info("uber-apk-signer 签名完成")
            return
    die("没有签名工具。装 apksigner 或放一个 uber-apk-signer.jar 在 injector/ 下")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("apk")
    ap.add_argument("dex")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--ks", default="debug.keystore")
    ap.add_argument("--alias", default="globalhook")
    ap.add_argument("--pass", dest="pw", default="globalhook")
    ap.add_argument("--keep", action="store_true", help="保留中间产物")
    a = ap.parse_args()

    if not os.path.exists(a.apk):
        die("APK 不存在: " + a.apk)
    if not os.path.exists(a.dex):
        die("payload.dex 不存在: " + a.dex)

    out = a.out or (os.path.splitext(a.apk)[0] + "-gh.apk")
    work = os.path.abspath(os.path.splitext(os.path.basename(a.apk))[0] + ".gh")
    if os.path.isdir(work):
        shutil.rmtree(work)

    tool = find_apktool()
    info("反编译中…")
    run(tool + ["d", "-f", "-o", work, os.path.abspath(a.apk)])

    with open(os.path.join(work, "AndroidManifest.xml"), "r", encoding="utf-8") as f:
        manifest = f.read()
    pkg = package_name(manifest)

    ensure_loader(work)
    app_cls = patch_manifest(work, pkg)
    if app_cls == APP_CLASS:
        ensure_app(work)
    patch_application(work, app_cls)
    put_payload(work, os.path.abspath(a.dex))

    info("回编译中…")
    unsigned = os.path.abspath("unsigned.apk")
    if os.path.exists(unsigned):
        os.remove(unsigned)
    run(tool + ["b", "-o", unsigned, work])

    sign(unsigned, os.path.abspath(out), a.ks, a.alias, a.pw)

    if not a.keep:
        shutil.rmtree(work, ignore_errors=True)
        for f in (unsigned, unsigned.replace(".apk", "-aligned.apk")):
            if os.path.exists(f):
                os.remove(f)

    print("\n[✓] 完成: " + os.path.abspath(out))
    print("    装上之前先卸载原版（签名不同，覆盖装会失败）")


if __name__ == "__main__":
    main()
