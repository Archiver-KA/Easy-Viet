# Giai đoạn 5–6 · Dàn nhân vật Easy Viet

![Đối chiếu 11 nhân vật cùng tỉ lệ](../../assets/reference/cast-v1/cast.webp)

Mở [cast.blend](../../assets/reference/cast-v1/cast.blend) bằng Blender 4.4. Cảnh **Easy Viet • Cast** đặt các mẫu trên cùng mặt sàn, đơn vị mét. Trong cảnh **Edit • Vy** hoặc cảnh tương ứng, chọn `Rig.vy` trong Outliner, bật Overlays rồi chuyển sang Pose Mode để chỉnh khớp. Mỗi collection `EV.<id>` là một asset độc lập, gốc giữa hai đế giày. Có thể dùng File → Append → Collection để đưa vào cảnh khác.

| Tuổi mẫu | ID | Dấu hiệu nhận biết |
| --- | --- | --- |
| 3 | mi, bin | Hai chùm tóc và yếm đỏ, tóc rối và yếm xanh |
| 9 | nhi, nam | Tóc đuôi ngựa và áo san hô, áo sọc cam |
| 16 | khoi | Mái ngắn và áo khoác khóa kéo |
| 26 | vy, minh | Búi cao và áo len tím, kính tròn và hoodie kem |
| 48 | hanh, son | Tạp dề tiệm bánh, polo xanh lam |
| 70 | lien, phuc | Búi thấp bạc và áo xanh nhạt, kính tròn và áo nâu |

## Giai đoạn 6 · Kiểm tra phom quần và giày

Đặt hai mẫu cùng chiều cao danh nghĩa khi so bản cũ với bản mới. [Bảng đối chiếu Vy và Minh](../../assets/reference/cast-v1/compare.webp) dùng cùng góc nhìn ở hai lần dựng.

[people.py](people.py) tách mức eo (`waistCm`) và đáy quần (`crotchCm`). Khoảng cách dọc giữa hai mốc (`riseCm`) bằng 9,6% chiều cao với nhóm dưới 12 tuổi và 10,6% với các mẫu còn lại. Đây là thông số tạo hình cho tỉ lệ thu nhỏ. Các cột số đo được làm tròn riêng đến 0,1 cm.

[tailoring.py](tailoring.py) nối hai ống bằng dải mặt cong ở đáy, dùng chung các đỉnh ở đường giữa. Một lưới kín chạy từ eo đến hai gấu quần. Khi xoay chân, trọng số chuyển dần từ xương gốc sang từng chân. Kiểm tra đế chạm sàn và hai bàn chân tách nhau trong cả dáng đứng lẫn dáng T. [footwear.py](footwear.py) dựng từng chiếc sneaker quanh cổ chân, chia riêng đế ngoài, đế giữa, thân, lưỡi gà, cổ đệm, bốn dây và tám lỗ xỏ. Tất cả chi tiết cùng theo một xương bàn chân.

### Thử trong tiệm bánh

![Minh bưng bánh và Vy sau quầy](../../assets/reference/cast-v1/shop.webp)

Mở [shop.blend](../../assets/reference/cast-v1/shop.blend) để xem cảnh tĩnh. Cả hai dùng bộ `baker`. Minh có mũ bếp riêng trong cảnh này. Động học ngược hai đoạn căn cổ tay, hướng khuỷu xuống dưới. Kiểm thử mở lại cảnh rồi đo mép bàn tay trên lưới so với đáy khay và mặt quầy, dung sai 5 mm. Cảnh chỉ lưu tư thế ở khung 1. Bộ chuyển động gốc nằm trong `cast.blend`.

## Tạo lại và thay trang phục

Dùng môi trường Python 3.11 trong [README](README.md), phông DejaVu Sans thường và đậm cho bảng ảnh. Riêng `--motion` dùng FFmpeg với libx264, đã thử bản 7.1.5. Chạy từng lệnh từ thư mục gốc trong tiến trình riêng, với thư mục đích mới. Công cụ đặt lại cảnh Blender trong tiến trình và ghi tệp cùng tên.

```sh
.venv/bin/python tools/scene3d/ensemble.py build/cast --motion
.venv/bin/python tools/scene3d/ensemble.py build/cast/bakery --only vy minh --outfit baker
.venv/bin/python tools/scene3d/bakery.py build/cast/shop
.venv/bin/python -m unittest discover -s tools/scene3d
```

- Mở `index.html` ngoại tuyến để chọn hai người, đổi chính diện, góc ¾, dáng T hoặc xem cận mặt và giày. Mặc định hai mẫu cùng tỉ lệ. Bỏ chọn để xem riêng từng vóc dáng trong khung. Cận mặt dùng camera riêng theo chiều cao đầu.
- `cast.blend`, `cast.webp`, `measurements.csv` và năm ảnh RGBA mỗi người được tạo với cùng lựa chọn. Bộ [đồng phục](../../assets/reference/cast-v1/bakery.webp) thay trang phục ngay lúc dựng, giữ mốc vai, khuỷu, cổ tay và khuôn mặt. Cần kiểm tra lại tiếp xúc khi tay ôm vật hoặc quần áo đổi độ dày.
- [wave.mp4](../../assets/reference/cast-v1/wave.mp4) là 60 khung hình đầu của Bin, Vy và ông Phúc. Tệp Blender có 72 khung hình ở 24 fps. Dùng khung 1 và 60 cho dáng nghỉ, 14 cho vẫy tay, 24 và 50 cho chớp mắt, 50 cho gật đầu, 72 cho dáng T.

## Quy tắc tạo thêm nhân vật

1. Thêm ID ổn định vào [people.json](../../assets/source/studio-v1/people.json) cùng hai bộ mốc ảnh. Giữ gốc tọa độ trên trái. Tuổi và chiều cao là thông số thiết kế. `refs` ghi số thứ tự ảnh gốc, hai ảnh đầu cùng thuộc Vy.
2. Dùng đúng ID đó trong [looks.json](../../assets/source/cast-v1/looks.json). Chọn màu da và tóc sRGB sáu ký tự, giới tính, hệ số vóc dáng `build` từ 0,85 đến 1,15 và mã trang phục. Có thể thêm kính hoặc đổi kiểu tóc. Mỗi bộ trang phục chỉ định kiểu, màu áo, viền, quần và giày. Muốn đổi màu cho một người, tạo mã bộ riêng. Cập nhật số mẫu trong kiểm thử khi duyệt thêm ID.
3. [people.py](people.py) tính chiều cao đầu theo tỉ lệ toàn thân bằng `a + 0,685 × tỉ lệ gốc`, với `a = 0,15` cho mẫu dưới 12 tuổi và `a = 0,138` cho các mẫu còn lại. Bề ngang đầu, khoảng cách mắt, vai, hông và gối lấy theo các mốc riêng. Góc xoay được ước lượng từ thay đổi khoảng cách mắt đã chuẩn hóa theo chiều cao đầu. Đây là quy ước tạo hình thu nhỏ. Chiều cao danh nghĩa không tính phần tóc nhô trên đỉnh đầu.
4. Kiểm tra cả năm ảnh, đối chiếu cột `headRatioSource` và `headRatio3D` trong CSV, đặc biệt khi đổi tuổi hoặc kiểu tóc. So hai bộ ảnh trước và sau đổi trang phục, xem khớp vai, tay áo, chân và đế giày ở các mốc chuyển động.

Theo [ADR-011](../../docs/adr/ADR-011-character-library.md), mỗi mẫu có 13 xương cùng tên và quan hệ cha con với Alex và cô Lan. Từng bộ xương có chiều dài và tư thế nghỉ riêng. Chuyển động chào dùng chung nhịp, sau đó tính góc trong hệ tọa độ của từng xương. Cần căn lại động tác cầm ly, tư thế ngồi hoặc đi bộ. Gối hiện là mốc tạo hình trên quần, chưa có khớp gập riêng. Bộ này phục vụ dựng ngoại tuyến, giữ nguyên Buddy V7 và cảnh quán đã duyệt ở các bước trước.
