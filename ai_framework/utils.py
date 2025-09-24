import json
import os
import subprocess
import time
from pathlib import Path
from typing import Dict, Any

import nltk
import requests


def setup_nltk():
    """Download and setup required NLTK data"""
    print("🔄 Setting up NLTK...")

    # List of NLTK data we need (updated for newer NLTK versions)
    nltk_data = [
        ('tokenizers/punkt', 'punkt'),
        ('tokenizers/punkt_tab', 'punkt_tab'),
        ('taggers/averaged_perceptron_tagger', 'averaged_perceptron_tagger'),
        ('taggers/averaged_perceptron_tagger_eng', 'averaged_perceptron_tagger_eng'),  # Added this
        ('corpora/stopwords', 'stopwords'),
        ('chunkers/maxent_ne_chunker', 'maxent_ne_chunker'),
        ('corpora/words', 'words')
    ]

    # Download each one if not already downloaded
    for data_path, download_name in nltk_data:
        try:
            nltk.data.find(data_path)
            print(f"{download_name} already available")
        except LookupError:
            print(f"Downloading {download_name}...")
            try:
                nltk.download(download_name)
                print(f"{download_name} downloaded successfully")
            except Exception as e:
                print(f"Failed to download {download_name}: {str(e)}")
                # Continue anyway - some packages might not be available

    print("✅ NLTK setup completed")


def is_appium_running(port=4723):
    """Check if Appium server is running on a specified port"""
    try:
        response = requests.get(f'http://localhost:{port}/status', timeout=3)
        return response.status_code == 200
    except:
        return False


def start_appium_server(port=4723):
    """Start Appium server programmatically"""
    
    if is_appium_running(port):
        print(f"✅ Appium server already running on port {port}")
        return None
    
    print(f"🚀 Starting Appium server on port {port}...")
    
    try:
        # Start Appium server as a background process
        process = subprocess.Popen(
            ['appium', '--port', str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )
        
        # Wait for server to start (max 30 seconds)
        for i in range(30):
            if is_appium_running(port):
                print(f"✅ Appium server started successfully on port {port}")
                return process
            time.sleep(1)
            print(f"⏳ Waiting for server to start... ({i+1}/30)")
        
        # If we get here, the server didn't start
        print("❌ Appium server failed to start within 30 seconds")
        process.terminate()
        return None
        
    except FileNotFoundError:
        print("❌ Appium not found. Please install it with:")
        print("   npm install -g appium")
        print("   appium driver install uiautomator2")
        return None
    except Exception as e:
        print(f"❌ Error starting Appium server: {str(e)}")
        return None


def stop_appium_server(process):
    """Stop Appium server process"""
    if process and process.poll() is None:  # Process is still running
        print("🛑 Stopping Appium server...")
        try:
            process.terminate()
            process.wait(timeout=10)
            print("✅ Appium server stopped")
        except subprocess.TimeoutExpired:
            print("⚠️ Force killing Appium server...")
            process.kill()
        except Exception as e:
            print(f"⚠️ Error stopping Appium server: {str(e)}")


def check_prerequisites():
    """Check if all prerequisites are available"""
    issues = []
    
    # Check if adb is available
    try:
        subprocess.run(['adb', 'version'], capture_output=True, check=True)
        print("✅ ADB is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("ADB not found. Install Android SDK Platform Tools")
    
    # Check if appium is available
    try:
        subprocess.run(['appium', '--version'], capture_output=True, check=True)
        print("✅ Appium is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("Appium not found. Install with: npm install -g appium")
    
    # Check if device is connected
    try:
        result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
        if 'device' in result.stdout and ('emulator' in result.stdout or 'device' in result.stdout):
            print("✅ Android device/emulator detected")
        else:
            issues.append("No Android device/emulator found. Start your emulator")
    except Exception:
        issues.append("Cannot check device status")
    
    return issues


def create_android_config(app_path: str = None):
    """Create Android configuration for MyTelkomsel app"""
    config = {
        'platformName': 'Android',
        'deviceName': 'emulator-5554',
        'automationName': 'UiAutomator2',
        'appPackage': 'com.telkomsel.mytelkomsel',
        'appActivity': 'com.telkomsel.mytelkomsel/.onboarding.ui.OnBoardingGuestActivityRevamp',
        'newCommandTimeout': 300,
        'noReset': True,
        'enforceXPath1': True,  # Fix XPath issues
    }

    # Only handle APK file case, remove package parameters for MyTelkomsel app
    if app_path:
        config['app'] = app_path
        # Remove appPackage and appActivity when using APK file
        config.pop('appPackage', None)
        config.pop('appActivity', None)

    return config


def create_mytelkomsel_config():
    """Convenience method - same as create_android_config() with no parameters"""
    return create_android_config()

def get_project_root() -> Path:
    """Get the project root directory"""
    return Path(__file__).resolve().parents[1]

def load_capabilities_config() -> Dict[str, Any]:
    """Load capabilities configuration from JSON file"""
    config_path = get_project_root() / "config" / "capabilities.json"
    
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file not found: {config_path}")
        print("Creating default config file...")
        
        # Create default config
        default_config = {
            "android": {
                "platformName": "Android",
                "automationName": "UiAutomator2",
                "deviceName": "Android Device",
                "platformVersion": "11.0",
                "appPackage": "com.example.app",
                "appWaitActivity": "*",
                "appWaitForLaunch": False,
                "appWaitDuration": 60000,
                "autoGrantPermissions": True,
                "dontStopAppOnReset": True,
                "newCommandTimeout": 300,
                "noReset": False,
                "fullReset": False
            },
            "ios": {
                "platformName": "iOS",
                "automationName": "XCUITest",
                "deviceName": "iPhone Simulator",
                "platformVersion": "15.0",
                "bundleId": "com.example.app",
                "autoAcceptAlerts": True,
                "autoDismissAlerts": False,
                "newCommandTimeout": 300,
                "noReset": False,
                "fullReset": False,
                "waitForQuiescence": False,
                "shouldUseTestManagerForVisibilityDetection": False
            }
        }
        
        # Create a config directory if it doesn't exist
        config_path.parent.mkdir(exist_ok=True)
        
        # Write default config
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        print(f"Default config created at: {config_path}")
        return default_config
    
    except json.JSONDecodeError as e:
        print(f"Invalid JSON in config file: {e}")
        raise
    except Exception as e:
        print(f"Error loading config: {e}")
        raise

def create_android_config(app_package: str = None, **overrides) -> Dict:
    """Create Android capabilities from JSON config"""
    config = load_capabilities_config()
    android_caps = config["android"].copy()
    
    # Override app package if provided
    if app_package:
        android_caps["appPackage"] = app_package
    
    # Add app path
    android_caps["app"] = get_app_path("android")
    
    # Apply any additional overrides
    android_caps.update(overrides)
    
    return android_caps

def create_ios_config(bundle_id: str = None, **overrides) -> Dict:
    """Create iOS capabilities from JSON config"""
    config = load_capabilities_config()
    ios_caps = config["ios"].copy()
    
    # Override bundle ID if provided
    if bundle_id:
        ios_caps["bundleId"] = bundle_id
    
    # Add app path
    ios_caps["app"] = get_app_path("ios")
    
    # Apply any additional overrides
    ios_caps.update(overrides)
    
    return ios_caps

def create_config_for_platform(platform: str, **overrides) -> Dict:
    """Create capabilities for specified platform"""
    platform = platform.lower()
    
    if platform.startswith("android"):
        return create_android_config(**overrides)
    elif platform.startswith("ios"):
        return create_ios_config(**overrides)
    else:
        raise ValueError(f"Unsupported platform: {platform}")

def get_app_path(platform: str) -> str:
    """
    Resolve app binary path from the env or./application folder.
    Priority:
      1) Env var
      2) First *.apk / *.ipa in application/<platform>/
      3) Conventional fallback name (app.apk / app.ipa)
    """
    platform_l = (platform or "").lower()
    root = get_project_root()

    if platform_l.startswith("android"):
        env_key = "APP_ANDROID_APK"
        folder = root / "application" / "android"
        fallback = folder / "app.apk"

        env_path = os.getenv(env_key)
        if env_path and Path(env_path).exists():
            return env_path

        # Auto-pick first .apk (handles MyTelkomsel.apk, etc.)
        for p in folder.glob("*.apk"):
            if p.is_file():
                return str(p)

        return str(fallback)

    # iOS
    env_key = "APP_IOS_IPA"
    folder = root / "application" / "ios"
    fallback = folder / "app.ipa"

    env_path = os.getenv(env_key)
    if env_path and Path(env_path).exists():
        return env_path

    for p in folder.glob("*.ipa"):
        if p.is_file():
            return str(p)

    return str(fallback)

def get_app_identifier(capabilities: dict) -> str:
    """Return app identifier (Android appPackage or iOS bundleId) from capabilities."""
    if not capabilities:
        return ""
    return capabilities.get("appPackage") or capabilities.get("bundleId") or ""