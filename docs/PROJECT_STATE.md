# MazePilot · Trạng thái dự án Auto Maze

**Bản ứng dụng gần nhất trong repo là v0.5.1 Windows x64**. Mốc đối chiếu mã `0d3d3e3c711085640bf1a3a933cb398f6e3b3823`. Đợt lập hồ sơ tri thức chỉ thay Markdown. Không đổi mã, thiết lập, ZIP, số phiên bản hoặc cài chiến thuật mới. Với HEAD khác mốc này, kiểm tra diff trước khi dùng kết luận cũ.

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
| `vision.py` · `Screen`, `Reader` | Chuẩn hóa khung hình về 1280 × 720, đổi lại tọa độ thiết bị khi bấm. OpenCV, mẫu `features.json`, bộ phân loại chữ số `digits.json`, OCR Tesseract tiếng Anh trong `tessdata/`. Chạy CPU cục bộ. |
| `strategy.py` · `DEFAULT`, `validate`, `classify`, `Pilot` | Kiểm tra thiết lập, chọn hành động, xác nhận chuyển trạng thái. `decide` vẫn đọc trực tiếp `Screen` và trả `Action` có điểm bấm. Chưa có bộ quy tắc chỉ nhận dữ liệu độc lập với UI. |
| `metrics.py`, `dataset.py` | Thống kê theo phiên. Lưu ảnh có đồng ý riêng, lọc trùng, giới hạn dung lượng, xuất ZIP thủ công. Xem [quyền riêng tư](../README.md#quyen-rieng-tu). |
| `test_pilot.py`, `test_privacy.py`, `test_desktop.py` | Mô phỏng và phát lại, quyền riêng tư, thời gian, hồ sơ và giao diện. Xem [cách chạy](../README.md#build). |

Cấu hình portable nằm trong `config/desktop.json`, `config/settings.json` và `config/player-*.json` cho hồ sơ bổ sung. `validate` chỉ lấy khóa trong `DEFAULT`, kiểm tra kiểu và yêu cầu thứ tự Route, buff là hoán vị hợp lệ. Thêm một khóa chiến thuật lạ vào JSON sẽ không kích hoạt tính năng. Khi mở lại, chế độ quan sát được bật. Chấp thuận ghi ảnh không được lưu vào cấu hình.

Tra `logs/session.log`, `previous.log` sau luân chuyển, `error.log` nếu có và `screenshots/last-error.json` khi chẩn đoán. Hồ sơ phụ có thư mục con riêng. Bản này không tự tạo `last-error.png`. Ảnh mẫu nằm trong `dataset/` khi người dùng bật. Mốc chờ chưa nhận diện 8 giây khác lỗi không tiến triển quá 100 giây ở chế độ tự động. Đối chiếu theo phiên, không nhập lặp các đoạn log đã xuất nhiều lần.

<a id="behavior"></a>

## Hành vi hiện tại và chênh lệch với đề xuất v1.0

Bảng phản ánh **mã đã triển khai**, chưa hàm ý đã thử thành công mọi nhánh trên game. Giá trị mặc định có thể khác hồ sơ đang dùng.

| Luồng | Mã v0.5.1 | Khoảng cách với đặc tả |
|---|---|---|
| Area và đội | `DEFAULT` chọn Area 50, 1 lượt. v0.5.1 cho chọn Area 1–200, 0 lượt để lặp. Dùng đội sẵn có. Kiểm tra Area trước Explore. | [D09](DECISIONS.md) đang chờ triển khai. Chưa biết danh sách đã clear, độ khỏe đội hay hiệu quả từng Area. Eco, Balanced và Performance chỉ đổi nhịp xử lý. Chưa có Auto Area hoặc bốn mode chiến thuật. |
| Route | `Screen.route` chỉ xét cột SELECT. `Pilot.decide` ưu tiên **Boss → Unknown → Event → Risky Battle → Battle → Shop → Rest → Help**. Người dùng đổi thứ tự năm mục giữa. Cùng loại thì ưu tiên hàng gần vị trí đang chọn. Unknown dựa OCR chứa `unk` hoặc `???` khi khớp mẫu yếu. | Boss được ưu tiên cả khi còn lựa chọn khác. Chưa phân biệt Boss bắt buộc, chưa chấm điểm theo HP, tiến độ, Ore hay Relic. Chưa có nhánh riêng cho Random hoặc Craft. |
| Event | `Screen.event` lấy phương án đầu theo hình dạng hoặc Next đang sáng. Có xử lý lớp RELIC OBTAINED, sau đó đọc lại màn. | Chưa đánh giá nội dung hay hậu quả. Event như Barter có thể làm phát sinh trao đổi dù bỏ Shop giữa lượt. |
| Relic | `classify` xét OCR của ba thẻ, ưu tiên **Tatsumiya Ore → Speed → ATK** theo cấu hình, lấy thẻ đầu khớp nhóm cao nhất. Không khớp thì ngẫu nhiên và giữ lựa chọn khi chờ. Override bị loại khỏi ưu tiên ATK, vẫn có thể được chọn ngẫu nhiên. | Từ khóa Ore có thể xuất hiện trong điều kiện bất lợi. Chưa định giá theo dấu tăng/giảm, tier, số lượng, cộng dồn, số trận còn lại hoặc khả năng sống sót. |
| Shop và hỗ trợ | Rời Shop giữa lượt, bỏ qua hỗ trợ khi nhận ra nút rời, giữ đội hiện có. | Chưa tính giá trị mua so với giữ Ore, chưa có công thức Craft hay chọn Help theo trạng thái đội. |
| Trận và SKIP | Mặc định bật. Cần TURN và SKIP sáng qua hai khung hợp lệ, kể cả Boss. Tối đa ba lần mỗi trận, cách ít nhất 1,5 giây. Kết quả trong 8 giây sau lần bấm cuối là ước tính. | Không có xác nhận riêng từ game. Chưa đo được xác suất thắng hoặc lượng HP mất theo loại trận. |
| Tune-up | `Pilot.tune` mặc định `spend=true`, `extra=false`, MAX. Danh sách ban đầu gồm `202` Mining / Technical Report rồi `100` Type Gear / Physical / Sensor. Có 42 vị trí Daily I/II, Type Gear, Mining, Artifacts. Bỏ qua LvMAX và nút không mua được. Chờ khi chưa rõ tab, nút hay số dư. Sau mua phải thấy Ore giảm. | Chưa định giá chi tiết theo cap, giá, tồn kho và tiền tệ. Disk và Unit chưa hỗ trợ. **Tắt tự mua vẫn có thể bấm Done và xác nhận bỏ Ore dư**. Hết lựa chọn cũng có thể Done. Đặc tả muốn dừng khi tắt tự mua. Chưa đổi hành vi này. |
| Kết thúc và số liệu | Đọc `Screen.total()` ở Search Results. `complete` khi trở lại Maze Dive sau Tune-up. Thắng và thua đều có thể được tính lượt. `Metrics.record` tính từ Explore đến khi về sảnh, trừ thời gian tạm dừng. Ore/giờ lấy Final Total, thiếu được cộng 0. | Chưa tách kết quả Clear, Defeat, thoát sớm, bị ép kết thúc và mất dữ liệu. Chưa có [Ore/phút theo quyết toán](MAZE_FARM_STRATEGY.md#measure), lịch sử theo chiến thuật hoặc tự quyết định bỏ lượt. |

## Mức kiểm chứng

| Nguồn | Phạm vi và kết quả | Chưa chứng minh |
|---|---|---|
| Log chơi thật trước v0.5.1 | Bốn tệp `session.log` có phần đầu trùng nhau. Dùng đoạn 970–1508 của bản dài nhất, SHA-256 bắt đầu `3956b324e5`. Ba lượt Area 50 dài 274,8 / 252,7 / 247,9 giây. Ghi 37 trận có SKIP, trong đó có 9 Boss. Ảnh đầu Tune-up tương ứng 1555 / 1312 / 2091 Ore. Cả ba log cuối Tune-up còn 0. | Không coi là ba Clear tự động. Có khả năng can thiệp tay tại Achievements Unlocked. Một lần OCR đổi 1585 sang 1555 trong cùng giây trước mua, chưa chứng minh mất 30 Ore. Chưa đủ để xếp hạng chính sách. |
| Phát lại khi chuẩn bị v0.5.1 | Đối chiếu 152 ảnh gốc 1080p từ 12 ZIP phân nhóm có thể đọc. Gồm 50 ảnh trận, trong đó 48 ảnh cho hành động SKIP, 2 cho chờ trận. Có kiểm tra popup, ảnh tối và ADB mô phỏng. | Đây là số ảnh và hành động dự kiến, không phải tỷ lệ bỏ qua thành công trên 50 trận. Tên thư mục không thay cho nhãn thủ công. |
| Bổ sung `routes2.zip` sau phát hành | Thêm 17 ảnh 1080p, nâng bộ ba lượt lên 169 PNG khác nhau theo SHA-256 trong 13 ZIP. Trên 17 ảnh mới, `Screen.route` khớp 36/36 ô với nhãn đọc thủ công, `Pilot.decide` mặc định khớp 4 thao tác chọn và 13 thao tác vào trong log. | 17 ảnh ứng với 16 bước riêng biệt. Không tính chọn rồi vào cùng một bước thành hai quyết định. |
| Phát lại bản đồ bằng v0.5.1 | 33 ảnh từ hai ZIP Route và 9 bản đồ từ hai ZIP Boss. 78/78 nhãn ô, vị trí SELECT và hành động trên 42/42 ảnh đều khớp. Thử lại trên bản thu nhỏ 720p cho cùng kết quả. Xem [bằng chứng D2](GAME_KNOWLEDGE.md#routes). | Có ảnh cho 39/42 bước chọn đường trong log, ba bước có cả ảnh chọn và ảnh vào. Thiếu ảnh ở lượt 1 bước 1 và 3, lượt 2 bước 1. Chưa có Unknown, Random hoặc Craft trong cột SELECT. Đây là kiểm tra tĩnh trên mẫu do app lưu, chưa chứng minh độ chính xác khi chạy thật hoặc hiệu quả farm. |
| Kiểm thử tự động khi lập hồ sơ | Bản sao sạch mã `0d3d3e3` trên Linux, Qt offscreen, `MAZE_FRAMES` có ảnh 720p và bộ thử phóng 1080p, ADB mô phỏng. `python3 -B -m unittest discover -v` đạt **60/60**. | Không có LDPlayer thật. Không kiểm thử các tính năng chỉ nằm trong đặc tả. |
| Kiểm tra Windows trước đây | Bộ chạy đóng gói qua Wine, 59 đạt và 1 bỏ qua do hệ điều hành không tạo liên kết thư mục cho ca riêng tư. | Cần xác minh lại trên Windows thật, khay hệ thống, liên kết thư mục và nhiều giả lập. |

## Tồn đọng và bước kế

1. **Rủi ro mất Ore** ở Done và Event. Giữ nguyên mã cho đến khi có quyết định. Thử các nhánh bằng phát lại và quan sát trước khi cho phép thay đổi. Xem [các điểm chờ chốt](DECISIONS.md).
2. **Cần thử trên v0.5.1 thật** với LDPlayer 9, 1920 × 1080 DPI 280. Theo dõi SKIP Boss, Achievements Unlocked → Close → sảnh, Barter → × → Next, số dư trước/sau mua, chọn lại Area, màn thua và các tình huống hiếm. Giữ kiểm tra hồi quy 1280 × 720 DPI 240.
3. **Thiếu nhãn và cách đo** cho Event, Route hiếm, Relic, tỷ lệ quyết toán và cơ chế Core. Đã có số dư, tiến độ và năm tỷ lệ HP trên bản đồ để đối chiếu thủ công. Ưu tiên ảnh kết quả [Acid](GAME_KNOWLEDGE.md#acid), các nhánh chưa gặp và dữ liệu từ lượt độc lập. Chưa triển khai đọc HP hoặc chấm điểm động.
4. **Bước kế đề xuất** là kiểm tra độ ổn định và độ phủ số liệu theo [lộ trình](ROADMAP.md). Chưa bật thu thập thêm hay đổi thuật toán.
5. **Area mở rộng · chỉ ghi nhận, chờ chốt bản sau.** Mốc 200 đang được áp dụng ở ô nhập trong `desktop.py`, kiểm tra hồ sơ `strategy.validate`, bộ đọc `Screen.lobby_area` và `Screen.area_rows` trong `vision.py`. `test_pilot.py` hiện coi 201 là lỗi. Bộ đọc ở sảnh còn kiểm tra tối đa ba chữ số. Khi triển khai cần xem lại vùng đọc, thông báo Anh/Việt trong `desktop.py`, `language.py` và hướng dẫn trong README. Xem [ca nghiệm thu D09](ROADMAP.md#area-d09).

## Kiểm tra khi mở phiên Codex mới

Mở checkout có commit tài liệu, ở gốc repo và trong cuộc trò chuyện trống. Kiểm tra `git ls-files AGENTS.md README.md CHANGELOG.md 'docs/*.md'`. Phải thấy đủ tám tệp. Thử yêu cầu sau mà không dán lại chiến thuật.

> Chỉ đọc. Hãy nêu phiên bản và mốc mã, thứ tự chọn Route, điều xảy ra khi tắt tự mua, bằng chứng về Core, cách tính Ore/phút đề xuất và việc nào cần chờ Chốt. Dẫn đường dẫn tệp và hàm liên quan. Không sửa gì.

Kết quả cần khớp bảng hành vi, phân biệt K07 với R03, dẫn mục 4 đặc tả và nhận ra giới hạn phạm vi. Kiểm tra lại `git status --short`. Nếu thiếu tài liệu, kiểm tra nhánh và commit đang mở trước khi suy luận. Bản ZIP Windows đã phát hành không thay thế checkout mã nguồn cho Codex.
