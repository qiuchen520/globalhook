plugins {
    id("com.android.application")
}

android {
    namespace = "com.ranxiaowu.globalhook"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.ranxiaowu.globalhook"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    // 模块本体不需要打进目标 APK，只要 payload.dex
    packaging {
        resources.excludes += setOf("META-INF/*.kotlin_module")
    }
}

dependencies {
    compileOnly("de.robv.android.xposed:api:82")
}
