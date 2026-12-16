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
| B1 | `last-error.zip`, sự kiện Barter. Đối chiếu mô tả thao tác đóng của người chơi. |
| D1 | Bộ ảnh 1080p của ba lượt Area 50, đối chiếu phần cuối `session.log`. Các hàng dưới dùng giờ trong `unknown`, `events`, `relics1/2`, `boss1/2` và `tune_up`. Tên nhóm do app đặt không phải nhãn đúng mặc định. |

## Kết quả, Ore và giao diện

| Mã | Nhãn | Điều quan sát được và giới hạn |
|---|---|---|
| K01 | VERIFIED | V1 hiện Area 50 15/15. Total Obtained 1118 gồm In Battle 922, Events 131, Team Buffs 0, Relic Effects 65. Total Spent/Lost 0. Final Total 1118 trùng số dư đầu Tune-up trong lượt này. |
| K02 | VERIFIED | S1 hiện DEFEAT, Next, rồi Search Results Area 200 0/15, Final Total 0 và Next. Lượt không có Ore không xác định được tỷ lệ giữ lại khi thua. |
| K03 | VERIFIED | S2 hiện Done, Suspend và cảnh báo “Quit with Tatsumiya Ore remaining?” cùng “Ore will not be carried over to the next Dive.” Có Cancel và OK. Cảnh báo chỉ rõ rủi ro mất phần dư. Chưa suy ra tác dụng của Suspend từ tên nút. |
| K04 | VERIFIED | S2 có Daily và Skill Report I, II với Today's Limit 0/14 và 0/5 trong ảnh. Có Type Gear và Artifacts với Physical, EN, Agile, Mining có ô LvMAX. Hệ số ×1 và MAX có thể hiển thị giá khác nhau. Số trong ảnh không phải hạn mức hay bảng giá chung. |
| K05 | VERIFIED | S3 và D1 có trận Boss với SKIP sáng. Có tình huống bấm tay bỏ qua được theo xác nhận người chơi. Nút sáng hoặc kết quả đến nhanh không chứng minh mọi lệnh SKIP đều thành công. |
| K06 | VERIFIED | D1 `unknown` 01:04:49 hiện Achievements Unlocked, Close và “After selecting Event Route 20 times, "Random" will be added as an option.” Phần thưởng ghi “New Route Unlocked - Random”. Chưa chứng minh Random đồng nghĩa với Unknown hay đã nhận diện được node đó. |

## Event

| Mã | Nhãn | Tín hiệu và bằng chứng |
|---|---|---|
| E01 Wings | VERIFIED | D1 01:00:46 có Risk it và Leave, 01:00:49 hiện +200 Ore và Burn cho trận sau. 01:09:37–01:09:40 hiện +400 Ore và Poison. Hai màn kết quả không cho biết xác suất, công thức hoặc lượng HP thực mất. |
| E02 Acid | VERIFIED | D1 01:01:47, 01:07:47 và 01:11:19 có Take Ore và Escape. Chưa có cặp ảnh chứng minh chi phí HP hay tỷ lệ thưởng. |
| E03 Big Fish | VERIFIED | D1 01:06:29 có Drink và Leave. 01:06:32 có Next. Log xen giữa ghi đóng RELIC OBTAINED. Chưa xác nhận tên và tác dụng Relic nhận được. |
| E04 Barter | VERIFIED | B1 có lớp RELIC OBTAINED với hai biểu tượng, dấu × góc phải và Next bị che phía dưới. Người chơi đóng × rồi bấm Next. Chưa xác minh chạm nơi khác, giá thực trừ hay phần thưởng cố định. |
| E05 Liên hệ tên | HYPOTHESIS | Wings có thể liên quan GIANT_POISON_WING, Acid có thể liên quan ACID_SWAMP. Phải khớp nội dung lựa chọn, điều kiện và kết quả trước khi gán ID. |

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
