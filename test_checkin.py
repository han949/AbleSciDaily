from checkin import *
from tempfile import TemporaryDirectory

with TemporaryDirectory() as d, sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    page = b.new_page()
    page.route(
        HOME,
        lambda route: route.fulfill(
            content_type="text/html",
            body='<meta charset="utf-8"><button onclick="this.textContent=\'今日已签到\'">今日打卡签到</button>',
        ),
    )
    page.goto(HOME)
    assert check(page, Path(d)) == "签到成功"
    assert check(page, Path(d)) == "今日已签到"
    page.reload()
    assert "已尝试" in check(page, Path(d))
    page.set_content("<button>登录</button>")
    assert state(page)[0] == "login"
    page.set_content("<button>发布文献求助</button>")
    assert state(page)[0] == "unknown"
    print("5 checks passed")
    b.close()
    assert profile_root("default") == BASE
    assert profile_root("sample") != BASE
    for invalid in ["../outside", "D:", "", "a/b", "Upper"]:
        try:
            profile_root(invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid profile accepted")
    print("Profile checks passed")
