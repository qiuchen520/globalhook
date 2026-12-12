.class public Lcom/ranxiaowu/globalhook/App;
.super Landroid/app/Application;
.source "App.java"


.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Landroid/app/Application;-><init>()V
    return-void
.end method


.method protected attachBaseContext(Landroid/content/Context;)V
    .locals 0
    invoke-super {p0, p1}, Landroid/app/Application;->attachBaseContext(Landroid/content/Context;)V
    invoke-static {p0}, Lcom/ranxiaowu/globalhook/Loader;->load(Landroid/content/Context;)V
    return-void
.end method
