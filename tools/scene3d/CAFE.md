# Giai đoạn 2 · Quán cà phê vỉa hè Sài Gòn

![Quán vỉa hè](../../assets/reference/cafe-v1/cafe.webp)

Cảnh `scene_sg_sidewalk_cafe` phục vụ lượt chào đầu tiên trong bài A1
[`node_sg_l1_cafe_intro`](../../content/lessons/nodes/node_sg_l1_cafe_intro.json),
slide `P001-S01`. Công cụ đọc hai lời thoại từ bài gốc và kiểm tra lại mã bài, mã cảnh, nhân vật, vật dụng và quyền FREE. Các nút mô tả đồ vật là ghi chú để duyệt hình. Bản xem chạy cục bộ, không ghi điểm, không tạo liên kết điều hướng hay cập nhật trạng thái duyệt.

## Dùng bản bàn giao

- Mở `index.html` sau khi giải nén để xem ba góc. Chọn điểm trong ảnh hoặc nút phía dưới. Chọn **Lời chào** để đổi người nói và **Bàn cà phê** để xem đồ uống. Trang tự chứa ảnh, không cần kết nối mạng.
- Mở `cafe.blend` bằng Blender 4.4 để chỉnh cảnh. Các collection `co_lan` và `alex` chứa mô hình ở tư thế chào, chưa có rig chuyển động. Cô Lan dùng mốc Hạnh 48 tuổi, 1,60 m. Alex dùng mốc Minh 26 tuổi, 1,74 m. Độ tuổi là giả định tạo hình. Đầu và nét mặt đã cách điệu cho góc nhìn xa.
- [Thư viện Blender](../../assets/reference/cafe-v1/coffee.blend) có hai collection `prop_caphe_suada` và `prop_phin_filter` đặt pivot ở đáy. Dùng File → Append → Collection để đưa từng món vào cảnh khác.
- Mở `Buddy-Cafe.blend` hoặc dùng **Căn phòng → Nhập JSON** trong [Buddy7.html](../../assets/source/characters/buddy-v7/out/Buddy7.html) với [Buddy-Cafe.json](../../assets/reference/cafe-v1/Buddy-Cafe.json). Đây là **toàn bộ phòng 24 × 24**. Xuất JSON của phòng hiện tại trước nếu cần giữ bố trí riêng vì Buddy lưu phòng vừa nhập. Hai món mới đi theo bàn trà. Bản HTML dùng lưới tĩnh, vật liệu và độ bóng có thể khác Blender.

| Lời chào | Bàn cà phê |
|---|---|
| ![Hai nhân vật chào nhau](../../assets/reference/cafe-v1/greeting.webp) | ![Cà phê sữa đá và phin](../../assets/reference/cafe-v1/coffee.webp) |

## Dựng lại từ repo

Dùng môi trường đã khóa trong [hướng dẫn studio](README.md) ở thư mục gốc. Chạy trong tiến trình Python riêng. Chỉ mở các tệp do quy trình này tạo.

```sh
.venv/bin/python -m unittest discover -s tools/scene3d
.venv/bin/python tools/scene3d/cafe.py build/cafe --scale 2 --samples 16
.venv/bin/python tools/scene3d/details.py build/cafe
.venv/bin/python tools/scene3d/buddy_cafe.py build/cafe
.venv/bin/python tools/scene3d/verify_cafe.py build/cafe
```

Chọn thư mục mới cho lần dựng tiếp theo. Dùng `--scale 1 --samples 4` khi thử bố cục. Các bản trong `assets/reference/cafe-v1` là kết quả tham khảo, không phải nguồn thứ hai. Khi cập nhật mẫu, đối chiếu ảnh rồi thay các bản tham khảo sau khi kiểm tra.

## Quy ước kỹ thuật

- [scene.json](../../assets/source/cafe-v1/scene.json) đặt các mô hình bằng mét. Xoay cả quán 26° quanh Z trong hệ camera trực giao của studio. Mỗi điểm `pin` được đo bằng mét sau khi chuẩn hóa kích thước, theo trục cục bộ đã xoay. `inspection.json` lưu tọa độ 3D, tọa độ logic 800 × 450, camera và hash nguồn.
- Nền `static` gồm kiến trúc, quầy và vỉa hè. Lớp `active` gồm hai người. Lớp `front` gồm bàn, ghế bên phải, phin và ly. Hai lớp trong suốt có bóng tiếp xúc mô phỏng. Khi ghép atlas RGBA 1728 × 3072, chồng ba dải 1728 × 1024 tại gốc rồi lấy khung 1600 × 900 từ (64,62). Hai ảnh cận được render riêng từ cùng cảnh, nằm ngoài atlas.
- Cảnh dùng lại sáu collection có sẵn trong Buddy V7. Chiều cao ly và phin trên bàn lấy từ kích thước bàn sau thu phóng. Công cụ xuất ngược qua `buddy_room.py` đã kiểm tra hash, chuyển đường cong thành mesh trên bản sao. Hai mẫu mới dùng tổng cộng 10.204 tam giác trong giới hạn 30.000 của bộ nhập. Không thay đổi phòng gốc, HTML gốc hay bài học.
- `verify_cafe.py` đối chiếu từng dải PNG, alpha WebP, phép ghép, vị trí máy ảnh và vật dụng, điểm neo, nguồn bài, thư viện mô hình và JSON phòng trước khi tạo trang xem. Mốc 108.800 byte đo cho ba WebP toàn cảnh 2×, chưa gồm ảnh cận và HTML. Chưa tích hợp vào ứng dụng, chưa đo hiệu năng thiết bị thật.
