pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        // Xposed API 82（老 api，LSPatch / LSPosed 都能吃）
        maven("https://api.xposed.info/")
    }
}

rootProject.name = "GlobalHook"
include(":app")
