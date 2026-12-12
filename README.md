# GlobalHook

免 root 的全局注入框架。两条路，共用同一份 payload。

## 是什么

- `GlobalHook-module.apk` —— 一个 Xposed 模块。用 **LSPatch** 免 root 把它补丁进目标 App，App 里所有 WebView 都会长出一个小球，点开就是一个能执行任意 JS 的面板。
- `payload.dex` —— 同一份逻辑的裸 dex。用 `inject.py` 直接重打包目标 APK，不需要 LSPatch，装上去就有。

两条路的差别只有一句：LSPatch 走代码 hook，纯 smali 走 View 树轮询。功能一样。

## 编译

不用本地环境，推上去 GitHub Actions 自己出包：

```
git push origin main
```

Actions 产出 `GlobalHook-module.apk` + `GlobalHook-toolchain.zip`（含 payload.dex、inject.py、smali 模板）。

本地编译（有 SDK 的机器）：

```
gradle :app:assembleDebug
```

## 用（路线 A：LSPatch，推荐）

1. 手机装 [LSPatch](https://github.com/LSPosed/LSPatch)，打开，选「本地补丁」
2. 选你的目标 App 的 APK（从别的 App 里导出，或 `adb shell pm path` 拿）
3. 补丁类型选「本地」，勾上 `GlobalHook-module.apk`
4. 生成的新 APK 装上，打开目标 App —— 右下角有个 `GH` 小球

## 用（路线 B：纯重打包，最全局）

```
# 一次性
./injector/make-keystore.sh

# 每次注入
python3 injector/inject.py 目标.apk payload.dex -o 注入版.apk
```

依赖：`apktool`、`zipalign`、`apksigner`（Termux: `pkg install apktool openjdk-17` + 从 build-tools 里拿 zipalign/apksigner）。

装上之前**必须先卸载原版**——签名变了，覆盖装会失败。目标 App 的数据用 `adb backup` 或者它自带的备份功能先留一份。

## 面板能干什么

- 直接对页面执行任意 JS（改文案、解锁视图、抓接口数据、改 DOM）
- 拿到 WebView 的上下文，所以 localStorage、fetch、Cookie 全都能碰
- 面板自己不带任何业务逻辑，逻辑你自己写

## 已知边界

- 目标 App 用原生渲染（非 WebView）时，这条路帮不上——那是 hook 层的活，得写针对性的 Xposed hook
- 有签名校验 / 加固的 APK，重打包后会闪退。加固的先脱壳，或用 LSPatch 路线（不改原签名）
- 走路线 B 注入过的 App 不能走应用商店自动更新，每次更新要重新注入

## 目录

```
app/            模块本体（Java，无 native）
injector/       重打包流水线
  inject.py     apktool 驱动
  smali/        Loader / App 模板
.github/        Actions 自动编译
```
