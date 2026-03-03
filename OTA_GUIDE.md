# Application Packaging & OTA Update Guide

This guide explains how to package the Emma Automation Controller into a standalone macOS `.app` (so you can install it simply by dragging it to the Applications folder), and how to publish updates so the app automatically updates itself via GitHub.

---

## 1. Building the `.app` Bundle
To turn your Python code into a native macOS application, we use PyInstaller.
I have already created the `build.spec` configuration file for you.

**Steps to build:**
1. Open your terminal in the project root (`v1/`).
2. Ensure your virtual environment is active:
   ```bash
   source venv/bin/activate
   ```
3. Run the PyInstaller build command using the spec file:
   ```bash
   pyinstaller build.spec --clean
   ```
4. Once completed, you will find a new `dist/` folder. Inside `dist/`, you will see your `Halaxy Automation.app` bundle.

*(Optional)* You can double-click this `.app` right now to test it locally.

---

## 2. macOS Code Signing (Crucial for Other Computers)
Because you have an Apple Developer subscription, you need to "Code Sign" the application so that when you put it on another computer, macOS doesn't say the app is "damaged" or from an "unidentified developer."

**Steps to sign:**
1. Open your macOS **Keychain Access** app.
2. Find your "Developer ID Application" certificate name (it usually looks like `Developer ID Application: Your Name (TeamID)`).
3. Open your terminal and run the native macOS signing tool against your newly built app:
   ```bash
   codesign --deep --force --verify --verbose --sign "Developer ID Application: YOUR_CERT_NAME" "dist/Halaxy Automation.app"
   ```
*(If you plan to distribute this widely on the internet, you will also need to "Notarize" it with `xcrun altool`, but for personal installs on a few devices, simple codesigning is usually enough).*

---

## 3. Setting up GitHub for OTA Updates
To make the application wirelessly update itself, we use **GitHub Releases**. The app connects to a public GitHub repository, checks the version, and downloads the new file.

### Step-by-step Setup:
1. **Create a GitHub Repository**:
   - Go to [GitHub.com](https://github.com) and create a **Public** repository (e.g., `halaxy-automation`). It must be public so the app can download the updates without complex authentication.
   
2. **Update the App URL**:
   - Open `src/updater/ota_manager.py`.
   - Change `GITHUB_OWNER` to your GitHub username.
   - Change `GITHUB_REPO` to the name of the repository you just created.

---

## 4. How to Publish a New Update
Whenever you want to release a new version of the app (e.g., adding a new feature or fixing a bug), follow this very simple process:

1. **Update the Version Number**:
   - Open `src/updater/version.py`.
   - Increment the number (e.g., change `1.0.0` to `1.0.1`).
2. **Rebuild the App**:
   - Run `pyinstaller build.spec --clean` to create the new `.app` with the new version number baked in.
3. **Zip and Sign**:
   - Code sign the new `.app` using the `codesign` command from step 2.
   - Compress the `.app` into a `.zip` file (Right click the `.app` -> Compress "Halaxy Automation.app"). Name the zip file something like `update.zip`.
4. **Publish to GitHub**:
   - Go to your GitHub repository page.
   - On the right sidebar, click **Releases**, then **Draft a new release**.
   - **Tag version**: Type `v1.0.1` (this MUST match the number you put in `version.py`, except with a 'v' at the front).
   - **Title**: "Update 1.0.1"
   - **Attach binaries**: Drag and drop your `update.zip` file into the "Attach binaries" box.
   - Click **Publish release**.

**That's it!** The next time anyone opens the Halaxy Automation app, it will see `v1.0.1` on GitHub, compare it to its internal `1.0.0`, ask the user to update, download the `update.zip`, extract the new `.app`, swap them out, and restart automatically.
