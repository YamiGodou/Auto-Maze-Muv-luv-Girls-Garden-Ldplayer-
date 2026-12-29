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
| D13 | Tách chiến thuật thông minh thành mục riêng có nút **!**. Giữ Classic và ưu tiên đã lưu. Thử [quy tắc Smart](MAZE_FARM_STRATEGY.md#smart-preview) và phục hồi khi treo máy trong bản riêng. | Người dùng muốn thử chiến thuật theo tình huống và giảm gián đoạn qua đêm. Chưa đo được lợi ích. Ngưỡng, cách dự phòng và thời gian theo dõi là tham số thử nghiệm. |
| D14 | Chốt v0.7 chính thức gồm Smart Strategy, Smart Recovery, Watchdog và Overnight Mode. Đăng mã và gói Windows trên GitHub. | Giảm gián đoạn, tránh lặp thao tác khi không có người trông máy. Dùng [quy tắc qua đêm](MAZE_FARM_STRATEGY.md#overnight) theo hồ sơ, giữ Classic mặc định và các giới hạn D04–D06. Đánh giá lợi ích qua cả thời gian treo máy, kể cả lúc kẹt. |
| D15 | Chốt v0.7.1 và phát hành lên GitHub. Phân biệt thao tác theo màn đã xác nhận, kiểm tra kết quả và giới hạn phục hồi. Áp dụng cho Leave ở Support và Shop, giữ Classic và bảo vệ giao dịch. | Hai màn liên tiếp có thể dùng cùng một nút. Tọa độ, thời gian hoặc thay đổi hoạt ảnh đơn lẻ không chứng minh đã chuyển màn. Xem [quy tắc](MAZE_FARM_STRATEGY.md#exit071). |
| D16 | Chốt phát hành v0.7.2 để giảm kẹt khi Smart chưa quyết định được ở Event, Relic và Route. Giữ Classic riêng, chặn bấm lặp, giữ quyền mua theo D05. | S1 có thể bỏ qua cả Refuse và dự phòng ở Barter. [S2](MAZE_FARM_STRATEGY.md#smart-s2) ưu tiên từ chối ở Barter. Dự phòng Classic chỉ áp dụng cho lựa chọn Event, mặc định tắt. Bật có thể tốn tài nguyên trong lượt kể cả khi tắt khôi phục. |
| D17 | Chốt cải thiện Smart khi kẹt và phân nhóm danh mục Tune-up, bổ sung Disk và Unit. | Giữ thứ tự ưu tiên đã lưu và quyền mua thêm. Tách việc đọc lại Event khỏi việc cho phép chọn dòng đầu. |
| D18 | Chốt v0.7.4 xử lý chuyển màn chậm và dừng sau Tune-up. Dùng lại nhận diện Event dự phòng trong Classic. | Giữ cách chọn hàng đầu, giới hạn thao tác và kiểm tra giao dịch. |
| D19 | Chốt v0.7.5 tối ưu Tune-up, thống kê kết quả, dung lượng ảnh và SKIP. | Giữ ưu tiên mua. Bộ nhớ có giới hạn và có thể xóa. Chỉ tính tỷ lệ khi có bằng chứng. Hybrid AI vẫn cần đánh giá riêng. |
| D20 | Chốt v0.8 cho Hybrid AI Offline và tối ưu Tune-up. Dùng bộ phân loại tiêu đề cục bộ để yêu cầu OCR kiểm tra lại. | Không cấp quyền bấm cho dự đoán đơn lẻ. Không nhớ Daily qua lượt vì nút tối có thể do thiếu Ore. |
| D21 | Giữ farm liên tục theo cấu hình kể cả khi đã mua hết Daily và nâng tối đa. Không thêm bộ hẹn giờ kiểm tra Daily hay tự dừng khi hết món. | Giữ luồng Tune-up hiện tại. Phiên 10 lượt dùng để thử độ ổn định. Xem K24 trong GAME_KNOWLEDGE.md. |
| D22 | v0.8.1 mở rộng nhận diện cục bộ, tăng tốc kiểm tra chuyển màn, phục hồi Achievements và hỗ trợ icon Nanairo do người dùng cung cấp. | Giữ D21, không hạ điều kiện nút SKIP sáng, chỉ đọc lại OCR trống khi đã có đủ dấu hiệu của hộp thoại. |
| D23 | v0.9 mở rộng Hybrid Offline và phục hồi, điều chỉnh chờ theo thời gian chụp, bổ sung dữ liệu chiến thuật. | Giữ D21 và trọng số hiện tại đến khi có nhóm lượt thực tế so sánh được. |
| D24 | Từ bản sau v0.9, mặc định tắt Chỉ quan sát cho hồ sơ mới và khi mở lại. Giữ chế độ quan sát khi phải phục hồi cấu hình lỗi. | Người dùng muốn giảm thao tác trước khi farm. Vẫn phải bấm Bắt đầu và cấp phép lưu ảnh riêng. |
| D25 | v0.9.1 giữ D21, bỏ hạn 10 lượt LvMAX, tách lượt chơi dở khỏi chỉ tiêu, đo Hybrid và mở rộng chờ thích ứng. | Chốt theo phiên 22/12. Hạn 24 giờ vẫn áp dụng với LvMAX. Daily không lưu ra đĩa vì chưa xác minh giờ làm mới. |
| D26 | Gộp v0.9.2, v0.9.3 và v0.10 vào v0.10. Chọn phương án A, chỉ đọc GitHub Releases, tải thủ công. Mở rộng nhận diện cục bộ và phục hồi có giới hạn. | Không nhúng token, không tải hay chạy mã tự động. Giữ chính sách chọn Route và chi Ore. |

## Chưa có quyết định thay thế

- Mô hình bổ sung cho popup vẫn ở mức đề xuất theo D03 và D08.
- Khi tắt tự mua, có dừng hẳn ở Tune-up như đề xuất hay giữ luồng Done hiện tại. Cách xử lý số dư khi đã hết danh sách cũng cần quyết định riêng.
- Chưa duyệt tự đổi Area, tự bỏ lượt, thay cách chọn của Classic, mua trong Shop giữa lượt hoặc dùng Craft. Cũng chưa duyệt bật mặc định bất kỳ chế độ thử nào.
- Ngoài D20, chưa chọn mô hình khác, ngưỡng hiệu năng bắt buộc hay lịch phát hành. Các mốc [lộ trình](ROADMAP.md) là đề xuất.

## v0.10.1

Chốt giữ hạn 24 giờ cho từng món để dự phòng tiến độ ngoài app. Kỷ lục Clear không hết hạn theo món. Xóa thủ công đặt lại cả hai để hỗ trợ đổi tài khoản.

| D27 | Khi Smart Classic fallback bật, chọn hàng đầu nếu khung Event và hàng lựa chọn đã xác nhận, kể cả OCR thiếu caption. Giữ chặn Barter và giao dịch được bảo vệ. | Chốt 29/12 theo ảnh Peeking Maze Shifter và log xác nhận fallback ON. |
