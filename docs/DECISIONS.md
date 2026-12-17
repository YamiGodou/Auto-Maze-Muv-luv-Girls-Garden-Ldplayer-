# Quyết định dự án Auto Maze

Chỉ ghi cam kết đã thống nhất và lý do. [Trạng thái](PROJECT_STATE.md) mô tả mã đang chạy. [Đặc tả](MAZE_FARM_STRATEGY.md) chứa đề xuất thử nghiệm. Khi thay đổi một quyết định đã chốt, thêm bản ghi mới, dẫn mã cũ, phạm vi thay thế, lý do và căn cứ phê duyệt. Giữ lại lịch sử.

| Mã | Quyết định đang áp dụng | Lý do và căn cứ |
|---|---|---|
| D01 | Ưu tiên Tatsumiya Ore thực nhận mỗi phút, đồng thời duy trì độ ổn định. So sánh trên dữ liệu đại diện trước khi đề xuất đổi. | Người dùng muốn farm tài nguyên lâu dài. Tổng Ore của một lượt may mắn hoặc số lượt đơn lẻ không phản ánh hiệu suất. |
| D02 | Ứng dụng Windows x64 portable, giao diện desktop, điều khiển LDPlayer qua ADB cục bộ. Hỗ trợ 1080p và giữ tương thích 720p. Dữ liệu người dùng nằm cạnh ứng dụng. | Mở bằng EXE, dễ di chuyển thư mục và giữ chuột Windows rảnh. Các mốc chuyển đổi trong [changelog](../CHANGELOG.md). |
| D03 | Nhận diện tại máy, miễn phí, không cần tài khoản AI, dịch vụ tính phí hoặc GPU bắt buộc. Chỉ mở rộng nhận diện khi đo được cải thiện và chi phí tài nguyên phù hợp. | Dự án cho cộng đồng, cần chạy nhẹ trên một máy và có thể mở rộng nhiều hồ sơ. |
| D04 | Người chơi kiểm soát Area, số lượt, đội có sẵn và thứ tự ưu tiên. Giữ chiến thuật hiện hành làm mốc so sánh. Giữ khả năng chạy lại sau khi kết thúc, SKIP khi khả dụng, tạm dừng, dừng và chỉ quan sát. | Thử một tài khoản trước, có thể lặp quy trình mà không phải sắp đội lại. Xem [quy tắc hiện hành](PROJECT_STATE.md#behavior). |
| D05 | Cho phép tự tiêu Ore cuối lượt theo danh sách có thể kéo thả. Mua ngoài danh sách là tùy chọn riêng, mặc định tắt. Bỏ qua Shop giữa lượt theo phương án ban đầu. | Phần Ore dư hết hiệu lực sau lượt. Người chơi cần tự quyết định ưu tiên tài nguyên. Quyền mua Tune-up không bao hàm mua trong Shop hoặc giao dịch Event mới. |
| D06 | Lưu ảnh mẫu mặc định tắt, cần đồng ý riêng mỗi phiên. Chỉ lưu cục bộ, xuất ZIP thủ công. Nêu rõ riêng tư trong app và trên GitHub. Không công bố dữ liệu cá nhân. | Ảnh có thể chứa UID, chat hoặc thông báo. Người chơi tự kiểm tra và chọn có chia sẻ hay không. |
| D07 | Hỗ trợ tiếng Anh, tiếng Việt, giao diện sáng, tối và Night màu đen. README hướng dẫn bằng tiếng Anh trước, tiếng Việt sau. Khi phát hành có ZIP Windows, đường dẫn tải, hướng dẫn và changelog theo phiên bản trên GitHub. | Người dùng cộng đồng cần bản chạy được, dễ cài và dễ kiểm tra thay đổi. Bộ mã nguồn và bản portable có mục đích riêng. |
| D08 | Trước khi thực hiện đề xuất, chờ người dùng chốt đúng phạm vi. Từng bước cải thiện kiến trúc hiện có. Codex cập nhật tài liệu liên quan trong cùng phiên khi có thay đổi thực chất. | Giữ quyết định qua nhiều phiên, tránh viết lại app và tránh làm thêm ngoài yêu cầu. Lần thiết lập hồ sơ dự án chỉ duyệt tài liệu. |
| D09 | Yêu cầu cho bản sau là bỏ giới hạn cứng Area 200. Giữ số nguyên dương từ 1, không thay 200 bằng một trần cố định khác theo nội dung game. Tôn trọng Area người chơi chọn và chỉ bắt đầu khi xác nhận được đúng Area trong game. | Người chơi cho biết 200 là mốc hiện tại và game có thể mở thêm tầng. [Ảnh S1](GAME_KNOWLEDGE.md) xác nhận có Area 200. Ban đầu chỉ ghi tài liệu. Người dùng đã chốt nâng cấp sau khi gửi ảnh S4. Xem [kết quả v0.5.2](PROJECT_STATE.md#checks052). |
| D10 | Chốt v0.5.3 trước v0.6. Giữ vị trí Prepare, khóa bấm lặp, ưu tiên đóng Auto và thông báo nhận Relic bằng chạm ngoài, kiểm tra kết quả. Giới hạn phục hồi qua Home ở bước chuẩn bị. | Tôn trọng D04, bảo vệ đội hình và số lượt. Ban đầu chỉ duyệt chẩn đoán sau v0.5.2, sau đó người dùng chốt triển khai và phát hành v0.5.3. Xem [kết quả](PROJECT_STATE.md#checks053). |
| D11 | Chốt v0.5.4 cho nhận diện kết quả dùng chung, Next theo bố cục, phục hồi giới hạn và nhật ký. Khi đề xuất sửa, xét cả nhóm lỗi và kiểm thử hồi quy theo [AGENTS](../AGENTS.md). | Cùng kiểu thông báo sau nhiều Route, icon và chữ có thể thay đổi. Một lần chạm ngoài, thêm tối đa một lần × khi bật khôi phục và xác nhận lại cùng thông báo. Giữ thứ tự Route, chính sách mua và ưu tiên Relic. Chưa duyệt dùng AI hoặc đổi chiến thuật. |
| D12 | Gộp cải tiến đo hiệu quả và lịch sử cục bộ vào thẳng v0.6 sau v0.5.4. | Đo theo D01 trước khi thay chiến thuật. Dùng [mục 4](MAZE_FARM_STRATEGY.md#measure) và đối chiếu [đợt 5 lượt](PROJECT_STATE.md#checks054). D03 vẫn áp dụng khi đánh giá mô hình bổ sung. |

## Chưa có quyết định thay thế

- Mô hình bổ sung cho popup vẫn ở mức đề xuất theo D03 và D08.
- Khi tắt tự mua, có dừng hẳn ở Tune-up như đề xuất hay giữ luồng Done hiện tại. Cách xử lý số dư khi đã hết danh sách cũng cần quyết định riêng.
- Chưa duyệt tự đổi Area, tự bỏ lượt, chọn theo HP, thay lựa chọn Event đầu tiên, đổi cách chọn ngẫu nhiên, mua giữa lượt hoặc dùng Craft. Cũng chưa duyệt bật mặc định bất kỳ chế độ thử nào.
- Chưa chọn mô hình mới, ngưỡng hiệu năng bắt buộc hay lịch phát hành. Các mốc [lộ trình](ROADMAP.md) là đề xuất.
