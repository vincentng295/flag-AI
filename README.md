# 🚩 Cướp Cờ Đáp Án AI

![FLAG-AI BACKGROUND](/frontend/img/background.png)

Game chiến thuật đồng đội **1v1 → 7v7** chạy trên trình duyệt (điện thoại hoặc máy tính). Hai đội **Xanh** và **Đỏ** tranh nhau các lá cờ ghi đáp án A/B/C/D của một câu hỏi, rồi mang về căn cứ của mình để cắm. Hết giờ mới chấm: cờ nằm ở căn cứ đội nào thì đội đó được cộng hoặc trừ điểm.

Có ba chế độ phòng: **PvP** (hai đội người chơi), **PvE** (đội Xanh là người, đội Đỏ do máy điều khiển với số bot bằng số người đội Xanh) và **EvE** (demo: cả hai đội đều là bot, mọi người chỉ xem). Bot trong PvE **biết đáp án**: chỉ đi lấy hoặc cướp lá cờ đúng (lỡ nhặt nhầm cờ sai thì tự thả), rồi về cắm và ở lại giữ căn cứ. Khi địch cắm đúng lá cờ đáp án, cả đội bot đi men rìa bản đồ sang tập kết ngoài căn cứ địch, nhử và bắn hạ hiệp sĩ canh, rồi một bot cướp cờ còn các bot khác đứng quanh yểm trợ. Bot còn hộ tống đồng đội đang vác cờ, chạy tới bắn giúp đồng đội đang giao tranh và chặn địch xâm nhập căn cứ. Người vào sau khi phòng đầy có thể **xem trận** với tư cách khán giả.

## Chế độ EvE - máy đấu máy (demo)

Dùng để trình diễn game mà không cần người chơi. Khi tạo phòng, chọn **Chế độ: EvE**:

- Chọn số bot mỗi đội (1v1 → 7v7) và số round như phòng thường. Khi chủ phòng bấm **Bắt đầu**, máy tự lập đủ bot cho **cả hai đội** (tên ngẫu nhiên, không trùng).
- **Mọi người vào phòng, kể cả chủ phòng 👑, đều là khán giả.** Chủ phòng vẫn là người duy nhất bấm Bắt đầu và Tạm dừng. Không ai đổi sang đội Xanh/Đỏ được.
- Hai đội bot đều **biết đáp án** như bot của PvE, nên trận nào cũng là cuộc đua cướp cờ đúng giữa hai đội máy. Khán giả xem toàn bản đồ hoặc bấm tên một bot để theo sát (phím `←/→`, `V` về toàn map).
- Hết trận phòng về sảnh, chủ phòng bấm Bắt đầu để chạy trận demo mới. Khi người xem cuối cùng rời đi thì phòng tự đóng.

## Khán giả đi dạo trong trận (mới)

Khán giả có thể bước xuống bản đồ bằng **nhân vật thầy Hakuma** 🐺 để đi vòng quanh xem trận ngay trên sân:

- **Bật/tắt:** nút **🐺 Đi dạo (thầy Hakuma)** trên thanh khán giả, hoặc phím `E`. Chỉ dùng được khi trận đang diễn ra; hết trận tự trở lại chế độ xem. Bấm tên một người chơi hoặc `E` lần nữa để thoát đi dạo.
- **Điều khiển:** `WASD`/mũi tên trên máy tính, hoặc vuốt nửa trái màn hình trên điện thoại/iPad. Camera đi theo thầy, bản đồ ban đêm có vòng sáng quanh thầy.
- **Chỉ di chuyển, không đấu được:** không bắn/chém, không dùng khiên hay nộ, không nhặt cờ/tim/súng tên lửa, đạn - tên lửa - quái - thiên thạch đều xuyên qua, không ai làm thầy bị thương. Thầy vẫn bị tường chặn như người chơi.
- Mọi người trong phòng (cả người chơi lẫn khán giả khác) đều thấy thầy đi dạo kèm tên khán giả (👁) và một chấm tím trên bản đồ nhỏ; thầy được vẽ dưới nhân vật người chơi nên không che tầm nhìn.
- Thầy Hakuma được vẽ trực tiếp bằng code cùng kiểu với 10 nhân vật động vật (sói xám, kính tròn gọng vàng, áo haori trắng viền vàng, cầm phấn và cuốn sổ), không dùng file ảnh. Máy chủ chỉ kiểm tra tốc độ và tường, nên khán giả không thể chạy nhanh hay xuyên tường.

## Nhân vật và vũ khí

| | |
|---|---|
| Nhân vật | 10 nhân vật động vật, chọn ở sảnh (xem bảng bên dưới) |
| Áo | Đội Xanh áo xanh, đội Đỏ áo đỏ |
| 🔫 Súng bong bóng nước | Bắn xa, đạn bay thẳng, 1 sát thương, hồi 0.32 giây. Có **tự ngắm**: đạn hút nhẹ về địch/quái gần tâm ngắm nhất, trong tầm và không bị tường chắn |
| 🗡️ Kiếm nhựa trẻ em | Chém hình quạt tầm gần (58 px), **2 sát thương**, hồi 0.55 giây. Trúng thì **đẩy lùi** và làm địch choáng, ngắt hành động của họ. **Aimlock:** có địch (người, quái, hiệp sĩ, thần giữ cờ) trong ~130 px (`SWORD_LOCK_R`) và không bị tường chắn thì nhát chém tự quay về phía địch gần nhất; nếu địch hơi xa tầm kiếm, nhân vật **lao vào** (0.15 giây) rồi chém ngay. Người núp bụi cỏ không bị khoá; bị đánh bật lùi thì mất đà lao |
| 🚀 Súng tên lửa (mới) | Nhặt trên bản đồ, được **3 quả**. Tên lửa **tự dẫn** tới địch/quái gần nhất trong 460 px (không dò được người đang núp bụi cỏ), nổ lan bán kính 62 px, **3 sát thương**, hồi 0.8 giây. Tường chặn được tên lửa, khiên chặn được vụ nổ từ phía trước |
| 🛡️ Khiên | Dùng được với cả 3 vũ khí (súng, kiếm, tên lửa); đang giơ khiên thì không bắn/chém được. Khiên có **5 máu** (hiện 5 ô nhỏ dưới chân), mỗi đòn chặn trừ máu khiên bằng sát thương của đòn đó, hết máu thì không giơ được; **hồi 1 máu mỗi 10 giây**, mỗi round đầy lại. Giơ khiên chặn được đòn (đạn, kiếm, laze, quái) đến từ phía trước trong khoảng ±66°, nhưng đi chậm còn 60% |

Trúng 1 đòn súng mất 1 máu, trúng 1 nhát kiếm mất 2 máu (mặc định có 3 máu). Hết máu thì bị "đóng băng" 5 giây rồi hồi sinh ở căn cứ. Người đang vác cờ không bắn và không chém được.

Tầm đạn bong bóng được chọn đúng bằng tầm laze của thần giữ cờ (480 px), nên không thể đứng ngoài tầm laze mà bắn trúng thần.

## 10 nhân vật động vật (mới)

Mỗi người chọn một nhân vật ở sảnh (bot chọn ngẫu nhiên). Nhân vật chốt khi bắt đầu trận, không đổi được giữa trận. Hiện mỗi nhân vật khác nhau ở **ngoại hình** và **nội tại về chỉ số**; mỗi nhân vật còn có **tuyệt chiêu** dùng bằng thanh Nộ (xem mục Nộ và tuyệt chiêu bên dưới).

| # | Nhân vật | Nội tại hiện có |
|---|---|---|
| 1 | 🦊 Cáo Lanh Lẹ | Chạy nhanh hơn 10% |
| 2 | 🐻 Gấu Thép | +2 máu, đi chậm hơn 8% |
| 3 | 🐰 Thỏ Nhảy | Chạy nhanh hơn 4%, qua sông chỉ chậm 10% |
| 4 | 🦉 Cú Thông Thái | +1 máu, qua sông chỉ chậm 15% |
| 5 | 🐘 Voi Khổng Lồ | +1 máu, đi chậm hơn 4% |
| 6 | 🐧 Cánh Cụt Băng | Qua sông chỉ chậm 10% |
| 7 | 🐱 Mèo Ninja | Chạy nhanh hơn 6% |
| 8 | 🐯 Hổ Dũng Mãnh | +1 máu, chạy nhanh hơn 2% |
| 9 | 🐸 Ếch Phép Thuật | Qua sông không bị chậm |
| 10 | 🦅 Đại Bàng Thiện Xạ | Chạy nhanh hơn 3%, qua sông chỉ chậm 15% |

Chỉ số nằm ở bảng `CHARS` đầu `backend/config.py` (máu cộng thêm, hệ số tốc độ, hệ số tốc độ khi lội sông). Client có bảng `CHS` trong `flag.html` dùng để dự đoán di chuyển, **hai bảng phải giống nhau**.

## Nộ và tuyệt chiêu (mới)

Mỗi người có **thanh Nộ 0-100**, reset mỗi round. Đầy nộ thì bấm `R` (điện thoại: nút 🔥 nằm ngay bên trái nút ngắm/bắn, kéo chỉnh được trong chế độ bố trí ⚙️) để dùng tuyệt chiêu của nhân vật; dùng xong nộ về 0.

- **Nộ nhận được:** gây 1 máu +4, mất 1 máu +6, hạ người +25, hạ quái +40% điểm của quái đó, cắm/cướp cờ +10. Bị hạ thì **vẫn giữ nguyên thanh nộ** (chỉ tuyệt chiêu đang chạy bị ngắt).
- **Chiêu tấn công** (Gấu, Voi, Mèo, Hổ, Ếch, Đại Bàng) không dùng được khi đang vác cờ. Chiêu của Cáo, Thỏ, Cú, Cánh Cụt dùng được khi vác cờ.
- Bot tự dùng chiêu theo tình huống. Bot chơi thay người AFK/rời trận thì không dùng.

| Nhân vật | Tuyệt chiêu | Hiệu ứng |
|---|---|---|
| 🦊 Cáo | Bão Cáo Lửa | 4 giây chạy nhanh +40% (đang vác cờ +25%) |
| 🐻 Gấu | Gấu Nổi Giận | 5 giây giảm nửa sát thương (làm tròn lên), miễn đẩy lùi/choáng, hồi 2 máu, kiếm chém vòng 360° |
| 🐰 Thỏ | Ba Cú Nhảy | 3 cú lướt 150 px bất tử, hạ cánh choáng địch 0.5s, 4 giây chạy +15% |
| 🦉 Cú | Mắt Cú Soi Sáng | 6 giây cả đội thấy mọi địch (kể cả trong bụi), đánh địch +1 sát thương, tên lửa dò được người trong bụi |
| 🐘 Voi | Voi Giậm Đất | Sóng 130 px: 2 sát thương, đẩy lùi, làm chậm 30% trong 3s, ngắt laze thần giữ cờ |
| 🐧 Cánh Cụt | Bão Tuyết | Vùng băng 140 px trong 5s: địch chậm 40%, ở lại ~2s thì đóng băng 1s; đồng đội +15% tốc độ |
| 🐱 Mèo | Ảnh Sát | Dịch chuyển ra sau lưng địch gần nhất (220 px), tàng hình 4s, đòn đầu +2 sát thương |
| 🐯 Hổ | Hổ Gầm | Choáng địch quanh 180 px trong 0.8s, 5s kiếm dài +25%, hút 1 máu mỗi 2 đòn, +8% tốc độ |
| 🐸 Ếch | Lưỡi Ếch Thần | Lưỡi 320 px kéo địch đầu tiên về, choáng 1s, đang vác cờ thì rơi cờ. Trượt hoặc bị khiên chặn: hoàn lại 50 nộ |
| 🦅 Đại Bàng | Xuyên Tâm | Ngắm 0.6s (có đường đỏ báo trước), tia xuyên người tầm 700 px, 3 sát thương |

Hằng số cân bằng nằm ở đầu `backend/config.py` (`RAGE_*`, `ULT_ATK`, `HOP_*`, `SHOCK_R`, `SNOW_R`, `ROAR_R`, `FROG_L`, `EAGLE_*`); hiệu lực từng chiêu nằm trong `use_ult()`. Nhớ chạy lại máy chủ và dùng `version.json` mới (v3.6) để các tab cũ tải lại.

## Map ngoài vũ trụ (mới)

Chọn **🌌 Ngoài vũ trụ** trong ô Bản đồ ở phòng chờ (không đi chung với map ban đêm). Địa hình giữ nguyên để cân bằng: sông thành dải plasma tím (vẫn làm chậm), đá thành thiên thạch, bụi cỏ thành tinh vân tím (vẫn núp được), không có zombie. Thần giữ cờ và hiệp sĩ vẫn như cũ; slime, dơi và golem được thay bằng quái ngoài hành tinh có đòn đánh riêng:

| Quái | Thay cho | Cách tấn công |
|---|---|---|
| 🐌 **Sên Axit** (động vật hành tinh) | Slime | Đứng xa phun cục axit (tầm ~260 px): 1 sát thương và **làm chậm 40% trong 2s**. Chết thì **nổ vũng axit** bán kính ~58 px, ai đứng sát mất 1 máu (nên hạ từ xa) |
| 🛸 **Đĩa bay Alien** | Dơi | Thấy người trong 300 px thì **gồng 0.5s** (vạch đỏ báo hướng) rồi **lao thẳng rất nhanh 0.4s**, trúng mất 1 máu (khiên chặn được). Nghỉ 4s rồi lao tiếp |
| ☄️ **Quái Sao Chổi** | Golem giữa map | Cứ 7s **gọi thiên thạch** rơi xuống tối đa 3 người ở gần, nhắm trước hướng đang chạy. Vẫn đánh cận chiến như golem |

**Mưa thiên thạch:** cứ 6-10 giây có một thiên thạch rơi gần một người chơi đang ở ngoài căn cứ. Vòng đỏ cảnh báo 1.3 giây, trúng mất 2 máu, **cả hai đội đều dính** (khiên không chặn được vì đòn rơi từ trên xuống). Căn cứ không bị thiên thạch tự nhiên rơi vào.

Hằng số ở `backend/config.py`: `MET_R`, `MET_T`, `MET_DMG` (thiên thạch); chiêu từng quái nằm trong `space_ability()`.

## Quái vật, hiệp sĩ, EXP và cấp độ

<img alt="fullmap_gameplay" src="https://github.com/user-attachments/assets/c81472c6-77d6-4950-bac3-c29553e50e7d" />

- **Quái vật:** mỗi round có 8 quái nhỏ đặt đối xứng hai bên (🟢 slime chậm, 🦇 dơi nhanh) và 1 **Golem** ở giữa bản đồ. Quái đuổi người ở gần, chạm vào là mất máu (Golem mất 2). Bị hạ thì hồi sinh sau 25 giây (Golem 45 giây).
- **Thần giữ cờ 👁️:** mỗi lá cờ có 1 thần (25 máu, +80 điểm) đi dạo ngẫu nhiên quanh lá cờ. Nó ngắm người gần nhất trong 480 px, nạp 0.9 giây (có đường đỏ báo trước, khoá hướng ở 0.35 giây cuối) rồi bắn tia laze xuyên người, dừng ở tường, mất 2 máu, hồi chiêu 2.6 giây. Laze trúng cả hai đội. Bị bắn hoặc chém thì nó **đuổi theo người đó** cho tới khi họ chạy thoát, ngã, hoặc bị kéo quá xa cờ rồi mới quay về. Kiếm trúng sẽ ngắt ngay lượt nạp laze. Khi có người nhấc lá cờ của nó lên, thần còn sống sẽ **bám theo người vác cờ** (giữ cách ~110 px, vẫn bắn laze) cho tới khi họ vào căn cứ đội mình, ngã hoặc thả cờ, rồi mới quay về chỗ cờ. Hạ được thì rớt nhiều EXP và luôn rớt ❤️, hồi sinh sau 45 giây.
- **Hiệp sĩ 🛡️ (mới):** mỗi đội có **5 hiệp sĩ** canh quanh căn cứ của mình, mang màu đội. Họ đi vòng chậm quanh căn cứ; địch lại gần căn cứ, hoặc bắn/chém trúng họ, thì họ lao ra đuổi đánh cận chiến (1 máu/đòn). Khi địch ở ngoài tầm cận chiến nhưng trong tầm 360 px và không bị tường chắn, hiệp sĩ vừa đuổi vừa **bắn súng bong bóng** (1 máu/viên, 1.4 giây/viên, không trúng quái trung lập, hạ người thì tính là "bởi quái vật"). Họ đuổi tới khi địch ngã, chạy thoát (cách hiệp sĩ hơn 520 px hoặc bị kéo quá xa căn cứ) rồi quay về chỗ gác quanh căn cứ. Hiệp sĩ có 6 máu, hạ được +25 điểm, rớt EXP và đôi khi ❤️. **Hiệp sĩ chết không hồi sinh** trong round đó (round sau được tạo lại đủ 5 con). Đòn của đội mình đi xuyên qua hiệp sĩ đội mình.
- **Điểm:** hạ slime +10, dơi +15, hiệp sĩ +25, Golem +60, thần giữ cờ +80, hạ một đối thủ +`POINTS_KILL` (mặc định 20). Điểm cộng cho cả đội và được tính vào cuối round cùng điểm cờ. Điểm hạ gục hiện nhỏ cạnh tổng điểm.
- **Rớt đồ ngẫu nhiên:** quái, hiệp sĩ và người bị hạ rớt 1-4 cục ⭐ EXP với giá trị ngẫu nhiên, đôi khi rớt thêm ❤️ hồi 1 máu (thần giữ cờ và Golem luôn rớt). Chạm vào để nhặt, ai nhặt trước người đó được. Đồ biến mất sau 25 giây.
- **Cấp độ (tối đa 5):** lên cấp cần `6 × cấp hiện tại` EXP. Mỗi cấp +1 máu tối đa (và hồi đầy máu), +4% tốc độ, kiếm dài thêm 4 px. Cấp độ reset mỗi round.

## Tim hồi máu, súng tên lửa và nâng cấp theo đội (mới)

- **💖 Tim hồi máu:** 6 tim đặt cố định, đối xứng quanh bản đồ (chấm hồng trên minimap). Ai thiếu máu chạm vào thì hồi 1 máu; tim đã nhặt hồi lại sau 20 giây (`HEART_RESPAWN`). Tim rớt từ quái/người bị hạ vẫn giữ nguyên như cũ.
- **🚀 Súng tên lửa:** 4 cây rải 4 góc bản đồ, đặt đối xứng (chấm cam trên minimap). Nhặt được 10 quả (bot cũng biết đi nhặt khi hết đạn), tự chuyển sang slot 3; hết đạn tự về súng bong bóng. Cây súng hiện lại sau 45 giây (`ROCKET_RESPAWN`). Đạn mất khi sang round mới.
- **💬 Chat:** nhấn `Enter` (hoặc nút 💬 góc trái trên) để mở khung chat; `Tab` hoặc nút 👥/🌐 đổi giữa kênh **Đội** (chỉ đồng đội thấy; khán giả chat với khán giả) và kênh **Cả map** (mọi người trong phòng). `Enter` gửi, `Esc` đóng. Tối đa 120 ký tự, cách nhau 0,6 giây/tin.
- **🤖 Bot dùng vũ khí:** khi hết đạn, bot (kể cả bot chơi thay người AFK) tự đi nhặt cây súng tên lửa gần nhất trong tầm ~1100 px (tối đa 2 bot cùng đội đi nhặt một cây). Có đạn thì bot bắn tên lửa vào người chơi địch (ưu tiên kẻ đang vác cờ), golem, hiệp sĩ địch và thần giữ cờ canh lá cờ bot đang nhắm tới (cần đường bắn không vướng tường, cách 90–420 px). Địch lọt vào tầm kiếm thì bot chuyển sang kiếm để chém, địch sắp tới gần thì bot áp sát để chém (trừ khi đang vác cờ/cắm cờ/cướp cờ). Xa hơn thì vẫn bắn súng bong bóng như cũ.
- **⬆️ Nâng cấp khi trả lời đúng:** đội nào cắm đúng cờ ở căn cứ khi hết round thì **round sau** được nâng 1 cấp, cộng dồn tối đa 3 cấp (`UPGRADE_MAX`), reset khi bắt đầu trận mới:

| Cấp | Máu tối đa | Súng bong bóng | Kiếm | Khiên (nửa góc chặn) |
|---|---|---|---|---|
| 0 | HP | 1 | 2 | 66° |
| 1 | HP+1 | 2 | 3 | 73° |
| 2 | HP+2 | 2 | 3 | 80° |
| 3 | HP+3 | 3 | 4 | 87° |

  Bảng ở đầu `backend/config.py`: `GUN_DMG`, `SWORD_DMG_UP`, `SHIELD_ARC_UP`. Bong bóng của đội đã nâng cấp to hơn một chút để dễ nhận ra.
- **🎉 Kết thúc trận:** hiện lời chúc mừng đội thắng (có pháo giấy), người chơi xuất sắc nhất (điểm cao nhất) và bảng thống kê Điểm / Kill / Defeat / K/D của cả hai đội.

## Cách chơi

1. Mỗi round 3 phút: 10 giây đọc đề, 170 giây tranh cờ, rồi xem kết quả.
2. Mỗi cờ ứng với một đáp án. **Trong lúc chơi không ai biết cờ nào đúng.**
3. Nhặt cờ, vác về căn cứ và đứng yên cho thanh tiến trình đầy để cắm. Khi cắm xong, đội đó thấy thông báo **"HÃY BẢO VỆ LÁ CỜ!"**.
   - **Mỗi đội chỉ có 1 lá cờ cắm ở căn cứ:** nhặt cờ là vô điều kiện (kể cả khi đội đã cắm cờ hoặc đã nhổ cờ trước đó). Mang lá cờ khác về cắm thì **lá cũ bị thay**, quay về vị trí gốc trên map và ai cũng nhặt lại được.
   - **Nhổ cờ nhà:** cắm nhầm thì đứng cạnh lá cờ nhà đã cắm rồi bấm `G` (điện thoại: nút ⛏️ hiện ở chỗ nút thả cờ khi đứng gần cờ) và đứng yên khoảng 2 giây (`UNPLANT_SECONDS`) để nhổ lên. Cờ về vị trí gốc, ai cũng nhặt lại được (kể cả đội vừa nhổ). Mỗi đội nhổ tối đa 2 lần/round (`UNPLANT_MAX`). Bot không tự nhổ cờ.
   - Cờ đã cắm ở căn cứ đối phương vẫn cướp được bằng cách đứng cạnh cờ cho thanh tiến trình đầy (khoảng 2.5 giây), nhưng phải vượt qua hiệp sĩ canh ở đó. Bị cướp mất cờ thì đội đó được nhặt cờ khác.
4. Hết giờ, đội giữ cờ ở căn cứ: đáp án đúng **+100**, sai **−50**.
5. Bản đồ có 2 căn cứ ở 2 góc, 3 đường, sông chéo (đi chậm), rừng và bụi cỏ (núp, địch không thấy).
6. **Thông báo bên trái màn hình** cho cả hai đội và khán giả, ví dụ:
   - `X đã lấy lá cờ đáp án A`
   - `Y đã cướp lá cờ đáp án B khỏi team đỏ`
   - `X đã cắm lá cờ đáp án A ở căn cứ`, `X đã thả lá cờ đáp án A`
   - `Z đã bị đánh bại bởi Y`
   - `Y đã bị đánh bại bởi quái vật` (quái thường, hiệp sĩ hoặc laze của thần giữ cờ)
7. **Bảng thống kê:** bấm vào thanh điểm ở giữa phía trên màn hình (có biểu tượng 📊) để mở bảng tên người chơi từng đội với **Điểm, Kill, Defeat, K/D**. Bảng cũng có ở màn hình kết quả mỗi round và cuối trận (nút 📊 Thống kê). Số liệu tính cả trận và reset khi bắt đầu trận mới:
   - **Điểm:** điểm cá nhân từ hạ đối thủ (`POINTS_KILL`) và hạ quái (slime, dơi, hiệp sĩ, Golem, thần giữ cờ). Không gồm điểm cờ, vì điểm cờ tính cho cả đội.
   - **Kill:** số đối thủ đã hạ. **Defeat:** số lần bị hạ (kể cả bởi quái). **K/D:** Kill chia Defeat (Defeat = 0 thì chia cho 1).
8. **Bot chơi thay người vắng mặt:**
   - **AFK:** đứng yên, không di chuyển/bắn/đổi vũ khí quá 10 giây (đổi bằng `AFK_SECONDS`, `0` = tắt) thì bot chơi thay tạm thời; bấm di chuyển hoặc bắn là lấy lại quyền ngay. Đang cắm/cướp cờ (phải đứng yên) hoặc đang bị đóng băng thì không tính là AFK.
   - **Mất kết nối giữa trận:** nhân vật do bot điều khiển trong lúc chờ, được giữ chỗ 90 giây để vào lại (đổi bằng `REJOIN_SECONDS`). Hết thời gian chờ thì bot giữ nhân vật đó đến hết trận.
   - **Thoát trận / rời phòng giữa trận:** nhân vật không biến mất mà do bot điều khiển tiếp đến hết trận (tên có thêm 🤖, điểm số và thống kê giữ nguyên, cờ đang vác bot vác nốt).
   - Bot thay người **không tự đi nhặt cờ dưới đất**. Bot **chỉ đi cướp lá cờ đáp án đúng** khi địch đã cắm nó ở căn cứ họ (và đội mình chưa có cờ), cùng đồng đội công thành. Còn lại bot yểm trợ: canh căn cứ, đánh địch, đuổi người vác cờ, hộ tống và chạy tới hỗ trợ đồng đội đang giao tranh, mang nốt lá cờ đang vác. Địch cắm cờ sai thì bot không đi cướp. Bảng tin bên trái báo khi ai đó AFK, quay lại hoặc rời trận.

**Điều khiển**

- Máy tính: `W A S D` hoặc phím mũi tên để di chuyển, chuột để ngắm, `Space` hoặc bấm chuột trái để tấn công, phím **`1`** súng bong bóng, **`2`** kiếm gỗ, **`3`** súng tên lửa (`E` / `Q` đổi vũ khí lần lượt), **giữ chuột phải hoặc `Shift` để giơ khiên** (mọi vũ khí; phím `E` chỉ còn đổi vũ khí), `G` để thả cờ / nhổ cờ nhà (khi đứng cạnh cờ đã cắm), `P` hoặc `Esc` để tạm dừng, `M` để tắt/bật âm thanh, bấm thanh điểm để xem thống kê (`Esc` để đóng).
- Điện thoại: cần trái để di chuyển, cần phải để ngắm và tự bắn, nút **1** 🔫 / **2** 🗡️ / **3** 🚀 (hiện số đạn) để chọn vũ khí, nút 🛡️ (kéo/giữ) để giơ khiên, nút 🏳️ để thả cờ (khi vác cờ) và đổi thành ⛏️ để nhổ cờ khi đứng gần lá cờ nhà đã cắm. Nên xoay ngang màn hình. Vị trí các nút có thể kéo chỉnh trong game.
- **Đáp án đã cắm:** thanh điểm giữa phía trên màn hình hiện chữ cái (A/B/C/D, đúng màu lá cờ) ngay sau điểm của mỗi đội đang cắm cờ, `–` nếu đội chưa cắm. Ở sân nhà mỗi đội có chữ cái lớn mờ trên nền đất, cộng thêm chữ nổi ngay phía trên lá cờ đã cắm, ai cũng thấy được.
- **Map ban đêm 🌙 (khó):** chủ phòng chọn ở mục Bản đồ trong Cài đặt phòng (chỉ đổi được ở phòng chờ). Màn hình tối, chỉ sáng quanh đồng đội, căn cứ và cờ đã cắm. Có `ZOMBIE_COUNT` zombie (mặc định 16, rải đối xứng) lang thang và đuổi người ở gần. **Khi có đội cắm cờ, cả bầy xông về nhà đội đó** (đi vòng tường, chỉ dừng đánh người trong tầm gần), bảng tin báo và đội bị tấn công thấy chữ "ZOMBIE TẤN CÔNG!". Zombie 5 máu, hạ được cho điểm và EXP, hồi sinh sau 30 giây. Bản đồ dùng cùng địa hình với ban ngày.
- Chủ phòng 👑 là người duy nhất bấm Bắt đầu và Tạm dừng.
- **Phòng chờ:** ai cũng đổi được **tên** (mục ✏️, bấm *Áp dụng tên mới*) và chọn **nhân vật** ngay trong phòng chờ. Chủ phòng 👑 có thêm mục **⚙️ Cài đặt phòng** và các nút cạnh tên từng người:
  - **Đổi chế độ 1v1 … 7v7** và số round, miễn là không đội nào đang đông hơn cỡ mới (nếu không sẽ báo lỗi và giữ nguyên).
  - **Giữ ghế chủ phòng:** chủ phòng đóng trang / rớt mạng ở phòng chờ vẫn được giữ ghế `HOST_KEEP_SECONDS` giây (mặc định 120). Mở lại game bằng đúng trình duyệt đó là nhận lại phòng; hết hạn thì quyền chủ phòng chuyển cho người kế tiếp.
  - **Nhường chủ phòng** (👑) và **Kick** (✖): người bị kick không vào lại được phòng đó bằng trình duyệt cũ. Kick giữa trận thì nhân vật do bot chơi tiếp.
  - **Tự động bắt đầu:** khi cả hai đội đủ người (PvE: đội Xanh đủ) và không ai đang mất kết nối, phòng đếm ngược `AUTO_START_SECONDS` giây (mặc định 5) rồi vào trận; thiếu người lại thì huỷ đếm. Sau mỗi trận chờ thêm `AUTO_START_AFTER_SECONDS` giây (mặc định 20) để kịp xem kết quả. Chủ phòng vẫn bấm Bắt đầu thủ công được.
  - **Khóa phòng:** không ai vào được nữa (người đang giữ chỗ chờ vào lại vẫn vào được). Bật/tắt được cả khi đang chơi.
  - **Khóa đội:** người chơi thường không tự đổi đội được; chủ phòng vẫn tự đổi và chuyển người khác (⇄ / 🔵 / 🔴).
  - **Chia đội ngẫu nhiên:** khi bấm Bắt đầu, toàn bộ người chơi được xáo ngẫu nhiên vào hai đội (chênh tối đa 1 người), ví dụ 10 người thành 5v5. Không áp dụng cho PvE/EvE.
  - **Cho vào giữa trận:** người mới vào phòng đang chơi sẽ được nhận một chỗ trống, hoặc **nhận lại nhân vật do bot đang giữ hộ** người đã rời (giữ máu, cờ, điểm). Hết chỗ thì vào ghế khán giả như cũ. Bảng tin báo "đã vào trận giữa chừng".

## Cài đặt

Cần Python 3.9 trở lên.

```bash
pip install -r requirements.txt
```

Cấu trúc project:

```
main.py              # điểm vào (python main.py)
gunicorn.py          # chạy bằng Gunicorn (khuyên dùng)
backend/
  config.py          # .env, phiên bản, hằng số cân bằng
  state.py           # Flask, Socket.IO, phòng đang mở
  models.py rooms.py questions.py gamemap.py matchmaking.py
  server.py web.py   # khởi động, phục vụ frontend
  events/            # handler Socket.IO: lobby, host, social, ingame
  game/              # loop, match, combat, skills, monsters, bots, navigation...
  net/               # Cloudflare Tunnel, HTTPS
  data/question.json # ngân hàng câu hỏi (không bị phục vụ ra web)
frontend/            # flag.html, socket_io_min.js, manifest, version.json, icon, img/
scripts/             # download-cloudflared.py
requirements.txt
.env.example         # mẫu cấu hình (copy thành .env ở thư mục gốc)
```

## Cấu hình

Sao chép mẫu cấu hình rồi sửa:

```bash
cp .env.example .env
```

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `HOST` | `0.0.0.0` | `127.0.0.1` chỉ máy này (dùng khi có tunnel), `0.0.0.0` cho cả lớp cùng Wi-Fi |
| `PORT` | `8889` | Cổng web |
| `ALLOWED_ORIGINS` | `*` | Nguồn được phép gọi, cách nhau bằng dấu phẩy |
| `ALLOWED_HOSTS` | `*` | Chỉ nhận request có header Host khớp (hỗ trợ `*.ten-mien.com`) |
| `QUESTION_FILE` | `backend/data/question.json` | Đường dẫn file câu hỏi |
| `VERSION_FILE` | `version.json` | File phiên bản |
| `TUNNEL` | `false` | Bật Cloudflare Tunnel |
| `TUNNEL_HOST` | | Tên miền của game (khi dùng tunnel có tài khoản) |
| `TUNNEL_TOKEN` | | Token tunnel. Để trống thì dùng tên miền tạm `trycloudflare.com` |
| `HTTPS_CERT`, `HTTPS_KEY` | | Chứng chỉ và khoá riêng để máy chủ tự phục vụ HTTPS |
| `TLS_HOST` | `0.0.0.0` | Địa chỉ lắng nghe HTTPS |
| `TLS_PORT` | `443` | Cổng HTTPS |
| `TLS_REFRESH_HOURS` | `12` | Tự tải lại chứng chỉ sau mỗi bấy nhiêu giờ (hữu ích khi cert gia hạn) |
| `MAX_SPECTATORS` | `30` | Số khán giả tối đa mỗi phòng |
| `ROAM_SPEED` | `220` | Tốc độ đi của khán giả ở chế độ đi dạo (px/giây); `0` = tắt chế độ đi dạo |
| `REJOIN_SECONDS` | `90` | Giữ chỗ cho người mất kết nối giữa trận (giây), `0` = tắt |
| `AUTO_START_SECONDS` | `5` | Đếm ngược trước khi tự bắt đầu khi phòng đủ đội |
| `AUTO_START_AFTER_SECONDS` | `20` | Sau khi hết trận, chờ chừng này giây mới tự bắt đầu trận kế |
| `ZOMBIE_COUNT` | `16` | Số zombie trên map ban đêm (`0` = không có) |
| `HOST_KEEP_SECONDS` | `120` | Giữ ghế chủ phòng khi chủ phòng đóng trang ở phòng chờ (giây), `0` = tắt |
| `READ_SECONDS` | `10` | Thời gian đọc đề |
| `PLAY_SECONDS` | `170` | Thời gian tranh cờ |
| `RESULT_SECONDS` | `12` | Thời gian hiện kết quả |
| `HP` | `3` | Số máu mỗi người |
| `DOWN_SECONDS` | `5` | Thời gian bị đóng băng sau khi hết máu |
| `POINTS_CORRECT` | `100` | Điểm khi cờ đúng |
| `POINTS_WRONG` | `-50` | Điểm khi cờ sai |
| `POINTS_KILL` | `20` | Điểm cho đội khi hạ một đối thủ |
| `HEART_RESPAWN` | `20` | Giây để tim trên bản đồ hiện lại sau khi bị nhặt |
| `ROCKET_RESPAWN` | `45` | Giây để súng tên lửa hiện lại sau khi bị nhặt |
| `UNPLANT_SECONDS` | `2` | Giây giữ yên để nhổ lá cờ nhà đã cắm |
| `UNPLANT_MAX` | `2` | Số lần nhổ cờ tối đa của mỗi đội trong một round |
| `UPGRADE_MAX` | `3` | Số cấp nâng cấp tối đa của một đội (tối đa 3 vì bảng sát thương có 4 mức) |

Nếu bật `TUNNEL` và đặt `ALLOWED_HOSTS` khác `*`, nhớ thêm `TUNNEL_HOST` vào danh sách.

Cân bằng nằm ở đầu `backend/config.py`:

- Tên lửa và nâng cấp: `RK_AMMO`, `RK_SPEED`, `RK_TURN`, `RK_SEEK`, `RK_DMG`, `RK_SPLASH`, `RK_COOL`, `GUN_DMG`, `SWORD_DMG_UP`, `SHIELD_ARC_UP`; vị trí tim và súng: `HEART_SPOTS_T`, `RK_SPOTS_T` (toạ độ ô).
- Súng và kiếm: `BSPEED`, `COOL`, `SWORD_R`, `SWORD_COOL`, `SWORD_DMG`, `SHIELD_ARC`, `SHIELD_K`.
- Thần giữ cờ: `LASER_RANGE`, `LASER_CHARGE`, `LASER_CD`, `LASER_DMG`, `GUARD_*`.
- Hiệp sĩ: bảng `MON[4]` (máu, tốc độ, sát thương, điểm) và các hằng `KNIGHT_N`, `KNIGHT_RING`, `KNIGHT_SEE`, `KNIGHT_LEASH`, `KNIGHT_ORBIT`, `KNIGHT_GUN_RANGE`, `KNIGHT_GUN_CD`, `KNIGHT_LOSE`.

## Ngân hàng câu hỏi

`question.json` là một danh sách (hoặc đối tượng có khóa `questions`). Mỗi câu gồm đề, một đáp án đúng, các đáp án sai và lời giải thích. Mỗi lượt game lấy 1 đáp án đúng và tối đa 3 đáp án sai:

```json
[
  {
    "question": "Thủ đô của Việt Nam là gì?",
    "correct": "Hà Nội",
    "wrong": ["Huế", "Đà Nẵng", "TP. Hồ Chí Minh"],
    "explanation": "Hà Nội là thủ đô của nước Cộng hòa Xã hội Chủ nghĩa Việt Nam."
  }
]
```

Cũng chấp nhận các khóa thay thế: `q`, `answer`, `wrongs`, `incorrect`, `explain`. Nếu không đọc được file, game dùng bộ câu hỏi dự phòng có sẵn.

## Chạy

```bash
python gunicorn.py   # khuyên dùng
python main.py       # máy chủ dev
```

Mở `http://127.0.0.1:8889/`. Với `HOST=0.0.0.0`, máy khác cùng Wi-Fi mở địa chỉ `http://<IP máy>:8889/` (máy chủ in sẵn địa chỉ này khi khởi động). Muốn chơi từ ngoài mạng, đặt `TUNNEL=true`, máy chủ sẽ tự tải và chạy `cloudflared`.

Các phần như chém, đẩy lùi, hiệp sĩ và thần giữ cờ đều do máy chủ quyết định, nên **phải chạy lại máy chủ sau khi cập nhật `main.py`**, và nhớ tăng `version` trong `version.json` để các tab cũ tải lại bản mới.


## Ghép trận, người online, chat riêng và lời mời (v3.10)

- **Đấu 6v6 và 7v7:** chọn khi tạo phòng hoặc đổi trong cài đặt phòng (phòng chờ). Cỡ phòng từ 1v1 đến 7v7.
- **Ghép trận tự động chỉ còn 5v5:** không còn ô chọn 1v1, 2v2... Máy chủ bỏ qua mọi cỡ khác do client gửi lên.
- **👥 Danh sách người online:** nút ở góc trên bên trái (sảnh và phòng chờ) mở danh sách mọi người đang online kèm trạng thái (ở sảnh, đang ghép trận, trong phòng, đang đánh, đang xem). Bấm 💬 để nhắn tin riêng; tin chưa đọc hiện số đỏ. Tin nhắn riêng không được lưu trên máy chủ.
- **✉️ Mời vào phòng:** chủ phòng (đang ở phòng chờ, phòng không khóa) bấm **Mời** cạnh tên một người online. Người đó thấy hộp thoại "X đang mời bạn vào phòng Y" kèm mã phòng, cỡ trận, số round, số người, bản đồ; bấm **Vào phòng** hoặc **Từ chối** (chủ phòng được báo khi bị từ chối). Lời mời hết hạn sau 2 phút; người được mời vào phòng có mật khẩu không cần nhập mật khẩu. Không mời được người đang giữa trận.
- Sự kiện Socket.IO mới: `nick`, `dm`, `invite`, `inv_no` (client gửi); `uid`, `online`, `dm`, `invited`, `invsent`, `inv_no` (máy chủ gửi). Phiên bản nâng lên v3.10 (version 30) nên client cũ phải tải lại trang.
