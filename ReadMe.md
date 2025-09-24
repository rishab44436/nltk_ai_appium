AI-Powered Mobile Automation Framework
======================================

Project Objective
-----------------

The **AI-Powered Mobile Automation Framework** is a revolutionary approach to mobile app testing that bridges the gap between human language and mobile automation. Instead of writing complex technical test scripts, testers and developers can write test cases in plain English and let the AI framework understand and execute them on real mobile devices.

Problem It Solves
-----------------

### Traditional Mobile Testing Challenges:

*   **Technical Barrier**: Writing Appium scripts requires programming knowledge and understanding of mobile element locators.
    
*   **Maintenance Overhead**: UI changes break tests frequently due to hard-coded element identifiers.
    
*   **Non-Technical Team Exclusion**: QA teams without programming skills cannot create automated tests.
    
*   **Time-Intensive**: Setting up and maintaining mobile automation infrastructure is complex.
    
*   **Brittle Element Location**: Tests fail when developers change button IDs or UI structure.
    

### Our Solution:

*   **Natural Language Processing**: Write tests in plain English like "tap on Login button".
    
*   **Intelligent Element Detection**: Uses multiple strategies to find elements even when IDs change.
    
*   **Zero Programming Required**: Anyone can write test cases using natural language.
    
*   **Auto-Infrastructure**: Automatically starts/stops Appium server.
    
*   **Cross-Platform**: Works with both Android and iOS apps.
    
*   **Smart Error Recovery**: Tries multiple approaches to locate elements.
    

Architecture Overview
---------------------

The framework processes a plain English command through a series of steps:

1.  **Plain English Input**: The process begins with a simple command like "tap on the login button".
    
2.  **NLP Processor (NLTK)**: This component tokenizes the sentence, extracts the action (tap, type, swipe), identifies the target (button, field), and calculates a confidence score.
    
3.  **Smart Element Locator**: The locator uses multiple strategies (Accessibility ID, Resource ID, Text matching, etc.) to find the target element on the device, generating target variations to increase the chances of a match.
    
4.  **Appium Automator**: This layer executes the action on the real device, managing the Appium sessions and device connections.
    
5.  **Mobile Device/Emulator**: The action is finally performed on the device.
    

Technology Stack
----------------

*   **Core Language**: Python 3.9.6
    
*   **Mobile Automation**: Appium (UiAutomator2 for Android, XCUITest for iOS)
    
*   **AI/NLP**: NLTK (Natural Language Toolkit)
    
*   **HTTP Client**: Requests (for Appium server communication)
    
*   **CLI Framework**: Click
    
*   **Package Management**: virtualenv
    

Project Structure
-----------------

```
ai-automation-framework/

├── ai_framework/           # Core Framework Engine

│   ├── __init__.py         # Public API exports

│   ├── framework.py        # Main orchestration class

│   ├── nlp_processor.py    # Natural language understanding

│   ├── element_locator.py  # Smart element finding strategies

│   ├── automator.py        # Appium action executor

│   ├── case_txt_loader.py  # Test case file parser

│   ├── models.py           # Data structures & enums

│   └── utils.py            # Appium server management & config

├── application/            # App Binaries

│   ├── android/

│   │   └── MyTelkomsel.apk # Sample Android app

│   └── iOS/                # iOS app directory

├── cases/                  # Natural Language Test Cases

│   └── onboarding.case.txt # Example test case

├── config/                 # Configuration Files

│   └── capabilities.json   # Device & platform settings

├── test_framework.py       # Framework testing & examples

└── case_txt_runner.py      # Command-line test runner

```

Quick Start Guide
-----------------

### Prerequisites

**Node.js & Appium**:

`npm install -g appium  appium driver install uiautomator` #For Android  
`appium driver install xcuitest` # For iOS

**Android SDK (for Android testing)**:

*   Install Android Studio or SDK Command Line Tools
    
*   Ensure adb is in your PATH
    

**Xcode (for iOS testing)**:

*   Install Xcode from Mac App Store
    
*   Set up iOS Simulator
    

### Installation

**Clone & Setup**:

`git clone   cd ai-automation-framework  python -m venv .venv  source .venv/bin/activate  # Windows: .venv\Scripts\activate   `

**Install Dependencies**:

`pip install click nltk requests selenium   `

**Initialize NLTK (automatic on first run)**:

`python -c "from ai_framework.utils import setup_nltk; setup_nltk()"   `

### First Test in 3 Steps

1.  Connect your Android device or start an emulator.
    
2.  \# My First AI Test@test Simple Login Testwait 3 secondstap on "Get Started" buttontype "john@example.com" in email fieldtap on "Login" buttonverify "Welcome" text appears
    
3.  python case\_txt\_runner.py --case-file my\_test.case.txt --platform android
    

Natural Language Commands
-------------------------

### Supported Actions

*   **Touch Actions**: tap on "Login", click "Submit"
    
*   **Text Input**: type "username" in "Email field", enter "password123" in password box
    
*   **Navigation & Gestures**: swipe left, scroll down, go back
    
*   **Wait & Timing**: wait 3 seconds, wait for "Loading" to disappear
    
*   **Verification**: verify "Success" text appears, check if "Error" is visible
    
*   **App Management**: launch app, uninstall app
    

### Configuration

#### Device Configuration

Edit config/capabilities.json:

```
{
  "android": {
    "platformName": "Android",
    "automationName": "UiAutomator2",
    "deviceName": "emulator-5554",
    "platformVersion": "16.0",
    "appPackage": "com.telkomsel.mytelkomsel",
    "appWaitActivity": "*",
    "appWaitForLaunch": false,
    "autoGrantPermissions": true,
    "newCommandTimeout": 300,
    "noReset": false
  },
  "ios": {
    "platformName": "iOS",
    "automationName": "XCUITest",
    "deviceName": "iPhone 16",
    "platformVersion": "18.6",
    "bundleId": "com.telkomsel.mytelkomsel",
    "autoAcceptAlerts": true,
    "newCommandTimeout": 300,
    "noReset": false
  }
}
```

How The AI Works
----------------

### 1\. Natural Language Processing Pipeline

*   **Input**: "tap on the login button"
    
*   **Tokenization**: \["tap", "on", "the", "login", "button"\]
    
*   **Action Extraction**: ActionType.TAP
    
*   **Target Identification**: "login button"
    
*   **Entity Recognition**: \["login", "button"\]
    
*   **Confidence Scoring**: 0.95
    

### 2\. Smart Element Location Strategies

The framework tries 6 different approaches to find elements:

*   Accessibility ID
    
*   Resource ID
    
*   Partial Text
    
*   Content Description
    
*   Class + Text
    
*   XPath Text
    

### 3\. Target Variation Generation

From "Login Button", the AI generates variations like:

*   "loginbutton" (no spaces)
    
*   "login\_button" (underscore)
    
*   "LoginButton" (camelCase)
    
*   "login", "button" (individual words)
    

Programming API
---------------

### Basic Usage

```
from ai_framework import AIAutomationFramework, create_android_config 
# Create configuration  config = create_android_config()  
# Initialize framework with auto-start  framework = AIAutomationFramework(config, auto_start_appium=True)  
# Start session (auto-starts Appium)  if framework.start_session():      
# Execute natural language commands      
  framework.execute_command("tap on Login button")      
  framework.execute_command("type 'user@test.com' in email field")      
  framework.execute_command("click Submit")      
# End session (auto-stops Appium if we started it)      framework.end_session()
```

### Batch Test Execution
```
commands = [
  "wait 2 seconds",
  "tap on Get Started",
  "type 'testuser@email.com' in email field",
  "tap on Continue button",
  "verify Welcome text appears"
]
result = framework.execute_test_script(commands)
print(f"Success rate: {result['success_rate']:.1f}%")
```

### Test Case Format

Create files with this simple format: .case.txt
```   
# Test Suite Name  
# Optional description lines  
@background  wait 2 seconds  launch app
 
@test Login Flow 
@smoke @critical  
tap on "Get Started"  
type "user@test.com" in email field  
type "password123" in password field  
tap on "Login" button  
verify "Dashboard" text appears  

@test Registration @smoke  
tap on "Sign Up"  
type "newuser@test.com" in email field  
tap on "Create Account"  
wait for "Verification" text
```

Command Line Interface
----------------------
```
# Run a specific test case  
python case_txt_runner.py --case-file cases/login.case.txt --platform android  
# Run with a custom app  python case_txt_runner.py --case-file tests/signup.case.txt --platform android --app-path /path/to/app.apk  
# Run on iOS  python case_txt_runner.py --case-file tests/onboarding.case.txt --platform ios
```


Advanced Features
-----------------

### Auto-Appium Server Management

The framework automatically handles the Appium server lifecycle.

### Environment Variables

```
# Override app paths  
export APP_ANDROID_APK="/path/to/MyTelkomsel.apk"  
export APP_IOS_IPA="/path/to/MyTelkomsel.ipa"
```

### Session Management

```
# Check if a session is active  
if framework.is_session_active():      
print("Session is running")  

# Restart a session if needed  
framework.restart_session()
```

Troubleshooting
---------------

### Common Issues & Solutions

*   **"Appium server not running"**: Check appium --version and install it with npm install -g appium.
    
*   **"No devices found"**: Use adb devices to check connected devices or emulator -avd YourAVDName to start an emulator.
    
*   **"Element not found"**: Try more descriptive names or add a wait command.
    
*   **"Session creation failed"**: Enable debug mode with logging.basicConfig(level=logging.DEBUG).
    

Benefits & Use Cases
--------------------

*   **For QA Teams**: Write tests without programming knowledge.
    
*   **For Developers**: Reduced test maintenance overhead with self-healing tests.
    
*   **For Business**: Faster time-to-market and reduced QA costs.
    

Future Roadmap
--------------

*   Web Browser Support
    
*   GPT Integration
    
*   Visual Testing
    
*   Cloud Device Support
    
*   Flutter/React Native Optimizations
    

Contributing
------------

*   Fork the repository.
    
*   Create a feature branch.
    
*   Add tests and commit your changes.
    
*   Push to the branch and create a Pull Request.
    

License
-------

This project is licensed under the MIT License - see the LICENSE file for details.

Support & Community
-------------------

*   **Issues**: Create GitHub issues for bugs and feature requests.
    
*   **Discussions**: Use GitHub Discussions for questions and ideas.
    
*   **Documentation**: Check the /docs folder for detailed guides.
    
*   **Examples**: See the /examples folder for sample implementations.
    

**Note**: This framework represents the future of mobile test automation - where natural language meets artificial intelligence to make testing accessible to everyone, regardless of technical background.