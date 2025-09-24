"""
Main automation executor with enhanced NLTK integration
"""
import re
import time
from typing import Dict, Optional, List
from selenium.webdriver.support.ui import WebDriverWait

from .models import ActionType, ParsedCommand
from .element_locator import ElementLocator
from .utils import get_app_path, get_app_identifier


class AppiumAutomator:
    """Main automation executor with enhanced NLTK integration"""

    def __init__(self, driver):
        self.driver = driver
        self.locator = ElementLocator(driver)
        self.wait = WebDriverWait(driver, 10)

    def execute_action(self, parsed_command: ParsedCommand) -> Dict:
        """Main method: Execute the parsed command"""
        result = {
            'success': False,
            'message': '',
            'action': parsed_command.action.value,
            'target': parsed_command.target,
            'confidence': parsed_command.confidence,
            'entities': parsed_command.extracted_entities
        }

        try:
            # Decide which action to perform
            if parsed_command.action in [ActionType.TAP, ActionType.CLICK]:
                result = self._execute_tap(parsed_command)
            elif parsed_command.action in [ActionType.SWIPE, ActionType.SCROLL]:
                result = self._execute_swipe(parsed_command)
            elif parsed_command.action == ActionType.TYPE:
                result = self._execute_type(parsed_command)
            elif parsed_command.action == ActionType.WAIT:
                result = self._execute_wait(parsed_command)
            elif parsed_command.action == ActionType.VERIFY:
                result = self._execute_verify(parsed_command)
            elif parsed_command.action == ActionType.NAVIGATE:
                result = self._execute_navigate(parsed_command)

            # Handle verification if specified
            if result['success'] and parsed_command.verification:
                verify_result = self._verify_element_present(
                    parsed_command.verification,
                    parsed_command.extracted_entities
                )
                result['verification'] = verify_result

        except Exception as e:
            result['message'] = f"Error executing action: {str(e)}"

        return result

    def _execute_tap(self, command: ParsedCommand) -> Dict:
        """Execute tap/click action"""
        # Use ElementLocator to find the element
        element = self.locator.find_element(command.target, command.extracted_entities)

        if element:
            element.click()
            return {
                'success': True,
                'message': f"Successfully tapped on '{command.target}' (confidence: {command.confidence:.2f})",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }
        else:
            return {
                'success': False,
                'message': f"Could not find element '{command.target}' or its variations",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }

    def _execute_swipe(self, command: ParsedCommand) -> Dict:
        """Execute swipe/scroll action"""
        size = self.driver.get_window_size()
        start_x = size['width'] // 2  # Middle of screen
        start_y = size['height'] // 2  # Middle of screen

        # Determine end coordinates based on direction
        if command.direction == 'up':
            end_x, end_y = start_x, size['height'] // 4
        elif command.direction == 'down':
            end_x, end_y = start_x, size['height'] * 3 // 4
        elif command.direction == 'left':
            end_x, end_y = size['width'] // 4, start_y
        elif command.direction == 'right':
            end_x, end_y = size['width'] * 3 // 4, start_y
        else:
            end_x, end_y = start_x, size['height'] // 4  # Default to up

        # Perform the swipe
        self.driver.swipe(start_x, start_y, end_x, end_y, 1000)

        return {
            'success': True,
            'message': f"Successfully swiped {command.direction or 'up'} (confidence: {command.confidence:.2f})",
            'action': command.action.value,
            'target': command.target,
            'confidence': command.confidence,
            'entities': command.extracted_entities
        }

    def _execute_type(self, command: ParsedCommand) -> Dict:
        """Execute type action"""
        # Find the text field
        element = self.locator.find_element(command.target, command.extracted_entities)

        if element and command.value:
            element.clear()  # Clear existing text
            element.send_keys(command.value)  # Type new text
            return {
                'success': True,
                'message': f"Successfully typed '{command.value}' in '{command.target}' (confidence: {command.confidence:.2f})",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }
        else:
            return {
                'success': False,
                'message': f"Could not find element '{command.target}' or no value specified",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }

    def _execute_wait(self, command: ParsedCommand) -> Dict:
        """Execute wait action"""
        wait_time = 2  # Default wait time

        # Look for numbers in the command
        if command.target:
            numbers = re.findall(r'\d+', command.target)
            if numbers:
                wait_time = int(numbers[0])

        time.sleep(wait_time)
        return {
            'success': True,
            'message': f"Waited for {wait_time} seconds (confidence: {command.confidence:.2f})",
            'action': command.action.value,
            'target': command.target,
            'confidence': command.confidence,
            'entities': command.extracted_entities
        }

    def _execute_verify(self, command: ParsedCommand) -> Dict:
        """Execute verification action"""
        element = self.locator.find_element(command.target, command.extracted_entities)

        if element:
            return {
                'success': True,
                'message': f"Successfully verified element '{command.target}' is present (confidence: {command.confidence:.2f})",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }
        else:
            return {
                'success': False,
                'message': f"Verification failed: element '{command.target}' not found",
                'action': command.action.value,
                'target': command.target,
                'confidence': command.confidence,
                'entities': command.extracted_entities
            }

    def _execute_navigate(self, command: ParsedCommand) -> Dict:
        """Execute navigation action (same as tap for now)"""
        return self._execute_tap(command)

    def _verify_element_present(self, verification_target: str, entities: Optional[List[str]] = None) -> Dict:
        """Helper method: Check if an element exists"""
        element = self.locator.find_element(verification_target, entities)
        return {
            'success': bool(element),
            'message': f"Verification: '{verification_target}' {'found' if element else 'not found'}"
        }

    def _detect_platform_name(self):
        caps = getattr(self.driver, "capabilities", {}) or {}
        return str(caps.get("platformName") or caps.get("platform") or "").lower()

    def install_app(self, app_path=None):
        """Install the app binary on the device/emulator."""
        try:
            platform = self._detect_platform_name()
            path = app_path or get_app_path(platform)
            self.driver.install_app(path)
            return True
        except Exception:
            return False

    def uninstall_app(self):
        """Uninstall the app using appPackage/bundleId from capabilities."""
        try:
            caps = getattr(self.driver, "capabilities", {}) or {}
            app_id = get_app_identifier(caps)
            if not app_id:
                return False
            self.driver.remove_app(app_id)
            return True
        except Exception:
            return False

    def reinstall_app(self, app_path=None):
        """Uninstall (ignore errors) then install the app."""
        caps = getattr(self.driver, "capabilities", {}) or {}
        platform = self._detect_platform_name()
        path = app_path or get_app_path(platform)
        try:
            app_id = get_app_identifier(caps)
            if app_id:
                try:
                    self.driver.remove_app(app_id)
                except Exception:
                    pass  # ignore not-installed
            self.driver.install_app(path)
            return True
        except Exception:
            return False