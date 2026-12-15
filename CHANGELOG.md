# MazePilot · Changelog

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
