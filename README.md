# MazePilot 0.4 • Auto Maze cho Muv-Luv Girls Garden X

## [⬇ Tải MazePilot 0.4 cho Windows 64-bit](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/raw/refs/heads/main/downloads/MazePilot-0.4-win64.zip)

[Changelog](CHANGELOG.md) · [Bản phát hành và mã SHA-256](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/tag/v0.4) · [Nâng cấp từ bản cũ](#chuyen) · [English quick start](#english) · [Bản 0.3](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/releases/tag/v0.3)

Giải nén toàn bộ **MazePilot-0.4-win64.zip**, mở **MazePilot.exe**. App desktop có sẵn tiếng Việt và tiếng Anh. Nhận diện chạy cục bộ trên CPU, miễn phí và không cần tài khoản AI, API key hay cài thêm Python. Game vẫn cần Internet.

Dùng liên kết tải phía trên để lấy đúng gói Windows. Nếu bạn đã tải cả repo bằng **Code → Download ZIP**, hãy giải nén tiếp `downloads/MazePilot-0.4-win64.zip` ở bên trong.

![Cửa sổ desktop MazePilot](docs/dashboard.png)

## Bắt đầu với một tài khoản

1. Giải nén **toàn bộ** ZIP vào thư mục có quyền ghi, ví dụ `D:\Games\MazePilot`. Giữ các thư mục và tệp bên cạnh `MazePilot.exe`.
2. Trong LDPlayer 9, chọn **Tablet → 1920 × 1080, DPI 280**. App cũng hỗ trợ **1280 × 720, DPI 240**. Bật kết nối ADB cục bộ (Local ADB), lưu và khởi động lại giả lập.
3. Đăng nhập game EroLabs, dùng giao diện tiếng Anh, chuẩn bị đội hình rồi mở **Quest → Maze Dive**. Giữ game ở phía trước bên trong Android. Bạn vẫn dùng được chuột Windows khi app chạy.
4. Mở **MazePilot.exe → Kết nối → Quét thiết bị**. Nếu app chưa tìm được ADB, bấm **Chọn tệp** và chọn `adb.exe` trong thư mục cài LDPlayer. Chọn mã máy hoặc nhập địa chỉ cục bộ phù hợp, ví dụ `127.0.0.1:5555`, rồi **Lưu thiết lập**.
5. Ở **Nhiệm vụ**, bật **Chỉ quan sát** và bấm **Bắt đầu**. Kiểm tra độ phân giải hiện trên thẻ Maze Dive và xem **Nhật ký**. Ở sảnh Maze, nếu nhận ra đúng Area, app dự kiến vào Prepare. Nếu khác hoặc chưa đọc được, app dự kiến mở danh sách Area. Ở chế độ này bạn tự bấm để chuyển các màn hình cần kiểm tra.
6. Bấm **Dừng**. Kiểm tra **Chiến thuật** và **Tiêu Ore**, chọn Area đã mở khóa, đặt **1 lượt**, tắt **Chỉ quan sát** rồi **Bắt đầu**. Theo dõi lượt đầu. Mỗi lần khởi động lại, app mặc định bật chế độ quan sát.

> **F10 dừng tất cả hồ sơ.** Nút Dừng, Tạm dừng và Tiếp tục chỉ tác động lên hồ sơ đang chọn. Lệnh chạm đã gửi có thể vẫn hoàn tất. App tự tiêu Ore và có thể bỏ Ore dư theo cấu hình. Tự động hóa có thể vi phạm quy định game.

## Tùy chỉnh v0.4

- **Nhiệm vụ → Hiệu năng** áp dụng riêng cho từng hồ sơ. Chọn Balanced khi bắt đầu. Eco chụp ít ảnh hơn. Performance phản hồi nhanh hơn và dùng thêm CPU. Cả ba đều yêu cầu hai lần nhận diện nhất quán trước khi gửi thao tác.
- **Chiến thuật** cho phép bật hoặc tắt tự bấm SKIP. App kiểm tra dấu hiệu trận đấu và nút SKIP đang sáng. Khi chưa đủ dấu hiệu, app chờ trận đấu diễn ra.
- **Chiến thuật** và **Tiêu Ore** hỗ trợ kéo thả từng dòng. Kéo sát mép danh sách để cuộn. Mục ở trên được ưu tiên trước. Bấm **Lưu thiết lập** để giữ thứ tự mới.
- Bấm **EN** để chuyển sang tiếng Anh và **VI** để quay lại tiếng Việt. Nút bên cạnh chuyển lần lượt qua giao diện sáng, tối và đen. Từ giao diện sáng, bấm **Giao diện tối** rồi **Giao diện đen** để bật Night Mode.

| Chế độ | Nghỉ giữa hai lần đọc thông thường | Khi chờ nhận diện | Khi đang đánh và chờ trận kết thúc |
| --- | ---: | ---: | ---: |
| Eco | 0,85 giây | 1,50 giây | 2,20 giây |
| Balanced | 0,50 giây | 0,85 giây | 1,40 giây |
| Performance | 0,28 giây | 0,50 giây | 0,85 giây |

Thời gian thực tế còn phụ thuộc vào ADB, xử lý ảnh và thời gian chờ sau mỗi thao tác. App không gửi ảnh, nhật ký hay cấu hình lên dịch vụ AI. Cách nhận diện hiện tại kết hợp OpenCV, bộ phân loại chữ số và Tesseract OCR. Chưa tích hợp mô hình nhận diện đối tượng ONNX.

## Chạy nền và nhiều giả lập

- Bấm **Xuống khay** để ẩn cửa sổ nhưng giữ phiên chạy. Bấm biểu tượng MazePilot trong khay Windows để mở lại. Đóng cửa sổ bằng nút X sẽ dừng các phiên rồi thoát. Nếu hệ điều hành không cung cấp khay, dùng nút thu nhỏ trên thanh tiêu đề.
- Dùng nút **+** cạnh **Hồ sơ** để tạo hồ sơ mới từ cấu hình đã lưu. Mở một máy LDPlayer khác, đăng nhập trong máy đó và chọn mã thiết bị riêng trong **Kết nối**. Bắt đầu từng hồ sơ sau khi kiểm tra. Mỗi hồ sơ có luồng xử lý, nhật ký và thống kê riêng. Dấu ● đánh dấu hồ sơ hoạt động. App từ chối hai phiên cùng mã máy và kiểm tra cặp mã ADB cục bộ thông dụng.
- App không quản lý mật khẩu. Khi có nhiều máy, nên chọn mã cụ thể cho từng hồ sơ. Không thay đổi độ phân giải giữa lượt.

<a id="chuyen"></a>

## Nâng cấp và sao lưu

**Từ v0.3**, đóng app, giải nén v0.4 vào thư mục mới, sao chép thư mục `config` cũ vào thư mục MazePilot mới. Giữ lại bản cũ tới khi bạn xác nhận thiết lập. Hồ sơ cũ mặc định dùng Balanced và bật SKIP. Khi mở app, chế độ Chỉ quan sát luôn được bật lại.

**Từ v0.2**, nhấn **Win + R**, nhập `%LOCALAPPDATA%\MazePilot`, sao chép `settings.json` vào `config` bên cạnh `MazePilot.exe` mới. Sao lưu tệp đích trước nếu bạn đã tạo cấu hình mới. Kiểm tra lại đường dẫn ADB và mã giả lập sau khi chuyển.

| Thư mục cạnh MazePilot.exe | Nội dung |
| --- | --- |
| `config` | `settings.json` cho hồ sơ chính, `player-*.json` cho hồ sơ khác và `desktop.json` cho chủ đề và ngôn ngữ |
| `logs` | `session.log`, `previous.log` khi xoay nhật ký, `error.log` khi có lỗi |
| `screenshots` | `last-error.png` giữ nguyên kích thước ảnh ADB gần nhất khi bị kẹt. Tệp `last-error.json` chứa điểm khớp và trạng thái nhận diện |

Các hồ sơ phụ có thư mục con riêng trong logs và screenshots. Dùng **Nhật ký → Ảnh lỗi** để đi thẳng tới đúng thư mục. Lỗi trước khi lấy được ảnh, như thiếu ADB, có thể chỉ có nhật ký. Hãy che thông tin tài khoản trước khi chia sẻ. Để mang app sang máy khác, đóng app rồi sao chép cả thư mục.

![Giao diện tối và danh sách mua bằng Ore](docs/tune-up.png)

## Cách app quyết định

- Area từ 1 đến 200. App đọc danh sách bằng bộ nhận dạng chữ số và OCR, đối chiếu số thứ tự các hàng rồi kiểm tra Area trên Quest Preparation trước khi bấm Explore. Lượt sau dùng lại Area nếu còn đúng.
- Ưu tiên mặc định là Unknown → Event → Risky Battle → Battle → Shop. Có thể sắp xếp lại. App chọn Boss khi bắt buộc. Rest và Help xếp sau danh sách. Event chọn phương án đầu. Bỏ qua Shop và hỗ trợ giữa lượt, giữ đội hình đang dùng.
- Relic ưu tiên Tatsumiya Ore → Speed → ATK. Khi không nhận ra ưu tiên nào, chọn ngẫu nhiên. Khi SKIP không khả dụng, trận đấu dùng chế độ sẵn có của game.
- Thắng hoặc thua đều qua Next và Search Results. Khi trở lại Maze Dive, app tính một lượt. Nhập 0 lượt để chạy liên tục. Thống kê tính tổng Ore nhận trên màn kết quả, không phải số còn lại. Nếu OCR không đọc được, lượt đó cộng 0.
- Tune-up dùng hệ số MAX. Danh sách mặc định dựa trên lượt mẫu, gồm Mining / Technical Report rồi Type Gear / Physical / Sensor. Hãy sửa trước khi chạy thật. App có danh mục 42 ô dựa trên vị trí trong Daily (Skill Report I, II), Type Gear, Mining và Artifacts. Các tab Disk và Unit bị khóa trong mẫu nên chưa hỗ trợ.
- Mặc định chỉ mua theo danh sách từ trên xuống. Bật **Mua thêm ngoài danh sách** để xét tiếp các mục còn lại được hỗ trợ. App kiểm tra tab, số dư, biểu tượng Ore, nút Max hoặc Use và yêu cầu số dư giảm sau mỗi lần mua. Không có lệnh mua bằng kim cương. Thứ tự cố định không bảo đảm tối ưu toán học hoặc tiêu hết Ore.
- **Tắt tự mua sẽ bỏ qua mua sắm và kết thúc lượt.** Khi hết lựa chọn, nếu còn Ore, app chỉ xác nhận bỏ dư sau khi đã bấm Done và nhận ra cảnh báo cụ thể. Ore dư sẽ mất, không chuyển sang lượt sau.

## Khi Tune-up dừng lại

Mở **Nhật ký** và xem số Ore vừa đọc. App bỏ qua ô LvMAX hoặc bị khóa. Khi không xác định được nút mua, app chờ để tránh bỏ mất Ore. Khi số dư chưa giảm sau thao tác mua, app dừng sau thời gian kiểm tra để tránh mua lặp. Bấm **Ảnh lỗi** để xem ảnh và tệp JSON. Điểm khớp do OpenCV tính chỉ là độ tương đồng với ảnh mẫu, không phải xác suất nhận diện đúng.

## Phạm vi kiểm thử

Đã thử nhận diện với ảnh từ một lượt thắng 720p và cùng bộ ảnh được phóng lên 1080p, dùng ADB mô phỏng. App chuẩn hóa ảnh về 1280 × 720, quy đổi điểm chạm và hai đầu vuốt về độ phân giải thật. App không thay đổi thiết lập DPI của LDPlayer. Chưa kiểm chứng trực tiếp trên LDPlayer ở DPI 280, điều khiển đồng thời nhiều máy thật hay khay hệ thống Windows. Các biến thể Unknown, Event, kết nối lại, màn thua, vật phẩm và Area chưa có đủ mẫu. Nhận diện có thể sai khi giao diện game thay đổi.

App so sánh hai lần nhận diện, giới hạn số lần thử và dừng khi bị kẹt. Nếu bật khôi phục, app thử kết nối lại ADB và mở lại game khi nhận ra launcher Android quen thuộc. Không tự nhập mật khẩu. Nếu giao diện không mở, chạy `MazePilot.exe --check` trong thư mục đã giải nén rồi xem `check.txt`. Bản thử chưa ký số.

<a id="english"></a>

## English quick start

1. Download the Windows x64 ZIP linked at the top and extract the entire folder somewhere writable. If upgrading from v0.3, close both versions and copy your old `config` folder into the new directory.
2. Enable local ADB in LDPlayer 9, set landscape to 1920 × 1080 at 280 DPI or 1280 × 720 at 240 DPI, then restart LDPlayer. Open the English EroLabs game with your team ready and go to Maze Dive.
3. Run **MazePilot.exe**, click **EN**, then open **Connection → Scan devices**. Browse to LDPlayer's `adb.exe` if needed. Select the correct emulator and save.
4. Start with **Observe only** enabled. Check Logs, stop, select the Area and one run, and review **Strategy** and **Spend Ore**. Drag rows to prioritize. Turn off Observe only to allow taps. Press **F10** to stop all profiles.
5. Tune-up uses MAX and may discard leftover Ore when leaving. Turning off purchases discards the entire balance. Use **Logs → Error screenshots** for local diagnostics. Review screenshots before sharing. Automation may violate the game's rules.

## Chạy từ mã nguồn

Dùng Python 3.12 x64. Mô hình OCR tiếng Anh được tải riêng và kiểm tra SHA-256.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --ocr-only
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

Để build Windows portable, cài Zig 0.13.0 trong PATH hoặc trỏ biến ZIG tới zig.exe. Chạy `python build.py` để nhận `dist/MazePilot-0.4-win64.zip`. Khi build lại hãy đổi tên thư mục dist/MazePilot cũ. Tệp ZIP chứa các thư viện nhị phân. Xem NOTICE.txt, LGPL-3 và GPL-3 về thành phần Qt.

Bộ Replay cần `MAZE_FRAMES` trỏ đến thư mục ảnh cục bộ 1280 × 720, tên `720_<thời điểm tính bằng 1/10 giây>.png`. Bài Replay1080 dùng cùng khung hình để kiểm tra quy đổi. Các bài này tự bỏ qua khi thiếu bộ ảnh. Repo không chứa video, ảnh gameplay đầy đủ hay hồ sơ thiết bị.

- `desktop.py`, `style.py`, `language.py` điều khiển Qt Widgets, khay hệ thống và giao diện sáng/tối/đen.
- `app.py`, `device.py` quản lý phiên và gửi thao tác qua ADB cục bộ.
- `vision.py`, `features.json`, `digits.json` nhận diện giao diện. `strategy.py` quyết định hành động.
- `launcher.c`, `resources.rc` và `boot.py` khởi động app Windows và hỗ trợ kiểm tra gói.

Dự án độc lập, tham khảo [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights) và [MaaFramework](https://github.com/MaaXYZ/MaaFramework). Không cần cài hai chương trình này.
