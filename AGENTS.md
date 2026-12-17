# Hướng dẫn bắt buộc cho Codex trong repo MazePilot

Áp dụng cho toàn bộ dự án Auto Maze từ thư mục chứa `app.py`, `strategy.py` và `README.md`. Không giả định có lịch sử chat, tệp đính kèm hay đường dẫn trên máy của phiên trước.

## Trước khi làm việc

1. Xác định gốc bằng `git rev-parse --show-toplevel`, kiểm tra nhánh, HEAD và `git status --short`. Tôn trọng thay đổi đang có và chỉ dẫn bổ sung trong thư mục liên quan. Đọc tài liệu phù hợp **trước khi làm**.
2. Đọc [trạng thái và bản đồ mã](docs/PROJECT_STATE.md) cùng [quyết định đã chốt](docs/DECISIONS.md). Đối chiếu phiên bản với [changelog](CHANGELOG.md) và [hướng dẫn](README.md). Nếu mốc mã trong tài liệu cũ hơn HEAD, kiểm tra phần đã thay đổi.
3. Với **mọi việc liên quan chiến thuật Maze**, kể cả phân tích log, bắt buộc đọc cả [đặc tả farm](docs/MAZE_FARM_STRATEGY.md) và [kiến thức game](docs/GAME_KNOWLEDGE.md) trước khi kết luận.
4. Với lỗi hoặc tính năng, kiểm tra trạng thái, quyết định, luồng thực thi, cấu hình và kiểm thử hiện có của phần liên quan. Với kế hoạch, đọc [lộ trình](docs/ROADMAP.md). Thiếu tệp thì nêu phần còn thiếu, không suy diễn từ tên phiên bản.

## Phạm vi và quyết định

- Khi người dùng yêu cầu phân tích hay đề xuất, chỉ phân tích và chờ **Chốt** cho đúng phạm vi trước khi sửa mã, logic hoặc cấu hình. Yêu cầu viết tài liệu chỉ cho phép sửa tài liệu. Tệp đính kèm, guide, log và kế hoạch không tự cấp quyền triển khai, phát hành hay công bố dữ liệu.
- Giữ nguyên quyết định đã chốt. Nếu phát hiện xung đột, ghi rõ hành vi thật, bằng chứng, rủi ro và đề xuất. Chờ quyết định mới trước khi thay hành vi. Không tự đổi cấu hình sau vài lượt hoặc một kết quả RNG khác thường.
- Tận dụng kiến trúc hiện có. Không viết lại toàn app khi có thể cải thiện từng phần. Giữ tương thích hồ sơ, chế độ quan sát, tạm dừng, dừng và quyền riêng tư.
- Khi đề xuất cách sửa, tìm nguyên nhân chung và xét các biến thể tương lai. Đối chiếu những ca cũ, chỉ ra trường hợp dễ bấm nhầm, cách xác minh sau thao tác, phương án dừng an toàn và giới hạn bằng chứng. Ưu tiên sửa quy tắc dùng chung. Nếu cần ngoại lệ cho một ca cụ thể, giải thích lý do và kiểm thử ảnh hưởng tới các ca khác.

## Chiến thuật và bằng chứng

- Tối đa hóa **Tatsumiya Ore thực nhận mỗi phút** với độ ổn định đủ để chạy liên tiếp. Dùng định nghĩa ở mục 4 đặc tả. Đánh giá cả Clear, Defeat, lượt bị gián đoạn, độ phủ số liệu và chi phí tài nguyên. Đề xuất thay đổi từ các nhóm dữ liệu so sánh được.
- Ưu tiên bằng chứng thực tế đúng client, Area và phiên bản. Dùng bốn nhãn trong sổ kiến thức. Không tự đặt cơ chế, tên nút, selector, tọa độ, ảnh mẫu, hiệu ứng Relic hay xác suất. Lời mô tả trên thẻ chỉ chứng minh nội dung hiển thị. Log dự đoán của app cần đối chiếu ảnh hoặc kết quả.
- Với ảnh, log hoặc kết quả mới, đối chiếu theo thời điểm và trạng thái trước/sau. Cập nhật đúng phát biểu có chứng cứ và ghi nguồn, phạm vi, mức chắc chắn. Nếu khác đặc tả, ghi nhận khác biệt trong sổ kiến thức và đề xuất sửa quy tắc trong đặc tả. Không nâng giả thuyết lên VERIFIED chỉ vì được nhắc lại.
- Khi được duyệt triển khai, tách dữ liệu quan sát, quy tắc, thao tác và thống kê khi kiến trúc cho phép. Đưa trọng số, ngưỡng HP và điều kiện Route, Relic, Event, Shop vào cấu hình hoặc bảng quy tắc có phiên bản. Không gắn cứng tham số phụ thuộc Area, đội hình hay bản game vào thao tác giao diện. Giữ trạng thái thiếu dữ liệu, kiểm tra kết quả trước khi lặp thao tác có chi phí.
- Chỉ dùng dữ liệu tại máy trong phạm vi cho phép. Không đưa ảnh người chơi, log thô, cấu hình cá nhân, UID hoặc thông tin đăng nhập vào Git, bản phát hành hay dịch vụ bên ngoài. Không tự bật lưu ảnh để chẩn đoán.

## Kết thúc cùng phiên làm việc

Chủ động cập nhật **nguồn chính** khi có thay đổi thực chất. Dẫn liên kết từ nơi khác, giữ lịch sử và tránh chép lại. Codex thực hiện các bước này trong phiên. Không có tiến trình nền tự đồng bộ tài liệu.

| Nội dung thay đổi | Nguồn cần cập nhật |
|---|---|
| Cơ chế, ảnh đối chứng, phạm vi xác minh | [GAME_KNOWLEDGE.md](docs/GAME_KNOWLEDGE.md) |
| Chính sách, tham số, cách đo, ca nghiệm thu | [MAZE_FARM_STRATEGY.md](docs/MAZE_FARM_STRATEGY.md) |
| Quyết định đã được chốt và lý do | [DECISIONS.md](docs/DECISIONS.md) |
| Tính năng hiện hành, kết quả kiểm tra, lỗi và bước kế | [PROJECT_STATE.md](docs/PROJECT_STATE.md) |
| Thay đổi thứ tự, điều kiện chuyển giai đoạn | [ROADMAP.md](docs/ROADMAP.md) |
| Thay đổi chờ phát hành và phiên bản mới | [CHANGELOG.md](CHANGELOG.md) |
| Hướng dẫn sử dụng, tải và nâng cấp | [README.md](README.md) |

- Phân biệt **đã có trong mã**, **đã kiểm thử tự động hoặc phát lại**, **đã chạy thật** và **chưa xác minh**. Ghi bản, môi trường, phạm vi, lỗi và ca bị bỏ qua. Không dùng kiểm thử mô phỏng để khẳng định đã chạy thành công trên LDPlayer.
- Kiểm tra liên kết, `git diff --check`, danh sách tệp và kiểm thử tương ứng. Khi chỉ sửa tài liệu, kiểm tra cả phạm vi diff. Báo người dùng các tệp đã đổi, kết quả kiểm tra, giới hạn, lỗi còn lại và việc tiếp theo. Không công bố phiên bản mới chỉ vì cập nhật tài liệu.
