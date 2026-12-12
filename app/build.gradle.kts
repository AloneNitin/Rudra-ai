plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "ai.rudra.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "ai.rudra.app"
        minSdk = 26
        targetSdk = 35
        versionCode = 2
        versionName = "0.2.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    sourceSets["main"].assets.srcDir("model-assets")
    packaging {
        resources.excludes += setOf(
            "META-INF/DEPENDENCIES", "META-INF/LICENSE*", "META-INF/NOTICE*"
        )
    }

    buildTypes {
        debug { applicationIdSuffix = ".debug" }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    buildFeatures { compose = true }
    testOptions { unitTests.isReturnDefaultValues = true }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    debugImplementation("androidx.compose.ui:ui-tooling")
    testImplementation("junit:junit:4.13.2")
}

tasks.register("verifyBundledModel") {
    group = "verification"
    description = "Checks that a licensed offline model has been supplied for a full release."
    doLast {
        val modelDir = file("model-assets")
        val models = modelDir.walkTopDown().filter { it.isFile }.toList()
        if (models.isEmpty()) {
            throw GradleException(
                "No offline model found. Place the approved model files in app/model-assets/ before building a full Rudra APK."
            )
        }
        val total = models.sumOf { it.length() }
        if (total > 1_350_000_000L) {
            throw GradleException("Bundled model assets exceed the 1.35 GB model budget reserved within the 1.5 GB final APK target.")
        }
        println("Bundled model assets: $total bytes across ${models.size} files")
    }
}

tasks.configureEach {\n    if (name == "assembleRelease" || name == "bundleRelease") {\n        dependsOn("verifyBundledModel")\n    }\n}
