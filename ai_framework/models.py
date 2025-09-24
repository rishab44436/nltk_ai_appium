"""
Data models and types for AI Appium Framework
"""
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List


class ActionType(Enum):
    """All possible actions the framework can perform"""
    TAP = "tap"
    CLICK = "click"
    SWIPE = "swipe"
    TYPE = "type"
    WAIT = "wait"
    VERIFY = "verify"
    NAVIGATE = "navigate"
    SCROLL = "scroll"
    INSTALL_APP = "install_app"
    UNINSTALL_APP = "uninstall_app"
    REINSTALL_APP = "reinstall_app"


@dataclass
class ParsedCommand:
    """Container that holds information about a parsed command"""
    action: ActionType
    target: str
    value: Optional[str] = None
    direction: Optional[str] = None
    verification: Optional[str] = None
    confidence: float = 0.0
    extracted_entities: Optional[List[str]] = None
