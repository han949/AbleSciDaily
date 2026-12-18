import argparse, os, sys, re, time, msvcrt
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

BASE = Path(os.environ["LOCALAPPDATA"]) / "AbleSciDaily"
ROOT = BASE


def profile_root(name):
    if not re.fullmatch("[a-z][a-z0-9_-]{0,30}", name):
        raise ValueError("Invalid profile")
    return BASE if name == "default" else BASE / "profiles" / ("user-" + name)


HOME = "https://www.ablesci.com/"
DONE = re.compile(
    r"^(?:(?:今天|今日)?已(?:经)?(?:打卡签到|签到|打卡)|(?:打卡)?签到成功|打卡成功)(?:$|[\s，,！!。+（(])"
)
SIGN = re.compile(
    r"^[\s\ue000-\uf8ff]*(?:今日打卡签到|今日签到|打卡签到|立即签到|每日签到|点击签到)[\s\ue000-\uf8ff]*$"
)


def log(msg):
    with (ROOT / "checkin.log").open("a", encoding="utf8") as f:
        print(datetime.now().isoformat(timespec="seconds"), msg, file=f)
    if sys.stdout:
        print(msg)


def state(page):
    if urlsplit(page.url).netloc != "www.ablesci.com" or not page.url.startswith(HOME):
        return "unexpected", None
    if page.locator("input[type=password]:visible").count():
        return "login", None
    if page.get_by_text(DONE).filter(visible=True).count():
        return "done", None
    button = page.get_by_text(SIGN).filter(visible=True)
    if button.count() == 1 and button.is_enabled():
        return "ready", button
    if (
        page.get_by_text(
            re.compile(
                r"^(登录|登录账号|立即登录|微信登录|登录科研通|请登录|用户登录)$"
            )
        )
        .filter(visible=True)
        .count()
        or page.locator("input[type=password]:visible").count()
    ):
        return "login", None
    return "unknown", None


def credited(page):
    if not page.locator("#day-sign-notice:visible").count():
        return False
    page.goto(HOME + "my/point", wait_until="domcontentloaded")
    if page.url != HOME + "my/point":
        return False
    today = datetime.now().strftime("%Y-%m-%d")
    for row in page.locator("tr:visible").all_inner_texts():
        if re.search(today + r"\s+\d\d:\d\d:\d\d\s+\+\d+\s+签到\s*$", row):
            log(
                "积分流水 "
                + re.search(r"\d{4}-\d\d-\d\d\s+\d\d:\d\d:\d\d\s+\+\d+\s+签到", row)
                .group()
                .replace("\t", " ")
            )
            return True
    return False


def check(page, folder):
    day = datetime.now().strftime("%Y%m%d")
    attempt = folder / "attempt"
    status, button = state(page)
    if status == "ready":
        if (
            attempt.exists()
            and attempt.read_text() == day
            and time.time() - attempt.stat().st_mtime < 3600
        ):
            return "今日已尝试，结果未确认，请人工核对"
        button.click(trial=True, timeout=5000)
        attempt.write_text(day)
        button.click(timeout=5000)
        for _ in range(12):
            page.wait_for_timeout(500)
            if state(page)[0] == "done":
                return "签到成功"
        page.goto(HOME, wait_until="domcontentloaded")
        page.wait_for_timeout(2000)
        return (
            "签到成功"
            if state(page)[0] == "done" or credited(page)
            else "点击后未确认，请检查验证码或积分记录"
        )
    if status == "unknown" and credited(page):
        return "今日已签到"
    return {
        "done": "今日已签到",
        "login": "需要登录，请用对应配置运行 login.cmd",
        "unknown": "未识别签到状态，请检查首页或登录状态",
        "unexpected": "页面跳转，已停止",
    }[status]


def main(args):
    login = args.login
    day = datetime.now().strftime("%Y%m%d")
    success = ROOT / "success"
    if (
        not login
        and not args.verify
        and success.exists()
        and success.read_text() == day
    ):
        return 0
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            ROOT / "Edge",
            channel="msedge",
            chromium_sandbox=True,
            headless=not login,
            viewport={"width": 1440, "height": 950},
        )
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(
                HOME + "my/assist-my" if login else HOME,
                wait_until="domcontentloaded",
                timeout=45000,
            )
            if login:
                print("请在专用 Edge 窗口登录，登录后自动检查。")
                page.locator(
                    'a[href*="/my/message"]:visible, a[href$="/my/point"]:visible'
                ).first.wait_for(timeout=600000)
                page.goto(HOME, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            if args.verify:
                if state(page)[0] == "done" or credited(page):
                    log("只读复核通过，今日已签到")
                    return 0
                log("只读复核未确认今日签到")
                return 1
            result = check(page, ROOT)
            log(result)
            if result in ("签到成功", "今日已签到"):
                success.write_text(day)
                return 0
            return 1
        finally:
            ctx.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default="default")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--login", action="store_true")
    modes.add_argument(
        "--verify", action="store_true", help="Read today's status without clicking"
    )
    args = parser.parse_args()
    ROOT = profile_root(args.profile)
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            sys.exit(2)
        try:
            sys.exit(main(args))
        except Exception as exc:
            log("运行失败 " + type(exc).__name__)
            sys.exit(1)
