plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Set only by `content/app/build.sh --release`. Without it every build is a test
// build: its own package id, the word "test" in its name, and the debug key.
val releaseKeystore: String? = System.getenv("YELAHZE_KEYSTORE")
fun releaseSecret(name: String) =
    System.getenv(name) ?: error("$name is not set, but YELAHZE_KEYSTORE is")

android {
    namespace = "ir.yelahze.yelahze_app"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        applicationId = if (releaseKeystore != null) "ir.yelahze.game" else "ir.yelahze.game.dev"
        manifestPlaceholders["appLabel"] =
            if (releaseKeystore != null) "یه لحظه!" else "یه لحظه! (آزمایشی)"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        // Uses the version code from pubspec.yaml. When using split APKs, 1000 * ABI_VERSION
        // is added automatically by Flutter. (https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions)
        // You can force using the value of versionCode by specifying the `-P force-version-code-ignoring-abi=true`
        // flag during build.
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    // Smaller direct-download APK, see docs/adr/0001-engine.md.
    packaging {
        jniLibs {
            useLegacyPackaging = true
        }
    }

    if (releaseKeystore != null) {
        signingConfigs.create("store") {
            storeFile = file(releaseKeystore)
            storePassword = releaseSecret("YELAHZE_KEYSTORE_PASSWORD")
            keyAlias = "yelahze"
            // A PKCS12 keystore has one password for the file and its key.
            keyPassword = storePassword
        }
    }

    buildTypes {
        release {
            signingConfig = signingConfigs.getByName(if (releaseKeystore != null) "store" else "debug")
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}
