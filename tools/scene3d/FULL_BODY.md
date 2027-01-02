# Giai đoạn 7 · Chuyển động toàn thân

![Vy nâng cốc bằng hai tay](../../assets/reference/motion-v1/vy-tea.png)

[Vy nâng cốc](../../assets/reference/motion-v1/vy-tea.mp4) và [Minh bước đi](../../assets/reference/motion-v1/minh-walk.mp4) là hai đoạn quay độc lập, mỗi đoạn dài 2 giây ở 24 hình/giây. Cảnh Vy bắt đầu khi hai tay đã ôm cốc. Vy nâng cốc rồi đặt xuống, tay vẫn giữ cốc. Cảnh Minh có bốn bước, di chuyển thật theo sàn. Khi phát lại, Minh trở về vị trí đầu.

![Minh chuyển chân trụ](../../assets/reference/motion-v1/minh-walk.png)

## Mở và chỉnh mẫu

Mở [full-body.blend](../../assets/reference/motion-v1/full-body.blend) bằng Blender 4.4. Cảnh **Easy Viet • Full body** đặt [11 mẫu](CAST.md) cạnh nhau. Chọn cảnh **Edit • Vy**, bật Overlays, chọn `Rig.vy` trong Outliner rồi vào Pose Mode để chỉnh riêng. Dùng File → Append → Collection để lấy `EV.vy` và `Tea.vy`. Đặt hai collection cùng gốc và cùng hướng. Bật bộ bàn ghế từ khung 61. Để xem sẵn ánh sáng và camera, dùng [vy-tea.blend](../../assets/reference/motion-v1/vy-tea.blend) hoặc [minh-walk.blend](../../assets/reference/motion-v1/minh-walk.blend).

| Khung Blender | Động tác |
| --- | --- |
| 1–48 | Hai chu kỳ đi. Chân trụ giữ vị trí trong 56% chu kỳ của mỗi bên. |
| 49–60 | Giữ tư thế cuối rồi cắt cảnh. |
| 61–108 | Ngồi, nâng cốc, đặt lại lên bàn. |
| 109 | Mốc kiểm tra cuối, cùng tư thế với khung 61. |

Mẫu `full-body-v1` dùng 19 xương. Mỗi bên có thêm một xương cẳng chân, một ngón cái và một nhóm bốn ngón. Cẳng chân điều khiển gấu quần, bàn chân điều khiển giày. Tay áo liền qua khuỷu. Độ cao đệm ghế lấy theo mặt quần đã biến dạng khi ngồi. Kích thước cốc thay đổi theo chiều cao nhân vật để thử tầm với. Đây là đạo cụ thử, cần kiểm tra lại khi thay bằng một cốc chung cho nhiều người.

Gọi `build_person(scene, b, articulated=True)` để tạo mẫu này. Mặc định các cảnh cũ tiếp tục dùng 13 xương theo [ADR-012](../../docs/adr/ADR-012-full-body-motion.md). Khi chuyển động tác giữa hai bộ xương cần tính lại các khung khóa theo trục và quan hệ cha con mới. Cảnh thử chạy ngoại tuyến, giữ nguyên Buddy V7 và bài học.

## Dựng lại

Dùng môi trường Python 3.11 và Blender Python 4.4.0 theo [README](README.md), kèm FFmpeg hỗ trợ libx264 cho hai video. Chạy ở thư mục gốc trong các tiến trình riêng.

```sh
.venv/bin/python tools/scene3d/motion_library.py build/motion
.venv/bin/python tools/scene3d/studio_motion.py build/motion
cp tools/scene3d/motion_review.html build/motion/index.html
.venv/bin/python -m unittest discover -s tools/scene3d
```

Mở `build/motion/index.html` để xem chậm và chọn khung. Có thể chép [trang xem](motion_review.html) cạnh hai MP4 và hai PNG có sẵn trong `assets/reference/motion-v1`. Cờ `--stills` của `studio_motion.py` chỉ xuất tệp Blender và ảnh tĩnh.

## Đọc kết quả

Lệnh `motion_library.py build/motion --verify-only` mở lại tệp đã lưu và ghi [motion.csv](../../assets/reference/motion-v1/motion.csv). Mỗi dòng ghi tuổi, độ dài một chu kỳ đi theo cm và các sai số lớn nhất theo mm qua 98 khung lấy mẫu. Các kiểm tra hiển thị đạo cụ bao gồm cả khoảng giữ tư thế.

- `stanceDriftMm` đo độ lệch mắt cá trong từng khoảng trụ và so với độ cao chuẩn.
- `ankleErrorMm` đo sai số mục tiêu mắt cá khi đi và độ cao khi ngồi.
- `wristAndCupTargetErrorMm` đo sai số cổ tay so với vị trí cầm và sai số tâm cốc so với quỹ đạo.
- `jointGapMm` đo khoảng cách giữa đầu và cuối các xương nối nhau ở gối, mắt cá, khuỷu và cổ tay.

Ngưỡng cho các phép đo xương và mục tiêu là 0,1 mm. [Kiểm thử bề mặt](test_articulation.py) đo thêm đế giày Minh trong 49 khung và khoảng cách lòng bàn tay Vy tới thành cốc ở 5 mốc với dung sai 5 mm. Cần duyệt hình riêng để phát hiện các ngón xuyên cốc hoặc vải xuyên ghế ở góc máy khác.
