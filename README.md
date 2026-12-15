# MazePilot • Auto Maze cho Muv-Luv Girls Garden X

## [⬇ Tải MazePilot v0.2 cho Windows 64-bit (87 MB)](https://github.com/YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-/raw/refs/heads/main/downloads/MazePilot-0.2-win64.zip)

**Bấm vào liên kết trên để lấy bản chạy sẵn.** Nếu dùng **Code → Download ZIP**, hãy mở thư mục `downloads` trong mã nguồn rồi giải nén thêm tệp `MazePilot-0.2-win64.zip`.

### Bắt đầu nhanh

1. Giải nén toàn bộ gói Windows, mở thư mục `MazePilot` và giữ nguyên các tệp đi kèm. Bạn không cần cài Python.
2. Bật **Local ADB** trong LDPlayer 9 và khởi động lại giả lập. Chọn **1280 × 720, DPI 240**. Mở game tiếng Anh ở màn hình **Quest → Maze Dive**.
3. Chạy **MazePilot.exe**. Trong tab trình duyệt vừa mở, chọn **Kết nối → Quét thiết bị**, chọn đúng giả lập rồi lưu.
4. Bật **Chỉ quan sát** và nhấn **Bắt đầu**. Kiểm tra nhật ký dự kiến mở danh sách Area. Bấm **Dừng** để chỉnh cấu hình.
5. Xem lại **Tiêu Ore** và **Chiến thuật**. Chọn Area đã mở khóa và **1 lượt**, bỏ chọn **Chỉ quan sát** và nhấn **Bắt đầu**. Nhấn **F10** nếu cần dừng.

> Bản thử chưa ký số, đã chạy kiểm thử trên Wine với ADB mô phỏng. Hãy theo dõi lượt đầu trên LDPlayer. App có thể tự tiêu Ore và xác nhận bỏ Ore dư theo cấu hình.

<details>
<summary>Kiểm tra tệp tải về bằng SHA-256</summary>

Trong PowerShell, mở thư mục chứa ZIP rồi chạy `Get-FileHash .\MazePilot-0.2-win64.zip -Algorithm SHA256`. Kết quả cần trùng với mã sau.

`9df10d232150825de8bb98a3f548a7279901e93f0e06472d3eb130d80d46380d`

</details>

Bản thử **0.2** cho một tài khoản trên LDPlayer 9, game EroLabs tiếng Anh. App đọc ảnh và gửi thao tác chạm qua ADB cục bộ. Bạn vẫn dùng được chuột Windows khi game chạy trong giả lập. Cần để game ở phía trước **bên trong Android**.

## Chạy bản Windows x64

1. Giải nén toàn bộ ZIP ra thư mục riêng. Giữ nguyên `runtime`, `tessdata` và các tệp đi kèm. Bản portable đã có Python. 
2. Trong LDPlayer 9 bật **ADB cục bộ** (Local connection), khởi động lại giả lập. Dùng màn hình ngang 1280 × 720, DPI 240, giao diện tiếng Anh. Cấu hình mẫu là LDPlayer 9.1.49.3 64-bit, 60 FPS.
3. Đăng nhập game, mở **Quest → Maze Dive** và kiểm tra đội hình. Chạy `MazePilot.exe`. Bảng điều khiển tiếng Việt mở ở một địa chỉ 127.0.0.1 ngẫu nhiên trong trình duyệt mặc định.
4. Mở **Kết nối → Quét thiết bị**. Nếu cần, nhập đường dẫn đầy đủ tới adb.exe trong thư mục cài LDPlayer. Khi thấy nhiều máy, chọn đúng mã. Nếu ADB chưa liệt kê máy, nhập địa chỉ cục bộ của máy, ví dụ `127.0.0.1:5555`. Lưu thiết lập.
5. Ở **Nhiệm vụ**, giữ **Chỉ quan sát** và bấm **Bắt đầu**. Trên màn Maze Dive, nhật ký phải hiện dự kiến mở danh sách Area. Chế độ này không chạm màn hình, không mua và không tự chuyển bước.
6. Bấm **Dừng**, xem lại **Tiêu Ore**. Chọn Area đã mở khóa, đặt 1 lượt, bỏ chọn **Chỉ quan sát** rồi bấm **Bắt đầu**. Theo dõi lượt thử đầu. Nút Bắt đầu tự lưu cấu hình. Mỗi lần mở lại app sẽ bật lại chế độ quan sát.
7. Dùng **Tạm dừng** để xử lý thủ công, **Tiếp tục** để chạy tiếp hoặc **F10** để yêu cầu dừng. Thao tác đã gửi đến LDPlayer vẫn có thể hoàn tất. Để đóng hẳn, chọn **Thoát ứng dụng**. Nếu tab mất liên lạc 100 giây, bộ điều khiển tự thoát. Giữ tab hoạt động khi chạy nền.

## Cách app quyết định

- Area từ 1 đến 200. App đọc danh sách bằng OCR, đối chiếu số thứ tự các hàng rồi kiểm tra Area trên Quest Preparation trước khi bấm Explore. Lượt sau dùng lại Area nếu còn đúng.
- Ưu tiên mặc định là Unknown → Event → Risky Battle → Battle → Shop. Có thể sắp xếp lại. App chọn Boss khi bắt buộc. Rest và Help xếp sau danh sách. Event chọn phương án đầu. Bỏ qua Shop và hỗ trợ giữa lượt, giữ đội hình đang dùng.
- Relic ưu tiên Tatsumiya Ore → Speed → ATK. Khi không nhận ra ưu tiên nào, chọn ngẫu nhiên. Chiến đấu dùng chế độ sẵn có của game.
- Thắng hoặc thua đều qua Next và Search Results. Khi trở lại Maze Dive, app tính một lượt. Nhập 0 lượt để chạy liên tục. Thống kê tính tổng Ore nhận trên màn kết quả, không phải số còn lại. Nếu OCR không đọc được, lượt đó cộng 0.
- Tune-up dùng hệ số MAX. Danh sách mặc định dựa trên lượt mẫu, gồm Mining / Technical Report rồi Type Gear / Physical / Sensor. Hãy sửa trước khi chạy thật. App có danh mục 42 ô dựa trên vị trí trong Daily (Skill Report I, II), Type Gear, Mining và Artifacts. Các tab Disk và Unit bị khóa trong mẫu nên chưa hỗ trợ.
- Mặc định chỉ mua theo danh sách từ trên xuống. Bật **Mua thêm ngoài danh sách** để xét tiếp các mục còn lại được hỗ trợ. App kiểm tra tab, số dư, biểu tượng Ore, nút Max hoặc Use và yêu cầu số dư giảm sau mỗi lần mua. Không có lệnh mua bằng kim cương. Thứ tự cố định không bảo đảm tối ưu toán học hoặc tiêu hết Ore.
- **Tắt tự mua sẽ bỏ qua mua sắm và kết thúc lượt.** Khi hết lựa chọn, nếu còn Ore, app chỉ xác nhận bỏ dư sau khi đã bấm Done và nhận ra cảnh báo cụ thể. Ore dư sẽ mất, không chuyển sang lượt sau.

## Giới hạn và xử lý lỗi

Đây là công cụ độc lập, chưa xác minh một lượt thật trên Windows với LDPlayer. Đã thử logic với ảnh của một lượt thắng, mô phỏng ADB, thử hộp thoại bằng chữ tổng hợp và đối chiếu bố cục ảnh thua. Bản Windows đã được kiểm tra phụ thuộc qua Wine. Chưa có đủ mẫu cho Unknown, các Event khác, toàn bộ Area, vật phẩm khóa, mất mạng và khôi phục sau crash. Chưa hỗ trợ chạy song song nhiều tài khoản. Tự động hóa có thể vi phạm quy định trò chơi và gây rủi ro cho tài khoản.

Nhận diện phụ thuộc bản tiếng Anh, màu nút và vị trí. Nếu game đổi giao diện, có thể chọn sai, bỏ qua vật phẩm mua được hoặc mất Ore dư. Hãy thử ở chế độ quan sát trước. App chờ hai lần nhận diện khớp, giới hạn thử lại và dừng nếu kẹt. Khi bật khôi phục, app thử nối lại ADB, nhận diện một số thông báo Retry và mở lại game nếu nhận ra launcher Android quen thuộc. Chỉ dùng phiên đăng nhập sẵn có. Không tự nhập mật khẩu hay xử lý CAPTCHA.

Cấu hình, nhật ký và ảnh lỗi gần nhất nằm ở `%LOCALAPPDATA%\MazePilot`. Không chia sẻ ảnh lỗi công khai nếu chưa che thông tin cá nhân. Nếu app không mở, chạy `MazePilot.exe --check` và xem `check.txt` trong thư mục đã giải nén. Bản thử chưa ký số.

## Mã nguồn và kiểm thử

Dùng Python 3.12 x64 và môi trường ảo. Các gói có trong requirements.txt. Mô hình OCR được tải riêng và kiểm tra SHA-256.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --ocr-only
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

Để build portable cần Zig 0.13.0 trong PATH hoặc biến ZIG trỏ đến zig.exe. Chạy `python build.py` để nhận `dist/MazePilot-0.2-win64.zip`. Build script tải CPython nhúng, wheel Windows và mô hình OCR theo mã SHA đã ghi. Sao lưu hoặc đổi tên thư mục dist/MazePilot trước khi build lại.

Các bài Replay cần biến MAZE_FRAMES trỏ tới thư mục ảnh 1280 × 720 từ video tham chiếu riêng. Tên ảnh theo mẫu `720_<thời điểm tính bằng 1/10 giây>.png`. Các bài này tự bỏ qua khi không có bộ ảnh. Video, ảnh đầy đủ, tài khoản và nhật ký không nằm trong repo.

- `device.py` điều khiển một mã thiết bị ADB cục bộ.
- `vision.py` và `features.json` đọc các vùng giao diện bằng OCR và đặc trưng thang xám đã lượng tử hóa.
- `strategy.py` tách quyết định theo trạng thái khỏi việc gửi thao tác.
- `app.py` quản lý phiên, kiểm tra lặp, phục hồi và HTTP nội bộ. `index.html` cung cấp giao diện.
- `launcher.c` và `boot.py` khởi chạy bản Windows và kiểm tra thư viện.

Tham khảo cách điều phối tác vụ và giới hạn thử lại trong [MAA ProcessTask](https://github.com/MaaAssistantArknights/MaaAssistantArknights/blob/dev/src/MaaCore/Task/ProcessTask.cpp) và [MaaFramework Pipeline](https://github.com/MaaXYZ/MaaFramework/blob/main/docs/en_us/3.1-PipelineProtocol.md). Bản này dùng Python, OpenCV, Tesseract và ADB trực tiếp. Không cần cài MAA hay MaaFramework.
