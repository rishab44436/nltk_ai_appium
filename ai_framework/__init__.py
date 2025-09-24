"""
AI Appium Framework - Natural Language Mobile Testing

A framework that allows QA engineers to write mobile test automation
using plain English commands instead of complex code.

Example usage:
    from ai_framework import AIAutomationFramework, create_android_config

    capabilities = create_android_config(package='com.example.app')
    framework = AIAutomationFramework(capabilities)

    if framework.start_session():
        framework.execute_command("tap on login button")
        framework.execute_command("type 'username' in email field")
        framework.end_session()
"""
from nltk import WordNetLemmatizer
from nltk.corpus import stopwords
import nltk

def _ensure_nltk_data():
    resources = ['wordnet', 'omw-1.4', 'stopwords']
    for resource in resources:
        try:
            nltk.data.find(f'corpora/{resource}')
        except LookupError:
            nltk.download(resource, quiet=True)

_ensure_nltk_data()

# Import main classes that users need
from .framework import AIAutomationFramework
from .models import ActionType, ParsedCommand
from .utils import (
    create_android_config, 
    create_ios_config,
    create_config_for_platform,
    setup_nltk
)

# Make these available when someone imports the package
__all__ = [
    'AIAutomationFramework',  # Main framework class
    'ActionType',  # Enum of possible actions
    'ParsedCommand',  # Data structure for parsed commands
    'create_android_config',  # Helper to create Android config
    'create_ios_config',  # Helper to create iOS config  
    'create_config_for_platform',  # Helper to create platform-specific config
    'setup_nltk'  # Helper to setup language processing
]

# Package information
__version__ = '1.0.0'
__author__ = 'Rishab'
__description__ = 'AI-powered mobile test automation framework'
