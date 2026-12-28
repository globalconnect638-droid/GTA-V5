plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val configuredGameUrl = providers.gradleProperty("GAME_URL").orElse("").get()

android {
    namespace = "com.grandcity.streetlife"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.grandcity.streetlife"
        minSdk = 24
        targetSdk = 34
        versionCode = 5
        versionName = "5.0.0"
        buildConfigField("String", "DEFAULT_GAME_URL", "\"${configuredGameUrl}\"")
    }

    buildFeatures { buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
