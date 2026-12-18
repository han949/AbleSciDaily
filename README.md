# AbleSciDaily · 科研通每日签到

Windows 本地工具。首次在专用 Edge 窗口登录，之后由任务计划程序在后台打开科研通首页。当天确认成功后，后续任务直接退出。

> 本项目与科研通无隶属关系。使用前请阅读[积分规则](https://www.ablesci.com/post/detail?id=NQKd7P)和[签到说明](https://www.ablesci.com/knowledge/detail?id=21)。平台禁止一人注册多号及多人协同获取、转移积分，违规可能导致清零或封号。仅在取得授权且符合平台规则时使用。工具不会处理验证码或绕过账号限制。

## 快速开始

需要 Windows、Microsoft Edge 和 Python 3.13。在项目目录打开 PowerShell，依次运行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\login.cmd
```

在弹出的窗口中完成登录和必要的验证，等待脚本检查当天状态。登录等待上限为 10 分钟。如页面提示失败，请先核对[积分历史](https://www.ablesci.com/my/point)。

```powershell
.\install.ps1
Get-ScheduledTaskInfo -TaskName "AbleSciDaily-$env:USERNAME"
Get-Content "$env:LOCALAPPDATA\AbleSciDaily\checkin.log" -Tail 5
```

安装会立即触发一次检查。之后每天按电脑本地时间 08:35、13:35、20:35 运行，需登录 Windows 并联网。错过触发时间后，系统会尝试补跑。移动项目目录前先移除旧任务。

## 使用和维护

运行 `.\.venv\Scripts\python.exe checkin.py --verify` 可跳过本地缓存，只读核对今日状态，不点击签到按钮。

- 重新登录请运行 `login.cmd`。脚本不接收密码参数。专用 Edge 目录包含敏感登录状态，请勿分享或上传。
- 默认配置位于 `%LOCALAPPDATA%\AbleSciDaily`。命名配置可用 `.\login.cmd sample`、`.\install.ps1 -Account sample` 和 `.\disable.cmd sample`。数据位于默认目录下的 `profiles\user-sample`，任务名追加 `-profile-sample`。配置名须以小写字母开头，只含小写字母、数字、下划线或短横线，最多 31 位。配置目录无法防止同一 Windows 用户访问彼此的登录状态。
- 当天已确认时直接退出。若点击后未确认，一小时内不会重复点击。脚本识别页面提示，也会在显示连续签到信息时核对首屏当日签到入账。网页改版、无积分奖励或记录翻页时可能无法确认。
- 退出码 0 表示已确认或当天已完成，1 表示检查失败，2 可能表示同一配置正在运行或参数错误。失败记录保存在本地，不发送通知。
- 停用默认任务请运行 `.\disable.cmd`。恢复和移除命令如下，移除任务会保留本地登录数据。

```powershell
Enable-ScheduledTask -TaskName "AbleSciDaily-$env:USERNAME"
Unregister-ScheduledTask -TaskName "AbleSciDaily-$env:USERNAME"
```

## 本地测试

```powershell
.\.venv\Scripts\python.exe test_checkin.py
```

测试使用模拟页面，覆盖签到、重复运行、未登录、未知页面和配置目录校验。真实网站行为可能变化。

[MIT License](LICENSE)
