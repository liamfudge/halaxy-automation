import urllib.request
import json
import os
import zipfile
import subprocess
import shutil
import tempfile
from pathlib import Path

from updater.version import APP_VERSION

# TODO: Replace with your actual GitHub username and repository name
GITHUB_OWNER = "your-username" 
GITHUB_REPO = "halaxy-automation"
GITHUB_API_URL = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"

def check_for_updates():
    """
    Pings the GitHub Releases API to see if a version newer than APP_VERSION exists.
    Returns: (update_available: bool, latest_version: str, download_url: str)
    """
    try:
        req = urllib.request.Request(GITHUB_API_URL)
        # It's good practice to provide a generic user agent for the GitHub API
        req.add_header('User-Agent', 'Halaxy-App-Updater')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                latest_version = data.get("tag_name", "").lstrip("v")
                
                # Check for a newer version (string comparison works for semantic versioning x.y.z)
                if latest_version and latest_version > APP_VERSION:
                    # Find the asset download URL. We assume there is a .zip attached to the release.
                    assets = data.get("assets", [])
                    download_url = None
                    for asset in assets:
                        if asset.get("name", "").endswith(".zip"):
                            download_url = asset.get("browser_download_url")
                            break
                    
                    if download_url:
                        return True, latest_version, download_url
                    
    except Exception as e:
        print(f"[Updater] Error checking for updates: {e}")
        
    return False, APP_VERSION, None

def download_and_install_update(download_url: str):
    """
    Downloads the .zip update to a temp folder, extracts it, and delegates 
    to a detached bash script to overwrite the current running application.
    """
    print(f"[Updater] Starting download from {download_url}...")
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "update.zip")
    
    try:
        # Download the zip file
        urllib.request.urlretrieve(download_url, zip_path)
        print("[Updater] Download complete. Extracting...")
        
        # Extract the zip file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
            
        # The zip should contain our "Halaxy Automation.app" directory
        extracted_app_path = None
        for item in os.listdir(temp_dir):
            if item.endswith(".app"):
                extracted_app_path = os.path.join(temp_dir, item)
                break
                
        if not extracted_app_path:
            raise Exception("No .app bundle found in the downloaded update zip.")

        # Determine where the CURRENT app is running from
        # When frozen by PyInstaller, sys.executable points inside the .app bundle
        import sys
        current_executablePath = Path(sys.executable)
        
        # We need to find the root .app path. e.g. /Applications/MyApp.app/Contents/MacOS/MyApp
        # we walk up the tree until we hit the .app folder
        current_app_path = None
        for parent in current_executablePath.parents:
            if parent.suffix == ".app":
                current_app_path = str(parent)
                break
                
        if not current_app_path:
            raise Exception("Could not determine the path of the currently running application. Are you running from source instead of PyInstaller?")

        print(f"[Updater] Preparing to swap old app at {current_app_path} with new app at {extracted_app_path}")

        # Create a detached bash script to do the swapping.
        # We must do this because we cannot delete the app while it is currently running.
        script_path = os.path.join(temp_dir, "update_swapper.sh")
        with open(script_path, "w") as f:
            f.write(f"#!/bin/bash\n")
            f.write(f"sleep 2\n") # Wait for the python app to close
            f.write(f"rm -rf '{current_app_path}'\n") # Delete old app
            f.write(f"mv '{extracted_app_path}' '{current_app_path}'\n") # Move new app into place
            f.write(f"open '{current_app_path}'\n") # Relaunch the new app

        os.chmod(script_path, 0o755) # Make executable
        
        # Launch the script detached from this python process
        subprocess.Popen(["/bin/bash", script_path], start_new_session=True)
        
        return True, "Triggering update restart..."
        
    except Exception as e:
        error_msg = f"[Updater] Error installing update: {e}"
        print(error_msg)
        return False, error_msg
