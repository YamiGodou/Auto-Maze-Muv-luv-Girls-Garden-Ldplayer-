# Sổ kiến thức Maze Dive

Phạm vi ban đầu là Muv-Luv Girls Garden X, bản EroLabs tiếng Anh trên LDPlayer. Chưa xác định số bản dựng game. Phiên bản MazePilot không đại diện cho phiên bản game. [Đặc tả](MAZE_FARM_STRATEGY.md) sở hữu cách ra quyết định. [Trạng thái](PROJECT_STATE.md) sở hữu hành vi của app.

## Cách đọc và cập nhật

| Nhãn | Ý nghĩa |
|---|---|
| **VERIFIED** | Ảnh, video hoặc phép đo trong game xác nhận đúng phát biểu và phạm vi ghi ở hàng đó. Một lần xuất hiện chỉ xác nhận trường hợp đó. |
| **REFERENCE** | Nội dung do wiki hoặc cộng đồng mô tả, kể cả khi được trích qua tài liệu người dùng. Chưa xác minh trên client mục tiêu. |
| **HYPOTHESIS** | Suy luận, liên hệ tên, cách tính hoặc quy tắc cần thử. Không tự dùng để bấm nút. |
| **DEPRECATED** | Bản ghi cũ đã hết hiệu lực trong phạm vi xác định. Giữ lại nguồn, lý do và liên kết đến bản thay thế khi có. |

Mỗi lần cập nhật, thêm mã bằng chứng, nguồn và mốc ảnh, client/ngôn ngữ, Area nếu biết, trạng thái trước, thao tác, kết quả và phần chưa biết. Đối chiếu ảnh với log cùng phiên, loại bản trùng. Phân biệt chữ nhìn thấy, lựa chọn đã bấm và thay đổi thật. Không suy ra thao tác thủ công từ khoảng trống trong log. Khi có mâu thuẫn, giữ cả hai phát biểu theo phạm vi, ghi phép thử phân biệt và dẫn tới phần chiến thuật chịu ảnh hưởng. Chỉ hạ xuống DEPRECATED khi đã xác định phạm vi hết hiệu lực. Hiện chưa có cơ chế đủ căn cứ để loại bỏ.

## Chỉ mục bằng chứng tại máy

Bảng này lưu kết luận tối thiểu để đối chiếu lại nếu có tệp gốc. Không đưa ảnh, log hay cấu hình người chơi vào repo. Giờ là mốc trong tệp, không phải định danh tài khoản.

| Mã | Tư liệu và phạm vi |
|---|---|
| V1 | `video1.mp4`, Area 50, 720p. Khung khoảng giây 366 ở Search Results và giây 375 ở Tune-up. |
| S1 | Cặp ảnh người dùng cung cấp sau DEFEAT, Area 200. |
| S2 | Ảnh Tune-up dư 65 Ore và hộp thoại sau Done. Bộ ảnh các tab, ảnh gốc 1080p khi có 160 Ore và ảnh lỗi Type Gear. |
| S3 | Ảnh trận có TURN và SKIP sáng. Người chơi xác nhận từng bấm SKIP thành công tại Boss. |
| S4 | Hai bộ `Screenshots.zip` gốc 1920 × 1080. SHA-256 bắt đầu `9c96d1946a1e` cho cặp 070 và `eb4b8bf6afc1` cho sáu ảnh sảnh bổ sung. |
| S5 | Cặp ảnh 1920 × 1080 do người chơi gửi trực tiếp, Maze Dive 050 và Quest Preparation Area 50. Dùng để đối chiếu vị trí nút. Cặp ảnh không ghi thời điểm chạm. |
| S6 | Ba ảnh có đánh dấu của người chơi. Theo thứ tự là sảnh Maze Dive, Home và Quest. Không có màn sau khi chạm Auto hoặc ảnh đội hình sau khi vào lại. |
| S7 | Hai PNG gốc 1080p trong `Auto open and close window.zip` (SHA-256 bắt đầu `28dc947e087a`). Cùng màn Quest Preparation khi mở và sau khi đóng Auto. |
| B1 | `last-error.zip`, sự kiện Barter. Đối chiếu mô tả thao tác đóng của người chơi. |
| B2 | Ba PNG 1920 × 1080 trong `Screenshot_20261216-220752.zip`, `logs.zip` và `logs3.zip`. SHA-256 của ZIP lần lượt bắt đầu bằng `94d9a59e0a6f`, `a0d546def639`, `c12d60ede650`. Xem [đối chiếu với nhật ký](PROJECT_STATE.md#relic-layouts). |
| B3 | `logs.zip` ngày 17/12/2026, SHA-256 bắt đầu `ab5b89113e63`. Tệp trùng tên với một phần B2 nhưng khác nội dung. Gồm `session.log` (`64cc43b2dfc3`) và `Screenshot_20261217-112049.png` 1920 × 1080 (`df4dc577b0ba`). Xem [phát lại](PROJECT_STATE.md#relic-lost). |
| B4 | `logs.zip` ngày 17/12/2026, SHA-256 bắt đầu `2c8037c99adf`. Ảnh `Screenshot_20261217-113619.png` 1920 × 1080. E03 Big Fish · VERIFIED trên ảnh có dải xanh RELIC OBTAINED, một ô giữa, dấu × và Next mờ. Xem [phát lại](PROJECT_STATE.md#big-fish-ocr). |
| D1 | Bộ ảnh 1080p của ba lượt Area 50, đối chiếu phần cuối `session.log`. Các hàng dưới dùng giờ trong `unknown`, `events`, `relics1/2`, `boss1/2` và `tune_up`. Tên nhóm do app đặt không phải nhãn đúng mặc định. |
| D2 | Cùng ba lượt D1. Đã ghép `routes1.zip`, `routes2.zip` (SHA-256 bắt đầu `bed5b2d75b55`) và các ảnh bản đồ trong `boss1/2`. Đối chiếu theo giờ lưu ảnh, lượt, Progress và thứ tự hành động. Giờ lưu có thể lệch sang giây kế so với log. HP ghi theo vị trí trái sang phải, không suy ra vai trò của nhân vật. |

## Kết quả, Ore và giao diện

| Mã | Nhãn | Điều quan sát được và giới hạn |
|---|---|---|
| K01 | VERIFIED | V1 hiện Area 50 15/15. Total Obtained 1118 gồm In Battle 922, Events 131, Team Buffs 0, Relic Effects 65. Total Spent/Lost 0. Final Total 1118 trùng số dư đầu Tune-up trong lượt này. |
| K02 | VERIFIED | S1 hiện DEFEAT, Next, rồi Search Results Area 200 0/15, Final Total 0 và Next. Lượt không có Ore không xác định được tỷ lệ giữ lại khi thua. |
| K03 | VERIFIED | S2 hiện Done, Suspend và cảnh báo “Quit with Tatsumiya Ore remaining?” cùng “Ore will not be carried over to the next Dive.” Có Cancel và OK. Cảnh báo chỉ rõ rủi ro mất phần dư. Chưa suy ra tác dụng của Suspend từ tên nút. |
| K04 | VERIFIED | S2 có Daily và Skill Report I, II với Today's Limit 0/14 và 0/5 trong ảnh. Có Type Gear và Artifacts với Physical, EN, Agile, Mining có ô LvMAX. Hệ số ×1 và MAX có thể hiển thị giá khác nhau. Số trong ảnh không phải hạn mức hay bảng giá chung. |
| K05 | VERIFIED | S3 và D1 có trận Boss với SKIP sáng. Có tình huống bấm tay bỏ qua được theo xác nhận người chơi. Nút sáng hoặc kết quả đến nhanh không chứng minh mọi lệnh SKIP đều thành công. |
| K06 | VERIFIED | D1 `unknown` 01:04:49 hiện Achievements Unlocked, Close và “After selecting Event Route 20 times, "Random" will be added as an option.” Phần thưởng ghi “New Route Unlocked - Random”. Chưa chứng minh Random đồng nghĩa với Unknown hay đã nhận diện được node đó. |
| K17 | VERIFIED | S4 cho thấy Start Area 010, 060, 023, 048, 097, 170 theo thứ tự thời gian trong bộ bổ sung. Số 0 đệm đầu nhạt hơn chữ số có nghĩa. Bộ trước có 070 ở sảnh và Area 70 ở Quest Preparation. Chưa quan sát giao diện khi số tầng vượt 200. |
| K18 | VERIFIED | Trên S5, một phần nút Prepare ở sảnh nằm cùng vị trí với nút Auto sau khi chuyển sang Quest Preparation. Explore nằm thấp hơn, tách khỏi Auto. Xem [phát lại chuyển màn chậm](PROJECT_STATE.md#prepare-auto). |
| K19 | VERIFIED | S6 hiện nút nhà ở góc phải trên sảnh Maze Dive, Quest ở thanh dưới màn Home và thẻ MAZE DIVE trên màn Quest. Thẻ ghi Area 71 trong khi Start Area ở sảnh ghi 050. Không dùng số trên thẻ để thay mục tiêu người chơi. |
| K20 | VERIFIED | Người chơi xác nhận khi thao tác thủ công có thể chạm ngoài để đóng bảng Auto. Khi về Home → Quest → Maze Dive → Prepare, người chơi thấy lại đội hình ban đầu. Xem ảnh bổ sung S7 và K21 về phạm vi đối chiếu. |
| K21 | VERIFIED | S7 hiện “Select auto-formation type”, Attack, Defense, Balance, Cancel và tùy chọn trang bị Memory. Ảnh sau khi đóng hiện Area 50 và Explore sáng. Một số ô đội hình và Memory bị che hoàn toàn ở ảnh đầu. Chưa thể kết luận từng ô giữ nguyên từ hai ảnh này. |
| H05 | HYPOTHESIS | Cần xác minh phục hồi tự động trực tiếp trên game. Không dùng Home khi còn bảng che. Kết quả [phát lại](PROJECT_STATE.md#checks053) chỉ kiểm tra nhận diện và lệnh gửi. | |

<a id="routes"></a>

## Bản đồ SELECT ROUTE

| Mã | Nhãn | Bằng chứng và phạm vi |
|---|---|---|
| K14 | VERIFIED | Trên D2, bản đồ hiển thị Progress dạng n/15, số dư Ore, năm tỷ lệ HP, cột SELECT và chi tiết ô đang chọn. Ở 01:06:24 ô Battle được tô sáng, phần REWARD hiện 55. Lúc 01:06:26 đã chọn Event, phần này trống. Cả hai ảnh vẫn ở 5/15 và 316 Ore. Không quy số thưởng trên ô đang xem cho ô sắp chọn. |
| K15 | VERIFIED | Lượt 3 ở 7/15, 1021 Ore. 01:10:59 đang chọn Battle, cột mờ kế tiếp hiện Battle / Battle / Rest. 01:11:01 đổi sang Risky Battle, cột đó hiện Risky Battle / Event / Risky Battle. Khi chuyển sang 8/15 ở 01:11:16, ba ô đó nằm trong cột SELECT. Chưa xác minh mọi lần xem trước đều khớp bước tiếp theo. |
| K16 | VERIFIED | Trong cả ba lượt Area 50, mỗi khi Progress hiện 4/15, 9/15 hoặc 14/15, cột SELECT chỉ có Boss Battle. Ô REWARD tương ứng hiện 102, 92 và 102 Ore. Đây là số hiển thị, chưa tính các thay đổi số dư sau trận. Chưa suy rộng sang Area khác. |
| H04 | HYPOTHESIS | Có thể đánh giá thêm một bước bằng cột mờ gắn với ô đang xem. Cần thử trường hợp đổi qua lại, ảnh đang chuyển và tính thêm thời gian thao tác. Không coi các ô mờ là nút có thể bấm ngay. |

## Event

| Mã | Nhãn | Tín hiệu và bằng chứng |
|---|---|---|
| E01 Wings | VERIFIED | D1 01:00:46 có Risk it và Leave, 01:00:49 hiện +200 Ore và Burn cho trận sau. 01:09:37–01:09:40 hiện +400 Ore và Poison. D2 xác nhận 44 → 444 Ore ở lần sau. Ở lần khác lúc 01:10:01, D2 ghi 499 → 799 giữa hai mốc Progress, thiếu màn kết quả để xác định debuff. |
| E02 Acid | VERIFIED | D1 01:01:47, 01:07:47 và 01:11:19 có Take Ore và Escape. D2 bổ sung số dư và HP hai phía của cả ba lần, xem bảng bên dưới. Log ghi thao tác “lựa chọn đầu / tiếp tục”, không ghi tên nút. |
| E03 Big Fish | VERIFIED | D1 01:06:29 có Drink và Leave. 01:06:32 có Next. Log xen giữa ghi đóng RELIC OBTAINED. D2 ở 5/15 và 6/15 hiện cùng 316 Ore và cùng năm giá trị HP. Ở lần khác, B2 lúc 22:44:40 hiện RELIC OBTAINED với một biểu tượng. Chưa xác nhận tên và tác dụng Relic nhận được. |
| E04 Barter | VERIFIED | Ảnh Barter kèm hai log Area 70 cho thấy hai nút Trade Relics và Refuse theo thứ tự từ trên xuống. Chưa xác minh kết quả Refuse. B1 có lớp RELIC OBTAINED với hai biểu tượng, dấu × góc phải và Next bị che phía dưới. Người chơi đóng × rồi bấm Next. Chưa xác minh giá thực trừ hay phần thưởng cố định. |
| E05 Liên hệ tên | HYPOTHESIS | Wings có thể liên quan GIANT_POISON_WING, Acid có thể liên quan ACID_SWAMP. Phải khớp nội dung lựa chọn, điều kiện và kết quả trước khi gán ID. |
| E06 Odd Pit | VERIFIED | B2 lúc 22:07:52 hiện “Get 1 Relic.” và RELIC OBTAINED với một biểu tượng. B3 lúc 11:20:49 hiện “Lose 1 Relic.”, chỉ có dải đỏ RELIC LOST, một ô giữa, dấu × góc phải và Next mờ. Chưa xác minh tên Relic, thay đổi kho, xác suất, quan hệ với lựa chọn hoặc ID UNKNOWN_PIT. |
| E07 Tượng vàng | VERIFIED | B2 lúc 22:47:18 hiện RELIC OBTAINED với ba biểu tượng phía trên và RELIC LOST với một biểu tượng phía dưới. Chữ kết quả ghi mất một và nhận ba Relic. Chưa biết tên chính xác của Event, điều kiện đổi hoặc tác dụng của từng Relic. Giữ ID GOLDEN_STATUE ở mức REFERENCE. |
| E08 Đóng thông báo | VERIFIED | B2 có dấu × trên nền tối và Next mờ ở cả ba ảnh. Người chơi xác nhận đã có thể chạm ngoài để đóng RELIC OBTAINED. Chưa có chuỗi ảnh trước và sau để xác định một điểm chạm an toàn cho mọi bố cục. Không suy rộng sang cửa sổ chọn thẻ, mua hàng, mất Ore hoặc thông báo lạ. |
| E09 Đường vào popup | VERIFIED | Người chơi báo có thể gặp thông báo Relic qua Unknown. B2 và B3 đều có log vào Unknown trước thao tác được app gọi là Event và ảnh Odd Pit tương ứng với hai kết quả ở E06. B3 ghi vào Unknown lúc 11:16:56. Chưa xác minh mọi đường vào, việc bỏ qua màn trung gian hay màn sau khi đóng trong từng trường hợp. |
| E10 Run | VERIFIED | Sau khi log ghi vào Unknown, ảnh `Screenshot_20261217-115306.png` trong `logs.zip` (SHA-256 bắt đầu `c42b1fb767db`) hiện tiêu đề Run, “We abandon some loot and head up.”, “Escaped.” và Next sáng, không có lớp phủ Relic. Chưa xác định lựa chọn dẫn đến đây, số tài nguyên mất hoặc màn sau Next. Xem [đối chiếu](PROJECT_STATE.md#run-next). |

<a id="acid"></a>

### E02 · Mức thay đổi quan sát được qua Acid

**VERIFIED** cho các số hiển thị trước và sau từng Event. Các cặp ảnh cách một bước Progress, không có trận xen giữa theo log. HP là phần trăm hiển thị của năm vị trí. Mức giảm được tính bằng điểm phần trăm.

| Lượt, giờ ảnh | Progress | Ore trước → sau | HP trước → sau |
|---|---|---|---|
| 1 · 01:01:44 → 01:01:52 | 5 → 6 | 455 → 682 (+227) | 80 / 66 / 51 / 79 / 79 → 60 / 46 / 31 / 59 / 59 |
| 2 · 01:07:43 → 01:07:51 | 10 → 11 | 692 → 830 (+138) | 12 / 81 / 49 / 66 / 100 → 1 / 51 / 19 / 36 / 70 |
| 3 · 01:11:16 → 01:11:24 | 8 → 9 | 1085 → 1627 (+542) | 72 / 69 / 72 / 72 / 73 → 62 / 59 / 62 / 62 / 63 |

**HYPOTHESIS** · Mức tăng xấp xỉ 50%, 20% và 50% có thể phụ thuộc kết quả ngẫu nhiên hoặc điều kiện khác. Mức giảm HP khác nhau giữa các lần. Một vị trí còn 1% chưa chứng minh game luôn chặn HP ở 1% hoặc không thể mất nhân vật. Chưa có ảnh màn kết quả Acid và mẫu Escape để tách từng hiệu ứng.

Các ID còn lại trong [bảng Event đề xuất](MAZE_FARM_STRATEGY.md#events) là tên ngữ nghĩa. Các giả định bên dưới đến từ tập guide do người dùng tổng hợp. Chưa có đủ ảnh để gán nút hoặc alias tiếng Anh.

| ID | Nhãn | Cơ chế cần đối chiếu |
|---|---|---|
| BLUE_OBJECT, RED_OBJECT | REFERENCE | Vật thể có thể dẫn đến Boss và thưởng Ore lớn. Cần tách màu, chiến đấu, kết quả và giá trị thật. |
| PERFECT_SPHERE, SHINING_LIGHT | REFERENCE | Khả năng nhận Collect hoặc gặp trận đấu tương ứng. Cần xem thẻ và màn kế tiếp. |
| ACID_SWAMP, GIANT_POISON_WING | REFERENCE | Có báo cáo mất 30% HP hoặc nhận debuff để đổi Ore. Không gán tỷ lệ này cho E01 hay E02. |
| STONE_WALL_MOUTH | REFERENCE | Có mô tả hiến 1000 Ore để nhận 7777 cùng rủi ro HP. Cần phân biệt hiến Ore, hiến Relic và nhảy vào. |
| GOLDEN_STATUE | REFERENCE | Có thể đổi Relic đang giữ lấy nhiều Relic. Chưa phân biệt biến thể tượng chuyển động ở Area cao. |
| UNKNOWN_PIT, ESCAPE_OFFER | REFERENCE | Có khả năng kết thúc bắt buộc hoặc được mời kết thúc. Cần cặp ảnh kết quả và Tune-up để phân loại. |
| FALL, OTHER | HYPOTHESIS | Nhóm tạm cho tình huống chưa định danh. Không gán kết quả hoặc nút mặc định. |

## Relic, Shop và Craft

<a id="core"></a>

**Mâu thuẫn cần ưu tiên · Tatsumiya Core**. Câu chữ K07 khác mô tả R03. Đề xuất ở [mục 6](MAZE_FARM_STRATEGY.md#relics) tính cả rủi ro khi vào Shop. Chưa có cơ sở để tự thử một giao dịch.

| Mã | Nhãn | Phát biểu theo đúng phạm vi |
|---|---|---|
| K07 Core | VERIFIED | D1 `relics` 01:02:53, thẻ Tatsumiya Core ghi mức 12% và “it loses its effects when you enter the shop.” Xác minh lời mô tả. Chưa quan sát hiệu ứng sau khi vào hoặc mua. |
| K08 Collector | VERIFIED | Cùng ảnh có Tatsumiya Collector ghi “Collect 25% more Tatsumiya Ore from battles.” Chưa xác nhận mọi tier hay đồng nhất với tên Collect của guide. |
| K09 Override | VERIFIED | D1 01:01:21, 01:05:15 và 01:11:57. Thẻ mô tả 40 DMG lên mọi kẻ địch đầu trận dựa trên ATK trung bình của đồng minh. Đoạn chữ này không mô tả buff tăng ATK. |
| K10 Death Code, Silent Device | VERIFIED | D1 01:10:19. Death Code ghi không nhận Relic trong Normal Battles và nhân đôi mọi chỉ số. Silent Device ghi Freeze lên toàn bộ kẻ địch đầu trận. Chỉ xác minh nội dung thẻ, chưa đo hiệu ứng hoặc xác nhận lựa chọn. |
| K11 Harvest, Amor Gear | VERIFIED | D1 01:01:21. Harvest ghi nhận một Relic ngẫu nhiên khi nghỉ. Thẻ có tiêu đề “Amor Gear” ghi nhận một Armor Gear+ ngay và thêm một khi nghỉ lần kế. Giữ nguyên khác biệt chính tả trên ảnh. Chưa đo lợi ích của Rest. |
| K12 Absolute Force | VERIFIED | D1 01:02:53. Thẻ ghi tăng một cấp Skill cho mọi đồng minh trong Dive và có chữ “Stackable”. Không suy rộng khả năng cộng dồn sang Relic khác. |
| K13 Life-X, Reflect | VERIFIED | D1 01:10:19 và 01:11:57. Life-X ghi tăng HP tối đa 14%. Reflect ghi 50% Physical DMG và PP 1. Chưa quan sát sát thương thực tế hoặc thời điểm trừ PP. |
| K22 Shop giữa lượt | VERIFIED | Ảnh người chơi báo Smart kẹt tại Shop hiển thị 375 Ore, “Choose a Relic to purchase for Ore”, hai cột thẻ có nút Purchase. Dưới danh sách có Status và Leave ở bên phải. Ảnh tĩnh không cho biết app đã chạm hay chưa. |
| R01 Quyết toán | REFERENCE | Guide nêu Clear 100%, chủ động kết thúc 70%, Defeat 30%. Cần số dư trước kết thúc lớn hơn 0, nguồn cộng/trừ, Final Total và số dư đầu Tune-up cho từng kiểu. Phân biệt trở về Home, tạm dừng, kết thúc và bị ép kết thúc. |
| R02 Area và Route | REFERENCE | Guide nêu Area bội 10 dài hơn, cap Tune-up phụ thuộc Area, Unknown có thể gặp Boss, mất tài nguyên, hồi phục hoặc kết thúc sớm. Cần đối chiếu các Area cùng đội và tiến độ. |
| R03 Core, Collect | REFERENCE | Theo guide, Core tăng thưởng battle ở R/SR/SSR/UR/LR lần lượt 12/59/106/153/200%, mất khi mua và vẫn còn nếu chỉ vào Shop. Collect cơ sở +25%, LR +100%. Đối chiếu K07–K08 trước khi áp dụng. |
| R04 Omega Mineral | REFERENCE | Guide nêu nhân ba Ore hiện có khi nhận, điều kiện mở Rank 90. Cần ảnh trước/sau nhận và điều kiện mở trên client. |
| R05 Omega Mine | REFERENCE | Guide nêu chọn Event kích hoạt, UR +50%, LR +200%, mở sau Clear Area ≥30 với ≥3000 Ore, có thể xuất hiện ở Shop với giá 200 tại một số Area theo nguồn JP. Chưa xác nhận giá, tiền tệ hay thời điểm nhân. |
| R06 Relic chiến đấu | REFERENCE | Boost Gear, Power Force, Barrier Crush, Battle Sync, Energy Link, Silent Device, Explode, Eraser và Necro Alchemy là ứng viên trong guide. Kiểm tra mô tả từng tier, AP/PP, điều kiện, giảm Ore, cộng dồn, hồi máu và thay đổi phần thưởng trước khi xếp hạng. |
| H01 Tương tác | HYPOTHESIS | Nhiều Mine nhân chồng, Unknown kích hoạt Mine, hoặc Collect là Collector đều cần thử độc lập. Tránh cộng lại bonus đã phản ánh vào số dư. |
| H02 Craft | HYPOTHESIS | Chưa có bằng chứng về khả năng dùng Craft, nguyên liệu, chi phí, kết quả hay tính tương thích công thức JP trên EroLabs. |
| H03 Shop | HYPOTHESIS | Chưa có phép đo lợi ích ròng khi mua Mine hay thiệt hại Core. Shop giữa lượt, giao dịch trong Event và Tune-up cuối lượt là ba bối cảnh riêng. |

### Các phép thử có thể phân biệt giả thuyết

- **Core**. So sánh các trận tương đương cùng Area, loại đối thủ, tier và bonus. Ghi thẻ, trạng thái và phần thưởng trước/sau trong ba trường hợp không vào, vào rồi rời, vào và mua khi đã được phép. Ghi riêng giá mua. Nếu không khớp điều kiện, giữ kết luận mở.
- **Mine và Mineral**. Ghi số dư ngay trước và sau nhận, chọn route và trả thưởng. Thử riêng một Mine, nhiều Mine, Event và Unknown. Tách thưởng node khỏi hiệu ứng nhân và kiểm tra làm tròn.
- **Event và quyết toán**. Ghi đúng nội dung lựa chọn, HP, debuff, Relic và số dư hai phía, kể cả thất bại. Không chủ động tiêu Ore, bỏ lượt hoặc gây thua để lấy mẫu nếu chưa được duyệt.

## Nguồn tham khảo

Các liên kết được chuyển từ tài liệu v1.0 người dùng cung cấp. Chưa kiểm tra độc lập nội dung hay phiên bản hiện tại của từng trang. Không gán một con số cho một bài cụ thể nếu bản gốc không chỉ rõ.

- [JP · Farm Ore](https://asobigokoro.work/Game-strategy-site/mabugaru-tatsumiya-ore-farming/)
- [JP · Maze, Event và Relic](https://asobigokoro.work/Game-strategy-site/muvluv-girls-garden-maze-guide/)
- [JP · Wiki cộng đồng](https://muvluv-girls-garden.wikiru.jp/?%E3%83%A1%E3%82%A4%E3%82%BA%E6%8E%A2%E7%B4%A2=)
- [Global · Báo cáo cộng đồng](https://www.reddit.com/r/MuvLuvGirlsGardenX/comments/1ycjslz/maximizing_your_maze_runs/)
- [Global · Area 100](https://laasekai.com/en/games/muv-luv-girls-garden/guides/muv-luv-girls-garden-maze-100/)

## Tune-up · Daily bổ sung

**VERIFIED** · Hai ảnh kèm báo cáo vòng lặp v0.7.2, 1920 × 1080. Ở ×1 với 40 Ore, Disk hiển thị Update Disc giá 40, Purchase sáng và giới hạn 2/2. Unit hiển thị Update Unit giá 50, Purchase tối và giới hạn 1/1. Chưa xác minh giá MAX, kết quả mua hoặc điều kiện mở khóa. Không dùng giá trên ảnh làm ngưỡng cố định.

### K23 · LDPlayer ngày 21/12/2026, v0.7.5 từ 09:34

- VERIFIED trong phiên theo xác nhận của người chơi đối chiếu log và CSV. Cố ý thua ngay trận đầu ở Area 200 chưa Clear, SKIP tối. Sáu lượt hoàn tất đều không gửi SKIP và ghi 0 Ore. Người chơi xác nhận ở cuối phiên Area 100 đã nâng tối đa Type Gear, Mining, Artifacts và mua hết Daily.
- HYPOTHESIS nếu suy rộng thành quy luật cho mọi Area. Chưa có ảnh xác minh vị trí chữ DEFEAT. Không dùng riêng trạng thái SKIP hay số Ore để gán kết quả.

### K24 · Daily đã hết lượt mua

VERIFIED qua bốn ảnh Tune-up tiếng Anh do người chơi cung cấp sau phiên thử v0.8. Với 40 Ore và ×1, Today's Limit hiển thị Skill Report I 0/20, Skill Report II 0/10, Disk 0/2 và Unit 0/1. Các nút Purchase đều tối. Ảnh Unit trước đó với 40 Ore cũng có nút tối dù còn 1/1 vì giá là 50. Không suy ra hết hạn mức từ màu nút hoặc cố định mẫu số. Chưa xác minh giờ làm mới.

## Giới hạn cấp sau khi Clear Area cao hơn

Theo xác nhận trực tiếp của người chơi khi đối chiếu v0.10, Clear Area cao hơn làm tăng giới hạn cấp của tất cả món thuộc Type Gear, Mining và Artifacts. Chưa có ảnh trước và sau để gắn nhãn VERIFIED hoặc xác định mức tăng. Không suy rộng sang hạn mua Daily.
