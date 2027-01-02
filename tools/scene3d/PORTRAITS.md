# Giai đoạn 9 · Thư viện nhân vật

[Tải trình xem HTML](../../assets/reference/portraits-v1/index.html) · [Xem bảng tuổi và vóc dáng](../../assets/reference/portraits-v1/lineup.png)

Mở `index.html` sau khi giải nén hoặc mở tệp HTML độc lập. Chọn một biểu cảm và một bộ trang phục để xem cùng lúc 11 nhân vật Easy Viet và Buddy. Chọn từng nhân vật để hiện sáu biểu cảm cùng ba bộ trang phục. **Tải ảnh cả nhóm** xuất bảng PNG theo lựa chọn hiện tại.

## Đối chiếu tuổi và vóc dáng

| Tuổi thiết kế | Nhân vật |
| --- | --- |
| 3 | Mi, Bin |
| 9 | Nhi, Nam |
| 16 | Khôi |
| 26 | Vy, Minh |
| 48 | Hạnh, Sơn |
| 70 | Liên, Phúc |

Ở chế độ **Toàn thân**, các mẫu Easy Viet cùng đứng trên một mặt sàn và có cùng tỉ lệ mét trên điểm ảnh. Buddy dùng máy quay riêng. Các ảnh toàn thân dùng nét mặt mỉm cười. Chế độ **Chân dung** căn theo bán kính đầu, cho phép so sánh 18 tổ hợp biểu cảm và trang phục trên từng nhân vật. Tệp `catalog.json` lưu danh sách, chiều cao thiết kế, tên bộ trang phục và thông số của sáu biểu cảm.

## Chỉnh trong Blender 4.4

Chọn `signature.blend` cho trang phục đặc trưng, `sport.blend` cho bộ thể thao hoặc `marine.blend` cho bộ thủy thủ. Mỗi tệp chứa 11 collection `EV.<id>` và các cảnh riêng `Edit • Tên`. Muốn dùng lại một mẫu, chọn File → Append → Collection. Muốn sửa khớp, mở cảnh riêng, bật Overlays, chọn `Rig.<id>` rồi chuyển sang Pose Mode. Các mốc là tư thế tĩnh để chọn và đối chiếu. Chuyển từ mốc này tới mốc tiếp theo bằng bước nhảy.

| Biểu cảm | Easy Viet và Buddy đặc trưng | Buddy thể thao | Buddy thủy thủ |
| --- | ---: | ---: | ---: |
| Thư thái | 1 | 73 | 145 |
| Mỉm cười | 13 | 85 | 157 |
| Tò mò | 25 | 97 | 169 |
| Ngạc nhiên | 37 | 109 | 181 |
| Tập trung | 49 | 121 | 193 |
| Nhắm mắt | 61 | 133 | 205 |

`buddy.blend` là bản dựng riêng từ các collection gốc của Buddy V7. Các chủ đề tương ứng dùng quần áo phù hợp với từng bộ xương. Ví dụ, chủ đề thể thao dùng áo khoác xanh và quần dài cho Easy Viet, áo cam và quần short cho Buddy. Buddy giữ điều khiển Mood, Blink, LookZ và Closet. Các bộ quần áo của người được dựng theo số đo từng mẫu. Bộ mẫu này chỉ phục vụ sản xuất và duyệt hình ngoại tuyến.

## Dựng lại trong kho Easy Viet

Dùng môi trường trong `tools/scene3d/README.md`. Chạy từ thư mục gốc, chọn thư mục đầu ra mới.

```sh
.venv/bin/python tools/scene3d/portrait_library.py build/cast9
.venv/bin/python tools/scene3d/portrait_render.py build/cast9
.venv/bin/python tools/scene3d/buddy_poses.py build/cast9
.venv/bin/python tools/scene3d/test_portrait_library.py build/cast9
.venv/bin/python tools/scene3d/portrait_review.py build/cast9
.venv/bin/python -m unittest discover -s tools/scene3d
```

Hai lệnh đầu chấp nhận thêm tên bộ đồ, ví dụ `sport`, để dựng lại một phần. Lệnh đóng gói yêu cầu đủ ba bộ và Buddy. Mỗi tệp WebP đặt theo ID nhân vật và chủ đề. Ảnh cận mặt có thêm ID biểu cảm, lược bỏ tên chủ đề khi dùng bộ đặc trưng. Thư mục webp trong ZIP chứa 252 ảnh nền trong suốt.

Giữ số đo trong `assets/source/studio-v1/people.json`, màu và kiểu trang phục trong `assets/source/cast-v1/looks.json`, mốc biểu cảm và ánh xạ tủ đồ trong `assets/source/cast-v1/studio.json`. Sau khi đổi thông số, dựng lại các bản có liên quan, kiểm tra hình ở tất cả mốc và chạy lại lệnh đóng gói.
