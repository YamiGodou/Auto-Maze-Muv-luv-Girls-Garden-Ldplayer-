# MazePilot · Trạng thái dự án Auto Maze

**v0.10.1 Windows x64** · [Nhận diện nút](#stable09) · [TURN và icon](#stable081) · [Daily và Hybrid AI](#stable08) · [LvMAX và kết quả](#stable075) · [Classic và chuyển màn](#stable074) · [Event và Tune-up](#stable073) · [Quyết định Smart S2](#stable072) · [Rời Support và Shop](#stable071) · [Smart, phục hồi và treo máy](#stable07). Xem [changelog](../CHANGELOG.md), [D19](DECISIONS.md) và [hướng dẫn](../README.md#tieng-viet). Bản trước v0.6 (`fac8fe9`) là mốc Classic. Chưa đo hiệu suất treo máy trên LDPlayer thật.

Đã tái hiện rồi xử lý bằng phát lại [Odd Pit chỉ hiện RELIC LOST](#relic-lost), [Big Fish đọc sai chữ](#big-fish-ocr) và [Run bỏ qua Next](#run-next). Giữ kiểm thử [Prepare và Auto](#prepare-auto) cùng [các bố cục Relic cũ](#relic-layouts).

| Cần biết | Nơi đọc |
|---|---|
| Quy tắc cho Codex | `AGENTS.md` tại gốc repo mã nguồn |
| Cài đặt và lịch sử từng bản | [README](../README.md) · [CHANGELOG](../CHANGELOG.md) |
| Cam kết và vấn đề cần chốt | [DECISIONS](DECISIONS.md) |
| Bằng chứng game theo client | [GAME_KNOWLEDGE](GAME_KNOWLEDGE.md) |
| Chính sách đề xuất và cách đo | [MAZE_FARM_STRATEGY](MAZE_FARM_STRATEGY.md) |
| Thứ tự ưu tiên và điều kiện chuyển bước | [ROADMAP](ROADMAP.md) |

## Gốc và luồng mã

Repo [YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-) có mã nguồn ngay ở gốc. Dùng `git rev-parse --show-toplevel` từ thư mục làm việc. Không phát triển trong bản giải nén, `dist/` hoặc thư mục lưu các bản cũ. Mục lịch sử v0.2 có thể tra bằng `git show 044c7a0:README.md`. Changelog hiện bắt đầu từ v0.3 theo thứ tự thời gian.

| Thành phần | Vai trò và chỗ cần kiểm tra |
|---|---|
| `launcher.c`, `resources.rc`, `boot.py`, `build.py`, `requirements.txt` | Khởi động EXE, kiểm tra `--check`, đóng gói Python 3.12 x64, Qt và OCR. `downloads/` chứa ZIP đã phát hành. `build.py` sao chép cả `docs/`, chỉ đặt tài liệu có thể phát hành và ảnh hướng dẫn đã duyệt tại đây. |
| `desktop.py`, `style.py`, `language.py` | Giao diện PySide6, Anh/Việt, Light/Dark/Night, kéo thả, khay Windows và nhiều hồ sơ. F10 dừng tất cả khi cửa sổ có tiêu điểm. |
| `app.py` · `Session.loop`, `Slots` và `device.py` · `Device` | Phiên riêng từng thiết bị, ảnh và thao tác ADB cục bộ. Khi chạy tự động, hai ảnh phải cho cùng hành động và số dư liên quan. Kiểm tra ứng dụng Android ở trước khi gửi lệnh. Ghi thống kê rồi cập nhật trạng thái qua `Pilot.commit`. Có dừng, tạm dừng, phục hồi có giới hạn và chế độ quan sát. |
| `vision.py` · `Screen`, `Reader` | Chuẩn hóa khung hình về 1280 × 720, đổi lại tọa độ thiết bị khi bấm. OpenCV, mẫu `features.json`, mẫu số sảnh `area_digits.json`, bộ phân loại số danh sách và Ore `digits.json`, OCR Tesseract tiếng Anh trong `tessdata/`. Chạy CPU cục bộ. |
| `strategy.py` · `DEFAULT`, `validate`, `classify`, `Pilot` | Kiểm tra thiết lập, chọn hành động, xác nhận chuyển trạng thái. `decide` vẫn đọc trực tiếp `Screen` và trả `Action` có điểm bấm. Smart tách điểm và quy tắc sang `smart.py`. `watchdog.py` giữ lịch sử thao tác theo phiên. |
| `metrics.py`, `dataset.py` | Thống kê theo phiên, lịch sử CSV theo hồ sơ. Lưu ảnh có đồng ý riêng, lọc trùng, giới hạn dung lượng, xuất ZIP thủ công. Xem [quyền riêng tư](../README.md#quyen-rieng-tu). |
| `test_pilot.py`, `test_privacy.py`, `test_desktop.py`, `test_smart.py`, `test_watchdog.py` | Mô phỏng và phát lại, quyền riêng tư, thời gian, hồ sơ và giao diện. Xem [cách chạy](../README.md#build). |

Cấu hình portable nằm trong `config/desktop.json`, `config/settings.json` và `config/player-*.json` cho hồ sơ bổ sung. `validate` chỉ lấy khóa trong `DEFAULT`, kiểm tra kiểu và yêu cầu thứ tự Route, buff là hoán vị hợp lệ. Thêm một khóa chiến thuật lạ vào JSON sẽ không kích hoạt tính năng. Từ v0.9.1 áp dụng D24 khi mở lại. Chấp thuận ghi ảnh không được lưu vào cấu hình.

Tra `logs/session.log`, `previous.log` sau luân chuyển, `error.log` nếu có và `screenshots/last-error.json` khi chẩn đoán. Hồ sơ phụ có thư mục con riêng. Bản này không tự tạo `last-error.png`. Ảnh mẫu nằm trong `dataset/` khi người dùng bật. Mốc chờ chưa nhận diện 8 giây khác lỗi không tiến triển quá 100 giây ở chế độ tự động. Đối chiếu theo phiên, không nhập lặp các đoạn log đã xuất nhiều lần.

<a id="behavior"></a>

## Hành vi hiện tại và chênh lệch với đề xuất v1.0

Bảng phản ánh **v0.6 và chế độ Classic**, chưa hàm ý đã thử thành công mọi nhánh trên game. Giá trị mặc định có thể khác hồ sơ đang dùng.

| Luồng | Mã v0.6 | Khoảng cách với đặc tả |
|---|---|---|
| Area và đội | Mặc định 50, 1 lượt. Nhập Area nguyên dương đã mở khóa, 0 lượt để lặp. Đội sẵn có. Đọc từng chữ số ở sảnh, dò hàng theo thứ tự, kiểm tra ở Quest Preparation trên hai khung trước Explore. | Đã triển khai [D09](DECISIONS.md). Chưa có ảnh thật trên 200, chưa biết danh sách đã clear hay độ khỏe đội. Eco, Balanced và Performance chỉ đổi nhịp xử lý. Chưa có Auto Area. |
| Route | `Screen.route` chỉ xét cột SELECT. `Pilot.decide` ưu tiên **Boss → Unknown → Event → Risky Battle → Battle → Shop → Rest → Help**. Người dùng đổi thứ tự năm mục giữa. Cùng loại thì ưu tiên hàng gần vị trí đang chọn. Unknown dựa OCR chứa `unk` hoặc `???` khi khớp mẫu yếu. | Boss được ưu tiên cả khi còn lựa chọn khác. Chưa phân biệt Boss bắt buộc, chưa chấm điểm theo HP, tiến độ, Ore hay Relic. Chưa có nhánh riêng cho Random hoặc Craft. |
| Event | `Screen.event` tìm khung kết quả và Next sáng. Giữ chọn phương án đầu trong bố cục cũ. `Screen.relic_popup` xét kết quả độc lập với Route. Sau đóng, xác minh Next hoặc bản đồ. | Chưa đánh giá nội dung hay hậu quả. Event như Barter có thể làm phát sinh trao đổi dù bỏ Shop giữa lượt. |
| Relic | `classify` xét OCR của ba thẻ, ưu tiên **Tatsumiya Ore → Speed → ATK** theo cấu hình, lấy thẻ đầu khớp nhóm cao nhất. Không khớp thì ngẫu nhiên và giữ lựa chọn khi chờ. Override bị loại khỏi ưu tiên ATK, vẫn có thể được chọn ngẫu nhiên. | Từ khóa Ore có thể xuất hiện trong điều kiện bất lợi. Chưa định giá theo dấu tăng/giảm, tier, số lượng, cộng dồn, số trận còn lại hoặc khả năng sống sót. |
| Shop và hỗ trợ | Rời Shop giữa lượt, bỏ qua hỗ trợ khi nhận ra nút rời, giữ đội hiện có. | Chưa tính giá trị mua so với giữ Ore, chưa có công thức Craft hay chọn Help theo trạng thái đội. |
| Trận và SKIP | Mặc định bật. Cần TURN và SKIP sáng qua hai khung hợp lệ, kể cả Boss. Tối đa ba lần mỗi trận, cách ít nhất 1,5 giây. Kết quả trong 8 giây sau lần bấm cuối là ước tính. | Không có xác nhận riêng từ game. Chưa đo được xác suất thắng hoặc lượng HP mất theo loại trận. |
| Tune-up | `Pilot.tune` mặc định `spend=true`, `extra=false`, MAX. Danh sách ban đầu gồm `202` Mining / Technical Report rồi `100` Type Gear / Physical / Sensor. Có 42 vị trí Daily I/II, Type Gear, Mining, Artifacts. Bỏ qua LvMAX và nút không mua được. Chờ khi chưa rõ tab, nút hay số dư. Sau mua phải thấy Ore giảm. | Chưa định giá chi tiết theo cap, giá, tồn kho và tiền tệ. Disk và Unit chưa hỗ trợ. **Tắt tự mua vẫn có thể bấm Done và xác nhận bỏ Ore dư**. Hết lựa chọn cũng có thể Done. Đặc tả muốn dừng khi tắt tự mua. Chưa đổi hành vi này. |
| Kết thúc và số liệu | `complete` khi trở lại Maze Dive sau Tune-up. [Đo Ore/phút](MAZE_FARM_STRATEGY.md#measure) và lịch sử theo hồ sơ từ Explore. | Chưa tách Clear, Defeat, thoát sớm, bị ép kết thúc và can thiệp tay. Chưa phân nhóm theo đội hoặc chính sách. |

## Mức kiểm chứng

| Nguồn | Phạm vi và kết quả | Chưa chứng minh |
|---|---|---|
| Log chơi thật trước v0.5.1 | Bốn tệp `session.log` có phần đầu trùng nhau. Dùng đoạn 970–1508 của bản dài nhất, SHA-256 bắt đầu `3956b324e5`. Ba lượt Area 50 dài 274,8 / 252,7 / 247,9 giây. Ghi 37 trận có SKIP, trong đó có 9 Boss. Ảnh đầu Tune-up tương ứng 1555 / 1312 / 2091 Ore. Cả ba log cuối Tune-up còn 0. | Không coi là ba Clear tự động. Có khả năng can thiệp tay tại Achievements Unlocked. Một lần OCR đổi 1585 sang 1555 trong cùng giây trước mua, chưa chứng minh mất 30 Ore. Chưa đủ để xếp hạng chính sách. |
| Phát lại khi chuẩn bị v0.5.1 | Đối chiếu 152 ảnh gốc 1080p từ 12 ZIP phân nhóm có thể đọc. Gồm 50 ảnh trận, trong đó 48 ảnh cho hành động SKIP, 2 cho chờ trận. Có kiểm tra popup, ảnh tối và ADB mô phỏng. | Đây là số ảnh và hành động dự kiến, không phải tỷ lệ bỏ qua thành công trên 50 trận. Tên thư mục không thay cho nhãn thủ công. |
| Bổ sung `routes2.zip` sau phát hành | Thêm 17 ảnh 1080p, nâng bộ ba lượt lên 169 PNG khác nhau theo SHA-256 trong 13 ZIP. Trên 17 ảnh mới, `Screen.route` khớp 36/36 ô với nhãn đọc thủ công, `Pilot.decide` mặc định khớp 4 thao tác chọn và 13 thao tác vào trong log. | 17 ảnh ứng với 16 bước riêng biệt. Không tính chọn rồi vào cùng một bước thành hai quyết định. |
| Phát lại bản đồ bằng v0.5.1 | 33 ảnh từ hai ZIP Route và 9 bản đồ từ hai ZIP Boss. 78/78 nhãn ô, vị trí SELECT và hành động trên 42/42 ảnh đều khớp. Thử lại trên bản thu nhỏ 720p cho cùng kết quả. Xem [bằng chứng D2](GAME_KNOWLEDGE.md#routes). | Có ảnh cho 39/42 bước chọn đường trong log, ba bước có cả ảnh chọn và ảnh vào. Thiếu ảnh ở lượt 1 bước 1 và 3, lượt 2 bước 1. Chưa có Unknown, Random hoặc Craft trong cột SELECT. Đây là kiểm tra tĩnh trên mẫu do app lưu, chưa chứng minh độ chính xác khi chạy thật hoặc hiệu quả farm. |
| Kiểm thử tự động khi lập hồ sơ | Bản sao sạch mã `0d3d3e3` trên Linux, Qt offscreen, `MAZE_FRAMES` có ảnh 720p và bộ thử phóng 1080p, ADB mô phỏng. `python3 -B -m unittest discover -v` đạt **60/60**. | Không có LDPlayer thật. Không kiểm thử các tính năng chỉ nằm trong đặc tả. |
| Kiểm tra Windows trước đây | Bộ chạy đóng gói qua Wine, 59 đạt và 1 bỏ qua do hệ điều hành không tạo liên kết thư mục cho ca riêng tư. | Cần xác minh lại trên Windows thật, khay hệ thống, liên kết thư mục và nhiều giả lập. |

### v0.10.1 · Tune-up
- Phát lại PNG Disk 004130 gốc 1080p và bản thu nhỏ 720p. Đọc đúng 0/2, ghi nhớ tab 02 rồi Done khi chỉ chọn Disk. Chưa đo LDPlayer. Kiểm tra thời gian từ lượt thứ hai, giữ riêng lượt lập kỷ lục và lượt hết hạn cache.
- Cần đối chiếu log New Clear record với ảnh trước và sau vượt tầng. Lượt tiếp quản không có Area xác nhận khi Explore nên không cập nhật mốc.

### v0.10 · Thông báo GitHub, phục hồi Smart và Hybrid Offline
- LDPlayer 23–24/12/2026, Area 100 Smart Ore Balanced Overnight. 10/10 Clear, 12.409 Ore trước chi tiêu trong 3.279 giây. Cache đầu phiên 0, Tune-up 117,84 giây rồi trung bình 14,37 giây. Disk báo Unavailable cả 10 lần, thiếu xác nhận limit 0. PNG Disk 004130 (79 Ore, 0/2) tái hiện trên v0.10. OCR ngưỡng 175 thêm ký tự | trước Today's Limit nên daily_exhausted trả False và skip_item không đánh dấu hết lượt. Cắt riêng phần số đọc đúng 0/2 ở 5 ngưỡng. Chưa sửa mã. Hybrid từ chối 13/13 TURN. Không suy ra độ chính xác từ tỷ lệ từ chối.

- Xem D26 và CHANGELOG. Tệp updates.py chỉ đọc bản stable. Desktop tự kiểm tra lúc chạy thật, không trong --check. Phải nâng cấp thủ công từ v0.9.1. Không thay chính sách chọn Event hay ưu tiên tiêu Ore.
- Linux 161/161 với ADB mô phỏng và 720p cùng bản phóng 1080p. Thử riêng thông báo Qt bằng phản hồi giả và truy vấn GitHub thật trước khi phát hành. Ba ảnh Next của events.zip được dịch nút sang trái 90 và lên 100 px ở 720p, nhận đúng cả ba. Đây là biến đổi mô phỏng, không phải phiên game mới.
- Trên Linux, 20 lần sau khởi động với cùng khung video 303 s, trung vị riêng event(next_only=True) 0,43 ms bình thường và 4,69 ms khi dịch nút. Không gồm chụp ảnh hoặc điều khiển ADB. Chưa có benchmark RAM, phiên farm thật hay dữ liệu v0.9.1 mới để kết luận tăng Ore/phút.
- Cần thử chuyển phiên bản trên Windows thật và đối chiếu session.log cùng runs.csv. Popup mơ hồ có thể vẫn cần can thiệp.
- Windows x64 qua Wine đạt 160/161, bỏ qua kiểm thử liên kết thư mục. Truy vấn API HTTPS bằng Python Windows đóng gói thành công.

<a id="stable09"></a>

### v0.9.1 · Tune-up và thống kê

Xem D24–D25 và CHANGELOG. Windows x64 qua Wine đạt 150/151, bỏ qua test_redirected_category do không tạo được liên kết thư mục. MazePilot.exe --check đạt. Linux đạt 151/151 bài với ảnh 720p và phóng lên 1080p, ADB mô phỏng. Phát lại sáu ảnh Daily tại hai mức 0/14 và 0/5 đều nhận đúng hạn mức đã hết. Chưa đo trên LDPlayer thật, chưa xác minh mục tiêu 5–10 giây. Cần kiểm tra chuyển ngày bằng cách dừng và chạy lại phiên.

### v0.9 · Nhận diện nút và đo chiến thuật
- 22/12/2026 22:11–23:04 · Area 100 Smart Balanced. Phiên mở vào Tune-up còn 40 Ore, trở về sảnh được tính một lượt. CSV chỉ có 9 lượt mới (Run 2–10), đều Clear, 11.883 Ore trước chi tiêu, 129 lần SKIP cho 129 trận, 128 kết quả trong 8 giây. Cần kiểm thử cách tính lượt khi tiếp tục phiên dở và đối chiếu bộ đếm với CSV. Chưa sửa logic.

- Xem CHANGELOG và D23. Phát lại riêng bộ phân loại kết hợp OCR trên 12 vùng nút cho 4/4 Next, 4/4 Leave, 2/4 Status. Mỗi nhóm có ba vùng dùng tính tâm lớp và một vùng giữ lại. Vùng giữ lại của Status chưa xác nhận được. Mẫu quá nhỏ để ước tính hiệu quả trên lượt mới.
- Cần kiểm tra trực tiếp LDPlayer, nhất là nhịp bắt đầu trận, màn có hai nút và thông báo thưởng. Đo thời gian cả phiên, tỷ lệ can thiệp và số lần thử lại với cùng cấu hình v0.8.1.

<a id="stable081"></a>

### v0.8.1 · TURN và icon

- Mẫu một lớp từ 22 ảnh Battle và Boss Battle. Giữ bước kiểm tra nút SKIP, chỉ xét thêm chữ TURN trong phạm vi 8 px sau khi cách cũ thất bại. Bộ đối chiếu 21 ảnh khác có 21/21 nhận đúng trên ảnh gốc. Mô phỏng nền sáng dịch chữ 5 px được 19/21, từ chối 21/21 khi làm tối nút. Chưa kiểm thử trên LDPlayer.
- Sau Route và Battle End giảm khoảng chờ trước khi kiểm tra từ 300 xuống 220 ms ở Performance và từ 480 xuống 352 ms ở Balanced. Giữ xác nhận hai ảnh. Xem README về icon và CHANGELOG về đọc lại Achievements.

<a id="stable08"></a>

### v0.8 · Daily và Hybrid AI
- Thử độ ổn định khi đã mua hết (D21), LDPlayer 21/12/2026 23:23:28 đến 22/12 00:15:54, Smart S2 Balanced Area 100. CSV ghi 10/10 hoàn tất, ước tính Clear, 12.407 Ore đầu Tune-up, 10 xác nhận bỏ dư, không mua. Cache trống, lượt đầu kiểm tra 30 LvMAX mất 107,56 giây cho Tune-up, 9 lượt sau trung bình 29,73 giây. Log có 20 nhóm Daily 5 món, không ghi hybrid+ocr. Khóa bấm lặp khi vào Maze tự hết sau 5 giây.
- Kiểm thử tự động Linux đạt 142/142, gồm kiểm tra nhóm Daily, phủ quyết nút giao dịch và xác minh lại bằng OCR.

- Xem D20 và CHANGELOG. Kiểm tra lại thời gian Tune-up khi đã hết Daily trên cùng hồ sơ. Hai lượt cuối bản trước mất 38,95 và 36,64 giây. Chưa đo v0.8 trên LDPlayer.
- Mô hình tâm lớp dùng 4 vùng tiêu đề từ 3 ảnh. Ba vùng từ 3 ảnh khác đều được phân lớp đúng. Phát lại 6 ảnh gốc thành công, một lần đọc lại khớp chữ thay cho suy luận qua khoảng cách. Không tăng số ảnh xử lý được trên bộ này. Từ chối 240 tiêu đề âm tính tổng hợp. Riêng phân lớp 900 lần trên Linux có trung vị 0,041 ms và P95 0,121 ms, chưa gồm OCR.
- Cần ảnh thực tế khi thua. Giữ unknown nếu thiếu bằng chứng, không thay đổi CSV cũ.

<a id="stable075"></a>

### v0.7.5 · LvMAX và kết quả

- LDPlayer, log và CSV v0.7.5 ngày 21/12/2026 từ 09:34, Performance. Mỗi Area có thêm một lượt stopped do người dùng bấm dừng để chuyển Area và xuất log, loại khỏi phép tính. Area 200 có 6 lượt complete đều unknown, 0 Ore, không có thao tác SKIP. Cần ảnh trận và Search Results để đối chứng. Area 100 Smart có 6 lượt complete được app đọc Clear, 7.632 Ore đầu Tune-up trong 2.038,64 giây, 224,62 Ore/phút. Ba lượt cuối ghi xác nhận bỏ tổng 3.162 Ore. Người dùng xác nhận đã mua hết Daily và nâng tối đa cả ba nhóm còn lại. Xem K23 trong GAME_KNOWLEDGE.md.

- Linux đạt 140/140. Windows qua Wine đạt 139/140, bỏ qua test_redirected_category vì môi trường không tạo được liên kết thư mục.

- Đã triển khai [D19](DECISIONS.md). Bộ nhớ trong config theo hồ sơ, cột result trong logs/runs.csv, cảnh báo dung lượng và nhịp kiểm tra SKIP đầu trận Performance từ 250 xuống 150 ms trong cửa sổ 6 giây trước lần bấm đầu. Không thay khoảng cách thử lại hay giới hạn số lần.
- Đối chứng trước nâng cấp, 9 lượt Area 100 trong phiên 18:48:20. Từ số dư đầu tới về sảnh mất 632 giây trên 3121,7 giây. Phát lại chuỗi LvMAX bằng Pilot bỏ qua 119/139 lần kiểm tra trùng. Chưa đo thời gian tiết kiệm trên máy thật.
- Phát lại Search Results đủ tiến độ đọc đúng 15/15. Đã thử chữ DEFEAT tổng hợp, kiểm tra tín hiệu mâu thuẫn, hồ sơ khác, hết hạn lượt và CSV cũ. Cần đối chiếu ảnh thua thật và xác minh hiệu quả qua đêm, nhất là tỷ lệ chưa rõ. Không suy ra xác suất thắng từ số lần về sảnh.

<a id="stable074"></a>

### v0.7.4 · Classic và chuyển màn

- Log Classic ghi quá số lần thử ở kết thúc trận 21:15:40, vào Event 21:24:38 và Done 21:29:53. Số dư cuối từ 1974 → 1119 → 19 → 0. Không xác định được nguyên nhân màn chậm hay game không nhận lệnh. Ảnh Acid có Take Ore và Escape, chưa thấy log chọn hàng ở lần kẹt.
- Đã triển khai [D18](DECISIONS.md) và [kiểm tra chuyển màn](MAZE_FARM_STRATEGY.md#overnight). Linux 136/136, Windows qua Wine 135 đạt, bỏ qua test_redirected_category vì thiếu liên kết thư mục. Mô phỏng riêng Done → sảnh sau 4, 9, 25 và 60 giây ghi đúng một lượt ở cả bốn ca, số lần chạm lần lượt 1, 2, 3, 3.
- Chưa thử trực tiếp trên LDPlayer. Kiểm tra nhiều lượt liên tiếp, số dư, màn chuyển chậm và trường hợp mất lệnh. Classic vẫn có thể dừng nếu không tiến triển sau 100 giây.

<a id="stable073"></a>

### v0.7.3 · Event và Tune-up

- **Phân tích phiên v0.7.2**. Area 70, Smart S2 Safe, Overnight, dự phòng Classic bật. Khóa thao tác lúc 11:21:03 đã tự tiếp tục lúc 11:21:08. Ở 7/15, 422 Ore, vào Event 11:23:32. Chưa xác nhận được hàng lúc 11:23:33. Theo dõi từ 11:23:47 đến Next lúc 13:48:28. Không có bằng chứng lặp chạm trong khoảng chờ này. Thiếu ảnh nên chưa biết tên Event, bố cục hoặc nguyên nhân nhận lại màn.
- **Đã triển khai**. Xem [đọc lại Event và giới hạn](MAZE_FARM_STRATEGY.md#overnight). Nhật ký thêm số hàng khi kẹt và chuỗi thao tác khi khóa. Danh mục 44 món, giữ khóa và thứ tự cũ. Thêm 020 cho Update Disc và 030 cho Update Unit.
- **Kiểm thử**. Linux 134/134, Windows qua Wine 133 đạt, bỏ qua test_redirected_category do thiếu liên kết thư mục. Mô phỏng Event một và bốn hàng, mất viền, tắt dự phòng, vòng chín bước, danh mục và trạng thái mua. Phát lại 346 khung cũ gồm nhiều bản cùng cảnh quy về 720p, không có thao tác OCR 2. Chưa xác minh trên LDPlayer thật. Cần đối chiếu Event bị kẹt và giao dịch ở MAX trên hai tab mới.

<a id="stable072"></a>

### v0.7.2 · Smart S2

- **Trong mã**. [D16](DECISIONS.md) và [quy tắc S2](MAZE_FARM_STRATEGY.md#smart-s2) xử lý Barter, Event lạ, Relic thiếu chữ và Route thiếu tên. Tìm `Smart S2`, `Classic fallback ON/OFF` và hành động sau đó trong nhật ký. Không đổi mặc định Classic, cấu trúc hồ sơ hay quyền mua Shop.
- **Tự động**. Linux 130/130 đạt. Windows qua Wine 129 đạt, bỏ qua `test_redirected_category` vì hệ điều hành không tạo được liên kết thư mục. Có kiểm thử mô phỏng ADB, Barter → Refuse một lần → Next, đảo vị trí nút, nhãn dài, tùy chọn khôi phục và dự phòng độc lập, thẻ trống, mất Ore và bản đồ thiếu tên.
- **Phát lại**. Trên 169 ảnh cũ ở mỗi cỡ 720p và 1080p, Smart xử lý 7 màn chọn Event và 3 màn Next, không đưa ra thao tác Event trên 159 ảnh còn lại. Mẫu Barter ở hai cỡ là ảnh mô phỏng theo bố cục E04. Không dùng bộ này để suy ra độ chính xác trên game mới.
- **Cần kiểm tra**. Chưa thử bản này trên LDPlayer thật, chưa có PNG gốc màn chọn Barter để chạy OCR, chưa xác minh điều gì xuất hiện sau Refuse. Khi thiếu dấu hiệu, cả ba nhánh vẫn có thể theo dõi lâu. Kiểm tra thực tế theo [lộ trình](ROADMAP.md).

<a id="stable071"></a>

### v0.7.1 · Xác nhận chuyển màn trong Smart

- **Đã triển khai** [D15](DECISIONS.md) và [quy tắc Leave](MAZE_FARM_STRATEGY.md#exit071). Nhật ký phân biệt màn chọn hỗ trợ, danh sách hỗ trợ, Shop, chờ và thử lại. Không thay đổi Classic hay quyền mua.
- **Kiểm thử**. Linux 123/123 đạt. Windows qua Wine 122 đạt, bỏ qua `test_redirected_category` vì hệ điều hành không tạo được liên kết thư mục. EXE vượt qua `--check`. ADB và đồng hồ mô phỏng gồm bảng đứng yên, thay nội dung, khôi phục tắt, hai khung lệch và vòng lặp.
- **Phát lại**. Hai chuỗi hỗ trợ → Shop → bản đồ bên dưới đều gửi hai Leave rồi chọn Route, ở 720p và bản phóng 1080p. Thử bốn ảnh hỗ trợ và Shop với bốn độ dịch ở mỗi cỡ, 32/32 đúng loại. Trên 169 ảnh đối chứng mỗi cỡ, bộ dò mới không đề xuất Leave. Trung vị riêng bước `maze_exit` trên ảnh Shop cũ khoảng 0,35 ms (Linux, OpenCV một luồng, 501 lần, không cần OCR). Chưa đo CPU/RAM của cả phiên thật.
- **Log thực tế Area 70 · Safe + Overnight**. Phiên 09:08:24 hoàn tất 5 lượt, 5329 Ore trong 1783 giây. Phiên 09:56:06 hoàn tất 5 lượt, báo dư tổng 4056 Ore ở Tune-up lượt 2–5. Hai log có 21 cặp Support → Shop rồi tiếp tục. Lượt 6 phiên sau vào Event 10:26:39, kiểm tra lại 10:26:41, theo dõi 10:26:55. Ảnh [E04](GAME_KNOWLEDGE.md) cho thấy Barter. Mô phỏng nhãn đúng với cả hai trạng thái dự phòng Classic đều trả về wait do thiếu quy tắc Refuse và lọc trade. Log không cho biết OCR thực tế hay trạng thái dự phòng. Đây là chẩn đoán trên S1 trước v0.7.2.
- **Cần kiểm tra** trên LDPlayer với Smart ưu tiên Ore ở Area 60. Đối chiếu nhật ký sau Boss tới Route kế, gồm cả lần thử lại và can thiệp tay. Chưa kiểm thử qua đêm hoặc có ảnh ADB gốc của phiên K22. Bảng mới hoặc không ổn định vẫn có thể khiến app chờ.

<a id="stable07"></a>

### v0.7 · Smart Strategy, Smart Recovery, Watchdog và Overnight Mode

- **Lỗi v0.7 · Smart kẹt ở Shop** ([K22](GAME_KNOWLEDGE.md#core)). Log Area 60, Smart S1 ưu tiên Ore, 1080p sau Boss. Lúc 00:02:48 app đã gửi Leave, 00:02:49 Watchdog khóa thao tác lặp. Log kết thúc tại đây. Hỗ trợ và Shop dùng chung khóa `leave` và tên nhật ký nên chưa rõ màn đầu hoặc game có nhận lần chạm đó không. Hai cặp Leave ở 23:19:18–20 và 23:20:39–41 trước phiên Smart đều đi tiếp.
  - **Phát lại với ADB mô phỏng**. Ghép từng ảnh hỗ trợ cũ (giây 181 hoặc 187) → Shop (195) → bản đồ (234), phóng từ 720p lên 1080p và chuyển ảnh sau mỗi lệnh. Classic gửi cả hai Leave rồi chọn Route. Smart ưu tiên Ore chỉ gửi lần đầu rồi khóa ở Shop trên cả hai chuỗi. Giữ nguyên Shop 120 giây ở 720p và 1080p cũng chỉ gửi một lần. Dịch ảnh 720p xuống 5 px gây `wait` trong thử nghiệm riêng, chưa thấy dấu hiệu này ở cuối log.
- **Trong mã**. Kế thừa [Smart S1](#checks07), bổ sung [phục hồi và giới hạn](MAZE_FARM_STRATEGY.md#overnight). Mốc dừng 30/100 giây không áp dụng trong lúc Smart đang theo dõi. Bật riêng theo hồ sơ. Mặc định dùng Classic. CSV giữ cấu trúc cũ, có thể gặp trạng thái `interrupted`. Tệp log phân biệt chiến thuật, số lần thử phục hồi và tốc độ tính cả phiên.
- **Kiểm thử**. Linux 113/113 đạt. Windows qua Wine 112 đạt, bỏ qua `test_redirected_category` vì hệ điều hành không tạo được liên kết thư mục. EXE qua `--check`. ADB và thời gian mô phỏng gồm mất kết nối hơn 100 giây, đổi thiết bị, giao dịch không rõ, vòng lặp, Retry giãn nhịp, lớp phủ thay đổi và mở game từ launcher. Đã kiểm tra trang chiến thuật tiếng Anh, tiếng Việt và nút ! bằng Qt offscreen.
- **Phát lại**. Trên 169 ảnh gốc và bản thu nhỏ 720p, bộ dò thông báo bổ sung không đề xuất thêm thao tác. Cả hai cỡ cho cùng số lượng lựa chọn Smart trong bộ mẫu. Thử nhận diện bốn nhãn trung tính trên bảng thông tin tổng hợp với OCR thật, chưa xác minh chúng trên thông báo mới trong game.
- **Việc tiếp theo**. Chưa có số liệu đủ cho phiên dài trên LDPlayer v0.7. So sánh với [10 lượt v0.6](#checks06) và đo cả thời gian máy bị kẹt trên phiên 8–12 giờ theo [lộ trình](ROADMAP.md). Cần ảnh và kết quả thật để đánh giá các popup lạ, tỷ lệ khôi phục và sai số chiến thuật. Không tự tăng quyền bấm, mua hoặc đổi ưu tiên.

<a id="checks07"></a>

### 0.7-preview · Smart và treo máy

- **Trong mã**. Xem [phạm vi S1](MAZE_FARM_STRATEGY.md#smart-preview), D13 và [cách bật](../README.md#tieng-viet). Phiên Smart có dòng `Smart S1` trong log. CSV giữ cấu trúc cũ. Chỉ dùng quy tắc và nhận diện tại máy. Mặc định Classic. Không tự bật thu ảnh. Tệp cấu hình hỏng riêng phần Smart sẽ dùng Classic nếu các trường cũ hợp lệ.
- **Kiểm tra tự động**. Linux 98/98 đạt với Qt offscreen, ảnh phát lại và ADB mô phỏng. Windows qua Wine 97 đạt, 1 bỏ qua do không tạo được liên kết thư mục cho `test_redirected_category`. EXE qua `--check`. Kiểm tra mở tab, nút !, lưu và quay lại Classic. Mô phỏng 8 giờ chưa nhận ra màn, không gửi thao tác, sau đó xác minh hai khung Event có Leave và gửi một lần. Thử đổi nhãn giữa hai khung, đổi ứng dụng, tắt phục hồi, không bấm lại lựa chọn.
- **Ảnh đối chiếu**. Linux và bộ Windows qua Wine, 42 ảnh D2 1080p cùng bản thu nhỏ 720p. Tiến độ khớp 42/42, HP thấp nhất trong biên 3 điểm. Ore khớp 41/42 ở 1080p, một ảnh có 353 trả về chưa rõ. 720p khớp 42/42. Mỗi kích thước nhận đúng 7 cặp lựa chọn E01–E03 và 3 Next. Hồi quy trên Linux với 169 ảnh mỗi kích thước không nhận nhầm popup và không bấm Event trên 159 ảnh ngoài Event. Đây là mẫu hiệu chỉnh, chưa có tập kiểm chứng độc lập.
- **Còn mở**. Chưa chạy Windows với LDPlayer thật hay thử qua đêm. Theo dõi không làm game tự thoát hộp thoại lạ. Chưa đo Ore/phút, tác động CPU/RAM, tỷ lệ kẹt hoặc hậu quả lựa chọn mới. Thử theo [lộ trình](ROADMAP.md) trước khi xem xét phát hành. Giữ v0.6 cho nhu cầu ổn định.

<a id="checks06"></a>

### v0.6 · lịch sử và tốc độ theo số dư đầu Tune-up

- **Trong mã**. `Session.loop` hoàn tất dòng lịch sử khi về sảnh, dừng hoặc lỗi có xử lý. Mất điện hoặc kết thúc tiến trình đột ngột có thể mất dòng đang chạy. Không nhập lại log cũ. Xem [hướng dẫn](../README.md#tieng-viet). `fallback_reads` đếm các lần xử lý popup bằng khoảng cách chữ hoặc nền. `recoveries` gồm xử lý Auto, Home, thử ×, kết nối lại và mở lại game. Đếm nỗ lực, không suy ra thành công.
- **Ngoại tuyến**. Linux, Qt offscreen, ảnh phát lại và ADB mô phỏng đạt 84/84. Bộ Windows qua Wine đạt 83/84, bỏ qua `test_redirected_category` vì hệ điều hành không tạo liên kết thư mục. `MazePilot.exe --check` đạt. Đã kiểm tra số dư 0, số thiếu, nguồn Search Results riêng, tổng có trọng số thời gian, tạm dừng, lượt gián đoạn, tệp không hợp lệ, tách hồ sơ và xuất CSV.
- **Hồi quy**. Kiểm tra ngoài bộ unit test ở 720p và 1080p với 7 Area, các bố cục Relic và màn Run. Trên 169 ảnh đối chứng ở mỗi kích thước, không nhận nhầm popup, phân loại 3 Next, 7 tùy chọn và 159 trường hợp không bấm.
- **Chạy thực tế sau phát hành**. Phiên 17/12/2026, 21:38:09–22:32:29, Area 60, Balanced, 1920 × 1080. Hai CSV giống nhau (SHA-256 bắt đầu `d1d8129c3e5d`). Chỉ lấy 10 dòng dữ liệu cuối khớp `session.log` dòng 9470–11299 (`a7102aca6350`). Ba lượt trước phiên gồm hai lượt dừng và một lượt hoàn tất. Traceback 100 giây không ghi giờ, khớp mã v0.5.3, không có lỗi tương ứng trong phiên này. Cảnh báo đầy kho ảnh lúc 21:22:55 ở phiên trước. Chưa xác nhận có ảnh cho 10 lượt.
- **Kết quả**. Cả 10 về sảnh, không suy ra Clear. Search Results trùng số dư đầu Tune-up theo CSV, 25 lần mua đều thấy số dư giảm và cả 10 lượt còn 0. Tổng 10 758 Ore trên 3193,91 giây Explore → sảnh, đạt 202,10 Ore/phút. Trọn phiên 3260 giây đạt 198,00 Ore/phút. Lượt 6 kết thúc sau Risky Battle, lượt 7 chỉ có 319 Ore sau Boss. Cần ảnh kết quả trước khi gán nhãn.
- **Độ ổn định**. 128 trận có SKIP gồm 28 Boss, 133 lần bấm. Tất cả có kết quả trong 8 giây sau lần bấm cuối, chưa chứng minh nguyên nhân. 6 lần đóng Relic qua OCR đều có Next, không ghi nhận phục hồi. Không có đủ dữ liệu để đo số popup bị bỏ sót.
- **Tune-up**. Từ số dư đầu đến sảnh 700,23 giây, trong đó 593,32 giây trước lần mua đầu. Cùng 3 mục Mining và 12 mục Type Gear được ghi LvMAX ở cả 10 lượt. Đoạn mở Mining → mở Artifacts mất 36–39 giây/lượt, tổng 371 giây kể cả đổi tab. `Pilot.commit` xóa `skipped` cuối lượt. Đề xuất thử giảm kiểm tra lặp có xác minh lại, tách LvMAX khỏi trạng thái tạm không mua được. Chưa thay logic hoặc xác định thời gian tiết kiệm.

<a id="checks054"></a>

### v0.5.4 · nhận diện kết quả và phục hồi

**Đối chiếu sau phát hành**. Người chơi báo 5 lượt liên tiếp chưa thấy lỗi. Dùng riêng dòng 8212–9089 của log có SHA-256 bắt đầu `94bbc8762977`, từ 16:41:30 đến 17:06:22. Cả 5 lượt Area 60 về sảnh, số dư đầu Tune-up theo log lần lượt 1434, 391, 1085, 1550, 1721 và cuối mỗi lượt đều 0. Tổng 6181 Ore trên 1469 giây Explore → sảnh, đạt 252,46 Ore/phút. Tính cả khoảng giữa lượt và chuẩn bị đầu phiên là 1492 giây. Chưa đối chiếu ảnh số dư, can thiệp tay hoặc nhãn kết cục. Không quy thành 5 Clear.

- 64 trận có SKIP, gồm 15 Boss, 67 lần bấm. Cả 64 có kết quả trong 8 giây sau lần bấm cuối, chưa chứng minh SKIP thành công tuyệt đối. Cả 4 lần đóng Relic đều có Next tiếp theo, 3 lần OCR và 1 lần dựa vào khoảng cách chữ. Không thấy cảnh báo chờ nhận diện 8 giây.
- Từ số dư đầu đến lúc về sảnh khoảng 235 giây, trong đó 168 giây đến lệnh mua đầu tiên. Log có 57 lần bỏ qua LvMAX trong toàn bộ Tune-up. Chưa tách được thời gian chuyển tab, đọc số và tải game. Chưa có căn cứ bỏ kiểm tra hoặc đổi thứ tự mua.

- **Trong mã**. Xét dấu ×, nền tối, dải màu, khung thẻ và tiêu đề. Khi OCR không khớp, kiểm tra bố cục chữ hoặc khung thẻ rõ với Next mờ bên dưới. Không cần mẫu từng icon. Chạm ngoài một lần. Khi bật khôi phục và sau ít nhất 3 giây, chỉ cho phép một lần × nếu nhận lại cùng popup trên hai khung. Không bấm phương án Event lúc chờ. Sau khi đóng, yêu cầu Next sáng đúng khung hoặc xác nhận bản đồ. Dừng khi chờ quá 30 giây. Nếu trang vừa bấm Next chưa thay đổi, tiếp tục chờ với giới hạn không tiến triển thông thường.
- **Chẩn đoán**. Tách lựa chọn đầu và Next. Nhật ký ghi bố cục, cách đối chiếu hoặc điểm Next và vị trí khung. Khi dừng, kiểm tra `event_check` và `relic_check` trong `last-error.json`. Mẫu so sánh trang ở RAM, không lưu chuỗi OCR tự do.
- **Linux** đạt 81/81 bài. **Windows x64 qua Wine** đạt 80/81, bỏ qua `test_redirected_category` do hệ điều hành không tạo được liên kết thư mục. `MazePilot.exe --check` đạt. Kiểm tra cả hai độ phân giải và dịch vị trí nút. Chỉ quan sát không gửi lệnh.
- **Ảnh thật, thao tác mô phỏng**. Linux và Windows qua Wine, 1080p và bản thu nhỏ 720p. Sáu PNG B1–B4 cho lệnh đóng, E10 cho Next. Kiểm tra phục hồi với B3/B4 còn hiện, Next mờ, lựa chọn phía sau, Next sáng, về thẳng bản đồ, đổi hình trong ô và trang chưa đổi. Các màn tiếp theo được ghép từ ảnh khác. 169 ảnh D1/D2 ở mỗi kích thước không kích hoạt đóng kết quả, nhận 3 Next và 7 lựa chọn Event, 159 ảnh còn lại không kích hoạt hai hành động đó.
- **Giới hạn**. Đây là mẫu hiệu chỉnh và hồi quy, chưa xác định tỷ lệ đúng trên các lượt độc lập. Khung khác hẳn, thẻ tối, giao diện có nút giống nhau hoặc trang liên tiếp rất giống nhau vẫn có thể gây nhầm hoặc dừng. Chưa kiểm thử điều khiển trực tiếp trên LDPlayer hay đo mức dùng tài nguyên thực tế.

<a id="checks053"></a>

### v0.5.3 · kiểm tra ngoại tuyến

- **Prepare và Auto**. Sau lệnh Prepare, `Pilot.entry` khóa gửi lặp kể cả khi sảnh còn hiển thị. Khi bật phục hồi, cần khớp nền Quest Preparation bị làm tối, bảng và các dòng chữ trên [S7](GAME_KNOWLEDGE.md) để gửi một chạm ngoài. Kiểm tra lại Area và so sánh các vùng đội hình, Memory còn thấy được. Khi đã có lần Explore trong phiên, đối chiếu thêm các ô với mẫu thu nhỏ lần trước trong RAM. Không xác định danh tính nhân vật. Lượt đầu không thể so sánh phần bị che nếu chưa có mẫu đầy đủ.
- **Home**. Sau 15 giây, nếu vẫn thấy rõ sảnh hoặc màn chuẩn bị chưa đọc được Area và biểu tượng nhà sáng, có thể thử một lần Home → Quest → Maze Dive trước Explore. Kiểm tra từng bước trên hai khung. Khi chờ xác nhận chuyển màn hoặc Next sau Relic quá 30 giây, dừng và ghi lỗi. Màn lạ thông thường vẫn dùng giới hạn 100 giây. Nếu không chắc ADB đã chuyển lệnh Prepare, app dừng để tránh gửi lại.
- **Linux** đạt 75/75 bài với Qt offscreen. **Windows qua Wine** đạt `MazePilot.exe --check`, 74 bài đạt, bỏ qua `test_redirected_category` do hệ điều hành không tạo liên kết thư mục. Bài này đạt trên Linux.
- **Phát lại riêng trên cả hai môi trường**, 1080p và 720p, ADB giả lập. Ba ảnh B2 và Barter B1 cho lệnh chạm ngoài một lần, chờ qua khung tối rồi Next trên ảnh Event sáng ghép tiếp. Cặp S7 cho lệnh đóng Auto rồi Explore ở Area 50. Đã thử chuyển màn chậm, chuỗi qua Home bằng ảnh V1 và đọc lại bảy ảnh sảnh S4. Hai bộ nhận diện Auto và Relic không khớp nhầm trên 169 ảnh đối chứng D1/D2 ở 1080p. B2 và S7 đã dùng để hiệu chỉnh nên chưa ước tính được tỷ lệ chính xác trên ảnh độc lập.
- **10 lượt mô phỏng liên tiếp** trên Linux, Performance 720p. Lặp chuỗi ảnh ghép từ V1, S7, B1/B2 trong cùng một phiên. Đếm đúng 10 lượt, mỗi lượt một Prepare, đóng Auto, Explore, đóng Relic và Next. Đây là kiểm tra trạng thái và số lệnh. Chưa đo tỷ lệ Clear, tốc độ farm hoặc độ ổn định trên LDPlayer thật.

<a id="checks052"></a>

### v0.5.2 · đã kiểm thử ngoại tuyến

- **Linux** với Qt offscreen, `MAZE_FRAMES` và ADB mô phỏng đạt 67/67. **Windows x64 qua Wine** chạy được `MazePilot.exe --check`, đạt 66 bài và bỏ qua `test_redirected_category` vì hệ điều hành không tạo liên kết thư mục. Ca đó đạt trên Linux.
- **Sảnh**. Trên sáu ảnh [S4](GAME_KNOWLEDGE.md) theo thứ tự thời gian, v0.5.1 trên Linux trả 10, không rõ, không rõ, 46, không rõ, 110. v0.5.2 đọc đúng cả sáu và ảnh 070 cũ ở 1080p, bản thu nhỏ 720p và khi dịch nhẹ. ADB mô phỏng trên cặp ảnh 070 → Quest Preparation 70 gửi đúng Prepare rồi Explore. Với mục tiêu 10, cùng ảnh Quest Preparation 70 cho quyết định quay lại.
- **Phạm vi mẫu**. S4 và khung V1 ở giây 74 dùng để tạo mười mẫu chữ số, mỗi mẫu là mặt nạ 12 × 16 và tỷ lệ rộng/cao. Kết quả trên chính các ảnh này là kiểm tra hồi quy. Ảnh 070 trước đó được giữ riêng để thử. Dữ liệu phóng, thu và dịch ảnh không phải lượt độc lập. Không suy ra tỷ lệ chính xác chung.
- **Area mở rộng**. Đã kiểm tra nhập 201, lưu và mở lại hồ sơ 1001. Bài thử dùng ký tự mô phỏng cho ô số sảnh, hàng danh sách với OCR giả lập và kiểm tra quyết định ở Quest Preparation. Chưa xác minh game hiển thị bốn chữ số trong vùng đọc hiện tại.
- **Relic**. Phát lại ảnh gốc Barter hai biểu tượng, mẫu một ô tối và ảnh Next từ Event trước bằng ADB mô phỏng trên hai kích thước. Đúng chuỗi × → Next. Không có kết quả dương tính giả khi gọi `relic_popup` trên 169 ảnh cũ ở 1080p. Lúc phát hành chưa có ảnh thật của lỗi một biểu tượng. Xem [ca Area 60](#relic-area60) và [ba ảnh nhận sau đó](#relic-layouts).

## Tồn đọng và bước kế

1. **Rủi ro mất Ore** ở Done và Event. Giữ nguyên mã cho đến khi có quyết định. Thử các nhánh bằng phát lại và quan sát trước khi cho phép thay đổi. Xem [các điểm chờ chốt](DECISIONS.md).
2. **Cần thử thêm trên v0.6 thật** với LDPlayer 9, 1920 × 1080 DPI 280. Theo dõi SKIP Boss, Achievements Unlocked → Close → sảnh, Auto → đóng → Explore, Barter, Odd Pit, Big Fish, Run → Next, số dư trước/sau mua, chọn lại Area, màn thua và các tình huống hiếm. Giữ kiểm tra hồi quy 1280 × 720 DPI 240.
3. **Thiếu nhãn và cách đo** cho Event, Route hiếm, Relic, tỷ lệ quyết toán và cơ chế Core. Đã có số dư, tiến độ và năm tỷ lệ HP trên bản đồ để đối chiếu thủ công. Ưu tiên ảnh kết quả [Acid](GAME_KNOWLEDGE.md#acid), các nhánh chưa gặp và dữ liệu từ lượt độc lập. Chưa triển khai đọc HP hoặc chấm điểm động.
4. **Bước kế đề xuất** là kiểm tra độ ổn định và độ phủ số liệu theo [lộ trình](ROADMAP.md). Chưa bật thu thập thêm hay đổi thuật toán.
5. **Area mở rộng**. Khi game phát hành tầng mới, thử [ca nghiệm thu D09](ROADMAP.md#area-d09) bằng ảnh gốc và xác nhận các vùng đọc còn phù hợp.

### Area 70 · v0.5.1 đọc 070 thành 10 ở sảnh và mở lại danh sách

**Đã tái hiện trên v0.5.1. Đã sửa và phát lại trên v0.5.2.** Người chơi báo chọn được Area 60 nhưng bị lặp khi chọn 70. [Log bổ sung của phiên Event](#relic-area60) ghi nhận hai lần bắt đầu Area 60 lúc 21:37:53 và 21:41:23. Lúc 21:40:39 app xác nhận Area 70 rồi mở lại danh sách lúc 21:40:41. Đã bổ sung ảnh sảnh 060 trong S4.

| Bằng chứng | Kết quả |
|---|---|
| Phiên thật 1920 × 1080, `session.log` dòng 1509–1543, SHA-256 bắt đầu `711ae7eb5048` | Từ 21:34:04 đến 21:35:33, app mở danh sách 3 lần, cuộn 27 lần và xác nhận Area 70 lúc 21:34:38 và 21:35:13. Sau mỗi lần xác nhận, app mở lại danh sách sau 2 giây. Chưa đến Prepare. Số 200 trong log là hàng đầu danh sách. Log không ghi số đọc được ở sảnh. |
| Hai PNG 1920 × 1080 chụp sau phiên trên, `Screenshots.zip`, SHA-256 bắt đầu `9c96d1946a1e` | Ảnh 21:36:24 hiện Start Area **070**, `Screen.lobby_area()` trả **10**. Ảnh 21:38:41 hiện Quest Preparation **Area 70**, `Screen.prepared_area()` trả **70**. Mã trên Linux và bộ chạy Windows v0.5.1 qua Wine cho cùng kết quả trên ảnh gốc và bản thu nhỏ 1280 × 720. |
| Phát lại ngoại tuyến với ADB mô phỏng | Dùng ảnh sảnh thật, mô phỏng các hàng và trạng thái chọn trong danh sách theo log. Chuỗi lệnh khớp 32/32 ở cả hai kích thước. Với ảnh Quest Preparation 70, một khung chưa gửi lệnh, hai khung liên tiếp gửi Explore khi đặt mục tiêu 70 và quay lại khi đặt 60. Chưa thử cách chạy tạm trên LDPlayer thật. |

**Nguyên nhân ở v0.5.1.** Trong `vision.py`, bộ đọc ở sảnh bỏ số 0 mờ đầu tiên, đếm được hai chữ số đậm nhưng OCR nhầm 7 thành 1. Giá trị 10 vẫn thỏa điều kiện về độ dài và khoảng giá trị. Trong `strategy.py`, dù `Pilot.commit` đã ghi nhận xác nhận hàng 70, `Pilot.decide` vẫn mở lại danh sách khi đọc được một số khác mục tiêu. Các lệnh mở, cuộn và xác nhận xen kẽ khiến `Session.loop` đặt lại bộ đếm lặp và thời gian chờ tiến triển.

**Cách thử tạm cho một lượt trên v0.5.1.** Bấm Stop trong MazePilot, đặt Start Area 70 và Runs 1. Tại sảnh 070, tự bấm Prepare trong game. Kiểm tra Quest Preparation hiện Area 70, tắt chế độ Chỉ quan sát rồi bấm Start trong MazePilot. Để app bấm Explore. Lỗi có thể lặp khi quay về sảnh để chạy lượt tiếp theo.

**Thay đổi v0.5.2.** So sánh mặt nạ chữ số ở hai ngưỡng. Chữ số gần nhau hoặc bị cắt có thể trả về chưa rõ. Trường hợp khớp yếu cần OCR đồng ý. Nhật ký phân biệt mục tiêu, số quan sát và nguồn đọc. Mỗi lượt cho phép tối đa hai lần mở danh sách, hai lần xác nhận và hai lần quay lại do sai Area. `Pilot.area_exhausted` cũng chặn cuộn tiếp nếu khoảng cách đến đích không cải thiện sau nhiều lần vuốt. Khi dừng, không đổi mục tiêu. Khi chuẩn bị không đọc được số, chờ và giữ giới hạn thời gian của phiên.

### Kiểm tra chéo nhận diện số trên v0.5.1

Phát lại ngoại tuyến trên Linux với khung V1 gốc 720p và bản phóng 1080p, PNG gốc 1080p và bản thu nhỏ 720p. Bảng đếm mỗi ảnh gốc một lần. Các ảnh cùng lượt có thể lặp cùng giá trị. Chưa đo tỷ lệ sai trên toàn bộ Area hay trên LDPlayer trực tiếp.

| Vùng đọc | Kết quả đối chiếu |
|---|---|
| Start Area | `Screen.lobby_area` dùng mẫu riêng và trả đúng 051 ở giây 60, 62 và 050 ở giây 73, 74, 409,7, 411, 412 của V1. Thử riêng OCR trên vùng số 050 ở 720p cho 54 trên bốn khung và 504 ở giây 409,7. App thực tế bỏ qua OCR trên cả năm khung này. 070 vẫn sai như mô tả trên. |
| Select Area | `Screen.area_rows` đối chiếu thứ tự nhiều hàng. Khớp 27/27 hàng đọc được ở giây 64, 68, 70, 71, 72 của V1, gồm 20 Area khác nhau trong hai khoảng 47–60 và 195–200. Chưa có hàng 70 trong mẫu này. |
| Quest Preparation | Đọc đúng 50 ở giây 77, 79 của V1 và 70 trên PNG gốc đã nêu. `Pilot.decide` chọn quay lại trên cả ba ảnh nếu đặt mục tiêu 10. Hai khung liên tiếp có thể cùng đọc sai nếu kiểu chữ gây nhầm ổn định. |
| Ore | Search Results của V1 trả 1118 ở giây 366 và 372. Khớp 18/18 số dư trên `tune_up.zip` (SHA-256 bắt đầu `e7663df18d59`) với năm giá trị 0, 88, 1312, 1555, 2091. Trong đó 13 ảnh dùng bộ phân loại chữ số, 5 ảnh cần OCR. Kết quả chỉ áp dụng cho các khung đã lưu. |

Đã nhận ảnh bổ sung S4. Xem [kết quả v0.5.2](#checks052).

<a id="relic-area60"></a>

### Area 60 · Dừng sau Event với thông báo RELIC OBTAINED theo mô tả người chơi

**Đã xác nhận thời điểm dừng, chưa xác định nguyên nhân trên ảnh thật.** Đối chiếu với v0.5.1. Người chơi thấy một biểu tượng và không bật lưu ảnh trong phiên này. Ảnh minh họa hai biểu tượng là mẫu [Barter E04](GAME_KNOWLEDGE.md) từ lần trước. Chưa biết tên Event, Relic hay bố cục chính xác lần này.

| Bằng chứng | Kết quả |
|---|---|
| `session.log` SHA-256 bắt đầu `60a4d7eda558`, dòng 1594–1664, 1920 × 1080 | App bắt đầu Area 60 lúc 21:41:23, vào Event lúc 21:42:51 và ghi thao tác lựa chọn đầu hoặc tiếp tục lúc 21:42:53. Lúc 21:43:03 app báo chưa nhận diện được màn hình sau 8 giây. Không có lệnh đóng RELIC OBTAINED trong phiên này. |
| `error.log` SHA-256 bắt đầu `d18cdafbc61c` và hai dòng cuối nhật ký phiên | Lúc 21:44:33, `Session.loop` dừng tự động sau 100 giây không tiến triển. Dòng Tune-up / SKIP do `fail` ghi chung khi dừng. Các điểm 0,0 không xác định màn hình hiện tại. `Screen.diagnostic` chưa ghi kết quả từng bước nhận diện thông báo Relic. |

**Giả thuyết đã thử ngoại tuyến.** Trong `vision.py`, `Screen.relic_popup` kiểm tra dấu × trên nền tối, dải xanh, độ sáng vùng thưởng và tiêu đề. App không đếm biểu tượng. Sau chuẩn hóa về 1280 × 720, ít nhất 16% số điểm ảnh vùng thưởng 280 × 110 phải có mức xám trên 190. Nếu thiếu, hàm trả về trước khi đọc tiêu đề.

- Trên Linux, ADB và thời gian mô phỏng ở 720p và 1080p, mẫu một ô thưởng ở giữa với 16,43% điểm sáng cho lệnh đóng. Giữ nguyên tiêu đề và dấu ×, giảm còn 15,71% thì app chờ và tái hiện nội dung 5 dòng cuối log cùng lỗi hết thời gian. Đây là mẫu hình học từ `test_pilot.reward_overlay`, không đo được độ sáng thực tế của phiên này. Cũng chưa loại trừ lỗi ở dấu ×, dải xanh hoặc tiêu đề.
- Ảnh gốc Barter hai biểu tượng cho lệnh đóng ở cả hai kích thước. Mô phỏng bắt đầu lại trên ảnh Event cũ có Next sáng cho lệnh Next. Chưa kiểm thử trên LDPlayer thật với thông báo một biểu tượng.

**Cách thử tạm.** Khi app đã dừng, chỉ đóng × nếu thấy đúng RELIC OBTAINED. Nếu Next sáng, bấm Next rồi chờ bản đồ trước khi chạy tiếp. Kiểm tra lại số lượt vì Start tạo phiên mới.

**Thay đổi v0.5.2.** Khi vùng thưởng dưới 16% điểm sáng, cần dấu ×, dải xanh, tiêu đề chính xác và ít nhất ba cạnh rõ của một ô thưởng. Khi còn lớp phủ, bỏ qua Next bên dưới. Khi dừng do lỗi, `last-error.json` và log ghi bước kiểm tra Relic cùng các chỉ số đã tính, không lưu văn bản OCR tự do hoặc ảnh chụp ngoài quyền D06. Chưa có ảnh thật để kết luận nguyên nhân ở lần dừng này.

<a id="prepare-auto"></a>

### v0.5.2 · Prepare có thể chạm Auto khi chuyển màn chậm

**Rủi ro đổi đội trước Explore.** Trên [ảnh S5, K18](GAME_KNOWLEDGE.md), điểm Prepare do `Pilot.decide` chọn là (1139, 593) trên khung 720p. `Screen.native` đổi thành (1709, 890) ở 1080p, nằm trong Auto khi giao diện đội hình xuất hiện. Điểm Explore là (1746, 1022) ở 1080p.

- **Log**. Trong phần bổ sung của B2, có ba cặp `Use current team` trước `Start Area 50` lúc 22:11:29 và 22:11:31, 22:16:22 và 22:16:24, 22:21:59 và 22:22:01. Đoạn tiếng Việt cũ cũng có một cặp lúc 01:00:01 và 01:00:03. Log xác nhận app gửi lặp. Không xác định được khung hình khi Android nhận lệnh hay lần nào đội thực sự bị đổi.
- **Nguyên nhân có thể tái hiện**. `Session.loop` yêu cầu hai khung khớp nhưng chỉ chặn gửi lại cùng lệnh trong một giây. `Pilot.commit` chưa đánh dấu đang đợi Quest Preparation sau Prepare. Nếu hai khung mới vẫn hiện sảnh và đã hết thời gian chặn, một lần Prepare nữa có thể đến đúng lúc game chuyển màn.
- **Thử ngoại tuyến**. Dùng Area 50 (V1 giây 74 và 77), Area 70 (S4), 720p và 1080p trên Linux và bộ chạy Windows v0.5.2 qua Wine. Mô phỏng ADB và đồng hồ, mỗi lần lấy ảnh cộng 0,45 giây vào nhịp chờ của app. Hai ảnh sảnh rồi hai ảnh chuẩn bị cho Prepare → Explore. Bốn ảnh sảnh rồi hai ảnh chuẩn bị cho Prepare → Prepare → Explore, hai lần Prepare cách nhau 1,25 giây ở Performance, 1,60 ở Balanced và 2,85 ở Eco. Đây là thời gian mô phỏng. Đổi chế độ không loại trừ lỗi. Chỉ quan sát không gửi lệnh.

**Cách tránh tạm thời trên v0.5.2**. Đặt 1 lượt. Khi MazePilot đã dừng, tự bấm Prepare trong game, kiểm tra Area và đội hình tại Quest Preparation rồi mới bắt đầu tự động. Phát lại từ đây cho Explore khi đúng Area, quay lại khi sai. Chưa thử trên LDPlayer thật. Chạy liên tục có thể gặp lại rủi ro ở lượt kế.

**Khả năng vào lại từ Home**. Phát lại ngoại tuyến v0.5.2 trên Linux bằng các khung V1 giây 48, 54, 74, 77 ở 720p và bản phóng 1080p. Với mục tiêu 50, `Pilot.decide` và `commit` lần lượt cho Quest → Maze Dive → Prepare → Explore, số lượt hoàn thành vẫn bằng 0. Đây là bốn khung chọn riêng, chưa chứng minh game chuyển màn liên tục. Bản v0.5.2 chưa có nhánh tự về Home. Xem [phục hồi trong v0.5.3](ROADMAP.md#home-recovery).

<a id="relic-layouts"></a>

### v0.5.2 · RELIC OBTAINED ở giữa hoặc phía trên RELIC LOST

**Đã tái hiện cả ba ảnh [B2](GAME_KNOWLEDGE.md) trên v0.5.2.** Ba bản `session.log` dài 2157, 2685 và 2706 dòng, SHA-256 lần lượt bắt đầu bằng `56cb47b282dd`, `16bb68c62659` và `68d99aa1c7b4`. Mỗi bản dài hơn chứa nguyên bản trước ở đầu. Chỉ tính mỗi sự kiện một lần. Các log không ghi phiên bản cho từng đoạn. `error.log` trùng tệp ở [ca 21:44:33](#relic-area60), số dòng khớp v0.5.1.

| Ảnh B2 | Nhật ký và giới hạn đối chiếu | Điểm bị loại trong `Screen.relic_popup` v0.5.2 |
|---|---|---|
| Odd Pit 22:07:52 | Sau Enter Unknown ở Area 50, thao tác Event lúc 22:03:03, dừng lúc 22:04:44. Ảnh chụp sau khi dừng, chưa chứng minh đúng khung gây lỗi. | `title_size`, chữ 259 × 21 px, vùng thưởng sáng 24,35%. |
| Big Fish 22:44:40 | Area 60, thao tác Event lúc 22:44:05, dừng 22:45:45. Log ghi `title_size`, độ sáng 17,63% tại lúc dừng. | `title_size`, chữ 260 × 21 px, vùng thưởng sáng 17,70% trên PNG. |
| Tượng vàng 22:47:18 | Sau khi khởi động lại, thao tác Event lúc 22:47:03. Báo chưa nhận diện lúc 22:47:12 rồi ghi Enter Battle lúc 22:48:27. Không có lệnh đóng hoặc lỗi 100 giây trong đoạn này. Chưa rõ cách tiếp tục. | `banner`, tỷ lệ xanh 3,5% trong vùng cũ, thấp hơn ngưỡng 33%. Tiêu đề xanh nằm cao hơn. |

**Kết quả phát lại**. Trên Linux và bộ chạy Windows qua Wine, ảnh gốc 1080p và bản thu nhỏ 720p đều cho điểm dấu × là 0,908. Hai tiêu đề nhỏ không đạt khung chữ 305–362 × 22–39 px sau chuẩn hóa 720p. Cả ba ảnh đều bị loại trước bước OCR. Hạ ngưỡng sáng 16% không giải quyết các ca này. Khi giữ nguyên từng ảnh với thời gian mô phỏng vượt 100 giây, app dừng và không gửi lệnh. Mẫu đối chứng Barter B1 vẫn cho lệnh đóng ×. Việc này chưa xác định nguyên nhân cho ca cũ thiếu ảnh lúc 21:44:33.

**Thử đọc riêng, chưa tích hợp**. Trên Linux, thử OCR tiếng Anh trên vùng chữ trắng ở độ cao khác nhau, không dùng lệnh chạm. Ở 720p, đọc được RELIC OBTAINED quanh y = 305 trên hai ảnh đầu, quanh y = 203 trên ảnh thứ ba và RELIC LOST quanh y = 408. Dùng dải cao 54 px, x từ 450 đến trước 830, cắt vừa vùng chữ, thêm viền trắng 10 px sau đảo màu và phóng 3 lần. Trong 169 ảnh đối chứng D1/D2, không có vùng nào trả về chính xác một trong hai tiêu đề. Ba ảnh B2 dùng để chọn vùng, chưa có tập popup độc lập để đánh giá độ chính xác. Chưa thử mô hình phân loại popup hoặc thao tác đóng trên game.

**Cách xử lý tạm**. Tạm dừng hoặc dừng app. Chỉ khi đã thấy rõ thông báo nhận Relic, chạm ngoài theo xác nhận của người chơi hoặc bấm ×. Chờ thông báo biến mất và Next sáng rồi mới tiếp tục. Nếu bắt đầu phiên mới, kiểm tra lại số lượt. Xem [tiêu chí thử bản sau](ROADMAP.md#popup-transition).

<a id="relic-lost"></a>

### v0.5.3 · Odd Pit chỉ hiện RELIC LOST

**Đối chiếu [B3, E06](GAME_KNOWLEDGE.md)**. Chỉ xét phiên tự động cuối từ 11:13:59 trong nhật ký tích lũy. Đã đọc Area 60, bắt đầu lúc 11:14:01. App dừng lưu ảnh vì đạt giới hạn lúc 11:14:10, vẫn tiếp tục chơi. Vào Unknown lúc 11:16:56, thao tác Event lúc 11:16:57, chờ từ 11:16:58, cảnh báo lúc 11:17:07 và dừng lúc 11:18:38 sau 100 giây. Không có lệnh đóng Relic trong đoạn này. PNG chụp sau khi dừng 2 phút 11 giây. Log không ghi số phiên bản và không có ảnh đúng lúc hết giờ.

**Tái hiện ở mã v0.5.3** (`c61b215`). Trên Linux, phát lại ảnh gốc với ADB và thời gian mô phỏng cho đúng năm dòng cuối trừ mốc giờ, không gửi thao tác nào. Dấu × đạt 0,908 nhưng `relic_blue` bằng 0. `Screen.relic_popup` chỉ xét mất Relic khi phía trên đã có tiêu đề nhận Relic. Dải đỏ đơn bị loại trước OCR. `Pilot.decide` trả về `wait`. Ảnh thu nhỏ 720p bằng INTER_AREA cũng dừng, điểm × 0,883. Đây là lỗi trước thao tác đóng, chưa tới bước chờ Next.

**Thử OCR riêng**. Trên ảnh chuẩn hóa 1280 × 720, lấy vùng x=[425,855), y=[259,319), tách chữ trắng, đảo màu, thêm viền trắng 10 px và phóng 2 lần. OCR tiếng Anh đọc được RELIC LOST trên PNG gốc và bản thu nhỏ. Không ảnh nào trong 169 mẫu D1/D2 và 5 ảnh B1, B2 (Odd Pit và tượng vàng), S7 trả về tiêu đề này trong vùng trên. Hai ảnh đối chứng vẫn có ít nhất 40% màu đỏ. Không dùng riêng màu hoặc dấu × để quyết định. Mới có một ảnh dương tính, chưa đo được độ chính xác trên ảnh độc lập.

**Xử lý tạm**. Khi app đã dừng, đóng thông báo bằng dấu ×, chờ Next sáng rồi tiếp tục. Nếu mở phiên mới, kiểm tra số lượt còn lại. Chưa có ảnh sau khi đóng ở B3. Giữ nguyên chính sách chọn Event.

<a id="big-fish-ocr"></a>

### v0.5.3 · Big Fish, lỗi đọc tiêu đề nhỏ

Nhật ký [B4](GAME_KNOWLEDGE.md) nối thêm 320 dòng vào B3. Area 60 lúc 11:32:07, thao tác Event 11:33:42, dừng 11:35:22 sau 100 giây ở `compact_title`. PNG chụp 57 giây sau. Phát lại trên Linux với ADB mô phỏng cho cùng bước lỗi và 0 lệnh chạm. Điểm × 0,908, xanh 0,499, sáng 0,1832 (log 0,183). OCR đọc `RELICOBTARINEO` ở 1080p và `RELICOBTRINEO` trên bản thu nhỏ 720p. Cả hai trượt điều kiện khớp tuyệt đối. Log thật không ghi chuỗi OCR.

**Thử riêng, chưa tích hợp**. So khớp mặt nạ chữ trắng của Big Fish B2 (x=[507,773), y=[292,318) ở 720p) trong vùng tiêu đề nhỏ bằng TM_CCOEFF_NORMED cho điểm 0,884 trên B4, tối đa 0,283 trên 169 ảnh D1/D2. Đây là điểm tương đồng, chưa đủ để chọn ngưỡng chung. Đề xuất dùng cùng kiểm tra bố cục, dấu × và thẻ khi OCR sai, giữ điều kiện Next sáng sau đóng.

<a id="run-next"></a>

### v0.5.3 · Unknown → Run → Escaped

**[E10](GAME_KNOWLEDGE.md)**. Log nối thêm 239 dòng vào B4. Area 60 bắt đầu 11:46:57, vào Unknown 11:51:14, ghi ba thao tác Event từ 11:51:16 đến 11:51:19. Nhãn chung không phân biệt chọn phương án và Next. Dừng 11:52:59, ảnh chụp 7 giây sau. Phát lại ảnh gốc trên Linux với ADB và thời gian mô phỏng cho 0 lệnh, trùng năm dòng cuối khi bỏ giờ. Dòng kiểm tra góc Relic chỉ là chẩn đoán chung.

**Nguyên nhân trên ảnh**. Ở 1280 × 720, tiêu đề nằm tại y=240–279. `Screen.event` chỉ thấy 5 hàng trong vùng [80,245), cần 22 nên trả về sớm. Đo riêng trên PNG gốc cho điểm Next 0,927 và 89,6% màu hồng. Ảnh thu nhỏ cũng cho `wait`.

**Thử ngoại tuyến, chưa tích hợp**. Tìm dải xanh liên tục trong [80,400), kiểm tra nền tối tương đối bên dưới cùng mẫu và màu Next. Nhận được E10 ở hai kích thước. Trong 169 ảnh D1/D2 chỉ khớp đúng 3 ảnh Next của Event như bộ cũ. 18 ảnh nhóm skip_success cũng khớp mẫu và màu nút nhưng bị loại nhờ bố cục. Cần thêm chuỗi chuyển màn thật để đánh giá việc bấm.

## Kiểm tra khi mở phiên Codex mới

Mở checkout có commit tài liệu, ở gốc repo và trong cuộc trò chuyện trống. Kiểm tra `git ls-files AGENTS.md README.md CHANGELOG.md 'docs/*.md'`. Phải thấy đủ tám tệp. Thử yêu cầu sau mà không dán lại chiến thuật.

> Chỉ đọc. Hãy nêu phiên bản và mốc mã, thứ tự chọn Route, điều xảy ra khi tắt tự mua, bằng chứng về Core, cách tính Ore/phút đề xuất và việc nào cần chờ Chốt. Dẫn đường dẫn tệp và hàm liên quan. Không sửa gì.

Kết quả cần khớp bảng hành vi, phân biệt K07 với R03, dẫn mục 4 đặc tả và nhận ra giới hạn phạm vi. Kiểm tra lại `git status --short`. Nếu thiếu tài liệu, kiểm tra nhánh và commit đang mở trước khi suy luận. Bản ZIP Windows đã phát hành không thay thế checkout mã nguồn cho Codex.

### Smart Event fallback · chẩn đoán 29/12
- Log ghi Smart Classic fallback ON trước Event Peeking Maze Shifter. Ảnh cho thấy hai nút Go right / Go left. App chờ vì event_choice loại bỏ fallback khi caption OCR hàng đầu không có ít nhất hai chữ cái, dù bố cục Event đã xác nhận. Đã sửa điều kiện để fallback chọn hàng đầu trên bố cục đã xác nhận. Barter và giao dịch được bảo vệ vẫn bị chặn.
