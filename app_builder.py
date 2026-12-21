"""
Android Web-to-APK Builder (Basic Edition)
Developer: Kamis Kalees
License: MIT
"""

import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "android-template"
WORKSPACE_DIR = BASE_DIR / "build_workspace"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATE_PACKAGE = "com.kamiskalees.webapp"

MIPMAP_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}


class WebApkBuilderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Android Web-to-APK Builder — by Kamis Kalees")
        self.geometry("920x740")
        self.minsize(820, 660)

        self.icon_path = ""
        self.splash_path = ""
        self.is_building = False

        self._build_ui()
        self._auto_detect_toolchain()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(self, corner_radius=0, fg_color=("#E2E8F0", "#0F172A"))
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Android Web-to-APK Builder",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(14, 2), sticky="w")

        ctk.CTkLabel(
            header,
            text="Basic Open-Source Edition  •  Developed by Kamis Kalees",
            font=ctk.CTkFont(size=12),
            text_color=("#475569", "#94A3B8"),
        ).grid(row=1, column=0, padx=20, pady=(0, 12), sticky="w")

        # Scrollable main body
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        body.grid_columnconfigure(0, weight=1)

        # --- App & Website Configuration ---
        app_card = ctk.CTkFrame(body, corner_radius=12)
        app_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        app_card.grid_columnconfigure(1, weight=1)
        app_card.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(
            app_card,
            text="1. App & Website Configuration",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=4, padx=16, pady=(14, 10), sticky="w")

        self.app_name_var = ctk.StringVar(value="My Web App")
        self.package_var = ctk.StringVar(value="com.kamiskalees.myapp")
        self.version_name_var = ctk.StringVar(value="1.0.0")
        self.version_code_var = ctk.StringVar(value="1")
        self.url_var = ctk.StringVar(value="https://example.com")

        self._add_field(app_card, 1, 0, "App Name", self.app_name_var)
        self._add_field(app_card, 1, 2, "Package Name", self.package_var)
        self._add_field(app_card, 2, 0, "Version Name", self.version_name_var)
        self._add_field(app_card, 2, 2, "Version Code", self.version_code_var)

        ctk.CTkLabel(app_card, text="Website URL").grid(
            row=3, column=0, padx=(16, 8), pady=(6, 14), sticky="w"
        )
        ctk.CTkEntry(app_card, textvariable=self.url_var, placeholder_text="https://example.com").grid(
            row=3, column=1, columnspan=3, padx=(0, 16), pady=(6, 14), sticky="ew"
        )

        # --- WebView Options & Assets ---
        opt_card = ctk.CTkFrame(body, corner_radius=12)
        opt_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        opt_card.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            opt_card,
            text="2. WebView Options & Branding Assets",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=16, pady=(14, 10), sticky="w")

        self.pull_refresh_var = ctk.BooleanVar(value=True)
        self.support_zoom_var = ctk.BooleanVar(value=False)
        self.confirm_exit_var = ctk.BooleanVar(value=True)

        ctk.CTkSwitch(opt_card, text="Pull to Refresh", variable=self.pull_refresh_var).grid(
            row=1, column=0, padx=16, pady=6, sticky="w"
        )
        ctk.CTkSwitch(opt_card, text="Pinch to Zoom", variable=self.support_zoom_var).grid(
            row=1, column=1, padx=16, pady=6, sticky="w"
        )
        ctk.CTkSwitch(opt_card, text="Confirm on Exit", variable=self.confirm_exit_var).grid(
            row=1, column=2, padx=16, pady=6, sticky="w"
        )

        asset_row = ctk.CTkFrame(opt_card, fg_color="transparent")
        asset_row.grid(row=2, column=0, columnspan=3, sticky="ew", padx=16, pady=(10, 14))
        asset_row.grid_columnconfigure(1, weight=1)
        asset_row.grid_columnconfigure(4, weight=1)

        self.icon_label_var = ctk.StringVar(value="Default Icon")
        self.splash_label_var = ctk.StringVar(value="Default Splash")

        ctk.CTkButton(asset_row, text="Choose App Icon", width=140, command=self._pick_icon).grid(
            row=0, column=0, padx=(0, 8)
        )
        ctk.CTkLabel(asset_row, textvariable=self.icon_label_var, anchor="w").grid(
            row=0, column=1, padx=(0, 16), sticky="ew"
        )

        ctk.CTkButton(asset_row, text="Choose Splash Image", width=150, command=self._pick_splash).grid(
            row=0, column=3, padx=(0, 8)
        )
        ctk.CTkLabel(asset_row, textvariable=self.splash_label_var, anchor="w").grid(
            row=0, column=4, sticky="ew"
        )

        # --- Toolchain Paths ---
        tool_card = ctk.CTkFrame(body, corner_radius=12)
        tool_card.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        tool_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            tool_card,
            text="3. Android Build Toolchain",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=16, pady=(14, 10), sticky="w")

        self.jdk_var = ctk.StringVar()
        self.sdk_var = ctk.StringVar()
        self.gradle_var = ctk.StringVar()

        self._add_path_row(tool_card, 1, "JDK Home (Java 17)", self.jdk_var, self._browse_dir)
        self._add_path_row(tool_card, 2, "Android SDK", self.sdk_var, self._browse_dir)
        self._add_path_row(tool_card, 3, "Gradle Executable", self.gradle_var, self._browse_file, pady=(4, 14))

        # --- Build Console & Actions ---
        console_card = ctk.CTkFrame(body, corner_radius=12)
        console_card.grid(row=3, column=0, sticky="nsew")
        console_card.grid_columnconfigure(0, weight=1)

        action_row = ctk.CTkFrame(console_card, fg_color="transparent")
        action_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))
        action_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            action_row,
            text="4. Build Output",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            action_row,
            text="Open Output Folder",
            width=150,
            fg_color="transparent",
            border_width=1,
            command=self._open_output_dir,
        ).grid(row=0, column=1, padx=(0, 10))

        self.build_btn = ctk.CTkButton(
            action_row,
            text="Build Debug APK",
            width=170,
            height=36,
            font=ctk.CTkFont(weight="bold"),
            command=self._start_build,
        )
        self.build_btn.grid(row=0, column=2)

        self.console = ctk.CTkTextbox(console_card, height=190, font=ctk.CTkFont(family="Consolas", size=12))
        self.console.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))
        self._log("Ready. Developed by Kamis Kalees.")

    def _add_field(self, parent, row, col, label, var):
        ctk.CTkLabel(parent, text=label).grid(row=row, column=col, padx=(16, 8), pady=6, sticky="w")
        ctk.CTkEntry(parent, textvariable=var).grid(
            row=row, column=col + 1, padx=(0, 16), pady=6, sticky="ew"
        )

    def _add_path_row(self, parent, row, label, var, picker, pady=(4, 4)):
        ctk.CTkLabel(parent, text=label, width=140, anchor="w").grid(
            row=row, column=0, padx=(16, 8), pady=pady, sticky="w"
        )
        ctk.CTkEntry(parent, textvariable=var).grid(row=row, column=1, padx=(0, 8), pady=pady, sticky="ew")
        ctk.CTkButton(parent, text="Browse", width=85, command=lambda v=var: picker(v)).grid(
            row=row, column=2, padx=(0, 16), pady=pady
        )

    def _browse_dir(self, var):
        selected = filedialog.askdirectory()
        if selected:
            var.set(selected)

    def _browse_file(self, var):
        selected = filedialog.askopenfilename()
        if selected:
            var.set(selected)

    def _pick_icon(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if path:
            self.icon_path = path
            self.icon_label_var.set(os.path.basename(path))

    def _pick_splash(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if path:
            self.splash_path = path
            self.splash_label_var.set(os.path.basename(path))

    def _auto_detect_toolchain(self):
        java_home = os.environ.get("JAVA_HOME", "")
        if java_home:
            self.jdk_var.set(java_home)

        sdk_home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT", "")
        if not sdk_home and sys.platform.startswith("win"):
            local_sdk = Path.home() / "AppData" / "Local" / "Android" / "Sdk"
            if local_sdk.exists():
                sdk_home = str(local_sdk)
        if sdk_home:
            self.sdk_var.set(sdk_home)

        gradle_bin = shutil.which("gradle") or ""
        if gradle_bin:
            self.gradle_var.set(gradle_bin)

    def _log(self, text):
        self.console.insert("end", text + "\n")
        self.console.see("end")

    def _open_output_dir(self):
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        if sys.platform.startswith("win"):
            os.startfile(str(OUTPUT_DIR))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(OUTPUT_DIR)])
        else:
            subprocess.Popen(["xdg-open", str(OUTPUT_DIR)])

    def _validate(self):
        pkg = self.package_var.get().strip()
        url = self.url_var.get().strip()
        if not self.app_name_var.get().strip():
            messagebox.showerror("Validation Error", "App Name is required.")
            return False
        if not re.match(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$", pkg):
            messagebox.showerror("Validation Error", "Invalid Package Name (e.g. com.kamiskalees.myapp).")
            return False
        if not (url.startswith("http://") or url.startswith("https://")):
            messagebox.showerror("Validation Error", "Website URL must start with http:// or https://")
            return False
        if not self.version_code_var.get().strip().isdigit():
            messagebox.showerror("Validation Error", "Version Code must be an integer.")
            return False
        if not self.jdk_var.get().strip() or not Path(self.jdk_var.get().strip()).exists():
            messagebox.showerror("Toolchain Missing", "Please select a valid JDK 17 folder.")
            return False
        if not self.sdk_var.get().strip() or not Path(self.sdk_var.get().strip()).exists():
            messagebox.showerror("Toolchain Missing", "Please select a valid Android SDK folder.")
            return False
        if not self.gradle_var.get().strip() or not Path(self.gradle_var.get().strip()).exists():
            messagebox.showerror("Toolchain Missing", "Please select a valid Gradle executable.")
            return False
        if not TEMPLATE_DIR.exists():
            messagebox.showerror("Template Missing", f"Template folder not found: {TEMPLATE_DIR}")
            return False
        return True

    def _start_build(self):
        if self.is_building or not self._validate():
            return
        self.is_building = True
        self.build_btn.configure(state="disabled", text="Building...")
        self.console.delete("1.0", "end")
        threading.Thread(target=self._run_build, daemon=True).start()

    def _run_build(self):
        try:
            app_name = self.app_name_var.get().strip()
            pkg = self.package_var.get().strip()
            ver_name = self.version_name_var.get().strip() or "1.0.0"
            ver_code = int(self.version_code_var.get().strip())
            target_url = self.url_var.get().strip()

            self._ui_log("Preparing build workspace...")
            if WORKSPACE_DIR.exists():
                shutil.rmtree(WORKSPACE_DIR, ignore_errors=True)
            shutil.copytree(TEMPLATE_DIR, WORKSPACE_DIR)

            # Update Java package if changed
            if pkg != TEMPLATE_PACKAGE:
                self._apply_package_rename(WORKSPACE_DIR, TEMPLATE_PACKAGE, pkg)

            # Update app/build.gradle
            app_gradle = WORKSPACE_DIR / "app" / "build.gradle"
            gradle_text = app_gradle.read_text(encoding="utf-8")
            gradle_text = gradle_text.replace(f"namespace '{TEMPLATE_PACKAGE}'", f"namespace '{pkg}'")
            gradle_text = gradle_text.replace(f'applicationId "{TEMPLATE_PACKAGE}"', f'applicationId "{pkg}"')
            gradle_text = re.sub(r"versionCode \d+", f"versionCode {ver_code}", gradle_text)
            gradle_text = re.sub(r'versionName ".*?"', f'versionName "{ver_name}"', gradle_text)
            gradle_text = re.sub(
                r'resValue "string", "app_name", ".*?"',
                f'resValue "string", "app_name", "{self._escape_java(app_name)}"',
                gradle_text,
            )
            gradle_text = re.sub(
                r'buildConfigField "String", "TARGET_URL", "\\".*?\\""',
                f'buildConfigField "String", "TARGET_URL", "\\"{self._escape_java(target_url)}\\""',
                gradle_text,
            )
            gradle_text = re.sub(
                r'buildConfigField "boolean", "CONFIRM_ON_EXIT", ".*?"',
                f'buildConfigField "boolean", "CONFIRM_ON_EXIT", "{str(self.confirm_exit_var.get()).lower()}"',
                gradle_text,
            )
            gradle_text = re.sub(
                r'buildConfigField "boolean", "PULL_TO_REFRESH", ".*?"',
                f'buildConfigField "boolean", "PULL_TO_REFRESH", "{str(self.pull_refresh_var.get()).lower()}"',
                gradle_text,
            )
            gradle_text = re.sub(
                r'buildConfigField "boolean", "SUPPORT_ZOOM", ".*?"',
                f'buildConfigField "boolean", "SUPPORT_ZOOM", "{str(self.support_zoom_var.get()).lower()}"',
                gradle_text,
            )
            app_gradle.write_text(gradle_text, encoding="utf-8")

            # Write local.properties
            sdk_escaped = self.sdk_var.get().strip().replace("\\", "\\\\")
            (WORKSPACE_DIR / "local.properties").write_text(f"sdk.dir={sdk_escaped}\n", encoding="utf-8")

            # Generate icons / splash if provided
            res_dir = WORKSPACE_DIR / "app" / "src" / "main" / "res"
            if self.icon_path:
                self._ui_log("Generating launcher icons...")
                self._generate_icons(self.icon_path, res_dir)
            if self.splash_path:
                self._ui_log("Updating splash screen...")
                self._generate_splash(self.splash_path, res_dir)

            # Run Gradle assembleDebug
            env = os.environ.copy()
            env["JAVA_HOME"] = self.jdk_var.get().strip()
            env["ANDROID_HOME"] = self.sdk_var.get().strip()
            env["ANDROID_SDK_ROOT"] = self.sdk_var.get().strip()

            cmd = [self.gradle_var.get().strip(), "assembleDebug", "--no-daemon"]
            self._ui_log(f"Running: {' '.join(cmd)}")

            creationflags = subprocess.CREATE_NO_WINDOW if sys.platform.startswith("win") else 0
            proc = subprocess.Popen(
                cmd,
                cwd=str(WORKSPACE_DIR),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                creationflags=creationflags,
            )
            for line in proc.stdout:
                self._ui_log(line.rstrip())
            proc.wait()

            if proc.returncode == 0:
                apk_src = WORKSPACE_DIR / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"
                if apk_src.exists():
                    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
                    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", app_name).strip("_") or "app"
                    apk_dst = OUTPUT_DIR / f"{safe_name}-v{ver_name}-debug.apk"
                    shutil.copy2(apk_src, apk_dst)
                    self._ui_log(f"\nBUILD SUCCESSFUL -> {apk_dst}")
                    self.after(0, lambda: messagebox.showinfo("Success", f"APK built successfully:\n{apk_dst}"))
                else:
                    self._ui_log("\nBuild finished but app-debug.apk was not found.")
            else:
                self._ui_log(f"\nBUILD FAILED (exit code {proc.returncode}).")
                self.after(0, lambda: messagebox.showerror("Build Failed", "Gradle build failed. Check console log."))
        except Exception as exc:
            self._ui_log(f"Error: {exc}")
            self.after(0, lambda e=exc: messagebox.showerror("Error", str(e)))
        finally:
            self.after(0, self._finish_build)

    def _finish_build(self):
        self.is_building = False
        self.build_btn.configure(state="normal", text="Build Debug APK")

    def _ui_log(self, msg):
        self.after(0, lambda m=msg: self._log(m))

    @staticmethod
    def _escape_java(text):
        return text.replace("\\", "\\\\").replace('"', '\\"')

    @staticmethod
    def _apply_package_rename(workspace, old_pkg, new_pkg):
        java_root = workspace / "app" / "src" / "main" / "java"
        old_dir = java_root / Path(*old_pkg.split("."))
        new_dir = java_root / Path(*new_pkg.split("."))
        new_dir.mkdir(parents=True, exist_ok=True)
        for java_file in old_dir.glob("*.java"):
            content = java_file.read_text(encoding="utf-8")
            content = content.replace(f"package {old_pkg};", f"package {new_pkg};")
            (new_dir / java_file.name).write_text(content, encoding="utf-8")
            java_file.unlink()

    @staticmethod
    def _generate_icons(src_path, res_dir):
        img = Image.open(src_path).convert("RGBA")
        for folder, size in MIPMAP_SIZES.items():
            out_dir = res_dir / folder
            out_dir.mkdir(parents=True, exist_ok=True)
            resized = img.resize((size, size), Image.Resampling.LANCZOS)
            resized.save(out_dir / "ic_launcher.png")

            mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
            rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            rounded.paste(resized, (0, 0), mask)
            rounded.save(out_dir / "ic_launcher_round.png")

    @staticmethod
    def _generate_splash(src_path, res_dir):
        drawable_dir = res_dir / "drawable"
        drawable_dir.mkdir(parents=True, exist_ok=True)
        img = Image.open(src_path).convert("RGBA")
        img.save(drawable_dir / "splash_screen.png")


if __name__ == "__main__":
    app = WebApkBuilderApp()
    app.mainloop()
