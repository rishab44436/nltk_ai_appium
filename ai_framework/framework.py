"""
Main AI Automation Framework class
"""
import requests
import time
from typing import Dict, List, Optional
import os
from pathlib import Path
from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.common.exceptions import WebDriverException
from .models import ActionType
from .utils import get_app_path

from .utils import (
    setup_nltk,
    is_appium_running,
    start_appium_server,
    stop_appium_server,
    check_prerequisites
)
from .nlp_processor import NLTKProcessor
from .automator import AppiumAutomator


class AIAutomationFramework:
    """Main framework class - coordinates everything"""

    def __init__(self, desired_capabilities: Dict, auto_start_appium: bool = True):
        # Setup NLTK language processing first
        setup_nltk()

        # Store settings
        self.desired_capabilities = desired_capabilities
        self.auto_start_appium = auto_start_appium
        self.appium_process = None  # Track if we started Appium

        # Initialize components
        self.driver = None                    # Connection to phone (starts as None)
        self.nlp_processor = NLTKProcessor()  # AI brain (ready immediately)
        self.automator = None                 # Action executor (starts as None)

    def start_session(self) -> bool:
        """Start connection to phone (auto-start Appium if needed)"""

        print("🚀 Starting AI Automation Framework session...")

        # Step 1: Check prerequisites
        issues = check_prerequisites()
        if issues:
            print("❌ Prerequisites check failed:")
            for issue in issues:
                print(f"   - {issue}")
            return False

        # Step 2: Auto-start Appium server if needed
        if self.auto_start_appium and not is_appium_running():
            self.appium_process = start_appium_server()
            if not self.appium_process:
                print("❌ Failed to start Appium server")
                return False
        elif not is_appium_running():
            print("❌ Appium server is not running")
            print("💡 Either start it manually or set auto_start_appium=True")
            return False

        # Step 3: Force close any existing sessions
        self._force_close_existing_sessions()

        # Step 4: Wait a bit for cleanup
        time.sleep(2)

        # Step 5: Try to start new session using modern Appium syntax
        try:
            print("📱 Connecting to device...")

            # Create UiAutomator2Options object (modern Appium way)
            options = UiAutomator2Options()

            # Set capabilities using the new options format
            for key, value in self.desired_capabilities.items():
                options.set_capability(key, value)

            # Create driver with options
            self.driver = webdriver.Remote(
                'http://localhost:4723',
                options=options
            )

            # Create automator now that we have driver
            self.automator = AppiumAutomator(self.driver)

            print("✅ Appium session started successfully")
            print(f"📋 Session ID: {self.driver.session_id}")
            return True

        except WebDriverException as e:
            print(f"❌ Failed to start session: {str(e)}")
            print("💡 Make sure your device is connected and accessible")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            return False

    def _force_close_existing_sessions(self):
        """Force close any existing Appium sessions"""
        try:
            print("🔍 Checking for existing Appium sessions...")

            # Get list of active sessions from Appium server
            response = requests.get('http://localhost:4723/sessions', timeout=5)

            if response.status_code == 200:
                sessions = response.json().get('value', [])

                if sessions:
                    print(f"⚠️ Found {len(sessions)} existing session(s). Force closing...")

                    # Close each session
                    for session in sessions:
                        session_id = session.get('id')
                        if session_id:
                            self._close_session_by_id(session_id)

                    print("✅ All existing sessions closed")
                else:
                    print("✅ No existing sessions found")
            else:
                print("⚠️ Could not check existing sessions")

        except requests.exceptions.ConnectionError:
            print("⚠️ Cannot connect to Appium server")
        except Exception as e:
            print(f"⚠️ Error checking existing sessions: {str(e)}")

    def _close_session_by_id(self, session_id: str):
        """Close a specific Appium session by ID"""
        try:
            response = requests.delete(
                f'http://localhost:4723/session/{session_id}',
                timeout=10
            )

            if response.status_code in [200, 404]:  # 404 means already closed
                print(f"✅ Session {session_id} closed")
            else:
                print(f"⚠️ Failed to close session {session_id}: HTTP {response.status_code}")

        except Exception as e:
            print(f"⚠️ Error closing session {session_id}: {str(e)}")

    def end_session(self):
        """End connection to phone and optionally stop Appium"""
        if self.driver:
            try:
                print("🔄 Ending Appium session...")
                session_id = self.driver.session_id
                self.driver.quit()
                print(f"✅ Session {session_id} ended successfully")
            except Exception as e:
                print(f"⚠️ Error ending session: {str(e)}")
            finally:
                self.driver = None
                self.automator = None

        # Stop Appium server if we started it
        if self.appium_process:
            stop_appium_server(self.appium_process)
            self.appium_process = None
        elif self.driver is None:
            print("✅ Session cleanup completed")

    def _project_root(self) -> Path:
        return Path(__file__).resolve().parents[1]

    def _platform_name(self) -> str:
        caps = self.desired_capabilities or {}
        return str(caps.get("platformName") or caps.get("platform") or "").lower()

    def _app_identifier(self) -> str:
        caps = self.desired_capabilities or {}
        return caps.get("appPackage") or caps.get("bundleId") or ""

    def _resolve_app_path(self) -> str:
        # Use the shared helper so it picks APP_ANDROID_APK env OR the first *.apk in /application/android
        plat = self._platform_name() or "android"
        return get_app_path(plat)

    def _install_app(self) -> Dict:
        try:
            path = self._resolve_app_path()
            self.driver.install_app(path)
            return {"success": True, "message": f"✅ App installed from {path}"}
        except Exception as e:
            return {"success": False, "message": f"❌ Failed to install app: {e}"}

    def _uninstall_app(self) -> Dict:
        app_id = self._app_identifier()
        if not app_id:
            return {"success": False, "message": "❌ appPackage/bundleId not found in desired capabilities"}
        try:
            self.driver.remove_app(app_id)
            return {"success": True, "message": f"✅ App '{app_id}' uninstalled"}
        except Exception as e:
            return {"success": False, "message": f"❌ Failed to uninstall app '{app_id}': {e}"}

    def _reinstall_app(self) -> Dict:
        app_id = self._app_identifier()
        path = self._resolve_app_path()
        try:
            if app_id:
                try:
                    self.driver.remove_app(app_id)
                except Exception:
                    pass
            self.driver.install_app(path)
            return {"success": True, "message": f"✅ App reinstalled from {path}"}
        except Exception as e:
            return {"success": False, "message": f"❌ Failed to reinstall app: {e}"}

    def execute_command(self, command: str) -> Dict:
        """Main method: Execute a plain English command"""

        # Check if the session is started
        if not self.driver or not self.automator:
            return {
                'success': False,
                'message': 'Session not started. Please call start_session() first.',
                'command': command
            }

        print(f"🔄 Processing command: '{command}'")

        # Step 1: Use AI brain to understand the command
        parsed_command = self.nlp_processor.parse_command(command)

        # Step 2: Show what the AI understood
        print(f"Parsed as: {parsed_command.action.value} on '{parsed_command.target}' (confidence: {parsed_command.confidence:.2f})")
        if parsed_command.extracted_entities:
            print(f"Found entities: {parsed_command.extracted_entities}")

        # Handle: launch the app / open app / start app
        if (
                parsed_command.action == ActionType.NAVIGATE
                and str(parsed_command.target).lower() == "app"
        ):
            try:
                # Use activate_app instead of deprecated launch_app
                app_id = self._app_identifier()
                if app_id:
                    self.driver.activate_app(app_id)
                    return {"success": True, "message": "✅ App launched"}
                else:
                    return {"success": False, "message": "❌ App identifier not found in capabilities"}
            except Exception as e:
                return {"success": False, "message": f"❌ Failed to launch app: {e}"}

        # Handle application lifecycle actions here
        if parsed_command.action in {
            ActionType.INSTALL_APP,
            ActionType.UNINSTALL_APP,
            ActionType.REINSTALL_APP,
        }:
            if parsed_command.action == ActionType.INSTALL_APP:
                result = self._install_app()
            elif parsed_command.action == ActionType.UNINSTALL_APP:
                result = self._uninstall_app()
            else:
                result = self._reinstall_app()

            result['command'] = command
            print(result['message'])
            return result

        # Step 3: Execute the action using the automator
        result = self.automator.execute_action(parsed_command)

        # Step 4: Show result
        if result['success']:
            print(f"{result['message']}")
        else:
            print(f"{result['message']}")

        # Step 5: Add original command to result
        result['command'] = command
        return result

    # ... the rest of the methods stay the same ...
    def execute_test_script(self, commands: List[str]) -> Dict:
        """Execute multiple commands in sequence"""
        results = []
        failed_commands = 0

        print(f"📝 Executing test script with {len(commands)} commands...")
        print("=" * 50)

        # Execute each command one by one
        for i, command in enumerate(commands, 1):
            print(f"\n--- Step {i}/{len(commands)} ---")

            # Execute single command
            result = self.execute_command(command)

            # Store result with step info
            results.append({
                'step': i,
                'command': command,
                'result': result
            })

            # Count failures but continue
            if not result['success']:
                failed_commands += 1
                print(f"⚠️  Step {i} failed, but continuing with next step...")

        # Create summary report
        successful_commands = len(commands) - failed_commands
        success_rate = (successful_commands / len(commands)) * 100 if commands else 0

        summary = {
            'total_commands': len(commands),
            'successful_commands': successful_commands,
            'failed_commands': failed_commands,
            'success_rate': success_rate,
            'results': results
        }

        # Print summary
        print("\n" + "=" * 50)
        print(f"📊 Test Script Summary:")
        print(f"   Total Commands: {summary['total_commands']}")
        print(f"   Successful: {summary['successful_commands']}")
        print(f"   Failed: {summary['failed_commands']}")
        print(f"   Success Rate: {summary['success_rate']:.1f}%")

        if failed_commands > 0:
            print(f"\n❌ Failed steps:")
            for result in results:
                if not result['result']['success']:
                    print(f"   Step {result['step']}: {result['command']}")

        return summary

    def is_session_active(self) -> bool:
        """Check if the session is currently active"""
        if not self.driver:
            return False

        try:
            # Try to get session info to verify it's still active
            self.driver.session_id
            return True
        except:
            return False

    def get_session_info(self) -> Dict:
        """Get information about the current session"""
        if not self.is_session_active():
            return {
                'active': False,
                'message': 'No active session'
            }

        try:
            # Get device info from driver
            session_id = self.driver.session_id
            capabilities = self.driver.capabilities

            return {
                'active': True,
                'session_id': session_id,
                'platform': capabilities.get('platformName', 'Unknown'),
                'device': capabilities.get('deviceName', 'Unknown'),
                'app': capabilities.get('appPackage', capabilities.get('app', 'Unknown'))
            }
        except Exception as e:
            return {
                'active': False,
                'message': f'Error getting session info: {str(e)}'
            }

    def restart_session(self) -> bool:
        """Restart the session (end currently and start new)"""
        print("🔄 Restarting session...")
        self.end_session()
        time.sleep(2)
        return self.start_session()
