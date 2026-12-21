# Android Web-to-APK Builder (Basic Edition)

A lightweight, open-source Windows/cross-platform desktop utility to wrap any website URL into a clean Android WebView APK.

**Developer:** Kamis Kalees

---

## Features (Basic Edition)

- **Simple Desktop GUI** built with `customtkinter`
- **Website to Android WebView**: Configure App Name, Package Name (`com.yourname.app`), Version Name/Code, and target Website URL
- **Icon & Splash Generator**: Pick any PNG/JPG image to automatically generate all Android `mipmap-*` launcher icons and splash screen drawable
- **Essential WebView Controls**:
  - Pull-to-Refresh (`SwipeRefreshLayout`)
  - Pinch-to-Zoom toggle
  - Confirm-on-Exit dialog (Light & Dark mode friendly)
- **One-Click Debug APK Build** with live Gradle build console

---

## Prerequisites

1. **Python 3.10+**
2. **Java Development Kit (JDK 17)** (`JAVA_HOME` configured or selected in the app)
3. **Android SDK** (Platform API 35 & Build Tools, `ANDROID_HOME` configured or selected in the app)
4. **Gradle 8.x** (`gradle` in `PATH` or `gradle.bat` selected in the app)

---

## Installation & Usage

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/android-web-apk-builder.git
cd android-web-apk-builder

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Run the builder
python app_builder.py
```

1. Enter your **App Name**, **Package Name**, **Version**, and **Website URL**.
2. Optionally choose a custom **App Icon** and **Splash Image**.
3. Verify your **JDK**, **Android SDK**, and **Gradle** paths in the **Toolchain** section.
4. Click **Build Debug APK** and grab your compiled `.apk` from the `output/` folder.

---

## License

MIT License — Copyright (c) 2026 **Kamis Kalees**. See [LICENSE](LICENSE) for details.
