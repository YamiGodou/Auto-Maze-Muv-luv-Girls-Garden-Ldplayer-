# MazePilot 0.10.2 · Maze Dive for Muv-Luv Girls Garden X

## [Download MazePilot 0.10.2 for Windows x64](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/download/v0.10.2/MazePilot-0.10.2-win64.zip)

[English](#english) · [Tiếng Việt](#tieng-viet) · [Privacy](#privacy) · [Quyền riêng tư](#quyen-rieng-tu) · [Changelog](CHANGELOG.md) · [Release & SHA-256](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/tag/v0.10.2)

<a id="english"></a>

**Data Collection is off by default.** MazePilot reads LDPlayer frames in memory to recognize the game. It saves screenshots only with your permission for one session. MazePilot never uploads images, logs or settings. You can use every automation feature with collection off.

MazePilot is a portable desktop app for LDPlayer 9 and the English EroLabs game. Recognition runs on the CPU with OpenCV, a digit classifier and Tesseract OCR. No paid API, AI account, GPU or separate Python installation is required. The game still needs internet access. Automation may violate the game’s rules.

## First run

1. Extract the **entire** `MazePilot-0.10.2-win64.zip` into a writable local folder. Open **MazePilot.exe** inside the extracted folder. Keep the other files beside it. If you used **Code → Download ZIP**, extract `downloads/MazePilot-0.10.2-win64.zip` inside the archive.
2. Click **EN** in the sidebar for English. The theme button cycles through Light, Dark and black Night mode.
3. In LDPlayer, choose **Tablet → 1920 × 1080 at 280 DPI** or **1280 × 720 at 240 DPI**. Enable **Local ADB**, save and restart the emulator.
4. Sign into the game, prepare your team and open **Quest → Maze Dive**. Keep the game in the foreground inside Android. MazePilot sends taps through local ADB, so you can still use your Windows mouse.
5. Open **Connection → Scan devices**. If necessary, browse to LDPlayer’s `adb.exe`. Select the correct emulator or enter its local address, for example `127.0.0.1:5555`. Click **Save settings**.
6. In **Dashboard**, choose an unlocked Area and **1 run**. For a preview, turn **Observe only** on and click **Start**. Check the resolution and proposed actions in **Logs**. Advance screens manually during this check.
7. Click **Stop**. Review **Strategy** and **Spend Ore** before turning off **Observe only**. Click **Start** and watch the first run. Set runs to **0** for continuous play.

> **Observe only** logs proposed actions without tapping or swiping. It starts **off** for new profiles and on every restart, even if you saved it on. If profile loading fails, it turns on for safety. With it off, **Start** lets MazePilot control the game and spend Ore according to your settings. Screenshot collection has its own switch.

**Press F10 while MazePilot has focus to stop all profiles.** Pause, Resume and Stop affect the selected profile. An input already sent can finish. The tray menu also has a stop-all command. Closing the window stops the sessions and exits.

![English dashboard in Night mode](docs/dashboard-en.png)

<a id="privacy"></a>

## Data Collection and privacy

**You control the files. The developer receives nothing automatically.** This optional feature helps you review missed SKIPs or recognition errors and prepare examples for possible future improvements. There is no automatic submission, cloud recognition or training on your PC.

| Setting | What happens on your PC |
| --- | --- |
| Off, including after a restart | LDPlayer frames are processed in RAM. No screenshot files are created, even on errors. Text logs and diagnostic scores can still be written locally. |
| On for one session | A confirmation is required for the selected profile. The app saves selected full LDPlayer frames as PNGs in `dataset/<profile>/` beside the executable. This also applies during Observe only. It does not record your Windows desktop or audio. |
| Export ZIP | After you stop, this creates a file at a location you choose. It includes matching PNGs from **all saved sessions of this profile** under category names. It excludes logs, settings, original file names and paths. It does not send the ZIP anywhere. |

1. Leave **Data Collection → Save samples for this session** off unless you want images. The switches below are preferences only. Turning on the main switch requires confirmation before Start. **Saving enabled** appears while permission is active. Turn it off anytime. Stopping or finishing the session clears permission. Saving settings or copying a profile never grants permission.
2. The default selection covers Boss Battle, unconfirmed SKIP and screens unrecognized for 8 seconds. **Other Maze screens** adds battles, routes, relics, events, results, quick SKIP results and Tune-up. Labels are estimates. Some unrecognized screens may be loading screens.
3. Near-duplicate filtering is enabled initially. New samples stop at the profile limit, **500 MiB** by default, adjustable from 1 to 5000 MiB. Existing files stay on disk. ZIPs use extra space. Saving full PNGs adds CPU and disk activity.
4. Use **Review images** to inspect or delete files. **Screenshots may expose your name, UID, chat, balances or notifications.** There is no automatic blurring. Delete sensitive images **before** export. Check the ZIP before sharing it yourself. Prefer a local folder outside cloud sync. Turning saving off or removing a profile does not delete earlier samples or ZIPs.
5. For a private bug report, you can just describe the screen, time and last action. Avoid posting your whole app folder, logs or unreviewed screenshots in public issues. Text logs may include a device ID or local path.

[Review the file and ZIP code](dataset.py) · [Session controls](app.py) · [Privacy tests](test_privacy.py)

![English privacy controls with saving off](docs/privacy-en.png)

## Smart Strategy and Overnight Mode

**Classic is the default.** Opening the Smart tab keeps your current strategy. Both modes share battle SKIP and Spend Ore settings.

1. Under **Connection**, select the LDPlayer device and enable **Reconnect and restore the game when possible**.
2. Open **Strategy → Smart Strategy**. Press **!** for help. Enable **Use Smart Strategy**. Smart ranks the current routes using estimated HP, progress and Ore. It reads three Relics and checks English choices for Acid, Wings, Big Fish and Barter. No paid API or additional AI model is needed.
3. For unattended runs, enable **Overnight Mode** and save. It temporarily uses the Safe goal. Turning it off restores the previous goal. **Use Classic for unrecognized Events** is optional and off by default. If enabled, it can choose the first option on a recognized Event even with recovery off. **This can cost HP, Ore or Relics.** Review this setting after upgrading.
4. Check Observe only, then supervise one live run with it off. Set **Runs** to **0** for continuous play. Keep Windows awake and LDPlayer running. **F10** stops all profiles.

![Overnight Mode in Smart Strategy](docs/overnight-en.png)

Smart blocks repeated taps and short screen loops. With recovery enabled, it checks unfamiliar notices for safe dismissal and waits for consistent frames. After 15 seconds without progress it monitors every 2 seconds, then every 5 seconds from the first minute. Overnight can keep reconnecting to the same ADB device. It can relaunch a previously identified game from the Android launcher.

After 5 seconds without progress, Smart can recheck 1–4 Event rows using their blue borders and a second OCR pass. Look for **OCR 2** in Logs. Unclear layouts may still stall.

**Smart decisions.** Smart chooses **Refuse** in Barter. On unfamiliar Events, recovery or Classic fallback looks for an exact Leave, Refuse or Decline label before considering the first option. Only Classic fallback permits that first option. Some purchase and exit labels are blocked. Check the session log for the fallback setting.

With recovery enabled, after 3 seconds without progress Smart can choose among readable Relics. After 5 seconds it can follow the highlighted SELECT tile if the route names are unreadable and the map and action button are confirmed. This route may differ from your preferred one.

**Leaving Support and Shop.** Smart checks the panel and both footer buttons on two frames. The log distinguishes Support selection, the Support list and the mid-run Shop. With recovery on, Smart may retry **Leave** once after at least four seconds if the same panel is still active. Smart never buys from this Shop. If the panel stays open, pause, tap **Leave** yourself and resume once the map is visible.

**Monitoring** can last indefinitely if an unknown prompt stays on screen. **Needs attention** means the session ended. Check Logs for the reason, such as an uncertain purchase or a different app. Do not assume uninterrupted play. The Smart summary in the session log includes waiting and pauses in elapsed time. [Test scope](docs/PROJECT_STATE.md#stable072).

## What's new in 0.10.2

Smart Classic fallback selects the top Event choice when the Event layout is confirmed but OCR misses its label. Barter and protected transactions remain blocked.

- Daily checks the limit label and counter separately. A stray line beside Today's Limit no longer prevents Disk from being remembered as sold out. Disabled buttons alone do not prove a zero limit. Daily memory lasts for this session.
- Classic and Smart save the highest confirmed Clear per profile and device. The first confirmed Clear with an older cache and each new record invalidate remembered LvMAX upgrades before Tune-up. Replays at or below the record, defeats and resumed runs keep the cache. Upgrades still expire after 24 hours.
- Extract into a new folder and copy config. Reset LvMAX cache also resets the record. After manual progression outside MazePilot, reset it to check upgrades immediately.


## What's new in 0.10

- Check for updates in the sidebar. At startup MazePilot checks GitHub for a stable release at most once per 24 hours. Notices wait until all profiles are idle. Choose Open GitHub, Later or Skip version. A manual check also shows skipped versions.
- Smart recovery rechecks moved Shop and Support controls after five seconds. It can retry a missed Next once after 15 seconds on the same unchanged panel. It never retries the Event choice.
- Offline Hybrid locates shifted Event Next buttons and checks the label with the existing classifier and OCR. Smart also recognizes more reward dialogs with a single Close button. Ambiguous prompts can still require your help.
- Upgrade manually from v0.9.1 or earlier. Extract to a new folder and copy your old config folder. Check the device, Ore preferences and Observe only before starting.

The public release check contacts api.github.com over HTTPS. GitHub sees normal connection metadata including your IP. No account, token, device ID, screenshots, settings or logs are sent. The app keeps the check time and skipped tag locally in `config/updates.json`. If offline, farming can continue. Only Open GitHub opens the official release page. Download and install manually.

## What's new in 0.9.1

- A resumed run finishes separately. Only runs started with Explore in this session count toward Runs and timed CSV history. Look for `Resumed Run` in Logs.
- After two matching readings of zero remaining purchases and inactive buttons, MazePilot skips that Daily tab until you stop. Restart the session after the game resets Daily limits. There is no periodic check. When everything is complete, MazePilot can go straight to Done and discard surplus Ore.
- Balanced and Performance also adapt the first wait after changing a Tune-up tab, section or route selection. No change to SKIP or purchase guards.
- The session log reports frames sent to Hybrid, calls by type, confirmations, rejections and average milliseconds per call. Multiple checks can occur in one frame. Confirmations are recognition results, not verified taps.
- The ZIP includes `config/icon.png`. Keep your custom PNG when upgrading. Replacing it changes the window and tray icons after restart. The EXE icon stays embedded.

## What's new in 0.9

- Offline Hybrid AI checks uncertain Event Next and Shop/Support Leave and Status labels. It requires an exact OCR match and existing screen checks. A prediction alone cannot trigger a tap.
- Balanced and Performance account for capture time after Route, Battle End and Search Results. The first wait can shrink by up to 25%. Eco, SKIP limits, purchases and Prepare locks remain unchanged.
- Smart recovery retries blank captions on eligible reward notices. Run statistics retry missing progress text and retain Unknown when reads disagree.
- Export run history to compare strategy, routes, relics and hybrid_buttons. Routes and Relics record attempted taps in order, including retries. Older CSV rows have blank new fields. No automatic changes to priorities or continuous farming.
- Extract to a new folder, copy config/ and back up logs/ before reusing history. Live LDPlayer validation pending.

## What's new in 0.8.1

- New Nanairo Narutaki icon. For the window, sidebar and tray, put a square PNG (recommended 512 × 512, maximum 4096 × 4096) at `config/icon.png` beside the app's other settings. Fully quit and reopen. Remove the PNG to reset. The EXE keeps its embedded icon. To change a Windows shortcut, open Properties → Shortcut → Change Icon and select an ICO file.
- Offline Hybrid AI checks shifted TURN text when normal checks fail on a bright SKIP button. Earlier checks after route selection and battle completion in Balanced and Performance. One extra OCR read for blank text in the Achievements dialog. Tune-up and continuous runs unchanged.
- Extract into a new folder and copy your previous `config/`. Live LDPlayer verification pending.

## What's new in 0.8

- Classic and Smart check consecutive unavailable Daily items together on the same tab. A changed batch needs a new confirmation. Purchases keep their priority and tabs with unconfirmed limits are checked next run.
- Offline Hybrid AI helps read RELIC OBTAINED and RELIC LOST. On an uncertain title, a small CPU classifier can request a second OCR pass. A prediction alone cannot trigger a tap. No setup, upload or paid API.
- Unknown run results include progress and defeat-check diagnostics in the log. Zero Ore alone does not prove defeat.
- Extract into a new folder and copy only config/ from the previous version. Back up logs separately. Live LDPlayer validation pending.

## What's new in 0.7.5

- **Spend Ore → Reset LvMAX cache** clears remembered upgrades for this profile. Stop before resetting. Reset after changing game accounts on the same device or after a game update. Both strategies skip confirmed LvMAX items for up to 24 hours. This file excludes Daily, locked tabs and unaffordable items. Check your priority list and extra purchases before running.
- **Run history** shows estimated Clear and Defeat rates among classified completed runs in the latest 200 records. Unknown includes older rows and uncertain results. The CSV gains a result column on the next save. Keep a backup of logs if moving to a new folder. Close spreadsheets before running.
- Data Collection warns at 80% and 95% of the profile limit and stops saving at the cap. Performance checks for the first SKIP more frequently during the initial battle window. Collection remains optional and local.

## Strategy and Ore · Classic

After entering a route, finishing a battle, selecting a Relic, advancing results or tapping Done, Classic waits for a screen change. Repeat taps require matching frames and a delay of at least 5 then 12 seconds. Classic sends an Event choice once. With recovery enabled, it can recheck a missed Event layout after 5 seconds and still chooses the first row. This may cost resources. A frozen screen can still trigger the 100-second timeout.

- **Start Area** accepts positive whole numbers and keeps your current team. Choose an unlocked Area. MazePilot reads each lobby digit separately and stops if the search repeatedly fails. The app checks both edges of the selected row, uses shorter swipes near the target and verifies the Area before Explore. If **Achievements Unlocked** appears, the app verifies the heading and **Close** button before tapping. Wins and losses count once Maze Dive reappears. Drag rows to reorder priorities, then save.
- Routes default to **Unknown → Event → Risky Battle → Battle → Shop**. Boss takes priority when present. Rest and Help come last. The app chooses the first event option, skips the mid-run Shop and keeps your team.
- **Result overlays** can appear after Event or Unknown. MazePilot checks the close control, dim background, title and card frames. It can handle a gain, a loss or both without knowing the icons. It taps outside once. With **Reconnect and restore the game when possible** on, it can try × once after three seconds if the same overlay is still visible.
- **Next** requires an active button on a matching result panel. If the map appears directly after a popup, MazePilot resumes route selection. If it stops, check the last Event or Relic entry in Logs before intervening. A new or ambiguous layout may still require manual input.
- **Prepare** is sent once per attempt. Keep **Reconnect and restore the game when possible** enabled for Auto recovery. If MazePilot recognizes **Select auto-formation type**, it taps outside once without selecting a formation, then checks the Area and visible team details. It can compare the full set of slots only when a previous Explore screen is available in that session.
- If the lobby or an unreadable preparation screen persists for 15 seconds before Explore, MazePilot may try **Home → Quest → Maze Dive** once when the in-game Home button is visible. This does not consume a run. If the screen cannot be verified, the app stops. Check the team, Memories and Area before restarting.
- Relics default to **Tatsumiya Ore → Speed → ATK**. Override deals damage based on ATK, so it no longer receives ATK priority. If no preference matches, the app chooses randomly.
- **Skip battles when available** looks for TURN and a lit SKIP in two consecutive frames. During bright battle effects, the app checks the white lettering of TURN separately. It can retry up to twice per battle, including bosses, at least 1.5 seconds apart. If the button is unavailable, the game continues normally.
- **Spend Ore** uses MAX. The initial list is Mining / Technical Report followed by Type Gear / Physical / Sensor. Choose a group (Daily, Type Gear, Mining or Artifacts), a tab if present and an item, then click Add. All 44 items share one draggable priority list. Daily → Disk → Update Disc and Daily → Unit → Update Unit are available when unlocked. Extra purchases outside your list are off by default.
- The app skips locked and LvMAX items. If the tab, balance or action is unclear, it waits. Two successive frames must agree on the Ore balance before a Tune-up action. After a purchase the balance must also decrease. Check **Logs** if Tune-up stops.
- **Turning off auto-buy can lose the entire Ore balance.** When leaving Tune-up with Done, the app can confirm the specific leftover Ore warning. Leftovers do not carry over. The priority list does not guarantee spending every last Ore.

![English Spend Ore priorities](docs/tune-up.png)

## Performance and statistics

| Dashboard mode | Active | Waiting | Longer battles |
| --- | ---: | ---: | ---: |
| Eco | 0.85 s | 1.50 s | 2.20 s |
| Balanced (default) | 0.30 s | 0.65 s | 1.25 s |
| Performance | 0.10 s | 0.36 s | 0.75 s |

These are base waits. The app checks more often near transitions and slows down on long loading screens. ADB, recognition and game animations add time. Performance uses more CPU. All modes check two consistent frames before planned taps.

### Run history and Ore per minute

Open **Logs → Run history** for the latest 200 runs of the selected profile. **Export CSV** copies its entire local history. A new installation starts with an empty history. MazePilot keeps summary rows in `logs/runs.csv` or `logs/player-…/runs.csv` even with Data Collection off. No images, device IDs or account names are added to these rows. Nothing is uploaded.

- **Ore/min** uses the first stable Ore balance at Tune-up before buying. Divide the total Ore by the total minutes for the same measured runs. Time runs from Explore to the Maze Dive lobby, including pauses. The dashboard session clock excludes pauses.
- **Measured runs** shows how many recorded runs contributed. A verified zero counts. A dash or blank CSV field means missing data. Stopped or failed runs stay in history but do not affect the rate. Observe only and sessions joined mid-run have no timed row until the app sends Explore.
- **Completed** means the app returned to the lobby. It does not establish a Clear. **Wait** includes transitions and balance checks. **Recovery** counts attempts. **First buy** measures seconds from the first stable balance to the first purchase tap.
- **Estimated SKIP** counts resolved battles with results within 8 seconds of the last SKIP tap. Fast natural wins can count. **Long waits** counts unrecognized periods of at least 8 seconds.

## Profiles, upgrades and troubleshooting

- Use **+** to copy saved preferences. Assign each profile a different LDPlayer device in **Connection**. Start each separately. **Minimize to tray** keeps sessions running. Click the tray icon to restore the window.
- Close the old version and extract v0.10.2 into a **new** folder. From v0.3 through v0.10, copy only `config/` beside the new executable. From v0.2, copy `%LOCALAPPDATA%\MazePilot\settings.json` into `config/`. Back up existing settings before replacing them. Check ADB, the device and Ore priorities again.
- `config/` contains profiles and display preferences. `logs/` contains local session and error logs. **Logs → Diagnostics** opens `screenshots/` for `last-error.json` when available. Older versions may have left a `last-error.png` in their own folder. v0.6 no longer creates this file.
- For **Area 70**, try one run in Observe only. Check that the log shows target 70 and read 70 in Maze Dive and Quest Preparation. In Select Area the logged number is the first visible row. A question mark means the reading was uncertain. If the search stops, check the unlocked Areas and keep the log for diagnosis.
- Do not change resolution during a run. If recovery is enabled, the app can retry ADB and reopen the game from a recognized Android launcher. It does not enter passwords. If startup fails, run `MazePilot.exe --check` from the extracted folder and read `check.txt`.
- Areas above 200 were simulated. Recovery was tested by replaying images with simulated input. This unsigned build was tested with recorded 720p frames, scaled 1080p frames, native 1080p captures including Achievements Unlocked and RELIC OBTAINED, and simulated ADB. Live LDPlayer at 280 DPI, Windows tray behavior and simultaneous real emulators still need verification. Rare events, defeat screens, different Areas and game updates can affect recognition.

**For contributors** · Start with [project status and documentation](docs/PROJECT_STATE.md) (Vietnamese). The index separates current behavior, in-game evidence and proposed farming rules. Codex instructions live in `AGENTS.md` at the repository root.

[Build from source](#build) · [Previous release](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/tag/v0.6)

<a id="build"></a>

## Build from source

Use 64-bit Python 3.12. The build script downloads the English OCR data and verifies its SHA-256 digest.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --ocr-only
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

To build the Windows ZIP, install Zig 0.13.0 on PATH or set `ZIG` to `zig.exe`. Run `python build.py` to produce `dist/MazePilot-0.10.2-win64.zip`. Move an existing `dist/MazePilot` directory before rebuilding. See [NOTICE.txt](NOTICE.txt), [LGPL-3](LGPL-3) and [GPL-3](GPL-3) for bundled components.

The optional replay suites use local 1280 × 720 frames named `720_<time in tenths of a second>.png` under `MAZE_FRAMES`. They skip when the directory is unset. The repository does not include gameplay footage or user profiles. This independent project takes inspiration from [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights) and [MaaFramework](https://github.com/MaaXYZ/MaaFramework). Neither is required.

---

<a id="tieng-viet"></a>

# MazePilot 0.10.2 · Tự động chạy Maze Dive

## [Tải MazePilot 0.10.2 cho Windows 64-bit](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/download/v0.10.2/MazePilot-0.10.2-win64.zip)

[Hướng dẫn tiếng Anh](#english) · [Thay đổi phiên bản](CHANGELOG.md) · [Bản phát hành và mã SHA-256](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/tag/v0.10.2) · [Nâng cấp](#chuyen)

**Lưu ảnh mẫu mặc định tắt.** MazePilot đọc hình ảnh LDPlayer trong RAM để nhận diện game. App chỉ lưu ảnh khi bạn đồng ý cho một phiên. MazePilot không tự gửi ảnh, nhật ký hay cấu hình cho tác giả. Bạn dùng được đầy đủ chức năng tự động khi tắt tính năng này.

Đây là ứng dụng desktop portable cho LDPlayer 9 và game EroLabs giao diện tiếng Anh. App nhận diện trên CPU bằng OpenCV, bộ phân loại chữ số và Tesseract OCR. Bạn không cần tài khoản AI, API trả phí, GPU riêng hay cài thêm Python. Game vẫn cần Internet.

Tải và giải nén toàn bộ **MazePilot-0.10.2-win64.zip**, mở **MazePilot.exe**. Nếu đã tải cả repo bằng **Code → Download ZIP**, hãy giải nén tiếp `downloads/MazePilot-0.10.2-win64.zip` bên trong. Bấm **VI** để chuyển về tiếng Việt. Nút chủ đề chuyển lần lượt giữa giao diện sáng, tối và đen.

## Bắt đầu với một tài khoản

1. Giải nén **toàn bộ** ZIP vào thư mục có quyền ghi, ví dụ `D:\Games\MazePilot`. Giữ các thư mục và tệp bên cạnh `MazePilot.exe`.
2. Trong LDPlayer 9, chọn **Tablet → 1920 × 1080, DPI 280**. App cũng hỗ trợ **1280 × 720, DPI 240**. Bật kết nối ADB cục bộ (Local ADB), lưu và khởi động lại giả lập.
3. Đăng nhập game EroLabs, dùng giao diện tiếng Anh, chuẩn bị đội hình rồi mở **Quest → Maze Dive**. Giữ game ở phía trước bên trong Android. Bạn vẫn dùng được chuột Windows khi app chạy.
4. Mở **MazePilot.exe → Kết nối → Quét thiết bị**. Nếu app chưa tìm được ADB, bấm **Chọn tệp** và chọn `adb.exe` trong thư mục cài LDPlayer. Chọn mã máy hoặc nhập địa chỉ cục bộ phù hợp, ví dụ `127.0.0.1:5555`, rồi **Lưu thiết lập**.
5. Ở **Nhiệm vụ**, bật **Chỉ quan sát** và bấm **Bắt đầu**. Kiểm tra độ phân giải hiện trên thẻ Maze Dive và xem **Nhật ký**. Ở sảnh Maze, nếu nhận ra đúng Area, app dự kiến vào Prepare. Nếu khác hoặc chưa đọc được, app dự kiến mở danh sách Area. Ở chế độ này bạn tự bấm để chuyển các màn hình cần kiểm tra.
6. Bấm **Dừng**. Kiểm tra **Chiến thuật** và **Tiêu Ore**, chọn Area đã mở khóa, đặt **1 lượt**, tắt **Chỉ quan sát** rồi **Bắt đầu**. Theo dõi lượt đầu.

> **Chỉ quan sát** ghi thao tác dự kiến vào Nhật ký và không chạm hay vuốt trong game. Chế độ này mặc định **tắt** khi tạo hồ sơ và mỗi lần mở lại app, kể cả khi bạn đã lưu ở trạng thái bật. Nếu tải hồ sơ gặp lỗi, app sẽ bật Chỉ quan sát để phòng thao tác nhầm. Khi chế độ này tắt, bấm **Bắt đầu** sẽ cho phép app điều khiển game và tiêu Ore theo thiết lập. Tính năng lưu ảnh mẫu có công tắc riêng.

> **Nhấn F10 khi cửa sổ MazePilot đang được chọn để dừng tất cả hồ sơ.** Nút Dừng, Tạm dừng và Tiếp tục chỉ tác động lên hồ sơ đang chọn. Lệnh chạm đã gửi có thể vẫn hoàn tất. App tự tiêu Ore và có thể bỏ Ore dư theo cấu hình. Tự động hóa có thể vi phạm quy định game.

![Giao diện Nhiệm vụ bằng tiếng Việt](docs/dashboard.png)

<a id="quyen-rieng-tu"></a>

## Ảnh mẫu (Data Collection) và quyền riêng tư

**Bạn quyết định có lưu và chia sẻ ảnh hay không.** Tính năng này giúp bạn xem lại các lần app bỏ lỡ SKIP hoặc đọc sai màn hình. Bạn có thể chủ động chọn ảnh để góp ý cải thiện nhận diện sau này. App không tự gửi dữ liệu, không dùng dịch vụ nhận diện đám mây và không tự huấn luyện AI trên máy của bạn.

| Trạng thái | Điều xảy ra trên máy bạn |
| --- | --- |
| Tắt, kể cả khi mở lại app | Khung hình LDPlayer được xử lý trong RAM. App không ghi ảnh xuống đĩa kể cả khi lỗi. Nhật ký chữ và điểm nhận diện vẫn có thể được lưu cục bộ. |
| Bật cho một phiên | Sau khi bạn xác nhận, app lưu các ảnh toàn màn hình LDPlayer đã chọn dưới dạng PNG tại `dataset/<mã hồ sơ>/` bên cạnh MazePilot.exe. Chế độ Chỉ quan sát cũng có thể lưu ảnh nếu đã được cho phép. App không chụp màn hình desktop Windows hay ghi âm. |
| Xuất ZIP | Sau khi dừng, app tạo tệp ở nơi bạn chọn. ZIP chỉ chứa các PNG hợp lệ theo nhóm của **mọi phiên đã lưu trong hồ sơ đang chọn**. App loại nhật ký, cấu hình, tên tệp gốc và đường dẫn máy. Xuất ZIP không gửi tệp đi đâu cả. |

1. Trong **Ảnh mẫu**, giữ **Lưu ảnh mẫu cho phiên này** ở trạng thái tắt nếu bạn không muốn lưu. Các công tắc bên dưới chỉ quy định loại ảnh. Muốn ghi ảnh, hãy bật công tắc chính và xác nhận trước khi bấm Bắt đầu. Khi có quyền lưu, app hiển thị **Lưu ảnh đang bật**. Bạn có thể tắt bất cứ lúc nào. Khi dừng hoặc hoàn tất phiên, quyền này tự hết. Lưu cấu hình hay sao chép hồ sơ không bật quyền lưu.
2. Mặc định app chọn Boss Battle, SKIP chưa xác nhận và màn hình chưa nhận diện sau 8 giây. **Các màn Maze khác** bổ sung trận thường, đường đi, Relic, Event, kết quả, kết quả nhanh sau SKIP và Tune-up. App có thể phân loại nhầm, kể cả khi game đang tải.
3. App mặc định bỏ qua ảnh gần trùng và dừng lưu khi chạm giới hạn **500 MiB mỗi hồ sơ**. Bạn có thể chỉnh từ 1 đến 5000 MiB. File ZIP dùng thêm dung lượng. Lưu PNG toàn màn hình tốn thêm CPU và ghi đĩa.
4. Bấm **Xem ảnh** để kiểm tra và xóa ảnh. **Ảnh có thể chứa tên, UID, chat, số dư hoặc thông báo.** App không tự che những phần này. Hãy xóa ảnh nhạy cảm trước khi xuất và kiểm tra lại ZIP trước khi tự chia sẻ. Nên dùng thư mục cục bộ ngoài vùng đồng bộ đám mây. Tắt lưu ảnh hoặc gỡ hồ sơ vẫn giữ các ảnh và ZIP đã tạo.
5. Khi báo lỗi, bạn có thể chỉ mô tả màn hình, thời điểm và thao tác cuối. Nhật ký có thể chứa mã thiết bị hoặc đường dẫn trên máy. Tránh đăng cả thư mục app, nhật ký hoặc ảnh chưa kiểm tra lên GitHub công khai.

[Mã lưu ảnh và xuất ZIP](dataset.py) · [Điều khiển phiên](app.py) · [Kiểm thử quyền riêng tư](test_privacy.py)

![Trang Ảnh mẫu với chế độ lưu đang tắt](docs/privacy-vi.png)

## Chiến thuật thông minh và treo máy qua đêm

**Mặc định dùng chiến thuật cũ.** Chỉ mở tab Thông minh sẽ giữ nguyên chế độ đang dùng. Hai chế độ dùng chung SKIP và Tiêu Ore.

1. Vào **Kết nối**, chọn đúng thiết bị LDPlayer và bật **Thử kết nối lại và khôi phục game khi có thể**.
2. Vào **Chiến thuật → Chiến thuật thông minh**, bấm **!** để xem hướng dẫn và bật **Dùng chiến thuật thông minh**. App xét HP ước tính, tiến độ và Ore ở cột đang chọn, đọc ba thẻ Relic và nhận diện lựa chọn tiếng Anh trong Acid, Wings, Big Fish và Barter. Không cần API trả phí hay thêm mô hình AI.
3. Bật **Treo máy qua đêm** và lưu. App tạm dùng mục tiêu An toàn. Tắt để trở về mục tiêu đã chọn. **Dùng lựa chọn cũ khi chưa nhận ra Event** mặc định tắt. Nếu bật, app có thể chọn hàng đầu ở Event đã nhận diện, kể cả khi tắt khôi phục. **Bạn có thể mất HP, Ore hoặc Relic.** Hãy kiểm tra lại tùy chọn này khi nâng cấp.
4. Kiểm tra ở chế độ Chỉ quan sát rồi tắt chế độ này và theo dõi một lượt chạy thật. Đặt **Số lượt** bằng **0** để chạy liên tục. Giữ Windows không ngủ và LDPlayer hoạt động. **F10** dừng tất cả hồ sơ.

![Treo máy qua đêm trong Chiến thuật thông minh](docs/overnight-vi.png)

Smart khóa thao tác lặp và vòng lặp ngắn giữa các màn. Khi bật khôi phục, app thử đóng thông báo đủ dấu hiệu an toàn và kiểm tra lại qua hai khung hình. Sau 15 giây chưa tiến triển, app theo dõi mỗi 2 giây, từ giây 60 mỗi 5 giây. Chế độ qua đêm có thể tiếp tục thử nối lại đúng thiết bị ADB và mở lại game đã nhận diện nếu bị văng ra màn hình Android.

Sau 5 giây chưa tiến triển, Smart có thể kiểm tra lại 1–4 hàng Event bằng viền xanh và cách đọc chữ thứ hai. Tìm **OCR 2** trong Nhật ký. Bố cục chưa rõ vẫn có thể kẹt.

**Cách Smart chọn.** Trong Barter, Smart chọn **Refuse**. Ở Event lạ, khi bật khôi phục hoặc dự phòng Classic, app ưu tiên nhãn khớp chính xác Leave, Refuse hoặc Decline. Chỉ khi bật dự phòng Classic, app mới có thể dùng hàng đầu nếu thiếu các nhãn trên. App chặn một số nhãn mua và thoát lượt. Nhật ký phiên ghi trạng thái dự phòng.

Khi bật khôi phục, sau 3 giây chưa tiến triển, Smart có thể chọn trong số thẻ Relic đọc được. Sau 5 giây, nếu không đọc được tên Route nhưng xác nhận được bản đồ, ô SELECT và nút vào đang sáng, app có thể đi theo ô đang chọn. Đường này có thể khác ưu tiên của bạn.

**Rời Support và Shop.** Smart kiểm tra bố cục và hai nút phía dưới trên hai khung hình. Nhật ký phân biệt màn chọn hỗ trợ, danh sách hỗ trợ và Shop giữa lượt. Khi bật khôi phục, Smart có thể thử lại **Leave** một lần sau ít nhất 4 giây nếu vẫn thấy đúng bảng đang hoạt động. Smart không mua trong Shop này. Nếu bảng vẫn mở, hãy tạm dừng, bấm **Leave** thủ công và tiếp tục khi đã thấy bản đồ.

**Đang theo dõi** có thể kéo dài nếu hộp thoại lạ đứng yên. **Cần kiểm tra** nghĩa là phiên đã dừng. Xem Nhật ký để biết nguyên nhân, ví dụ chưa xác nhận được giao dịch hoặc ứng dụng đã thay đổi. Chưa có bảo đảm chạy xuyên đêm. Dòng tổng kết Smart cuối nhật ký phiên tính cả thời gian chờ và tạm dừng. [Phạm vi thử](docs/PROJECT_STATE.md#stable072).

## Điểm mới trong 0.10.2

Smart Classic fallback chọn lựa chọn đầu khi đã xác nhận bố cục Event nhưng OCR bỏ sót nhãn. Barter và giao dịch được bảo vệ tiếp tục bị chặn.

- Daily đọc riêng nhãn và số lượt còn lại. Vạch thừa cạnh Today's Limit không còn khiến app bỏ sót Disk đã hết lượt. Nút tối chưa đủ để kết luận hết lượt. App chỉ nhớ Daily trong phiên.
- Classic và Smart lưu Area Clear cao nhất theo hồ sơ và thiết bị. Lần Clear đầu khi dùng cache cũ và mỗi lần phá kỷ lục sẽ xóa nhớ LvMAX trước Tune-up. Farm lại cùng tầng hoặc thấp hơn, Defeat và lượt tiếp quản giữa chừng giữ nguyên cache. Từng món vẫn hết hạn sau 24 giờ.
- Giải nén vào thư mục mới rồi sao chép config. Xóa nhớ LvMAX cũng xóa kỷ lục. Nếu tự vượt tầng bên ngoài MazePilot, dùng nút này để kiểm tra nâng cấp ngay.

## Điểm mới trong 0.10

- Chọn Kiểm tra cập nhật ở thanh bên. Khi mở app, MazePilot kiểm tra bản chính thức trên GitHub tối đa một lần mỗi 24 giờ. Thông báo đợi tất cả hồ sơ ngừng chạy. Chọn Mở GitHub, Để sau hoặc Bỏ qua bản này. Kiểm tra thủ công vẫn thấy bản đã bỏ qua.
- Smart tìm lại nút bị dịch chuyển trong Shop và Support sau 5 giây. Nếu vẫn thấy đúng màn hình và nút Next sáng rõ ở cùng vị trí, app có thể thử lại một lần sau 15 giây. Không bấm lại lựa chọn Event.
- Hybrid Offline tìm nút Next bị lệch trong Event rồi kiểm tra nhãn bằng bộ phân loại hiện có và OCR. Smart nhận thêm bố cục thông báo thưởng có một nút Close. Màn hình chưa rõ vẫn có thể cần bạn xử lý.
- Từ v0.9.1 trở về trước, tải thủ công, giải nén vào thư mục mới rồi chép thư mục config cũ sang. Kiểm tra thiết bị, Tiêu Ore và Chỉ quan sát trước khi chạy.

App đọc bản phát hành công khai từ api.github.com qua HTTPS. GitHub thấy thông tin kết nối như địa chỉ IP. App không gửi tài khoản, token, mã thiết bị, ảnh, cấu hình hay nhật ký. Thời điểm kiểm tra và phiên bản bỏ qua nằm trong `config/updates.json`. Nếu GitHub không phản hồi, app vẫn farm. Chỉ khi chọn Mở GitHub, trình duyệt mới mở trang phát hành chính chủ để bạn tự tải và cài.

## Điểm mới trong 0.9.1

- Lượt chơi dở được ghi riêng trong Nhật ký bằng `Resumed Run`. Chỉ lượt app bấm Explore trong phiên mới tính vào Số lượt và lịch sử CSV đo thời gian.
- Khi hai khung hình cùng xác nhận hạn mức còn 0 và các nút mua đều bị vô hiệu hóa, app bỏ qua tab Daily đó đến khi dừng. Sau khi game làm mới Daily, dừng rồi bắt đầu lại để kiểm tra. Không quét lại định kỳ. Khi hết mục mua, app có thể bấm Done ngay và bỏ Ore dư.
- Balanced và Performance điều chỉnh thời gian chờ sau khi chuyển tab, nhóm Tune-up hoặc chọn Route. Giữ các điều kiện bảo vệ khi SKIP và mua hàng.
- Cuối phiên, nhật ký thống kê số khung hình cần Hybrid, số lần gọi theo loại, số lần xác nhận, từ chối và thời gian trung bình mỗi lần gọi (ms). Một khung có thể cần nhiều lần kiểm tra. Số lần xác nhận không đo độ chính xác thao tác.
- ZIP có sẵn `config/icon.png`. Khi nâng cấp, giữ lại PNG riêng của bạn. Thay ảnh rồi mở lại app để đổi icon cửa sổ và khay hệ thống. Icon EXE vẫn được nhúng khi đóng gói.

## Điểm mới trong 0.9

- Hybrid AI Offline kiểm tra lại Next trong Event và Leave, Status trong Shop/Support khi nhận diện chưa chắc chắn. Cần OCR khớp chính xác và đủ dấu hiệu màn hình. Dự đoán riêng lẻ không thể kích hoạt thao tác.
- Balanced và Performance tính đến thời gian chụp ảnh sau khi chọn Route, kết thúc trận và qua Search Results. Giảm tối đa 25% khoảng chờ đầu tiên. Giữ Eco, giới hạn SKIP, thao tác mua và khóa Prepare.
- Smart đọc lại nhãn trống trên thông báo thưởng đủ điều kiện. Thống kê đọc lại tiến độ bị thiếu và giữ Chưa rõ khi kết quả mâu thuẫn.
- Xuất lịch sử để so sánh strategy, routes, relics và hybrid_buttons. Route và nhóm Relic ghi theo thứ tự bấm, gồm cả lần thử lại. Các dòng CSV cũ để trống trường mới. Giữ nguyên ưu tiên và farm liên tục.
- Giải nén vào thư mục mới, chép config/ và sao lưu logs/ trước khi dùng lại lịch sử. Chưa kiểm thử trực tiếp trên LDPlayer.

## Điểm mới trong 0.8.1

- Biểu tượng mới Nanairo Narutaki. Muốn đổi icon cửa sổ, thanh bên và khay hệ thống, lưu PNG vuông (nên dùng 512 × 512, tối đa 4096 × 4096) thành `config/icon.png`. Thoát hẳn app rồi mở lại. Xóa PNG để khôi phục mặc định. EXE giữ icon nhúng. Để đổi icon lối tắt Windows, vào Properties → Shortcut → Change Icon và chọn tệp ICO.
- Hybrid AI Offline kiểm tra chữ TURN bị lệch khi nút SKIP sáng và cách đọc thường thất bại. Balanced và Performance kiểm tra sớm hơn sau khi chọn đường và kết thúc trận. Đọc lại một lần nếu OCR trả về chữ trống trên bảng Achievements. Giữ nguyên Tune-up và farm liên tục.
- Giải nén vào thư mục mới và chép `config/` từ bản đang dùng. Chưa kiểm thử trực tiếp trên LDPlayer.

## Điểm mới trong 0.8

- Classic và Smart kiểm tra chung các món Daily liên tiếp chưa mua được trên cùng tab. Khi nhóm thay đổi, app xác nhận lại. Giữ thứ tự mua và kiểm tra lại tab chưa xác nhận hết hạn mức ở lượt kế tiếp.
- Hybrid AI Offline hỗ trợ đọc RELIC OBTAINED và RELIC LOST. Khi tiêu đề chưa rõ, mô hình nhỏ chạy trên CPU có thể yêu cầu OCR đọc lại. App không bấm chỉ dựa vào dự đoán. Không cần thiết lập, tải ảnh lên hay trả phí API.
- Với kết quả chưa rõ, nhật ký bổ sung tiến độ và trạng thái kiểm tra Defeat. Riêng số dư 0 Ore chưa đủ kết luận thua.
- Giải nén vào thư mục mới và sao chép riêng config/ từ bản cũ. Sao lưu logs riêng. Chưa kiểm thử trực tiếp trên LDPlayer.

## Điểm mới trong 0.7.5

- **Tiêu Ore → Xóa nhớ LvMAX** xóa bộ nhớ của hồ sơ đang chọn. Dừng trước khi xóa. Nên xóa khi đổi tài khoản trên cùng thiết bị hoặc khi game cập nhật. Cả hai chiến thuật bỏ qua món đã xác nhận LvMAX tối đa 24 giờ. Tệp này không lưu Daily, tab khóa hay món thiếu Ore. Kiểm tra thứ tự ưu tiên và quyền mua ngoài danh sách.
- **Lịch sử lượt** hiển thị tỷ lệ Clear và Defeat ước tính trên các lượt hoàn tất phân loại được trong 200 bản ghi gần nhất. Các dòng cũ hoặc thiếu bằng chứng hiện Chưa rõ. CSV được thêm cột result trong lần lưu kế. Sao lưu logs nếu chuyển thư mục. Đóng bảng tính trước khi chạy.
- Ảnh mẫu cảnh báo khi đạt 80% và 95% hạn mức hồ sơ và ngừng lưu khi đầy. Performance kiểm tra nút SKIP đầu tiên thường xuyên hơn lúc mới vào trận. Lưu ảnh vẫn là tùy chọn cục bộ.

## Chiến thuật và tiêu Ore · Chế độ cũ

Sau khi vào Route, kết thúc trận, chọn Relic, chuyển qua kết quả hoặc bấm Done, Classic chờ chuyển màn. Mỗi lần thử lại cần khung hình khớp và khoảng nghỉ tối thiểu lần lượt 5 rồi 12 giây. Classic chỉ gửi lựa chọn Event một lần. Khi bật khôi phục, sau 5 giây app có thể đọc lại bảng Event bị bỏ sót và vẫn chọn hàng đầu. Lựa chọn này có thể tốn tài nguyên. Màn hình đứng yên vẫn có thể khiến app dừng sau 100 giây không tiến triển.

- **Area bắt đầu** nhận số nguyên dương. Chọn Area đã mở khóa. App đọc từng chữ số ở sảnh và dừng khi tìm lại nhiều lần mà vẫn không khớp. App cuộn ngắn hơn khi gần đến Area cần tìm, kiểm tra cả hai mép hàng đang chọn rồi đọc lại Area trên Quest Preparation trước khi bấm Explore. Lượt sau dùng lại Area nếu còn đúng.
- Ưu tiên mặc định là Unknown → Event → Risky Battle → Battle → Shop. Có thể sắp xếp lại. Boss được ưu tiên khi xuất hiện. Rest và Help xếp sau danh sách. Event chọn phương án đầu. Bỏ qua Shop và hỗ trợ giữa lượt, giữ đội hình đang dùng.
- **Thông báo kết quả** có thể xuất hiện sau Event hoặc Unknown. App kiểm tra dấu ×, nền tối, tiêu đề và khung thẻ để xử lý nhận, mất hoặc đồng thời nhận và mất Relic. Không cần biết từng icon. App chạm ngoài một lần. Khi bật **Thử kết nối lại và khôi phục game khi có thể**, sau 3 giây app có thể bấm × thêm một lần nếu vẫn nhận ra cùng thông báo.
- **Next** chỉ được bấm khi nút sáng và khớp khung kết quả. Nếu đóng popup xong đã về bản đồ, app tiếp tục chọn đường. Nếu app dừng, xem dòng Event hoặc Relic cuối trong Nhật ký trước khi can thiệp. Bố cục lạ hoặc không rõ có thể cần xử lý thủ công.
- App chỉ bấm **Prepare** một lần mỗi lần chuẩn bị. Bật **Thử kết nối lại và khôi phục game khi có thể** để xử lý bảng Auto. Khi nhận ra **Select auto-formation type**, app chạm ngoài một lần, không chọn đội tự động. App kiểm tra lại Area và vùng đội hình còn nhìn thấy. Từ lượt thứ hai trong cùng phiên, app có thêm dữ liệu đối chiếu tất cả các ô từ lần Explore trước. Dữ liệu so sánh chỉ nằm trong RAM.
- Nếu sau 15 giây vẫn ở sảnh hoặc chưa đọc được Area tại màn chuẩn bị, app có thể thử **Home → Quest → Maze Dive** một lần khi thấy rõ nút Home trong game trước Explore. Việc này không tính thêm lượt. Nếu app dừng vì chưa xác minh được màn hình, kiểm tra lại đội hình, Memory và Area trước khi tiếp tục.
- Relic ưu tiên Tatsumiya Ore → Speed → ATK. Override gây sát thương dựa trên ATK nên không còn được ưu tiên như thẻ tăng ATK. Khi không có thẻ phù hợp, app chọn ngẫu nhiên. Khi bật **Tự bấm SKIP khi có thể**, app cần thấy chữ TURN và nút SKIP sáng ở hai khung hình liên tiếp. Khi nền sáng do hiệu ứng, app kiểm tra riêng nét chữ trắng của TURN. App bấm tối đa 3 lần mỗi trận, kể cả Boss, cách nhau ít nhất 1,5 giây. Khi SKIP chưa sẵn sàng, game tiếp tục đánh bình thường.
- Thắng hoặc thua đều qua Next và Search Results. Nếu hiện **Achievements Unlocked**, app kiểm tra tiêu đề và nút **Close** trước khi bấm. Khi trở lại Maze Dive, app tính một lượt. Nhập 0 lượt để chạy liên tục.
- Tune-up dùng hệ số MAX. Danh sách mặc định dựa trên lượt mẫu, gồm Mining / Technical Report rồi Type Gear / Physical / Sensor. Hãy sửa trước khi chạy thật. Chọn nhóm (Daily, Type Gear, Mining hoặc Artifacts), tab nếu có, rồi vật phẩm và bấm Thêm. Danh mục 44 món dùng chung thứ tự kéo thả. Daily có thêm Disk → Update Disc và Unit → Update Unit khi mở khóa.
- Mặc định chỉ mua theo danh sách từ trên xuống. Bật **Mua thêm ngoài danh sách** để xét tiếp các mục còn lại được hỗ trợ. App kiểm tra tab, biểu tượng Ore và nút Max hoặc Use. Trước khi thao tác tại Tune-up, app cần đọc được cùng số dư ở hai khung hình liên tiếp. Sau mỗi lần mua, số dư phải giảm. Không có lệnh mua bằng kim cương. Thứ tự cố định không bảo đảm tối ưu toán học hoặc tiêu hết Ore.
- **Tắt tự mua sẽ bỏ qua mua sắm và kết thúc lượt.** Khi hết lựa chọn, nếu còn Ore, app chỉ xác nhận bỏ dư sau khi đã bấm Done và nhận ra cảnh báo cụ thể. Ore dư sẽ mất, không chuyển sang lượt sau.

Kéo thả các dòng trong Chiến thuật và Tiêu Ore để đổi thứ tự ưu tiên. Kéo sát mép danh sách để cuộn rồi bấm **Lưu thiết lập**. Khi Tune-up dừng, xem **Nhật ký** để kiểm tra số dư. Nếu chưa xác nhận được Ore đã giảm, app dừng để tránh mua lặp.

![Danh sách ưu tiên tiêu Ore](docs/tune-up-vi.png)

## Hiệu năng và thống kê

| Nhiệm vụ → Hiệu năng | Đang thao tác | Chờ nhận diện | Trận kéo dài |
| --- | ---: | ---: | ---: |
| Eco | 0,85 giây | 1,50 giây | 2,20 giây |
| Balanced (mặc định) | 0,30 giây | 0,65 giây | 1,25 giây |
| Performance | 0,10 giây | 0,36 giây | 0,75 giây |

Đây là thời gian chờ cơ bản. App kiểm tra nhanh hơn khi chuyển màn và giảm tần suất lúc tải lâu. Tốc độ thực tế còn phụ thuộc vào ADB, nhận diện và hiệu ứng game. Performance dùng thêm CPU. Cả ba chế độ đều kiểm tra hai khung hình nhất quán trước khi bấm.

### Lịch sử lượt và Ore/phút

Mở **Nhật ký → Lịch sử lượt** để xem 200 lượt gần nhất của hồ sơ đang chọn. **Xuất CSV** sao chép toàn bộ lịch sử của hồ sơ. Bản mới bắt đầu với lịch sử trống. App ghi số liệu tại `logs/runs.csv` hoặc `logs/player-…/runs.csv` kể cả khi tắt lưu ảnh mẫu. Các dòng này không kèm ảnh, mã thiết bị hay tên tài khoản. App không tải dữ liệu lên mạng.

- **Ore/phút** lấy tổng số dư ổn định đầu Tune-up trước khi mua chia cho tổng số phút của cùng nhóm lượt đủ dữ liệu. Tính từ Explore đến khi trở về sảnh Maze Dive, kể cả tạm dừng. Đồng hồ phiên ở màn Nhiệm vụ vẫn trừ thời gian tạm dừng.
- **Đủ dữ liệu** cho biết số lượt dùng tính tốc độ trên số lượt đã ghi. Số 0 đã xác nhận vẫn được tính. Dấu — hoặc ô trống trong CSV là thiếu dữ liệu. Lượt dừng hoặc lỗi có trong lịch sử và được loại khỏi tốc độ. Chỉ quan sát và lượt vào giữa chừng chưa có dòng thống kê cho đến khi app tự bấm Explore ở lượt mới.
- **Hoàn tất** nghĩa là đã về sảnh, chưa đủ kết luận Clear. **Chờ** gồm cả chuyển màn và chờ xác nhận số dư. **Phục hồi** đếm số lần thử. **Mua đầu** tính số giây từ khi xác nhận số dư đầu đến lúc gửi lệnh mua đầu tiên.
- **SKIP ước tính** tính các trận có kết quả trong 8 giây sau lần bấm SKIP cuối trên số trận đã bấm và xác định kết thúc. Trận thắng tự nhiên đủ nhanh cũng có thể được tính. **Chờ lâu** đếm các đợt chưa nhận diện được màn hình từ 8 giây trở lên.

## Chạy nền và nhiều giả lập

- Bấm **Xuống khay** để ẩn cửa sổ nhưng giữ phiên chạy. Bấm biểu tượng MazePilot trong khay Windows để mở lại. Đóng cửa sổ bằng nút X sẽ dừng các phiên rồi thoát. Nếu hệ điều hành không cung cấp khay, dùng nút thu nhỏ trên thanh tiêu đề.
- Dùng nút **+** cạnh **Hồ sơ** để tạo hồ sơ mới từ cấu hình đã lưu. Mở một máy LDPlayer khác, đăng nhập trong máy đó và chọn mã thiết bị riêng trong **Kết nối**. Bắt đầu từng hồ sơ sau khi kiểm tra. Mỗi hồ sơ có luồng xử lý, nhật ký và thống kê riêng. Dấu ● đánh dấu hồ sơ hoạt động. App từ chối hai phiên cùng mã máy và kiểm tra cặp mã ADB cục bộ thông dụng.
- App không quản lý mật khẩu. Khi có nhiều máy, nên chọn mã cụ thể cho từng hồ sơ. Không thay đổi độ phân giải giữa lượt.

<a id="chuyen"></a>

## Nâng cấp và xử lý lỗi

- Đóng bản cũ và giải nén v0.10.2 vào **thư mục mới**. Với các bản từ v0.3 đến v0.10, sao chép riêng thư mục `config` sang cạnh MazePilot.exe mới. Từ v0.2, sao chép `%LOCALAPPDATA%\MazePilot\settings.json` vào `config`. Sao lưu thiết lập trước khi ghi đè. Kiểm tra lại ADB, mã giả lập và danh sách mua.
- `config/` chứa hồ sơ và thiết lập giao diện. `logs/` chứa nhật ký phiên và lỗi. **Nhật ký → Chẩn đoán** mở `screenshots/` để xem `last-error.json` nếu có. Bản cũ có thể còn `last-error.png` trong thư mục riêng. v0.6 không tạo tệp ảnh này nữa.
- Khi thử **Area 70**, chọn một lượt ở chế độ Chỉ quan sát. Kiểm tra nhật ký ở Maze Dive và Quest Preparation đều ghi mục tiêu 70 và đọc 70. Trong Select Area, số app ghi là hàng đầu đang hiển thị. Dấu hỏi cho biết app chưa đọc chắc chắn. Nếu app dừng tìm, kiểm tra tầng đã mở khóa và giữ nhật ký để đối chiếu.
- Nếu bật khôi phục, app có thể kết nối lại ADB và mở lại game từ một số launcher Android quen thuộc. App không tự nhập mật khẩu. Nếu không mở được giao diện, chạy `MazePilot.exe --check` trong thư mục đã giải nén rồi xem `check.txt`.
- Area trên 200 mới được thử bằng dữ liệu mô phỏng. Đã phát lại ảnh để kiểm tra phục hồi. Bản portable chưa ký số. Đã kiểm thử với ảnh video 720p, ảnh phóng lên 1080p, ảnh gốc 1080p gồm cả Achievements Unlocked và RELIC OBTAINED, cùng ADB mô phỏng. Chưa kiểm chứng trực tiếp LDPlayer ở DPI 280, khay hệ thống Windows và nhiều máy thật chạy đồng thời. Một số Event, màn thua, Area và thay đổi giao diện game có thể làm nhận diện sai.

**Dành cho người phát triển** · Đọc [trạng thái dự án và mục lục tài liệu](docs/PROJECT_STATE.md) để phân biệt hành vi hiện tại, bằng chứng trong game và chiến thuật đề xuất. Hướng dẫn cho Codex nằm trong `AGENTS.md` ở gốc repo.

## Chạy từ mã nguồn

Dùng Python 3.12 x64. Mô hình OCR tiếng Anh được tải riêng và kiểm tra SHA-256.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --ocr-only
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

Để build Windows portable, cài Zig 0.13.0 trong PATH hoặc trỏ biến ZIG tới zig.exe. Chạy `python build.py` để nhận `dist/MazePilot-0.10.2-win64.zip`. Khi build lại hãy đổi tên thư mục dist/MazePilot cũ. Tệp ZIP chứa các thư viện nhị phân. Xem NOTICE.txt, LGPL-3 và GPL-3 về thành phần Qt.

Bộ Replay cần `MAZE_FRAMES` trỏ đến thư mục ảnh cục bộ 1280 × 720, tên `720_<thời điểm tính bằng 1/10 giây>.png`. Bài Replay1080 dùng cùng khung hình để kiểm tra quy đổi. Các bài này tự bỏ qua khi thiếu bộ ảnh. Repo không chứa video, ảnh gameplay đầy đủ hay hồ sơ thiết bị.

- `desktop.py`, `style.py`, `language.py` điều khiển Qt Widgets, khay hệ thống và giao diện sáng/tối/đen.
- `dataset.py` lưu ảnh và xuất ZIP. `metrics.py` tính thống kê từng phiên.
- `app.py`, `device.py` quản lý phiên và gửi thao tác qua ADB cục bộ.
- `vision.py`, `features.json`, `area_digits.json`, `digits.json` nhận diện giao diện. `strategy.py` quyết định hành động.
- `launcher.c`, `resources.rc` và `boot.py` khởi động app Windows và hỗ trợ kiểm tra gói.

Dự án độc lập, tham khảo [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights) và [MaaFramework](https://github.com/MaaXYZ/MaaFramework). Không cần cài hai chương trình này.
