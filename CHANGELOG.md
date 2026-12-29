# MazePilot · Changelog

## v0.10.2 · Windows x64

### English

- Smart Classic fallback now chooses the first row in a confirmed Event layout when OCR misses its label. Barter and protected transactions remain blocked.

### Tiếng Việt

- Smart Classic fallback chọn hàng đầu khi bố cục Event đã xác nhận nhưng OCR bỏ sót nhãn. Barter và giao dịch được bảo vệ tiếp tục bị chặn.

## Chưa đóng gói · Smart Event fallback

- Khi bật **Use classic for unrecognized event**, Smart chọn hàng đầu trong bố cục lựa chọn Event đã xác nhận dù OCR bỏ sót chữ ở hàng đó. Barter và nhãn giao dịch được bảo vệ tiếp tục bị chặn.
- SHA-256: `76bd52ef3acdbbe200c2e37076e9d15425e5aa4d0f8db26fcbf9962c6b6e43db`.

## v0.10.1 · Windows x64

### English

- Daily checks the limit label and counter separately. A stray line beside Today's Limit no longer prevents Disk from being remembered as sold out. Disabled buttons alone do not prove a zero limit. Daily memory lasts for this session.
- Classic and Smart save the highest confirmed Clear per profile and device. The first confirmed Clear with an older cache and each new record invalidate remembered LvMAX upgrades before Tune-up. Replays at or below the record, defeats and resumed runs keep the cache. Upgrades still expire after 24 hours.
- Extract into a new folder and copy config. Reset LvMAX cache also resets the record. After manual progression outside MazePilot, reset it to check upgrades immediately.

### Tiếng Việt

- Daily đọc riêng nhãn và số lượt còn lại. Vạch thừa cạnh Today's Limit không còn khiến app bỏ sót Disk đã hết lượt. Nút tối chưa đủ để kết luận hết lượt. App chỉ nhớ Daily trong phiên.
- Classic và Smart lưu Area Clear cao nhất theo hồ sơ và thiết bị. Lần Clear đầu khi dùng cache cũ và mỗi lần phá kỷ lục sẽ xóa nhớ LvMAX trước Tune-up. Farm lại cùng tầng hoặc thấp hơn, Defeat và lượt tiếp quản giữa chừng giữ nguyên cache. Từng món vẫn hết hạn sau 24 giờ.
- Giải nén vào thư mục mới rồi sao chép config. Xóa nhớ LvMAX cũng xóa kỷ lục. Nếu tự vượt tầng bên ngoài MazePilot, dùng nút này để kiểm tra nâng cấp ngay.

## v0.10 · Windows x64

### English

- Check for updates in the sidebar. At startup MazePilot checks GitHub for a stable release at most once per 24 hours. Notices wait until all profiles are idle. Choose Open GitHub, Later or Skip version. A manual check also shows skipped versions.
- Smart recovery rechecks moved Shop and Support controls after five seconds. It can retry a missed Next once after 15 seconds on the same unchanged panel. It never retries the Event choice.
- Offline Hybrid locates shifted Event Next buttons and checks the label with the existing classifier and OCR. Smart also recognizes more reward dialogs with a single Close button. Ambiguous prompts can still require your help.
- Upgrade manually from v0.9.1 or earlier. Extract to a new folder and copy your old config folder. Check the device, Ore preferences and Observe only before starting.

### Tiếng Việt

- Chọn Kiểm tra cập nhật ở thanh bên. Khi mở app, MazePilot kiểm tra bản chính thức trên GitHub tối đa một lần mỗi 24 giờ. Thông báo đợi tất cả hồ sơ ngừng chạy. Chọn Mở GitHub, Để sau hoặc Bỏ qua bản này. Kiểm tra thủ công vẫn thấy bản đã bỏ qua.
- Smart tìm lại nút bị dịch chuyển trong Shop và Support sau 5 giây. Nếu vẫn thấy đúng màn hình và nút Next sáng rõ ở cùng vị trí, app có thể thử lại một lần sau 15 giây. Không bấm lại lựa chọn Event.
- Hybrid Offline tìm nút Next bị lệch trong Event rồi kiểm tra nhãn bằng bộ phân loại hiện có và OCR. Smart nhận thêm bố cục thông báo thưởng có một nút Close. Màn hình chưa rõ vẫn có thể cần bạn xử lý.
- Từ v0.9.1 trở về trước, tải thủ công, giải nén vào thư mục mới rồi chép thư mục config cũ sang. Kiểm tra thiết bị, Tiêu Ore và Chỉ quan sát trước khi chạy.

## v0.9.1 · Windows x64

### English

- A resumed run finishes separately. Only runs started with Explore in this session count toward Runs and timed CSV history. Look for `Resumed Run` in Logs.
- After two matching readings of zero remaining purchases and inactive buttons, MazePilot skips that Daily tab until you stop. Restart the session after the game resets Daily limits. There is no periodic check. When everything is complete, MazePilot can go straight to Done and discard surplus Ore.
- Balanced and Performance also adapt the first wait after changing a Tune-up tab, section or route selection. No change to SKIP or purchase guards.
- The session log reports frames sent to Hybrid, calls by type, confirmations, rejections and average milliseconds per call. Multiple checks can occur in one frame. Confirmations are recognition results, not verified taps.
- The ZIP includes `config/icon.png`. Keep your custom PNG when upgrading. Replacing it changes the window and tray icons after restart. The EXE icon stays embedded.

- Observe only defaults to off for new profiles and on restart. Check the switch before pressing Start. Profile load errors enable preview mode.

### Tiếng Việt

- Lượt chơi dở được ghi riêng trong Nhật ký bằng `Resumed Run`. Chỉ lượt app bấm Explore trong phiên mới tính vào Số lượt và lịch sử CSV đo thời gian.
- Khi hai khung hình cùng xác nhận hạn mức còn 0 và các nút mua đều bị vô hiệu hóa, app bỏ qua tab Daily đó đến khi dừng. Sau khi game làm mới Daily, dừng rồi bắt đầu lại để kiểm tra. Không quét lại định kỳ. Khi hết mục mua, app có thể bấm Done ngay và bỏ Ore dư.
- Balanced và Performance điều chỉnh thời gian chờ sau khi chuyển tab, nhóm Tune-up hoặc chọn Route. Giữ các điều kiện bảo vệ khi SKIP và mua hàng.
- Cuối phiên, nhật ký thống kê số khung hình cần Hybrid, số lần gọi theo loại, số lần xác nhận, từ chối và thời gian trung bình mỗi lần gọi (ms). Một khung có thể cần nhiều lần kiểm tra. Số lần xác nhận không đo độ chính xác thao tác.
- ZIP có sẵn `config/icon.png`. Khi nâng cấp, giữ lại PNG riêng của bạn. Thay ảnh rồi mở lại app để đổi icon cửa sổ và khay hệ thống. Icon EXE vẫn được nhúng khi đóng gói.
- Chỉ quan sát mặc định tắt khi tạo hồ sơ và khi mở lại app. Kiểm tra công tắc trước khi bấm Bắt đầu. Nếu tải hồ sơ gặp lỗi, app bật Chỉ quan sát.

## v0.9 · Windows x64

### English

- Offline Hybrid AI checks uncertain Event Next and Shop/Support Leave and Status labels. It requires an exact OCR match and existing screen checks. A prediction alone cannot trigger a tap.
- Balanced and Performance account for capture time after Route, Battle End and Search Results. The first wait can shrink by up to 25%. Eco, SKIP limits, purchases and Prepare locks remain unchanged.
- Smart recovery retries blank captions on eligible reward notices. Run statistics retry missing progress text and retain Unknown when reads disagree.
- Export run history to compare strategy, routes, relics and hybrid_buttons. Routes and Relics record attempted taps in order, including retries. Older CSV rows have blank new fields. No automatic changes to priorities or continuous farming.
- Extract to a new folder, copy config/ and back up logs/ before reusing history. Live LDPlayer validation pending.

### Tiếng Việt

- Hybrid AI Offline kiểm tra lại Next trong Event và Leave, Status trong Shop/Support khi nhận diện chưa chắc chắn. Cần OCR khớp chính xác và đủ dấu hiệu màn hình. Dự đoán riêng lẻ không thể kích hoạt thao tác.
- Balanced và Performance tính đến thời gian chụp ảnh sau khi chọn Route, kết thúc trận và qua Search Results. Giảm tối đa 25% khoảng chờ đầu tiên. Giữ Eco, giới hạn SKIP, thao tác mua và khóa Prepare.
- Smart đọc lại nhãn trống trên thông báo thưởng đủ điều kiện. Thống kê đọc lại tiến độ bị thiếu và giữ Chưa rõ khi kết quả mâu thuẫn.
- Xuất lịch sử để so sánh strategy, routes, relics và hybrid_buttons. Route và nhóm Relic ghi theo thứ tự bấm, gồm cả lần thử lại. Các dòng CSV cũ để trống trường mới. Giữ nguyên ưu tiên và farm liên tục.
- Giải nén vào thư mục mới, chép config/ và sao lưu logs/ trước khi dùng lại lịch sử. Chưa kiểm thử trực tiếp trên LDPlayer.

## v0.8.1 · Windows x64

### English

- New Nanairo Narutaki icon. For the window, sidebar and tray, put a square PNG (recommended 512 × 512, maximum 4096 × 4096) at `config/icon.png` beside the app's other settings. Fully quit and reopen. Remove the PNG to reset. The EXE keeps its embedded icon. To change a Windows shortcut, open Properties → Shortcut → Change Icon and select an ICO file.
- Offline Hybrid AI checks shifted TURN text when normal checks fail on a bright SKIP button. Earlier checks after route selection and battle completion in Balanced and Performance. One extra OCR read for blank text in the Achievements dialog. Tune-up and continuous runs unchanged.
- Extract into a new folder and copy your previous `config/`. Live LDPlayer verification pending.

### Tiếng Việt

- Biểu tượng mới Nanairo Narutaki. Muốn đổi icon cửa sổ, thanh bên và khay hệ thống, lưu PNG vuông (nên dùng 512 × 512, tối đa 4096 × 4096) thành `config/icon.png`. Thoát hẳn app rồi mở lại. Xóa PNG để khôi phục mặc định. EXE giữ icon nhúng. Để đổi icon lối tắt Windows, vào Properties → Shortcut → Change Icon và chọn tệp ICO.
- Hybrid AI Offline kiểm tra chữ TURN bị lệch khi nút SKIP sáng và cách đọc thường thất bại. Balanced và Performance kiểm tra sớm hơn sau khi chọn đường và kết thúc trận. Đọc lại một lần nếu OCR trả về chữ trống trên bảng Achievements. Giữ nguyên Tune-up và farm liên tục.
- Giải nén vào thư mục mới và chép `config/` từ bản đang dùng. Chưa kiểm thử trực tiếp trên LDPlayer.

## v0.8 · Windows x64

### English

- Classic and Smart check consecutive unavailable Daily items together on the same tab. A changed batch needs a new confirmation. Purchases keep their priority and Daily is checked again next run.
- Offline Hybrid AI helps read RELIC OBTAINED and RELIC LOST. On an uncertain title, a small CPU classifier can request a second OCR pass. A prediction alone cannot trigger a tap. No setup, upload or paid API.
- Unknown run results include progress and defeat-check diagnostics in the log. Zero Ore alone does not prove defeat.
- Extract into a new folder and copy only config/ from the previous version. Back up logs separately. Live LDPlayer validation pending.

### Tiếng Việt

- Classic và Smart kiểm tra chung các món Daily liên tiếp chưa mua được trên cùng tab. Khi nhóm thay đổi, app xác nhận lại. Giữ thứ tự mua và kiểm tra lại Daily ở lượt kế tiếp.
- Hybrid AI Offline hỗ trợ đọc RELIC OBTAINED và RELIC LOST. Khi tiêu đề chưa rõ, mô hình nhỏ chạy trên CPU có thể yêu cầu OCR đọc lại. App không bấm chỉ dựa vào dự đoán. Không cần thiết lập, tải ảnh lên hay trả phí API.
- Với kết quả chưa rõ, nhật ký bổ sung tiến độ và trạng thái kiểm tra Defeat. Riêng số dư 0 Ore chưa đủ kết luận thua.
- Giải nén vào thư mục mới và sao chép riêng config/ từ bản cũ. Sao lưu logs riêng. Chưa kiểm thử trực tiếp trên LDPlayer.

## v0.7.5 · Windows x64

### English

- Classic and Smart remember LvMAX per profile and device for up to ten more runs or 24 hours. Reset in Spend Ore after switching accounts.
- Added estimated run outcomes, rates for known completed results and backward-compatible CSV migration. Unknown results are excluded from rates.
- Added 80% and 95% sample storage alerts and faster initial SKIP polling in Performance. No new AI model or paid API.

### Tiếng Việt

- Classic và Smart nhớ LvMAX theo hồ sơ và thiết bị tối đa 10 lượt tiếp theo hoặc 24 giờ. Xóa bộ nhớ trong Tiêu Ore khi đổi tài khoản.
- Thêm kết quả ước tính, tỷ lệ trên các lượt hoàn tất đã phân loại và chuyển đổi CSV cũ. Loại lượt chưa rõ khỏi mẫu tính tỷ lệ.
- Cảnh báo ảnh mẫu ở 80% và 95%, tăng nhịp tìm SKIP đầu trận trong Performance. Chưa thêm mô hình AI hay API trả phí.

## v0.7.4 · Windows x64

### English

- Classic waits for delayed transitions including Done, route entry and battle results. Two spaced retries require a matching panel. After the last tap Classic keeps looking for the next screen within its timeout.
- Classic can reuse Event row recovery with the first choice policy. No automatic retry of Event choices or unconfirmed purchases.

### Tiếng Việt

- Classic chờ chuyển màn chậm sau Done, vào Route và kết thúc trận. Hai lần thử lại cần bảng khớp và được giãn cách. Sau lần bấm cuối, Classic tiếp tục tìm màn kế trong thời hạn chờ.
- Classic dùng được nhận diện Event dự phòng và vẫn chọn hàng đầu. Không tự gửi lại lựa chọn Event hay giao dịch chưa xác nhận.

## v0.7.3 · Windows x64

### English

- Smart checks Event rows again after five seconds using button borders and alternate OCR. Classic fallback can now choose the first option on a verified 1–4 row layout and may cost HP, Ore or Relics. Unknown screens can still stall.
- Detect longer loops and log blocked actions. Group the 44 Tune-up items by shop section and tab. Added Daily → Disk → Update Disc and Daily → Unit → Update Unit. Review extra purchases after upgrading.

### Tiếng Việt

- Smart đọc lại hàng Event sau 5 giây bằng viền nút và OCR bổ sung. Dự phòng Classic có thể chọn hàng đầu trên bố cục 1–4 hàng đã xác nhận, có thể mất HP, Ore hoặc Relic. Màn lạ vẫn có thể kẹt.
- Phát hiện chuỗi lặp dài hơn và ghi thao tác bị khóa. Chia 44 món Tune-up theo nhóm và tab. Thêm Daily → Disk → Update Disc và Daily → Unit → Update Unit. Kiểm tra tùy chọn mua ngoài danh sách sau khi nâng cấp.

## v0.7.2 · Windows x64

### English

- Smart S2 selects **Refuse** in Barter. For unfamiliar Events, recovery or Classic fallback prioritizes exact Leave, Refuse and Decline labels.
- **Review Classic fallback after upgrading.** Off by default. When enabled it can choose the first row in a confirmed two or three choice Event even with recovery off. This can cost HP, Ore or Relics. The session log records ON or OFF. Classic mode and Shop permissions are unchanged.
- With recovery on, Smart retries unreadable Relics and can pick from readable cards after 3 seconds. If no route labels match, it can follow a confirmed SELECT tile after 5 seconds.
- [Upgrade guide](README.md#english) · [Tests and limits](docs/PROJECT_STATE.md#stable072)

### Tiếng Việt

- Smart S2 chọn **Refuse** trong Barter. Ở Event lạ, khi bật khôi phục hoặc dự phòng Classic, app ưu tiên nhãn khớp chính xác Leave, Refuse và Decline.
- **Kiểm tra dự phòng Classic khi nâng cấp.** Mặc định tắt. Khi bật, app có thể chọn hàng đầu ở Event đã nhận diện có hai hoặc ba lựa chọn kể cả khi tắt khôi phục. Bạn có thể mất HP, Ore hoặc Relic. Nhật ký ghi ON hoặc OFF. Giữ nguyên chế độ Classic và quyền mua ở Shop.
- Khi bật khôi phục, Smart đọc lại Relic và có thể chọn trong số thẻ đọc được sau 3 giây. Nếu không đọc được tên Route, app có thể đi theo ô SELECT đã xác nhận sau 5 giây.
- [Hướng dẫn nâng cấp](README.md#chuyen) · [Kiểm thử và giới hạn](docs/PROJECT_STATE.md#stable072)

## v0.7.1 · Windows x64

### English

- Fixed Smart blocking **Leave** when Support and Shop appeared in succession. Each panel now has its own log entry. Classic behavior is unchanged.
- Smart checks the layout and tracks small button shifts. If template matching is uncertain, it reads the button labels locally. With recovery enabled, the same confirmed panel gets at most one extra Leave tap after four seconds. This adds no purchase permissions.
- [Upgrade guide](README.md#english) · [Replay results and limitations](docs/PROJECT_STATE.md#stable071)

### Tiếng Việt

- Sửa lỗi Smart khóa **Leave** khi Support và Shop xuất hiện liên tiếp. Nhật ký phân biệt từng màn. Giữ nguyên chế độ Classic.
- Smart kiểm tra bố cục, tìm nút khi vị trí xê dịch nhẹ và đọc nhãn cục bộ nếu so khớp mẫu chưa chắc chắn. Khi bật khôi phục và xác nhận bảng cũ vẫn mở, app thử lại Leave tối đa một lần sau ít nhất 4 giây. Giữ nguyên giới hạn mua.
- [Hướng dẫn](README.md#tieng-viet) · [Kết quả phát lại và giới hạn](docs/PROJECT_STATE.md#stable071)

## v0.7 · Windows x64

### English

- Classic remains the default. Smart Strategy adds per-profile goals, HP and Ore thresholds, a **!** guide and local rules for routes, Relics and three Events.
- Smart Recovery can dismiss verified notices. Watchdog blocks repeated inputs and short loops. Overnight Mode favors Safe and can keep reconnecting the selected device. Optional Classic Event fallback can cost resources.
- [Setup](README.md#english) · [Tests and limitations](docs/PROJECT_STATE.md#stable07)

### Tiếng Việt

- Mặc định giữ chiến thuật cũ. Chiến thuật thông minh có mục tiêu theo hồ sơ, ngưỡng HP và Ore, hướng dẫn **!** cùng quy tắc cục bộ cho Route, Relic và ba Event.
- Smart Recovery thử đóng thông báo đã xác nhận. Watchdog khóa thao tác lặp và vòng lặp ngắn. Treo máy qua đêm dùng mục tiêu An toàn và có thể tiếp tục nối lại thiết bị đã chọn. Dự phòng Event kiểu cũ có thể mất tài nguyên.
- [Cách bật](README.md#tieng-viet) · [Kiểm thử và giới hạn](docs/PROJECT_STATE.md#stable07)

## v0.6 · Windows x64

### English

- Ore/min and Ore/hour now use confirmed opening Tune-up balances and wall time for the same completed runs. Missing balances and verified zero are distinct. Search Results stays separate.
- **Logs → Run history → Export CSV** shows recent runs and exports the selected profile’s full local history. Review waits, pauses, recovery attempts, SKIP, popup detection, LvMAX and time to first purchase.
- Existing recognition, strategy, purchase safeguards and screenshot consent are unchanged. No additional AI model, account or paid API is required.
- [Upgrade from v0.5.4](README.md#english) · [Test scope](docs/PROJECT_STATE.md#checks06)

### Tiếng Việt

- Ore/phút và Ore/giờ dùng số dư đã xác nhận đầu Tune-up và thời gian thực của cùng nhóm lượt hoàn tất. Phân biệt thiếu dữ liệu với 0 Ore. Lưu số từ Search Results riêng.
- **Nhật ký → Lịch sử lượt → Xuất CSV** cho phép xem các lượt gần nhất và xuất toàn bộ lịch sử cục bộ theo hồ sơ. Theo dõi thời gian chờ, tạm dừng, phục hồi, SKIP, popup, LvMAX và thời gian tới lần mua đầu.
- Giữ nguyên nhận diện, chiến thuật, kiểm tra mua và quyền lưu ảnh. Không thêm mô hình AI, tài khoản hoặc API trả phí.
- [Nâng cấp từ v0.5.4](README.md#tieng-viet) · [Phạm vi kiểm thử](docs/PROJECT_STATE.md#checks06)

## v0.5.4 · Windows x64

### English

- **Result recognition** handles standalone RELIC LOST, RELIC OBTAINED with imperfect OCR and combined results. It checks the layout without requiring a previous Event or a list of known icons.
- **Next** follows the result panel, including the lower Run / Escaped screen. MazePilot distinguishes options from Next and waits when a tapped page stays unchanged.
- **Recovery** checks for the map or a bright Next after dismissal. With recovery enabled, the same overlay can receive one × attempt after three seconds. Logs now include the check that failed and numeric scores where available.
- [Upgrade from 0.5.3](README.md#english) by copying only `config/` to a fresh installation. [Offline tests and limits](docs/PROJECT_STATE.md#checks054).

### Tiếng Việt

- **Nhận diện kết quả** hỗ trợ RELIC LOST đứng riêng, RELIC OBTAINED khi OCR sai và màn nhận kèm mất. App kiểm tra bố cục, không cần có bước Event trước đó hay danh sách icon.
- **Next** được tìm theo khung kết quả, gồm cả màn Run / Escaped nằm thấp. App phân biệt Next với lựa chọn và chờ khi trang vừa bấm chưa đổi.
- **Phục hồi** kiểm tra bản đồ hoặc Next sáng sau khi đóng. Khi bật khôi phục, app có thể thử × một lần sau 3 giây nếu cùng thông báo vẫn còn. Nhật ký bổ sung bước nhận diện bị lỗi và điểm khớp khi có.
- [Nâng cấp từ 0.5.3](README.md#chuyen) vào thư mục mới, chỉ chép `config/`. [Kiểm thử ngoại tuyến và giới hạn](docs/PROJECT_STATE.md#checks054).

## v0.5.3 · Windows x64

### English

- **Prepare** locks after one tap to avoid hitting Auto or Player Memory during slow transitions. Explore requires a confirmed Area.
- **Recovery** recognizes the Auto formation dialog, taps outside once and checks the visible team and Memory slots. A single in-game Home → Quest → Maze Dive retry is available before Explore on recognized screens when recovery is enabled.
- **Relic rewards** support compact titles and combined gained/lost results. MazePilot dismisses the overlay once and waits for a bright Next. Local logs identify the layout, recovery attempts and timeouts.
- **Upgrade** in a fresh folder and copy only `config/` from v0.5.2. [Instructions](README.md#english) · [Offline test scope](docs/PROJECT_STATE.md#checks053)

### Tiếng Việt

- **Prepare** chỉ bấm một lần khi chờ chuyển màn, tránh chạm Auto hoặc Player Memory. Cần đúng Area trước Explore.
- **Phục hồi** nhận diện bảng Auto, chạm ngoài một lần và đối chiếu vùng đội hình, Memory nhìn thấy. Khi bật khôi phục, app có thể thử Home → Quest → Maze Dive một lần trước Explore trên màn đã nhận diện.
- **Phần thưởng Relic** hỗ trợ tiêu đề nhỏ và màn vừa nhận vừa mất Relic. App đóng một lần rồi chờ Next sáng. Nhật ký cục bộ ghi bố cục, lần phục hồi và lỗi hết thời gian.
- **Nâng cấp** vào thư mục mới, chỉ chép `config/` từ v0.5.2. [Hướng dẫn](README.md#tieng-viet) · [Phạm vi thử ngoại tuyến](docs/PROJECT_STATE.md#checks053)

## v0.5.2 · Windows x64

### English

- **Start Area** now recognizes the ten lobby digits individually. This fixes the 070 → 10, 048 → 46 and 170 → 110 readings on the supplied samples. Uncertain matches require agreement with OCR.
- **Area search** accepts positive whole numbers beyond 200. It stops repeated searches, records target and observed values, and checks Quest Preparation before Explore. Unlocks still depend on the game.
- **RELIC OBTAINED** can recognize a dim single card using the full title, close control and card edges. Failure details stay local. The single-card case and future Areas above 200 have only been simulated.
- **Upgrade** by extracting into a new folder and copying only `config/` from v0.5.1. [English guide](README.md#english)
- Added repository instructions for Codex and a [project knowledge index](docs/PROJECT_STATE.md) covering current behavior, game evidence, decisions, the proposed farming strategy and the roadmap.

### Tiếng Việt

- **Start Area** đọc riêng từng chữ số. Sửa các ca 070 → 10, 048 → 46 và 170 → 110 trên ảnh đã nhận. Khi kết quả chưa chắc chắn, app đối chiếu với OCR.
- **Tìm Area** nhận số nguyên dương trên 200. App giới hạn số lần tìm lại, ghi mục tiêu cùng số đọc được và kiểm tra Quest Preparation trước Explore. Game quyết định tầng nào đã mở khóa.
- **RELIC OBTAINED** có thể nhận một ô tối qua tiêu đề đầy đủ, dấu × và các cạnh thẻ. Chi tiết lỗi lưu tại máy. Ca một ô tối và Area trên 200 mới được thử bằng dữ liệu mô phỏng.
- **Nâng cấp** bằng cách giải nén vào thư mục mới rồi chép riêng `config/` từ v0.5.1. [Hướng dẫn](README.md#tieng-viet)
- Bổ sung hướng dẫn cho Codex và [mục lục tài liệu dự án](docs/PROJECT_STATE.md) phân biệt hành vi hiện tại, bằng chứng trong game, quyết định đã chốt, chiến thuật đề xuất và lộ trình.

## v0.5.1 · Windows x64

### English

- **Achievements Unlocked** — MazePilot checks the dialog title and Close button on two frames, then dismisses it. A run finishes when Maze Dive returns.
- **Battle and Boss SKIP** — When effects brighten the background, the app checks the white strokes of TURN. It still requires a lit SKIP on two frames and keeps the existing retry limit.
- **Tune-up** — Ambiguous digits get a second check at two contrast thresholds. Two consecutive readings must agree before the app logs a balance or takes an action. Purchases still require a confirmed decrease.
- **Relics** — Override scales damage with ATK. It no longer gets priority as an ATK increase. It can still appear in a random pick.
- **Area selection** — Shorter swipes near the target, checks on both edges of the highlighted row and a fresh Area check after returning to the lobby.
- **Upgrade** — Extract the ZIP to a new folder. Copy only `config/` from v0.5. Data Collection stays off by default. [English guide](README.md#english) · [Privacy](README.md#privacy)

### Tiếng Việt

- **Achievements Unlocked** — App kiểm tra tiêu đề và nút Close qua hai khung hình rồi đóng thông báo. Lượt chạy kết thúc khi Maze Dive hiện lại.
- **SKIP trận thường và Boss** — Khi hiệu ứng làm sáng nền, app kiểm tra riêng nét chữ trắng của TURN. App vẫn cần thấy nút SKIP sáng ở hai khung hình và giữ nguyên giới hạn bấm lại.
- **Tune-up** — App thử thêm hai ngưỡng tương phản khi chữ số khó đọc. Hai lần đọc liên tiếp phải khớp trước khi ghi số dư hoặc thao tác. Sau khi mua, số dư phải giảm.
- **Relic** — Override gây sát thương dựa trên ATK nên không còn được ưu tiên như thẻ tăng ATK. App vẫn có thể chọn thẻ này khi chọn ngẫu nhiên.
- **Chọn Area** — App vuốt ngắn hơn khi gần đến mục tiêu, kiểm tra hai mép của hàng đang chọn và đọc lại Area khi về sảnh.
- **Nâng cấp** — Giải nén vào thư mục mới, chỉ chép thư mục `config/` từ v0.5. Tính năng lưu ảnh vẫn mặc định tắt. [Hướng dẫn](README.md#tieng-viet) · [Quyền riêng tư](README.md#quyen-rieng-tu)

## v0.5 · Windows x64

### English

- **Barter fix.** When RELIC OBTAINED covers an Event, MazePilot recognizes the reward banner and close control. It taps ×, waits until Next is active and continues. This also works when starting the session on the overlay.
- **Battle SKIP.** Checks the lit SKIP button and TURN on two frames. If a battle continues, the app can retry twice with at least 1.5 seconds between taps. Route recognition now checks the Boss and Risky prefixes. Relic recognition retries an empty title.
- **Speed.** Shorter waits in Performance and Balanced, with slower polling during long waits. Performance's normal active delay is now 0.10 seconds. Actual timing depends on ADB and the game.
- **Logs.** Added last and average run time, runs/hour, Ore/hour, SKIP taps, battles with SKIP, estimated SKIP and long waits. The estimate uses results within 8 seconds of a tap. The game does not confirm whether a tap caused the result.
- **Privacy.** Optional Data Collection is off by default. Consent is per profile and ends with the session. No automatic uploads. Select categories, skip near-duplicates, set a limit (500 MiB by default), review your local PNGs and optionally create a ZIP containing images only. Images may reveal personal information. Review them before sharing.
- **Diagnostics.** Removed automatic `last-error.png` writes. Local text logs and `screenshots/last-error.json` remain available. A ZIP export does not include these files.
- Extract into a new folder and copy only `config` from v0.3 or v0.4. Try one run in Observe only first. [English guide](README.md#english) · [Privacy](README.md#privacy)

### Tiếng Việt

- **Sửa lỗi Barter.** Khi RELIC OBTAINED che Event, app nhận diện thông báo và dấu ×, đóng thông báo rồi chờ Next sáng để bấm tiếp. Có thể bắt đầu phiên ngay tại thông báo đang kẹt.
- **SKIP trong trận.** Kiểm tra nút SKIP sáng và chữ TURN qua hai khung hình. Nếu trận vẫn tiếp tục, app có thể thử lại hai lần, mỗi lần cách nhau ít nhất 1,5 giây. App kiểm tra thêm chữ Boss và Risky khi đọc đường đi, đọc lại tên Relic nếu kết quả trống.
- **Tốc độ.** Giảm thời gian chờ ở Performance và Balanced, giảm tần suất kiểm tra khi chờ lâu. Performance có thời gian nghỉ cơ bản 0,10 giây khi đang thao tác. Tốc độ thực tế còn phụ thuộc ADB và game.
- **Nhật ký.** Thêm thời gian lượt gần nhất, trung bình, lượt/giờ, Ore/giờ, số lần bấm SKIP, số trận có SKIP, tỷ lệ SKIP ước tính và số lần chờ lâu. Tỷ lệ ước tính dựa trên kết quả xuất hiện trong 8 giây sau lần bấm cuối. Game không báo trực tiếp lần bấm có hiệu lực hay không.
- **Quyền riêng tư.** Ảnh mẫu mặc định tắt. Bạn quyết định có cho phép lưu theo từng hồ sơ trong một phiên. App không tự gửi dữ liệu. Bạn có thể chọn loại ảnh, bỏ qua ảnh gần trùng, đặt giới hạn (mặc định 500 MiB), xem ảnh và xuất ZIP chỉ chứa PNG. Kiểm tra và xóa ảnh nhạy cảm trước khi chia sẻ.
- **Chẩn đoán.** Bỏ tự động ghi `last-error.png`. Nhật ký chữ và `screenshots/last-error.json` vẫn lưu cục bộ. ZIP ảnh không chứa các tệp này.
- Giải nén vào thư mục mới và chỉ sao chép `config` từ v0.3 hoặc v0.4. Thử một lượt với Chỉ quan sát trước. [Hướng dẫn tiếng Việt](README.md#tieng-viet) · [Quyền riêng tư](README.md#quyen-rieng-tu)

## v0.4 · Windows x64

### Có gì mới

- **Tune-up** tìm các nút quanh vị trí dự kiến và đọc số dư theo vị trí biểu tượng Ore. Bộ nhận dạng chữ số nhỏ chạy trên CPU. Khi kết quả chưa rõ, app dùng OCR tiếng Anh có sẵn trong gói.
- **Chiến thuật** có tùy chọn tự bấm SKIP, bật mặc định. App kiểm tra chữ TURN, nút SKIP và màu trạng thái. App gửi tối đa một lệnh SKIP mỗi trận.
- **Area** vào thẳng Prepare nếu nhận ra Area đang hiển thị trùng với cấu hình. App vẫn kiểm tra lại Area trước khi bấm Explore.
- **Kéo thả** để đổi thứ tự mua Ore, đường đi và Relic. Danh sách tự cuộn khi kéo sát mép. Vẫn có nút Lên và Xuống.
- **Giao diện** có thêm nền đen Night Mode và chuyển đổi tiếng Việt / English ngay khi đang mở. Lựa chọn này áp dụng cho toàn app. Các dòng nhật ký mới trên đĩa dùng ngôn ngữ đang chọn.
- **Hiệu năng** có Eco, Balanced và Performance cho từng hồ sơ. Mặc định là Balanced. App giảm tần suất lấy ảnh khi chờ và bỏ bộ đệm khung hình cũ trước lần chụp tiếp theo.

### Sửa lỗi và kiểm soát mua Ore

- Xử lý trường hợp nhận diện Tune-up thất bại khi vị trí nút lệch nhẹ. Phân biệt Max, Use, LvMAX, nút bị khóa và ô thiếu nguyên liệu.
- Nếu chưa rõ tab, số dư hay nút mua, app chờ. Chỉ bỏ qua món đã nhận diện là không mua được. Chỉ cộng số lần mua khi quan sát được số Ore giảm.
- Ghi số Ore và cách đọc vào nhật ký. Khi dừng do lỗi nhận diện, app lưu ảnh và điểm khớp từng vùng tại `screenshots/last-error.png` và `screenshots/last-error.json` nếu đã lấy được khung hình hợp lệ.

### Khi nâng cấp

Đóng bản cũ, giải nén sang thư mục mới rồi sao chép thư mục `config` của v0.3. Kiểm tra thứ tự mua và thử một lượt ở chế độ **Chỉ quan sát** trước khi bật tự động. Tổng Ore dư sẽ mất khi xác nhận Done. Giao diện game cần để tiếng Anh.

Nhận diện chạy cục bộ, không cần API key, máy chủ AI hay GPU riêng. Bản này chưa có mô hình phát hiện đối tượng ONNX. Đã kiểm tra bằng ảnh từ video và ADB mô phỏng. Chưa kiểm chứng trực tiếp trên LDPlayer thật ở DPI 280.

### English summary

- Added English UI and logs, black Night mode, drag-and-drop priorities, per-profile performance modes and optional battle SKIP.
- Improved Tune-up recognition and balance checks. Unclear purchase controls now pause decision-making. The app checks your selected Area before opening the list.
- Extract into a new folder, copy the previous `config` folder and start with **Observe only**. Keep the game in English. Recognition runs locally without a paid API. The replay tests used recorded frames and simulated ADB.

## v0.3

- Chuyển sang giao diện desktop Qt Widgets và lưu cấu hình, nhật ký, ảnh lỗi bên cạnh MazePilot.exe.
- Hỗ trợ ADB ở 1920 × 1080 và 1280 × 720, nhiều hồ sơ, thu nhỏ xuống khay và F10 để dừng tất cả.
