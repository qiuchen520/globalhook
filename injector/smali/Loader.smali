.class public Lcom/ranxiaowu/globalhook/Loader;
.super Ljava/lang/Object;
.source "Loader.java"


.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method


# static fields
.field private static loaded:Z


.method public static load(Landroid/content/Context;)V
    .locals 8

    sget-boolean v0, Lcom/ranxiaowu/globalhook/Loader;->loaded:Z
    if-eqz v0, :do_load

    const/4 v0, 0x1
    sput-boolean v0, Lcom/ranxiaowu/globalhook/Loader;->loaded:Z

    :try_start_0
    new-instance v1, Ljava/io/File;
    invoke-virtual {p0}, Landroid/content/Context;->getFilesDir()Ljava/io/File;
    move-result-object v2
    const-string v3, "payload.dex"
    invoke-direct {v1, v2, v3}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {v1}, Ljava/io/File;->exists()Z
    move-result v2
    if-nez v2, :do_load

    invoke-virtual {p0}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;
    move-result-object v2
    const-string v3, "payload.dex"
    invoke-virtual {v2, v3}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;
    move-result-object v2

    new-instance v3, Ljava/io/FileOutputStream;
    invoke-direct {v3, v1}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V

    const/16 v4, 0x2000
    new-array v4, v4, [B

    :goto_copy
    invoke-virtual {v2, v4}, Ljava/io/InputStream;->read([B)I
    move-result v5
    if-lez v5, :copy_done
    const/4 v6, 0x0
    invoke-virtual {v3, v4, v6, v5}, Ljava/io/FileOutputStream;->write([BII)V
    goto :goto_copy

    :copy_done
    invoke-virtual {v3}, Ljava/io/FileOutputStream;->close()V
    invoke-virtual {v2}, Ljava/io/InputStream;->close()V

    :do_load
    new-instance v2, Ldalvik/system/DexClassLoader;
    invoke-virtual {v1}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {p0}, Landroid/content/Context;->getCacheDir()Ljava/io/File;
    move-result-object v4
    invoke-virtual {v4}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;
    move-result-object v4
    const/4 v5, 0x0
    invoke-direct {v2, v3, v4, v5, v5}, Ldalvik/system/DexClassLoader;-><init>(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/ClassLoader;)V

    const-string v3, "com.ranxiaowu.globalhook.Bootstrap"
    invoke-virtual {v2, v3}, Ldalvik/system/DexClassLoader;->loadClass(Ljava/lang/String;)Ljava/lang/Class;
    move-result-object v3

    const/4 v4, 0x1
    new-array v4, v4, [Ljava/lang/Class;
    const/4 v6, 0x0
    const-class v7, Landroid/content/Context;
    aput-object v7, v4, v6

    const-string v5, "start"
    invoke-virtual {v3, v5, v4}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;
    move-result-object v3

    const/4 v4, 0x0
    const/4 v6, 0x1
    new-array v6, v6, [Ljava/lang/Object;
    const/4 v7, 0x0
    aput-object p0, v6, v7
    invoke-virtual {v3, v4, v6}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    return-void

    :catch_0
    move-exception v0
    invoke-virtual {v0}, Ljava/lang/Throwable;->printStackTrace()V
    return-void
.end method
