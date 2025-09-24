
"""
Test the AI Appium Framework - MyTelkomsel Lewati Test (Auto-start Appium)
"""
from ai_framework import AIAutomationFramework, create_android_config


def main():
    print("MyTelkomsel AI Framework - Auto-start Test")

    # 1. Create MyTelkomsel configuration
    capabilities = create_android_config()

    # 2. Initialize framework with auto-start enabled
    framework = AIAutomationFramework(capabilities, auto_start_appium=True)

    # 3. Start session (will auto-start Appium if needed)
    if framework.start_session():
        print("\n📱 MyTelkomsel session started! Testing Lewati button...")

        try:
            # Simple test commands
            test_commands = [
                "wait 3 seconds",
                "tap on Lewati",
                "wait 2 seconds"
            ]
            
            # Execute test
            result = framework.execute_test_script(test_commands)
            
            # Check if Lewati was found
            lewati_step = result['results'][1]  # Second command
            if lewati_step['result']['success']:
                print("\nSUCCESS! Framework found and clicked Lewati!")
            else:
                print("\nCould not find Lewati button")
                print(f"Details: {lewati_step['result']['message']}")
                
        except Exception as e:
            print(f"Error during test: {str(e)}")

        # 4. End session (will also stop Appium if we started it)
        framework.end_session()
        
    else:
        print("Could not start session")


if __name__ == "__main__":
    main()