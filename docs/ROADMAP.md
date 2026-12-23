# Lộ trình tối ưu MazePilot

Các số phiên bản dưới đây là mốc **đề xuất** để thảo luận, chưa phải lịch phát hành. Mỗi giai đoạn cần được chốt đúng phạm vi. Dùng [trạng thái hiện tại](PROJECT_STATE.md) làm mốc so sánh, [quyết định dự án](DECISIONS.md) làm giới hạn và [mục 4 đặc tả](MAZE_FARM_STRATEGY.md#measure) để đánh giá. Nếu một thay đổi tăng Ore/phút nhưng làm tăng nguy cơ mất Ore, bấm sai hoặc kẹt lượt, giữ phương án đang dùng và báo đánh đổi.

## 1 · Ổn định một tài khoản và đo đúng · đang thực hiện

- Chạy quan sát trước trên LDPlayer 9, 1080p DPI 280. Đề xuất đợt 5–10 lượt Area 50 với cùng đội, cấu hình và chế độ để tìm lỗi kỹ thuật. Ghi riêng can thiệp tay, thời gian ADB, nhận diện, từ lúc SKIP sáng đến thao tác, lỗi chuyển màn, số dư và thời gian cuối lượt. Dùng ảnh phát lại để kiểm tra lại ở 720p.
- Kiểm tra riêng Boss, Achievements, Barter, chọn Area, Defeat, OCR số dư và mua MAX. Làm rõ phương án khi tắt tự mua hoặc còn dư. Không tiêu Ore để thử nhánh chưa được phép.
- v0.6 đã có [lịch sử từng lượt tại máy](PROJECT_STATE.md#checks06). Tiếp theo kiểm tra độ phủ thực tế, thời gian tới lần mua đầu theo số mục LvMAX, rồi xác minh nhãn kết quả trước khi tối ưu chiến thuật. Đối chiếu số dư đầu Tune-up với Search Results, khoản đã chi và dư. Không cần bật lưu ảnh để dùng thống kê.

**Điều kiện chuyển bước**. Truy được từng lượt từ bắt đầu đến kết cục hoặc lý do thiếu dữ liệu. Không có giao dịch lặp hay hành động ngoài phạm vi trong bộ kiểm tra. Báo tỷ lệ thiếu và các ca chưa giải quyết. Đợt thí điểm không đủ để tự đổi Area.

<a id="popup-transition"></a>

### Chuyển màn và thông báo kết quả · đã triển khai v0.5.3–v0.5.4, đã có log thử một phần

Đối chiếu [phạm vi đã thử](PROJECT_STATE.md#checks053) trước khi đánh giá mô hình bổ sung. Nếu nhận ra đúng bảng Auto, ưu tiên chạm ngoài một lần theo [K20](GAME_KNOWLEDGE.md) ở vùng đã kiểm tra. Đọc lại Quest Preparation và kiểm tra đội trước khi tiếp tục. Giữ [đường về Home](#home-recovery) làm dự phòng.

1. **Giữ nguyên đội**. Phát lại [ca Prepare](PROJECT_STATE.md#prepare-auto) cả khi sảnh kéo dài, ADB chậm, tạm dừng rồi tiếp tục hoặc mất kết nối lúc gửi. Sau khi gửi Prepare một lần, khóa gửi lại cho đến khi xác định được kết quả. Nếu không rõ trạng thái, chờ có giới hạn rồi dừng. Chỉ Explore khi Quest Preparation ổn định và khớp Area. Thử cả quay lại do sai Area, mở phiên ngay tại Quest Preparation và chạy lượt kế tiếp. Không để khóa cũ chặn lượt mới.
2. **Phục hồi sau thông báo**. Đối chiếu [kết quả v0.5.4](PROJECT_STATE.md#checks054) với lượt mới qua Event và Unknown. Đếm số lần chạm ngoài thành công, phải dùng ×, bị dừng và bấm nhầm. Thử cả trở về bản đồ và mở phiên giữa popup. Kiểm tra cấu hình tắt khôi phục và Chỉ quan sát.
3. **Khả năng áp dụng cho bố cục mới**. Giữ bộ ca B1–B4, E10, dịch chuyển tiêu đề và nút, thay icon, đổi số ô, Next mờ, trang chưa đổi và hộp thoại có lựa chọn. Bổ sung ảnh độc lập trước khi nới quy tắc cho kiểu thông báo chưa rõ. Đo trên cùng máy và cùng chế độ trước khi đề xuất thêm mô hình.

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

### Rời Support và Shop · v0.7.1

Đối chiếu [kết quả phát lại](PROJECT_STATE.md#stable071) với lượt Area 60 trên LDPlayer. Theo dõi loại màn trước và sau Leave, số lần thử lại, thao tác tay và thời gian kẹt. Kiểm tra lại sau khi game đổi bố cục. Chỉ mở rộng cơ chế thử lại khi có bằng chứng thao tác an toàn và cách xác nhận kết quả.

### Smart khi thiếu dữ liệu · v0.7.2

Đối chiếu [kết quả S2](PROJECT_STATE.md#stable072) trên LDPlayer ở Area 70. Xác nhận màn sau Refuse, số lượt cần can thiệp, thời gian chờ, chi phí của lựa chọn dự phòng và Ore/phút tính cả phiên. Phân nhóm theo trạng thái dự phòng Classic và khôi phục.

## 2 · Nhận diện có kiểm chứng · ứng viên v0.8

Rà soát v0.7.5 trên tám nhóm ảnh đã chia sẻ cho 169 PNG khác nhau theo SHA-256, gồm 10 Event, 1 Unknown. Đây là nhóm nguồn, chưa phải nhãn popup được kiểm chứng. Không đưa ảnh hay chỉ mục cá nhân lên GitHub. Cần phân biệt khung gần trùng và bổ sung phiên độc lập trước khi so sánh mô hình với OCR. Chưa huấn luyện mô hình mới.

- **Hybrid AI cho popup**. [v0.8](PROJECT_STATE.md#stable08) đã thử giới hạn ở tiêu đề nhận và mất Relic. Bước tiếp theo là kiểm tra trên phiên độc lập có cả hộp thoại cần lựa chọn, trước khi mở rộng sang nhóm khác. Giữ kiểm tra hình ảnh nhẹ ở luồng chính. So sánh OCR nhiều vị trí với một bộ phân loại ảnh nhỏ chạy CPU cục bộ khi dấu hiệu lớp phủ có mặt nhưng bố cục quen thuộc không khớp. Cho phép trả về “chưa biết”. Bộ phân loại chỉ đề xuất loại màn, luồng thao tác vẫn phải xác nhận trước và sau khi bấm. Chỉ cân nhắc thêm mô hình nếu có lợi trên lượt mới. Lỗi gửi lại Prepare cần kiểm soát riêng dù nhận diện đúng.
- Đo riêng số popup bị bỏ sót, đóng nhầm, đã gửi đóng nhưng lớp phủ còn hiện và thời gian tới Next hợp lệ. Chia theo bố cục và phiên, kiểm tra thêm khi đổi phiên bản game. Không dùng lại ba ảnh đã chọn vùng OCR để ước lượng kết quả trên lượt mới.
- Ưu tiên cải thiện vùng đọc, chữ số, thời gian chờ và xác nhận trạng thái. Lập bộ đối chứng bằng mẫu được chia sẻ tự nguyện, gồm nút sáng, mờ, bị che, popup và màn chuyển tiếp. Tách theo phiên hoặc lượt để các ảnh gần trùng không lọt giữa tập hiệu chỉnh và tập đánh giá.
- Chỉ thử mô hình nhẹ chạy tại máy cho tình huống bộ nhận diện hiện có còn mơ hồ. So sánh bỏ sót, bấm nhầm, độ trễ trung vị và phân vị 95, CPU và RAM trên cùng máy. Tách tài nguyên MazePilot khỏi LDPlayer. Không cần dịch vụ trả phí.
- Các mốc từng được cân nhắc để đo là RAM dưới 250 MB, CPU trung bình dưới 5% trên i5-14400F với một hồ sơ và mô hình bổ sung dưới 10 MB nếu cần. Chưa có số đo đảm bảo những mốc này. GPU vẫn là tùy chọn.

**Điều kiện chuyển bước**. Có kết quả trên dữ liệu độc lập và LDPlayer thật, đo cả tình huống âm tính. Chỉ giữ thay đổi khi lợi ích ổn định, không làm yếu kiểm tra trước thao tác, có cách quay về bộ nhận diện cũ. Có thể bỏ qua mô hình mới nếu cải thiện theo quy tắc đã đủ.

## 3 · Chiến thuật theo dữ liệu · đã có dữ liệu từ v0.9

Đã đưa một phần bước 1–2 vào [Smart và Overnight](PROJECT_STATE.md#stable07). Cần đo hiệu suất trong 8–12 giờ trên LDPlayer thật. Ưu tiên kiểm tra 1 lượt có giám sát rồi nhiều lượt trước khi thử qua đêm. Ghi tổng Ore chia cho toàn bộ thời gian treo máy, kể cả lúc chờ và trước Explore. Tách số giây theo dõi, lần tự tiếp tục, can thiệp tay, lựa chọn Event có chi phí và thời gian Tune-up. So với Classic cùng Area, đội, danh sách mua và chế độ hiệu năng. Từ v0.9 lọc CSV theo strategy. Với bản cũ phải đối chiếu log. Đánh giá thêm Status trên ảnh độc lập trước khi mở rộng.

1. Tách từng phần của `Pilot` thành quyết định thuần dữ liệu. Tái hiện lựa chọn hiện tại trong kiểm thử, giữ khóa Area, hồ sơ và thứ tự người chơi đã lưu. Ghi lý do cùng phương án thay thế trong chế độ quan sát.
2. Nhận diện Event và lựa chọn có bằng chứng, tách Relic theo tác dụng, xác minh Core và cách tính thưởng. Chỉ dùng điểm Route và rủi ro theo HP khi đã đọc được dữ liệu cần thiết. So sánh phương án mới với phương án hiện tại trên cùng chuỗi trạng thái.
3. Thử có kiểm soát theo nhóm Area, đội hình và phiên bản. Tách riêng việc phê duyệt Auto Area, thoát sớm, Shop, Craft và thay luồng Done. Chưa xác minh được thì giữ tắt các nhánh mới.

**Điều kiện chuyển bước**. Đạt các ca áp dụng ở mục 10 đặc tả, báo các ca chưa thử, đo Ore/phút, Clear, Defeat và thời gian bị kẹt trên mẫu so sánh được. Không tự ghi đè cấu hình từ một nhóm kết quả nhỏ.

## 4 · Mở rộng nhiều hồ sơ · chưa ấn định phiên bản

Dựa trên quản lý hồ sơ và khóa thiết bị hiện có. Thử nhiều LDPlayer thật, mất kết nối, tạm dừng một phiên, dừng tất cả, tranh chấp ADB, tách thống kê và giới hạn tài nguyên. Đo cả khi tắt và khi có đồng ý lưu ảnh.

**Điều kiện chuyển bước**. Không gửi thao tác nhầm thiết bị hoặc trộn nhật ký, ảnh và số liệu giữa hồ sơ trong bộ thử. Đưa ra khuyến nghị số phiên dựa trên phép đo thực tế.

## 5 · Phân phối cộng đồng và độ ổn định dài hạn · ứng viên v1.0

Xem xét nhập/xuất cấu hình có kiểm tra, hỗ trợ nâng cấp, thông báo cập nhật tùy chọn và hoàn thiện giao diện song ngữ. Không nhập kèm quyền lưu ảnh. Kiểm tra bản portable mới trong thư mục sạch, nâng cấp từ bản cũ và khả năng quay lại. Cập nhật hướng dẫn Anh trước, Việt sau, changelog, tải ZIP và SHA-256 khi phát hành.

**Mục tiêu nghiệm thu đề xuất**. Thử dài hạn 100 lượt không can thiệp, công bố điều kiện thử, số lượt thực tế, lỗi, tỷ lệ kết quả và chi phí tài nguyên. Đây là mục tiêu kiểm chứng độ ổn định, chưa phải cam kết 100 lượt thắng hoặc kết quả đã đạt.

## Sau v0.8.1

Đã tích hợp [icon tùy chỉnh và hỗ trợ TURN](PROJECT_STATE.md#stable081). Đo tỷ lệ cần bấm SKIP lần hai trên LDPlayer cùng Area, đội và chế độ. Đối chiếu các dòng Hybrid · TURN với ảnh thực tế nếu có. Tiếp tục kiểm tra các trường hợp nút tối trước khi cân nhắc điều chỉnh ngưỡng.

## v0.9.1 · Kiểm chứng hiệu năng

So sánh phiên cùng Area, đội và chế độ. Tách Tune-up lần đầu và lần sau khi đã nhớ hết Daily. Kiểm tra lượt chơi dở, hạn mức vừa làm mới, nhật ký Hybrid và khả năng chạy dài.

Gói mới kèm sẵn Nanairo tại `config/icon.png` từ `assets/icon.png`. Không thêm nút vào app. Cập nhật hướng dẫn song ngữ khi phát hành và nhắc người dùng giữ PNG tùy chỉnh khi nâng cấp.

## v0.10 · Gộp theo D26

Đo số lần thử lại Next, tình trạng kẹt ở Shop, Support và thông báo lạ trên phiên dài. Kiểm tra thông báo khi có bản chính thức kế tiếp. Tiếp tục đánh giá Ore/phút cùng điều kiện trước khi đổi trọng số Smart.

## Sau v0.10.1 · đề xuất

1. Đo 10–20 lượt cùng Area, tách thời gian kiểm tra lần đầu khỏi lượt đã nhớ. Mục tiêu Tune-up dưới 5 giây khi hết lựa chọn.
2. Kiểm chứng phá kỷ lục, Defeat và chạy lại sau khi mở app. Ưu tiên xử lý sai lệch trước khi tối ưu tốc độ.
3. So sánh Classic và Smart cùng Area và đội hình theo Ore thực nhận/phút, Clear và gián đoạn. Chỉ mở rộng Hybrid khi có mẫu lỗi đối chứng.
