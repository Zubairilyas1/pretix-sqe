"""
GitHub screenshots taken as the repository owner (logged in), including pages only the owner can see
(Settings -> Branches) and the job log views of the Actions runs.

A visible Chromium window opens on github.com/login; the owner logs in there (the script never sees the password;
the browser profile is kept in a temporary folder outside the repository). As soon as the login is detected the
script opens each page and saves a screenshot to figures/gh_*.png. Nothing is drawn on the images.

    python docs/sqe/final_report/capture/capture_github_loggedin.py <profile-dir>
"""
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[4]
FIG = REPO / "docs/sqe/final_report/figures"
URL = "https://github.com/Zubairilyas1/pretix-sqe"
GREEN_PR15, RED_PR35, FIX_RED, FIX_GREEN, DEPLOY = 46131379965, 46116193890, 46116198842, 46139643240, 46139613932
GATE1_JOB_PR35, GATE5_JOB_PR15 = 140890469140, 140947762504

PAGES = [  # (file, url, full page, step number to scroll to in a job log or None)
    ("gh_01_repository", f"{URL}", False, None),
    ("gh_02_pull_requests", f"{URL}/pulls?q=is%3Apr", False, None),
    ("gh_03_actions_runs", f"{URL}/actions/workflows/sqe_quality_gate.yml", False, None),
    ("gh_04_green_run_all_gates", f"{URL}/actions/runs/{GREEN_PR15}", True, None),
    ("gh_04b_gate5_merge_log", f"{URL}/actions/runs/{GREEN_PR15}/job/{GATE5_JOB_PR15}", False, 6),
    ("gh_05_pr15_checks", f"{URL}/pull/15", True, None),
    ("gh_06_blocked_pr35", f"{URL}/pull/35", True, None),
    ("gh_07_blocked_pr35_red_run", f"{URL}/actions/runs/{RED_PR35}", True, None),
    ("gh_07b_pr35_gate1_failing_tests", f"{URL}/actions/runs/{RED_PR35}/job/{GATE1_JOB_PR35}", False, 5),
    ("gh_08_fix_pr36", f"{URL}/pull/36", True, None),
    ("gh_09_fix_pr36_commits", f"{URL}/pull/36/commits", False, None),
    ("gh_10_issues", f"{URL}/issues?q=is%3Aissue", True, None),
    ("gh_11_issue_16_dz01", f"{URL}/issues/16", True, None),
    ("gh_12_issue_23_w07", f"{URL}/issues/23", True, None),
    ("gh_13_commits_zubair_branch", f"{URL}/commits/main", False, None),
    ("gh_14_workflow_file", f"{URL}/blob/main/.github/workflows/sqe_quality_gate.yml", False, None),
    ("gh_15_fix_run_failure", f"{URL}/actions/runs/{FIX_RED}", True, None),
    ("gh_15_fix_run_success", f"{URL}/actions/runs/{FIX_GREEN}", True, None),
    ("gh_16_deploy_run_main", f"{URL}/actions/runs/{DEPLOY}", True, None),
    ("gh_17_branch_protection", f"{URL}/settings/branches", False, None),
    ("gh_18_pr37_final", f"{URL}/pull/37", True, None),
]


def goto(page, url, tries=3):
    """The connection to GitHub is unstable: retry each page a few times."""
    for k in range(tries):
        try:
            page.goto(url, wait_until="load", timeout=90_000)
            return
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(10)


def logged_in(page):
    return page.evaluate("() => !!document.querySelector('meta[name=user-login]')"
                         " && document.querySelector('meta[name=user-login]').content !== ''")


def main(profile):
    FIG.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(profile, headless=False, viewport={"width": 1366, "height": 900},
                                                   locale="en-US")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            page.goto("https://github.com/login", timeout=90_000)
        except Exception as e:                    # slow network: the window stays open, the user can reload
            print("login page did not load yet:", e, flush=True)
        print("waiting for the login in the browser window ...", flush=True)
        for _ in range(600):                      # up to 10 minutes; GitHub sets the cookie logged_in=yes
            if any(c["name"] == "logged_in" and c["value"] == "yes" for c in ctx.cookies("https://github.com")):
                break
            time.sleep(1)
        else:
            raise SystemExit("no login within 10 minutes")
        page = ctx.new_page()
        goto(page, "https://github.com/")
        print("logged in as", page.evaluate("() => document.querySelector('meta[name=user-login]').content"), flush=True)
        for name, url, full, step in PAGES:
            try:
                goto(page, url)
                time.sleep(4)
                if step is not None:                  # job log: open the step and let GitHub scroll to its end
                    loc = page.locator(f"#step-{step}, [data-step-number='{step}'] summary, "
                                       f"check-step[data-number='{step}'] summary").first
                    try:
                        if loc.count():
                            loc.click(timeout=5000)
                    except Exception:
                        pass
                    time.sleep(5)
                    page.keyboard.press("End")
                    time.sleep(2)
                if name == "gh_17_branch_protection":
                    page.screenshot(path=str(FIG / f"{name}.png"), full_page=True)
                    edit = page.locator("a[href*='branch_protection_rules/']").first
                    if edit.count():
                        edit.click()
                        page.wait_for_load_state("load")
                        time.sleep(3)
                        page.screenshot(path=str(FIG / "gh_17b_branch_protection_rule.png"), full_page=True)
                        print("saved gh_17b_branch_protection_rule", flush=True)
                else:
                    page.screenshot(path=str(FIG / f"{name}.png"), full_page=full)
                print("saved", name, flush=True)
            except Exception as e:
                print("FAILED", name, e, flush=True)
        ctx.close()


if __name__ == "__main__":
    main(sys.argv[1])
