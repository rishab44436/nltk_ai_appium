"""
Smart element locator using multiple strategies
"""
import re
from typing import List, Optional
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class ElementLocator:
    """Smart element locator using multiple strategies"""
    
    def __init__(self, driver):
        self.driver = driver  # The connection to your phone
        self.wait = WebDriverWait(driver, 10)  # Wait up to 10 seconds
    
    def find_element(self, target: str, entities: Optional[List[str]] = None):
        """Main method: Find element using multiple strategies"""
        print(f"🔍 Searching for element: '{target}'")
        if entities:
            print(f"🔍 Using entities: {entities}")
        
        # Try with original target first
        element = self._try_all_strategies(target)
        if element:
            print(f"✅ Found element using original target: '{target}'")
            return element
        
        # Try with entities if available
        if entities:
            for entity in entities:
                if entity.lower() != target.lower():  # Don't repeat same search
                    print(f"🔍 Trying entity: '{entity}'")
                    element = self._try_all_strategies(entity)
                    if element:
                        print(f"✅ Found element using entity: '{entity}'")
                        return element
        
        # Try with processed variations of the target
        variations = self._generate_target_variations(target)
        for variation in variations:
            print(f"🔍 Trying variation: '{variation}'")
            element = self._try_all_strategies(variation)
            if element:
                print(f"✅ Found element using variation: '{variation}'")
                return element
        
        print(f"❌ Could not find element: '{target}'")
        return None  # Couldn't find it
    
    def _try_all_strategies(self, target: str):
        """Try 6 different ways to find the element"""
        strategies = [
            ('Accessibility ID', self._find_by_accessibility_id),
            ('Resource ID', self._find_by_resource_id),
            ('Partial Text', self._find_by_partial_text),
            ('Content Description', self._find_by_content_desc),
            ('Class + Text', self._find_by_class_and_text),
            ('XPath Text', self._find_by_xpath_text),  # Move to last (problematic)
        ]
        
        for strategy_name, strategy in strategies:
            try:
                print(f"Trying {strategy_name} for '{target}'")
                element = strategy(target)
                if element:
                    print(f"Found with {strategy_name}")
                    return element
            except (NoSuchElementException, TimeoutException):
                print(f"{strategy_name} failed")
                continue  # Try next strategy
            except Exception as e:
                print(f"{strategy_name} error: {str(e)[:100]}...")
                continue
        
        return None
    
    def _generate_target_variations(self, target: str) -> List[str]:
        """Create different versions of the target name"""
        variations = []
        
        # Remove common words like "the", "a", "an"
        cleaned = re.sub(r'\b(the|a|an)\b', '', target, flags=re.IGNORECASE).strip()
        if cleaned != target:
            variations.append(cleaned)
        
        # Try individual words
        words = target.split()
        if len(words) > 1:
            for word in words:
                if len(word) > 2:  # Skip very short words
                    variations.append(word)
        
        # Try different naming styles
        variations.append(target.replace(' ', ''))      # "loginbutton"
        variations.append(target.replace(' ', '_'))     # "login_button"
        variations.append(''.join(word.capitalize() for word in words))  # "LoginButton"
        
        return variations
    
    def _find_by_accessibility_id(self, target: str):
        """Strategy 1: Find by accessibility ID"""
        return self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, target)
    
    def _find_by_xpath_text(self, target: str):
        """Strategy 2: Find by text content (simplified)"""
        # Simplified XPath to avoid the translation error
        xpath = f"//*[@text='{target}']"
        return self.driver.find_element(AppiumBy.XPATH, xpath)
    
    def _find_by_partial_text(self, target: str):
        """Strategy 3: Find by partial text match"""
        return self.driver.find_element(AppiumBy.PARTIAL_LINK_TEXT, target)
    
    def _find_by_content_desc(self, target: str):
        """Strategy 4: Find by content description"""
        xpath = f"//*[@content-desc='{target}']"
        return self.driver.find_element(AppiumBy.XPATH, xpath)
    
    def _find_by_class_and_text(self, target: str):
        """Strategy 5: Find by combining element type and text"""
        common_classes = ['android.widget.Button', 'android.widget.TextView',
                          'android.widget.ImageView', 'android.widget.EditText']
        
        for class_name in common_classes:
            try:
                xpath = f"//{class_name}[@text='{target}']"
                return self.driver.find_element(AppiumBy.XPATH, xpath)
            except NoSuchElementException:
                continue
        return None
    
    def _find_by_resource_id(self, target: str):
        """Strategy 6: Find by resource ID patterns"""
        resource_id = target.lower().replace(' ', '_')
        possible_ids = [
            f"*:id/{resource_id}",
            f"*:id/{resource_id}_btn",
            f"*:id/{resource_id}_button", 
            f"*:id/btn_{resource_id}",
            f"*:id/{resource_id}_text",
            f"*:id/{resource_id}_icon",
            f"*:id/{resource_id.replace('_', '')}"
        ]
        
        for res_id in possible_ids:
            try:
                return self.driver.find_element(AppiumBy.ID, res_id)
            except NoSuchElementException:
                continue
        return None

    def _is_android(self) -> bool:
        caps = getattr(self.driver, "capabilities", {}) or {}
        plat = str(caps.get("platformName") or caps.get("platform") or "").lower()
        return plat.startswith("android")

    def _is_ios(self) -> bool:
        caps = getattr(self.driver, "capabilities", {}) or {}
        plat = str(caps.get("platformName") or caps.get("platform") or "").lower()
        return plat.startswith("ios")

    def _try_text_contains_android(self, text: str):
        try:
            return self.driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().textContains("{text}")'
            )
        except Exception:
            return None

    def _try_text_contains_ios(self, text: str):
        try:
            # Match if label / name / value contains the substring
            return self.driver.find_element(
                AppiumBy.IOS_PREDICATE,
                f'label CONTAINS "{text}" OR name CONTAINS "{text}" OR value CONTAINS "{text}"'
            )
        except Exception:
            return None