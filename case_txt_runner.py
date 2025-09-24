# case_txt_runner.py
import argparse
from pathlib import Path
from typing import List, Optional
from ai_framework.utils import get_app_path, create_config_for_platform

#Use your actual framework class
from ai_framework import AIAutomationFramework
from ai_framework.case_txt_loader import load_case_txt


def run_step(fw: AIAutomationFramework, text: str) -> bool:
    """
    Sends the plain-text step to the NLP framework.
    Uses AIAutomationFramework.execute_command(text).
    """
    if not hasattr(fw, "execute_command"):
        raise RuntimeError("AIAutomationFramework must expose execute_command(text)")

    result = fw.execute_command(text)  # can be a dict or an object

    # --- normalize result ---
    if isinstance(result, dict):
        ok = bool(result.get("success", False))
        err = result.get("error")
        msg = result.get("message")
    else:
        ok = bool(getattr(result, "success", False))
        err = getattr(result, "error", None)
        msg = getattr(result, "message", None)

    # Print a helpful line
    line = f"    {text} --> {'PASS' if ok else 'FAIL'}"
    if msg:
        line += f" | {msg}"
    print(line)

    if not ok and err:
        print(f"      Error: {err}")

    return ok


def should_run(test_tags: List[str], include_tags: List[str]) -> bool:
    if not include_tags:
        return True
    return any(t in include_tags for t in test_tags)


def run_suite(path: Path, include_tags: List[str], platform: str = "android") -> int:
    suite = load_case_txt(path)
    print(f"\n=== Suite: {suite.name} ({path.name}) ===")
    for d in suite.description:
        print(f"  {d}")

    # Create capabilities from JSON config
    caps = create_config_for_platform(
        platform, 
        appPackage="com.telkomsel.mytelkomsel",  # Override for MyTelkomsel
        appWaitActivity="*",
        appWaitForLaunch=False,
        appWaitDuration=60000,
        autoGrantPermissions=True,
        dontStopAppOnReset=True
    )

    # Remove hard-coded activity for splash screen tolerance
    caps.pop("appActivity", None)

    fw = AIAutomationFramework(desired_capabilities=caps, auto_start_appium=True)

    # Ensure a session exists before steps
    if not fw.start_session():
        print("Could not start Appium session.")
        return 1

    failures = 0
    for test in suite.tests:
        if not should_run(test.tags, include_tags):
            continue

        print(f"\n  Test: {test.name}  Tags: {', '.join(test.tags) if test.tags else '-'}")

        # Run background steps
        for st in suite.background:
            if not run_step(fw, st):
                failures += 1
                break
        else:
            # Run test steps
            for st in test.steps:
                if not run_step(fw, st):
                    failures += 1
                    break

    # Teardown
    try:
        fw.end_session()
    except Exception:
        pass

    print(f"\n=== Run complete. Failures: {failures} ===")
    return failures


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--case", required=True, help="Path to .case.txt file")
    p.add_argument("--tags", nargs="*", default=[], help="Only run tests with any of these tags")
    p.add_argument("--platform", choices=["android", "ios"], default="android", help="Platform to run tests on")
    args = p.parse_args(argv)

    return run_suite(Path(args.case).resolve(), args.tags, args.platform)


if __name__ == "__main__":
    raise SystemExit(main())
