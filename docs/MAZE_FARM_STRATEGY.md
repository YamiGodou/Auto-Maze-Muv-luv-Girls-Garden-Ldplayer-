# Auto Maze · Đặc tả chiến thuật farm Tatsumiya Ore

**Bản tích hợp từ đề xuất v1.0 ngày 16/12/2026 · Muv-Luv Girls Garden X**

Tệp gốc do người dùng cung cấp có SHA-256 `f3d05759c457d3e699149be996f8a77a8430540df6b86dbddb04f768bec9d1dd`. Mã này dùng để nhận biết tệp đầu vào trước khi biên tập. Phần cơ chế và năm nguồn guide đã chuyển sang [sổ kiến thức](GAME_KNOWLEDGE.md).

> Mục tiêu đã thống nhất. Các mode, điểm, ngưỡng, công thức dự báo và ca nghiệm thu dưới đây là **HYPOTHESIS** cho đến khi được kiểm chứng và phê duyệt. Không nhập trực tiếp vào settings hiện tại. Xem [hành vi hiện tại và chênh lệch](PROJECT_STATE.md#behavior) trước khi dùng.

<a id="smart-preview"></a>

<a id="smart-s2"></a>

## Smart S2 · v0.7.2

Chỉ bật khi chọn **Dùng chiến thuật thông minh** trong hồ sơ. Hiệu quả của các quy tắc là **HYPOTHESIS**. Bảng trọng số nằm trong `smart.py` (S2), thông số người dùng ở `strategy.DEFAULT`. Classic dùng [quy tắc v0.6](PROJECT_STATE.md#behavior).

- **Route**. Chấm điểm các ô đọc được trong cột SELECT, hòa điểm chọn hàng gần nhất. An toàn ưu tiên Battle, Cân bằng ưu tiên Risky Battle, Ưu tiên Ore thiên về Unknown trong 35% đầu rồi Event. Khi thanh HP thấp nhất trong 5 vị trí ≤ ngưỡng (mặc định 30%) cộng 3 điểm, ưu tiên Rest rồi Battle. Khi đạt ngưỡng Ore (mặc định 3000) hoặc tiến độ từ 70%, ưu tiên Battle. Thiếu số liệu chuyển sang thận trọng. Không đoán lượt Boss hoặc số dư còn thiếu. Nếu không đọc được loại của bất kỳ ô nào, bật khôi phục cho phép đi theo ô đang chọn sau 5 giây chưa tiến triển. Phải xác nhận bản đồ, dấu SELECT đúng hàng, dải sáng và nút vào hoạt động. Có thể đi vào đường ngoài ưu tiên.
- **Event**. Khớp tiêu đề và cặp nút tiếng Anh E01–E04 theo [bằng chứng](GAME_KNOWLEDGE.md), chọn theo nhãn. Barter luôn chọn Refuse theo nhãn. An toàn hoặc thận trọng dùng Escape cho Acid và Leave cho Wings, Big Fish. Nếu đủ điều kiện, chọn Take Ore, Drink và chỉ Risk it ở chế độ Ưu tiên Ore. Dữ liệu đội từ lần vào Route đã xác nhận, sau một lựa chọn không gửi lại trong lúc chờ kết quả. Chưa xác minh giá trị kỳ vọng.
- **Relic**. Đọc ba thẻ, thử lại với độ tương phản khác nếu thiếu cả tên và mô tả. Khi bật khôi phục, sau 3 giây chưa tiến triển có thể xét riêng các thẻ đọc được. Nếu tất cả đều trống hoặc bị lọc thì chờ. Ưu tiên mô tả tăng Ore, chuyển sang Speed rồi ATK khi An toàn hoặc thận trọng. Sau trận chỉ có trạng thái bản đồ trước trận. Lọc các mẫu mô tả mất Ore đọc được. Khi cùng hạng, xếp Core sau thẻ khác rồi ưu tiên từ trái qua phải. Lỗi OCR hoặc hiệu ứng mới vẫn có thể làm sai thứ tự.
- **Event chưa khớp quy tắc**. Nếu bật khôi phục hoặc dự phòng Classic, ưu tiên đúng nhãn Leave, Refuse rồi Decline. Đọc hai vùng và kiểm tra chữ phía sau. Decline là nhãn dự kiến, chưa có bằng chứng về tác dụng. Nếu không có các nhãn này, chỉ khi bật dự phòng Classic mới được dùng hàng đầu trên bố cục Event quen thuộc có 2–3 hàng và đọc được nhãn đầu. Chặn Barter thiếu Refuse, Trade Relics và một số nhãn mua, tiền cao cấp hoặc thoát lượt. OCR và bộ lọc có thể bỏ sót. Có thể mất HP, Ore hoặc Relic. Dự phòng mặc định tắt. S1 từng yêu cầu cả khôi phục, đúng hai nhãn và loại nhiều từ chỉ chi phí.
- **Treo máy**. Hai khung phải khớp hành động và nội dung lựa chọn. Không áp dụng cho hộp thoại bất kỳ. Sau popup có thể tiếp tục khi hiện rõ Next, bản đồ hoặc sau 5 giây có đủ dấu hiệu kết quả trận hay lượt.
- **Giới hạn**. Khi tự chạy và bật khôi phục, nếu chờ hoặc đang trong trận từ 15 giây, không có giao dịch đang chờ xác minh, kiểm tra sau 2 giây mỗi lần, từ giây 60 là 5 giây. Gặp ứng viên thì xác minh lại ở tốc độ hoạt động. Chỉ tiếp tục sau khi vượt kiểm tra của phiên. Màn lạ không đổi có thể giữ app ở chế độ theo dõi cả đêm. Giữ khóa Prepare, chống mua lặp, giới hạn thử lệnh, kiểm tra thiết bị và ứng dụng. Không dùng Home để hủy lượt. Không tự tăng quyền mua, đổi Area hay sửa cấu hình sau khi quan sát kết quả.

<a id="overnight"></a>

## Phục hồi và treo máy · v0.7

Từ v0.7.4, TransitionGuard theo dõi Route, kết thúc trận, thẻ Relic, kết quả và Done. Classic chỉ thử lại khi vùng bảng vẫn khớp với lần bấm và hai khung mới nhất khớp nhau. Xem [thời gian chờ](../README.md#tieng-viet). Smart giữ thêm Watchdog. Không bấm lại lựa chọn Event liên tiếp. Khi bật khôi phục, Classic có thể dùng bộ đọc hàng dự phòng nếu nhận ra tiêu đề và chưa tìm được nút. Giữ hàng đầu kể cả khi Smart sẽ chọn khác.

Từ v0.7.3, khi bật khôi phục hoặc dự phòng Classic, sau 5 giây chưa tiến triển nếu không xác nhận được hàng Event, đọc lại trong vùng rộng hơn. Yêu cầu tiêu đề Event, 1–4 hàng sáng có viền xanh ở cả hai cạnh trên dưới, xác nhận lựa chọn trên hai khung. Dùng cùng quy tắc S2, kể cả chặn nhãn nguy hiểm và yêu cầu bật dự phòng để chọn hàng đầu chưa biết. Không bấm khi không xác nhận được. Nhật ký ghi OCR 2 khi chọn theo nhánh này.

Tune-up phân biệt nhóm và tab theo món đang xét để tránh khóa nhầm khi trở lại cùng tab cho món khác. Bỏ qua Disk hoặc Unit nếu tab tối. Hai món mới nằm cuối phần mua thêm khi người dùng bật mua ngoài danh sách.


- **Smart Recovery** cần bật khôi phục. Khi chưa có hành động trong 5 giây và đã biết ứng dụng game, thử nhận diện thông báo dạng kết quả có nền tối, dấu × và thẻ sáng hoặc bảng thông tin sáng có một nhãn trung tính ở dưới. Đọc lại hai khung. Với lớp kết quả chưa biết tên, chạm ngoài tối đa một lần, sau ít nhất 5 giây mới thử × nếu vẫn là cùng bảng. Bảng thông tin cần cả nội dung kết quả và nhãn Close, OK, Next hoặc Continue. Loại trừ dấu hiệu lựa chọn, đăng nhập và thanh toán. Các kiểu mới chỉ là giả thuyết nhận diện, không gán cơ chế game mới.
- **Watchdog** dùng cho Smart tự chạy. `watchdog.py` so sánh loại thao tác, không dựa vào pixel động hoặc thời gian chờ. Chặn lặp ngay trên nhiều loại nút và chặn chuỗi dài 2–32 thao tác lặp hai vòng trước khi gửi vòng thứ ba. Đổi bước Route theo chiều tăng, xác nhận số dư giảm sau mua hoặc hoàn thành lượt mới xóa lịch sử. SKIP, cuộn Area, mua và Retry có kiểm soát riêng. Khi bị khóa, đợi tín hiệu hợp lệ khác. Không thử bấm bừa để thoát.
- **Qua đêm** tắt mặc định. Khi bật Smart và qua đêm, dùng mục tiêu An toàn, giữ mục tiêu thường trong hồ sơ. Khi bật khôi phục, ADB thử lại sau 2, 4, 8, 16, 32 rồi 60 giây. Khi chưa kết nối lần đầu chỉ chờ dài nếu đã chỉ định thiết bị. Khi đang chạy kiểm tra đúng thiết bị và ứng dụng. Nút Retry của thông báo mạng có khoảng nghỉ 10, 60 rồi 300 giây. Chỉ mở lại game đã biết sau hai lần thấy cùng launcher Android, giãn nhịp sau hai lần thử. Nếu quay về sảnh giữa lượt sau khi mở lại, ghi lượt bị gián đoạn thay vì cộng lượt hoàn tất.
- **Dừng an toàn** khi chưa xác định kết quả giao dịch, mất kết nối lúc gửi lệnh nhạy cảm, sai ứng dụng, sai thiết bị, phát hiện yêu cầu đăng nhập hoặc đội hình không khớp sau phục hồi. Giữ bảo vệ giới hạn bước, tìm Area, độ phân giải và lỗi nghiêm trọng. Không có bảo đảm phát hiện mọi hộp thoại hoặc tự vượt màn xác minh. Chỉ quan sát không gửi thao tác phục hồi.
- **Đo hiệu quả**. Nhật ký cuối phiên Smart tự chạy ghi số Ore từ lượt hoàn tất có số dư xác nhận chia cho toàn bộ thời gian phiên kể cả chờ, tạm dừng và gián đoạn. Ký hiệu ↻ đếm lần thử phục hồi. Phân biệt chỉ số này với chỉ số lượt ở [mục 4](#measure). Luôn kiểm tra độ phủ số liệu.

<a id="exit071"></a>

### Xác nhận rời màn trong Smart · v0.7.1

- Ghép hành động với loại màn đã nhận diện. Cùng nút Leave trên màn chọn hỗ trợ, danh sách hỗ trợ và [Shop giữa lượt](GAME_KNOWLEDGE.md#core) là ba hành động khác nhau. Đối chiếu bố cục, Status và Leave đang sáng, dùng OCR cục bộ khi nhãn không khớp mẫu. Hai khung liên tiếp phải khớp loại, điểm chạm và nội dung vùng bảng. Khi thấy màn kế tiếp, kiểm tra hành động mới theo quy tắc của màn đó.
- Nếu vẫn là hành động vừa gửi, chỉ thử lại Leave khi bật khôi phục, đã qua ít nhất 4 giây và bảng vẫn khớp ảnh thu nhỏ trước lần chạm. Ghi một lần thử phục hồi, tối đa một lần thử lại. Không mở lại chuỗi A → B → A khi chưa có mốc tiến triển. Nếu vẫn kẹt, theo dõi theo giới hạn ở trên. Không dùng ngoại lệ này cho Leave của Event, Prepare, Purchase hoặc Tune-up.

### Đo và tối ưu v0.7.5

Hai khung thống nhất LvMAX trước khi nhớ món ngoài Daily. Lưu theo hồ sơ và mã băm thiết bị. Từ v0.9.1 giữ hạn 24 giờ và bỏ bộ đếm 10 lượt. Daily chỉ nhớ trong phiên khi hai khung cùng xác nhận hạn mức còn 0 và toàn tab không mua được. Không suy từ thiếu Ore. Không tự sắp xếp lại hàng mua. Theo dõi first_buy_s, tune_to_end_s, ore_min và số dư cuối. Đối chiếu các nhóm cùng Area, đội và danh sách mua.

Kết quả là ước tính. Hai chế độ đọc Progress phải trùng nhau. Đủ tiến độ và không phát hiện DEFEAT cho Clear. Thiếu tiến độ kèm DEFEAT đọc trùng hai lần cho Defeat. Còn lại unknown. Tỷ lệ trong lịch sử tính riêng trên complete có kết quả rõ. Kiểm tra cả số unknown để tránh diễn giải sai.

## 1. Mục tiêu và phạm vi

Tối đa hóa lượng Tatsumiya Ore thực nhận và có thể sử dụng mỗi phút khi farm Area đã clear. Duy trì khả năng chạy liên tiếp, đo cả thời gian và phần Ore bỏ phí. Giữ chức năng đã có, tôn trọng Area và danh sách mua của người chơi. Chỉ dùng cách tương tác được game cho phép, không sửa dữ liệu game, vượt cơ chế chống tự động hóa hoặc tự mua bằng tiền tệ cao cấp.

## 2. Cơ chế cần đối chiếu trên client

Đọc [GAME_KNOWLEDGE.md](GAME_KNOWLEDGE.md) cùng đặc tả này. Dùng K01–K06 để xác định màn hình và giới hạn quan sát, K07–K13 cho mô tả thẻ, [K14–K16 cho bản đồ](GAME_KNOWLEDGE.md#routes), E01–E05 cho Event, R01–R06 và H01–H04 cho giả định còn mở. Ưu tiên dữ liệu đã xác minh đúng phiên bản hơn guide JP/Global. Dùng số thực tế tại Tune-up. Không gán tỷ lệ khi thiếu ảnh quyết toán. Chỉ dùng SKIP khi khả dụng, kể cả trận Event.

Phân biệt `UNKNOWN` là một loại node trong game, `UNKNOWN_SCREEN` là app chưa nhận ra màn hình. Random cần bằng chứng riêng. Không suy ra loại node từ tên thư mục ảnh.

## 3. Chế độ chiến thuật và dữ liệu trạng thái

Bốn chế độ thử nghiệm độc lập với nhịp chụp ảnh Eco, Balanced và Performance.

| Chế độ đề xuất | Mục đích |
|---|---|
| AUTO_FARM | Mặc định của phương án mới. Chọn trong các Area đã clear khi Auto Area được bật. Thiếu dữ liệu thì ưu tiên an toàn. |
| SAFE_FARM | Giảm rủi ro, hạn chế Unknown và ưu tiên Clear. |
| HIGH_YIELD | Chấp nhận nhiều Event hoặc Unknown khi kỳ vọng tốt, giữ mọi kiểm tra an toàn. |
| PUSH_AREA | Tùy chọn tắt mặc định. Giữ đội sống và ưu tiên Relic chiến đấu. Không tự chuyển sang chế độ này. |

Trạng thái tối thiểu dự kiến có thể thiếu từng trường. Lưu độ tin cậy và mốc quan sát đi cùng giá trị.

| Nhóm | Trường |
|---|---|
| Phiên và tiến độ | `area`, `highest_cleared_area`, `progress.current`, `progress.max`, `remaining_nodes`, `commander_rank`, `elapsed_seconds`, `screen_state` |
| Đội và chiến đấu | `alive_count`, `team_hp_pct`, `tank_hp_pct`, `carry_hp_pct`, `bonus_count`, `active_debuffs`, `recent_battle_results`, `skip_available` |
| Tài nguyên và lựa chọn | `ore`, `relic_inventory{name,tier,count,effect}`, `route_choices`, `shop_items{name,cost,currency}` |
| So sánh | `policy_version`, `client_version`, `locale`, nhóm đội hình và trang bị |

Giữ giá trị thiếu là `null`. Không điền 0 hoặc HP 100%. Tránh nhận dạng chỉ bằng vị trí hoặc màu. Lịch sử trận có thể hỗ trợ quyết định ít rủi ro. Khi thiếu thông tin quan trọng, không tự mua, đổi đồ hoặc kết thúc lượt. Ghi lại trường chưa biết, node và Relic chưa nhận ra.

<a id="measure"></a>

## 4. Chọn Area và đo hiệu quả

Ưu tiên Area ghim thủ công. Khi người dùng bật Auto Area, xét mốc 10n đã clear cao nhất, 1–2 mốc thấp hơn và Area ghim nếu phù hợp. Cho phép mốc khác khi dữ liệu tốt hơn hoặc cần cap khác. Khi hết chỗ chi vì cap hoặc Daily, cảnh báo và chỉ cân nhắc chuyển trong phạm vi cho phép. Hỗ trợ khóa Area, tách hoặc đặt lại lịch sử khi đổi đội, Gear, Artifact hay bản game.

### Phạm vi đo của v0.6

Đã áp dụng công thức Ore/phút dưới đây trên lượt tự động có Explore, số dư đầu Tune-up ổn định và xác nhận về sảnh. Dùng `wall_s` làm thời lượng, gồm cả tạm dừng và đoạn trở về sảnh. Không tính khoảng chuẩn bị giữa hai lượt. `results_ore` chỉ dùng đối chiếu. `last_balance` là số cuối xác nhận được, chưa chứng minh đã bỏ dư. `status` ghi trạng thái vận hành. Chưa xác định kết cục game, can thiệp tay hoặc chiến thuật từ các trường này.

### Quy ước đo đề xuất

| Đại lượng | Điểm ghi nhận |
|---|---|
| `gross_ore`, `final_total` | Đọc riêng Total Obtained và Final Total tại Search Results. Ghi khoản chi/mất trong Maze nếu đọc được. |
| `settled_ore` | Số dư ổn định đầu Tune-up, trước giao dịch đầu tiên, gắn đúng lượt. Nếu không thấy Tune-up, chỉ dùng nguồn thay thế đã đối chiếu cho đúng loại kết thúc. Nếu không có thì để thiếu. |
| `spent_ore`, `wasted_ore` | Tổng giảm số dư đã xác nhận do mua tại Tune-up và phần dư thực sự bị bỏ khi kết thúc. Tách khỏi khoản chi giữa Maze. Không trừ hai lần. |
| `duration_s` | Từ bắt đầu Explore đến khi xác nhận kết thúc Tune-up, hoặc kết thúc đã xác minh nếu game bỏ qua Tune-up. Ghi cả thời gian thực, thời gian tạm dừng, chờ, can thiệp và thời gian trở lại sảnh để phân tích. |
| `outcome` | CLEAR, DEFEAT, RETREAT, FORCED_END hoặc UNKNOWN. Tách trạng thái app dừng/lỗi và dấu can thiệp tay khỏi kết quả game. |

- Gom theo Area, đội và trang bị, phiên bản luật, client, chế độ và điều kiện chạy. Trên cùng tập lượt có đủ số liệu và thời gian dương, tính **Ore/phút = 60 × Σ settled_ore / Σ duration_s**. Dùng thời gian thực cho chỉ số chính. Báo thêm Ore thực chi/phút, trung vị Ore, Ore dư, độ dài lượt và thời gian chờ. Không lấy trung bình tỷ lệ từng lượt.
- Ghi mọi lần thử, kể cả thua, thoát sớm và lỗi. Tính tỷ lệ Clear, Defeat, Retreat, Forced End và Unknown trên tổng số lần đã bắt đầu, mỗi lượt đúng một nhóm. Báo cả số lượt đủ dữ liệu trên tổng số lượt, phần thời gian thiếu, lỗi, can thiệp tay và số lần phải xử lý kẹt. Lượt có số dư 0 đã xác minh vẫn tính. Không thay số thiếu bằng 0 hoặc dùng riêng nhóm thắng.
- Nếu thiếu số liệu, ghi rõ tỷ lệ chỉ đại diện cho tập đo được. Không xếp hạng khi thiếu có hệ thống, ví dụ mất toàn bộ lượt Defeat. Dùng chung mốc thời gian cho hai phương án, tách lượt bị can thiệp và báo cả kết quả toàn phiên.

### Điều kiện thí điểm

Gợi ý 5 lượt mỗi Area để thăm dò, ít nhất 10 mẫu so sánh được mỗi Area và chênh lệch hiệu suất ≥10% trước khi đề xuất đổi ổn định. Mục tiêu Clear ≥90%, Defeat ≤5%. Đây là ngưỡng cấu hình thử, chưa đủ để khẳng định độ tin cậy. Thua 2 trong 3 lượt gần nhất hoặc đội bất ổn là tín hiệu cảnh báo để xem xét hạ Area. Không tự hạ Area vì chuỗi ngắn, một lượt xấu hoặc một lần trúng thưởng lớn. Giữ khóa thủ công và chờ phê duyệt quy tắc tự đổi.

## 5. Quy tắc chọn Route động

Kiểm tra màn hình → hành động bắt buộc → khả năng sống sót → điểm từng Route → chọn → xác minh chuyển trạng thái. Chỉ loại Boss khỏi so sánh khi có bằng chứng đó là lựa chọn bắt buộc. Nếu bằng điểm, ưu tiên ít rủi ro, ít thời gian, rồi thứ tự ổn định.

Điểm bên dưới biểu diễn ưu tiên tương đối. Chỉ điều chỉnh khi dữ liệu đủ tin cậy.

**Đề xuất thử ngoại tuyến theo K14–K15**. Ghép REWARD và các ô xem trước với đúng ô đang có nhãn SELECT. Khi đổi ô, chờ phần chi tiết ổn định và đọc lại. Đo lợi ích của việc nhìn trước một bước so với chi phí đổi ô. Không gán cho một Event số thưởng đang hiển thị của Battle trước đó.

| Route | Base score | Điều kiện điều chỉnh |
|---|---:|---|
| Event nhận diện được, có lợi lớn | 90 | Tăng nếu có Mine. Giảm nếu có rủi ro boss/HP |
| Event chưa biết chi tiết nhưng đúng loại EVENT | 65 | Tăng theo Mine. Chọn lựa chọn trong event theo rule riêng |
| Risky Battle | 75 | Tăng nếu win/skip ổn định, có Core/Collect. Giảm nếu trận khó |
| Battle | 60 | Tăng nếu skip nhanh và có Core/Collect |
| UNKNOWN | 65 | +20 đầu run khỏe. -40 cuối run hoặc Ore lớn. Khóa nếu nguy cơ cao |
| Rest | 15 | +90 khi hồi máu có thể tránh defeat |
| Help | 25 | +65 khi có thể khôi phục sức mạnh/bonus mà không làm yếu đội |
| Shop | 15 | +65 nếu có khả năng mua Mine sinh lời hoặc cần relic để sống |
| Craft | 45 | +50 nếu có công thức sinh lời hoặc nâng sức mạnh cần thiết |

- Dùng tiến độ thực. Đầu lượt ≤35%, giữa lượt trên 35% và dưới 70%, cuối lượt ≥70%. Thiếu mẫu số thì dùng lịch sử đúng Area nếu tin cậy hoặc giữ chính sách an toàn.
- Có Mine thì tăng ưu tiên Event khi lợi nhuận và rủi ro phù hợp. Không mặc định Unknown kích hoạt Mine. Có Core hoặc Collect thì ưu tiên nhiều trận an toàn, nhanh, vẫn xét Event có giá trị cao.
- Ore lớn tạm lấy từ phân vị 75 trở lên của Ore quyết toán các lượt trước cùng Area. Có thể thử ngưỡng 3000 khi chưa đủ mẫu. Hạn chế node dễ mất Ore hoặc ép thoát. Đội khỏe có Mine vẫn có thể chọn Event.
- Khi nguy cấp, Rest, Help hoặc Relic chiến đấu có thể vượt ưu tiên farm. Chỉ cân nhắc kết thúc sớm theo mục 8.

Khi đủ mẫu, so sánh đến cùng mốc quyết toán qua `EV = Σ p(outcome) × settled_ore(outcome)` và `rate = EV / expected_remaining_minutes`. Tính cả thời gian bắt đầu lượt kế khi xét thoát và chạy lại. Không chia số Ore đang có cho thời gian riêng một node. Ước lượng xác suất từ dữ liệu, làm trơn thống kê, giữ quy tắc dự phòng khi mẫu ít và kiểm tra ảnh hưởng của ngoại lệ.

<a id="relics"></a>

## 6. Relic, Shop và Craft

Đánh giá tác dụng, tier, điều kiện, kho Relic, Ore, đường còn lại và sức mạnh đội. Không chọn theo độ hiếm hoặc tên gần giống. Các quy tắc sau cần điều kiện đã kiểm chứng trong [sổ kiến thức](GAME_KNOWLEDGE.md).

- **Omega Mineral**. Nếu R04 đúng, lợi ích tức thời là `2 × ore`. Ưu tiên lúc số dư lớn. Với số dư nhỏ và đường dài, so với Core, Collect và Relic sống còn. Không giả định được hoãn chọn.
- **Omega Mine**. Ước lượng số Event còn có thể chọn. Không mua vô điều kiện hoặc gắn cứng số Event và phép nhân cộng dồn. Thiếu dữ liệu khi gần cuối lượt hoặc có Core mạnh thì bỏ mua.
- **Core và Collect**. Ước lượng lợi ích từ các trận còn lại. Giữ Collect khi không có lý do thay. [K07 và R03 mâu thuẫn](GAME_KNOWLEDGE.md#core) về lúc mất Core. Đề xuất so sánh cả khả năng mất ngay khi vào Shop và khi mua. Chưa có dữ liệu thì tránh tự vào Shop chỉ để xem giá khi cần giữ Core.
- **Chiến đấu**. Xét các ứng viên R06 và hồi phục theo tình trạng thực, điều kiện AP/PP và khả năng cộng dồn. Tránh thẻ gây giảm Ore mỗi trận, debuff nặng, chặn hồi máu khi cần healer hoặc làm mất thưởng. Ưu tiên phương án an toàn đã biết hơn thẻ chưa rõ tác dụng.

### Shop giữa lượt

Chỉ xét mua bằng Ore khi người chơi cho phép và đọc chắc chắn giá, tiền tệ và vật phẩm. So sánh `projected_final_ore_buy` với `projected_final_ore_keep` sau khi trừ giá, rủi ro mất Core và cơ hội Battle/Event. Thử biên lợi ích dương 15% hoặc điều kiện cứu lượt làm tăng đáng kể khả năng Clear. Cả hai nhánh đều cần đủ quyền và kiểm tra giao dịch. Quyền mua cuối lượt không tự cho phép mua giữa lượt.

Ví dụ giả định chỉ có một Mine UR, 2000 Ore, giá 200, chắc chắn còn ba Event và không có nguồn thu khác. Nếu R05 đúng, phương án mua cho `(2000 - 200) × 1.5³ = 6075`, giữ nguyên cho 2000. Khi có Core, tính phần thưởng trận bị bỏ lỡ ở từng nhánh. Không còn Event thì mô hình này không tạo thêm lợi ích. Ví dụ không chứng minh cách cộng nhiều Mine.

### Craft

Chỉ xét khi xác nhận client có tính năng và nhận ra công thức, chi phí, nguyên liệu và kết quả. Ưu tiên tăng Core, Collect, Mine hoặc Speed, ATK theo đội. Giữ Relic chủ lực và thẻ hiếm hữu ích. Không dùng công thức JP chưa kiểm tra trên Global.

<a id="events"></a>

## 7. Bảng quy tắc Event

Bảng đề xuất tách khỏi thao tác UI. Mỗi bản ghi cần `event_id`, locale, dải Area, tên thay thế, dấu hiệu ảnh nếu có, `option_id`, ý nghĩa, điều kiện, rủi ro, kết quả dự kiến và thực tế, nguồn, nhãn xác minh. Xác minh Event và nội dung phương án trên từng màn hình vì thứ tự có thể đổi. ID dưới đây không phải tên nút đã nhận diện. Mỗi hàng là **HYPOTHESIS** phụ thuộc bằng chứng tương ứng.

| Event semantic ID | Chính sách khởi tạo |
|---|---|
| BLUE_OBJECT / RED_OBJECT (trứng xanh/cầu đỏ) | Nhặt khi đủ sức đánh boss Event. Nếu chưa biết độ khó hoặc HP nguy cấp, cân nhắc bỏ qua. |
| PERFECT_SPHERE | Chạm để lấy Collect nếu đúng nội dung. |
| ACID_SWAMP | Kiểm tra [E02 Acid](GAME_KNOWLEDGE.md#acid) trước khi gán tên. Giữ kịch bản giảm 30 điểm phần trăm HP để thử sức chịu đựng của từng thành viên. Chưa coi đó là chi phí cố định hoặc mức tối đa. So sánh lợi ích theo số dư, ưu tiên phương án ít nguy cơ khi HP thấp hoặc chưa rõ. |
| STONE_WALL_MOUTH | Nếu tùy chọn hiến 1000 Ore để nhận thưởng 7777 tồn tại, đủ Ore và chịu được chi phí HP, ưu tiên. Không nhầm với hiến relic hoặc nhảy vào. |
| SHINING_LIGHT | Theo ánh sáng nếu đủ sức chiến đấu. |
| GOLDEN_STATUE | Có thể đổi mất relic đang có lấy nhiều relic. Tránh nếu đang sở hữu relic cốt lõi khó thay. Không nhầm bản tượng chuyển động ở Area cao. |
| GIANT_POISON_WING | Chỉ nhận rủi ro nếu Ore thêm đáng giá và đội chịu được debuff. |
| UNKNOWN_PIT | Cân nhắc nhảy đầu lượt khi khỏe. Ưu tiên bỏ qua nếu cuối lượt, Ore lớn hoặc đội yếu. Có thể bị buộc kết thúc. |
| ESCAPE_OFFER | Tiếp tục nếu an toàn. Kết thúc chỉ theo chính sách retreat. |
| FALL / OTHER | Chọn theo hậu quả hiển thị. Nếu cả hai có nguy cơ, dùng rule đã xác minh hoặc pause. |

Mở rộng theo từng Event gặp thật. Không suy ra phần thưởng cố định từ guide JP hoặc báo cáo Global. Nếu không có lựa chọn an toàn đã xác định, tạm dừng, ghi lý do và chỉ lưu ảnh khi được bật cho phiên đó. Không tự ánh xạ các ID vào lựa chọn đầu tiên.

## 8. An toàn, kết thúc lượt và Tune-up

| Mức thử | Điều kiện |
|---|---|
| Healthy | HP trung bình ≥80%, tank và carry đều ≥70%, đủ 5 thành viên |
| Caution | HP đội <60% hoặc tank hay carry <50% |
| Critical | HP đội <40%, tank hay carry <25%, hoặc mất nhân vật chủ lực |

Xét mức nguy cấp trước khi có điều kiện chồng lấn. Không mặc định khỏe khi chỉ số thiếu hoặc nằm giữa các ngưỡng. Điều chỉnh theo đội, sát thương gần đây, debuff, SKIP, Relic chiến đấu, Boss kế, hồi phục và thay người. Một ngưỡng HP riêng lẻ không đủ để quyết định bỏ lượt khi còn đường cứu.

Nếu rủi ro thua cao và không thể cứu, so sánh giá trị kết thúc sớm với EV đi tiếp và thời gian. Chỉ mô phỏng tỷ lệ R01 cho tới khi có số liệu thực tế. Thiếu dữ liệu thì không tự kết thúc, trừ quy tắc dự phòng đã xác minh và được người dùng bật. Phân biệt Home, Pause và End Maze. Xác minh màn kết quả và số thực nhận.

**Hành vi đề xuất cần chốt riêng**. Tắt tự mua thì dừng tại Tune-up. Khi bật, theo đúng ưu tiên người dùng. Một gợi ý để người chơi cân nhắc là Daily cần thiết → Mining → Type Gear → Artifacts, có thể điều chỉnh nếu kẹt Maze. Kiểm tra cap, giá, tồn kho, tiền tệ, Ore và phạm vi cho phép. Không mua ngoài phạm vi hoặc bấm Done khi còn mục hợp lệ có thể mua. Khi hết lựa chọn, ghi số dư và xử lý theo thiết lập. Chỉ chạy tiếp khi về đúng màn hình.

## 9. Kiến trúc và độ tin cậy

Đề xuất phân tách dần theo trách nhiệm. Tên sau dùng để thiết kế, không khẳng định đã có các lớp này.

| Trách nhiệm | Điểm tích hợp hiện có | Đầu ra dự kiến |
|---|---|---|
| StateReader | `vision.Screen` | Trạng thái, nguồn quan sát và độ tin cậy |
| StrategyPolicy | `strategy.Pilot.decide` | `decide(state, config, history) → {action, target, reason, score, confidence, alternatives}`, không thao tác UI |
| EventCatalog | Tách khỏi nhận dạng Event | Bản ghi mục 7 có phiên bản |
| ActionExecutor | `app.Session`, `device`, `Pilot.commit` | Kiểm tra trước và sau, thi hành và ghi nhận kết quả |
| RunStats | `metrics.Metrics` | Tổng kết mục 4, theo phiên và phiên bản chiến thuật |

Đặt trọng số, ngưỡng và điều kiện theo mode, Area, sức mạnh đội và phiên bản game trong cấu hình được kiểm tra kiểu hoặc bảng luật. Giữ cấu hình cũ và mặc định đã chốt, thử ở chế độ chỉ quan sát trước. Sau mỗi thao tác, chờ trạng thái mong đợi với thời hạn và số lần thử hữu hạn. Chỉ lặp hành động an toàn. Không lặp mua hoặc End Maze khi chưa đối chiếu kết quả. Giữ Stop, Pause, giới hạn lượt, đề xuất giới hạn thời gian và dừng khi mất trạng thái. Dry-run chỉ ghi đề xuất.

Nhật ký quyết định dự kiến lưu tại máy theo `run_id`, Area, tiến độ, màn hình, Ore trước/sau, HP nếu biết, các lựa chọn, thao tác, lý do, độ tin cậy, thay đổi Relic, thời gian và kết quả trận, thời gian đã chạy, phiên bản luật. Ghi trường thiếu và rule chưa nhận ra. Tổng kết bằng CSV hoặc kho cục bộ tương đương. Không ghi bí mật hay định danh tài khoản.

## 10. Kiểm thử nghiệm thu

Danh sách **chưa nghiệm thu** cho chiến thuật mới. Dùng trạng thái giả lập, phát lại dữ liệu được phép và kiểm tra riêng trên game. Các ví dụ số học kiểm thử giả định đầu vào.

1. Không Mine, đầu lượt khỏe, so sánh Event tốt, Risky và Unknown. Cuối lượt Ore lớn, Unknown giảm ưu tiên.
2. Có Mine, Event vượt Battle khi lợi ích cao. Không tự gán kích hoạt cho Unknown.
3. Mineral ở 5000 Ore ước lượng thêm 10000 theo R04. Ore thấp thì so với Core và Collect.
4. Có Core mạnh và chỉ còn Battle thì không mua Mine. Nhiều Event và lợi ích đủ lớn thì xét mua nếu đủ điều kiện. Kiểm tra cả hai giả thuyết mất Core.
5. Acid Swamp khi HP thấp không chọn nhặt chỉ vì Ore cao. Stone Wall phải đúng phương án, đủ Ore và chịu được chi phí HP.
6. Khi đội nguy cấp, xét Rest, Help hoặc kết thúc theo quy tắc. Không tự lao vào Boss không SKIP được khi thiếu bằng chứng an toàn.
7. Với màn lạ, OCR mâu thuẫn hoặc UI chậm, chờ hoặc dừng an toàn, không bấm tùy tiện hay ghi nhận thành công sai.
8. Phân loại đúng Clear, Retreat, Defeat và Forced End, lấy quyết toán từ UI, không mất Ore do Done sớm.
9. So sánh Area bằng tổng Ore quyết toán chia tổng thời gian, kể cả thất bại. Giữ khóa Area, phân biệt số dư 0 với số thiếu.
10. Không mua bằng tiền tệ cao cấp. Stop có hiệu lực. Không lặp mua hoặc End. Tắt tự mua thì dừng tại Tune-up theo phương án mới.
11. Kiểm thử hồi quy mọi chế độ và thiết lập cũ. Nếu chưa có game thật, ghi phần chưa thử cùng danh sách kiểm tra thủ công.

## 11. Thứ tự triển khai khi được duyệt

1. Theo `AGENTS.md` ở gốc repo, đối chiếu mã, cấu hình, log, nhận diện và kiểm thử từ chọn đường đến kết quả.
2. Thử quy tắc và cấu hình độc lập, dùng lại bộ nhận diện, giữ trạng thái thiếu dữ liệu và chạy quan sát khi chưa đủ bằng chứng.
3. Tích hợp lần lượt Event, Relic, Shop, thống kê và kiểm tra kết quả. Auto Area và thay đổi Tune-up cần phạm vi được duyệt riêng.
4. Báo tệp thay đổi, mức xác minh, kết quả kiểm thử và danh sách thử thật. Xem [lộ trình](ROADMAP.md) để biết điều kiện chuyển giai đoạn.

### Daily v0.8

Chỉ gom các món liên tiếp cùng tab có trạng thái disabled hoặc unavailable trên hai khung nhất quán. Gặp món có thể mua, trạng thái chưa rõ hoặc tab khác thì kết thúc nhóm. Không đảo thứ tự, không ghi LvMAX từ Daily. Đối chiếu thời gian Tune-up và số lượt mua theo cùng điều kiện trước khi mở rộng.

### Đối chiếu lịch sử v0.9

Nhóm theo strategy và mode riêng, cùng Area, đội, thiết lập mua và phiên bản. routes và relics lưu chuỗi thao tác đã gửi, không xác nhận nhận thưởng. hybrid_buttons đếm thao tác Event hoặc Leave có xác nhận bổ sung ở khung quyết định. Không suy ra tỷ lệ chính xác AI từ cột này. Đối chiếu thao tác lặp với log và ghi nhận lượt dừng riêng trước khi so Ore/phút.

## Tune-up v0.10.1

Chỉ cập nhật kỷ lục khi app đã xác nhận Area trước Explore và kết quả Clear. Mốc đầu tiên hoặc cao hơn làm mất hiệu lực toàn bộ nhớ LvMAX trước Tune-up. Không thay đổi ưu tiên mua. Daily cần nhãn và phân số 0/N nhất quán ở hai ngưỡng, mọi ô bị khóa mua và thao tác thống nhất trên hai khung.
