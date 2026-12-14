plugins {
    id("com.android.application") version "9.0.0"
}

android {
    namespace = "net.micode.notes"
    compileSdk = 36
    useLibrary("org.apache.http.legacy")

    defaultConfig {
        applicationId = "net.micode.notes"
        minSdk = 23
        targetSdk = 28
        versionCode = 1
        versionName = "0.1"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
        encoding = "UTF-8"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    testOptions {
        unitTests.isReturnDefaultValues = true
    }

    lint {
        abortOnError = false
        checkReleaseBuilds = false
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
}
