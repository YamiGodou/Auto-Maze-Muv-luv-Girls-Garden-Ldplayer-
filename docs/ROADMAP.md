# Lộ trình tối ưu MazePilot

Các số phiên bản dưới đây là mốc **đề xuất** để thảo luận, chưa phải lịch phát hành. Mỗi giai đoạn cần được chốt đúng phạm vi. Dùng [trạng thái hiện tại](PROJECT_STATE.md) làm mốc so sánh, [quyết định dự án](DECISIONS.md) làm giới hạn và [mục 4 đặc tả](MAZE_FARM_STRATEGY.md#measure) để đánh giá. Nếu một thay đổi tăng Ore/phút nhưng làm tăng nguy cơ mất Ore, bấm sai hoặc kẹt lượt, giữ phương án đang dùng và báo đánh đổi.

## 1 · Ổn định một tài khoản và đo đúng · đang thực hiện

- Chạy quan sát trước trên LDPlayer 9, 1080p DPI 280. Đề xuất đợt 5–10 lượt Area 50 với cùng đội, cấu hình và chế độ để tìm lỗi kỹ thuật. Ghi riêng can thiệp tay, thời gian ADB, nhận diện, từ lúc SKIP sáng đến thao tác, lỗi chuyển màn, số dư và thời gian cuối lượt. Dùng ảnh phát lại để kiểm tra lại ở 720p.
- Kiểm tra riêng Boss, Achievements, Barter, chọn Area, Defeat, OCR số dư và mua MAX. Làm rõ phương án khi tắt tự mua hoặc còn dư. Không tiêu Ore để thử nhánh chưa được phép.
- Khi được duyệt, bổ sung thống kê từng lượt tại máy và phân loại kết quả trước khi tối ưu chiến thuật. Đối chiếu số dư đầu Tune-up với Search Results, khoản đã chi và dư. Không cần bật lưu ảnh để dùng thống kê.

**Điều kiện chuyển bước**. Truy được từng lượt từ bắt đầu đến kết cục hoặc lý do thiếu dữ liệu. Không có giao dịch lặp hay hành động ngoài phạm vi trong bộ kiểm tra. Báo tỷ lệ thiếu và các ca chưa giải quyết. Đợt thí điểm không đủ để tự đổi Area.

<a id="popup-transition"></a>

### Chuyển màn và thông báo Relic · đã triển khai v0.5.3, chờ thử thực tế

Đối chiếu [phạm vi đã thử](PROJECT_STATE.md#checks053) trước khi đánh giá Hybrid AI cho v0.6. Nếu nhận ra đúng bảng Auto, ưu tiên chạm ngoài một lần theo [K20](GAME_KNOWLEDGE.md) ở vùng đã kiểm tra. Đọc lại Quest Preparation và kiểm tra đội trước khi tiếp tục. Giữ [đường về Home](#home-recovery) làm dự phòng.

1. **Giữ nguyên đội**. Phát lại [ca Prepare](PROJECT_STATE.md#prepare-auto) cả khi sảnh kéo dài, ADB chậm, tạm dừng rồi tiếp tục hoặc mất kết nối lúc gửi. Sau khi gửi Prepare một lần, khóa gửi lại cho đến khi xác định được kết quả. Nếu không rõ trạng thái, chờ có giới hạn rồi dừng. Chỉ Explore khi Quest Preparation ổn định và khớp Area. Thử cả quay lại do sai Area, mở phiên ngay tại Quest Preparation và chạy lượt kế tiếp. Không để khóa cũ chặn lượt mới.
2. **Đóng đúng thông báo**. Thử [B1 và B2](PROJECT_STATE.md#relic-layouts) ở cả hai độ phân giải. Kiểm tra ngữ cảnh, tiêu đề, ô thưởng và nền mờ qua hai khung. Khi chắc chắn đây là thông báo nhận Relic, thử đóng một lần ở vùng ngoài đã kiểm tra. Đọc lại màn hình, chỉ tiếp tục nếu thông báo đã biến mất và Next sáng. Nếu còn lớp phủ hoặc nhận diện mâu thuẫn, không bấm xuyên hay thử liên tục.
3. **Kiểm tra nhầm lẫn**. Dùng cả thông báo chưa biết, dấu × đơn lẻ, Next mờ, màn chọn Relic, hộp thoại mua và xác nhận bỏ Ore. Không suy ra quyền đóng từ một dấu × hay một từ khóa. Chế độ quan sát phải gửi 0 thao tác.

**Đề xuất mở rộng sau v0.5.3, chờ chốt**. Theo E09, thử cả Event, Unknown và mở phiên ngay tại popup. Nhận diện kết quả nhận, mất hoặc cả hai qua tiêu đề và bố cục ổn định. Dùng viền ô làm tín hiệu phụ, thử thay hình bên trong bằng icon chưa gặp. Không bắt buộc có lịch sử Event hay mẫu từng Relic. Sau khi đóng, nhận diện lại màn hiện tại. Chỉ bấm Next khi xác nhận đúng nút đang sáng. Nếu đã chuyển thẳng sang màn quen thuộc, xử lý theo màn đó sau khi xác nhận. Với màn lạ, chờ có giới hạn và dừng an toàn.

**Tiếp tục sau kết quả, chờ chốt**. Dùng [E10](PROJECT_STATE.md#run-next) để thử tìm vị trí thật của khung và kiểm tra vùng bên dưới theo khung. Tách nhận diện Next khỏi chọn phương án. Ưu tiên kiểm tra lớp phủ, yêu cầu hai khung nhất quán, xác minh chuyển màn sau mỗi lần bấm. Ghi riêng loại thao tác, điểm khớp và lý do chờ. Thử cả Next mờ, màn sau trận, nhiều trang kết quả và màn chưa biết. Không đổi chiến thuật chọn Route hoặc Event.

<a id="home-recovery"></a>

### Về Home trước Explore · dự phòng v0.5.3

- Giữ điểm Prepare và khóa bấm lặp. Chỉ cân nhắc phục hồi khi chắc chắn chưa bắt đầu lượt, nhận ra màn cụ thể và nút Home trong game đang dùng được. Không bấm theo tọa độ khi gặp màn lạ, cửa sổ che nút, Event, trận hoặc Tune-up.
- Tối đa một lần phục hồi qua Home cho mỗi lần chuẩn bị lượt. Kiểm tra từng màn Home → Quest → Maze Dive, giữ số lượt và mục tiêu. Đọc lại Start Area ở sảnh theo [K19](GAME_KNOWLEDGE.md), kiểm tra Area ở Quest Preparation. Không tính lần quay về này là hoàn thành lượt.
- Đối chiếu vùng đội hình và Memory nhìn thấy khi đóng Auto, thêm các ô đã lưu trong RAM ở lượt trước nếu có. Nếu phát hiện khác biệt, có hộp thoại lạ hoặc phục hồi thất bại thì dừng báo người chơi. Chưa xác minh [H05](GAME_KNOWLEDGE.md).

<a id="area-d09"></a>

### Area mở rộng · đã triển khai trong v0.5.2, chờ thử trên game

Xem [phạm vi đã thử](PROJECT_STATE.md#checks052). Theo [D09](DECISIONS.md), kiểm tra riêng việc nhập số và việc game thực sự cho phép vào tầng. Không yêu cầu bật Auto Area.

- Kiểm tra nhập, tăng từ 200 lên 201, lưu và mở lại hồ sơ. Thử 1, 200, 201 và số có bốn chữ số bằng dữ liệu mô phỏng. Từ chối 0, số âm và giá trị không nguyên ở ô Area. Giữ quy ước 0 ở ô số lượt để chạy liên tục.
- Phát lại danh sách đi qua mốc 200, kiểm tra số trên hàng được chọn, ở sảnh và tại Quest Preparation. Chỉ bấm Explore khi đọc đúng số đã yêu cầu. Ghi riêng phần chưa kiểm chứng trên game thật.
- Nếu tầng chưa mở, không tồn tại hoặc chưa đọc chắc chắn, giới hạn số lần tìm và báo rõ cho người chơi. Không tự hạ xuống 200, đổi sang tầng gần nhất hoặc cuộn vô hạn.

## 2 · Nhận diện có kiểm chứng · ứng viên v0.6

- **Hybrid AI cho popup**. Giữ kiểm tra hình ảnh nhẹ ở luồng chính. So sánh OCR nhiều vị trí với một bộ phân loại ảnh nhỏ chạy CPU cục bộ khi dấu hiệu lớp phủ có mặt nhưng bố cục quen thuộc không khớp. Cho phép trả về “chưa biết”. Bộ phân loại chỉ đề xuất loại màn, luồng thao tác vẫn phải xác nhận trước và sau khi bấm. Chỉ cân nhắc thêm mô hình nếu có lợi trên lượt mới. Lỗi gửi lại Prepare cần kiểm soát riêng dù nhận diện đúng.
- Đo riêng số popup bị bỏ sót, đóng nhầm, đã gửi đóng nhưng lớp phủ còn hiện và thời gian tới Next hợp lệ. Chia theo bố cục và phiên, kiểm tra thêm khi đổi phiên bản game. Không dùng lại ba ảnh đã chọn vùng OCR để ước lượng kết quả trên lượt mới.
- Ưu tiên cải thiện vùng đọc, chữ số, thời gian chờ và xác nhận trạng thái. Lập bộ đối chứng bằng mẫu được chia sẻ tự nguyện, gồm nút sáng, mờ, bị che, popup và màn chuyển tiếp. Tách theo phiên hoặc lượt để các ảnh gần trùng không lọt giữa tập hiệu chỉnh và tập đánh giá.
- Chỉ thử mô hình nhẹ chạy tại máy cho tình huống bộ nhận diện hiện có còn mơ hồ. So sánh bỏ sót, bấm nhầm, độ trễ trung vị và phân vị 95, CPU và RAM trên cùng máy. Tách tài nguyên MazePilot khỏi LDPlayer. Không cần dịch vụ trả phí.
- Các mốc từng được cân nhắc để đo là RAM dưới 250 MB, CPU trung bình dưới 5% trên i5-14400F với một hồ sơ và mô hình bổ sung dưới 10 MB nếu cần. Chưa có số đo đảm bảo những mốc này. GPU vẫn là tùy chọn.

**Điều kiện chuyển bước**. Có kết quả trên dữ liệu độc lập và LDPlayer thật, đo cả tình huống âm tính. Chỉ giữ thay đổi khi lợi ích ổn định, không làm yếu kiểm tra trước thao tác, có cách quay về bộ nhận diện cũ. Có thể bỏ qua mô hình mới nếu cải thiện theo quy tắc đã đủ.

## 3 · Chiến thuật có cấu hình · ứng viên v0.7

1. Tách từng phần của `Pilot` thành quyết định thuần dữ liệu. Tái hiện lựa chọn hiện tại trong kiểm thử, giữ khóa Area, hồ sơ và thứ tự người chơi đã lưu. Ghi lý do cùng phương án thay thế trong chế độ quan sát.
2. Nhận diện Event và lựa chọn có bằng chứng, tách Relic theo tác dụng, xác minh Core và cách tính thưởng. Chỉ dùng điểm Route và rủi ro theo HP khi đã đọc được dữ liệu cần thiết. So sánh phương án mới với phương án hiện tại trên cùng chuỗi trạng thái.
3. Thử có kiểm soát theo nhóm Area, đội hình và phiên bản. Tách riêng việc phê duyệt Auto Area, thoát sớm, Shop, Craft và thay luồng Done. Chưa xác minh được thì giữ tắt các nhánh mới.

**Điều kiện chuyển bước**. Đạt các ca áp dụng ở mục 10 đặc tả, báo các ca chưa thử, đo Ore/phút, Clear, Defeat và thời gian bị kẹt trên mẫu so sánh được. Không tự ghi đè cấu hình từ một nhóm kết quả nhỏ.

## 4 · Mở rộng nhiều hồ sơ · ứng viên v0.8

Dựa trên quản lý hồ sơ và khóa thiết bị hiện có. Thử nhiều LDPlayer thật, mất kết nối, tạm dừng một phiên, dừng tất cả, tranh chấp ADB, tách thống kê và giới hạn tài nguyên. Đo cả khi tắt và khi có đồng ý lưu ảnh.

**Điều kiện chuyển bước**. Không gửi thao tác nhầm thiết bị hoặc trộn nhật ký, ảnh và số liệu giữa hồ sơ trong bộ thử. Đưa ra khuyến nghị số phiên dựa trên phép đo thực tế.

## 5 · Phân phối cộng đồng · ứng viên v0.9 đến v1.0

Xem xét nhập/xuất cấu hình có kiểm tra, hỗ trợ nâng cấp, thông báo cập nhật tùy chọn và hoàn thiện giao diện song ngữ. Không nhập kèm quyền lưu ảnh. Kiểm tra bản portable mới trong thư mục sạch, nâng cấp từ bản cũ và khả năng quay lại. Cập nhật hướng dẫn Anh trước, Việt sau, changelog, tải ZIP và SHA-256 khi phát hành.

**Mục tiêu nghiệm thu đề xuất**. Thử dài hạn 100 lượt không can thiệp, công bố điều kiện thử, số lượt thực tế, lỗi, tỷ lệ kết quả và chi phí tài nguyên. Đây là mục tiêu kiểm chứng độ ổn định, chưa phải cam kết 100 lượt thắng hoặc kết quả đã đạt.
