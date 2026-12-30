plugins {
    id("com.android.application")
}

android {
    namespace = "com.fyroz.psychassist"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.fyroz.psychassist"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
        buildConfigField(
            "String",
            "START_URL",
            "\"https://psychassist-3rucmj6uyhjsw3pocmsbbw.streamlit.app/\""
        )
    }

    buildFeatures { buildConfig = true }
}
