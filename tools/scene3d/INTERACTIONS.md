# Giai đoạn 11 · Cử chỉ đời thường

Giải nén và mở `index.html`. Chọn cảnh, bấm Phát hoặc chọn mốc để xem một tư thế. Bấm **Xem ảnh chi tiết** để xem ảnh 1.000 × 800 px. `interactions.mp4` ghép năm cảnh theo thứ tự bên dưới. Mỗi cảnh có một tệp Blender 4.4, một ảnh PNG và một đoạn phim riêng.

![Vy dùng đũa](../../assets/reference/interactions-v1/sticks.png)

| Tệp | Nhân vật | Điểm cần xem |
| --- | --- | --- |
| `tea` | Liên, 70 tuổi | Hai tay ôm cốc, nâng lên rồi hạ về đế. Kiểm tra ở khung 25. |
| `sticks` | Vy, 26 tuổi | Đũa khép từ khung 3 đến 11, nhấc viên thức ăn rồi mở sau khung 41. |
| `read` | Nhi, 9 tuổi | Bìa xoay quanh gáy từ khung 8 đến 39. Tay đi theo cạnh ngoài của bìa. |
| `type` | Minh, 26 tuổi | Ngón trỏ lần lượt nhấn bốn phím vàng. Hai tay đổi vị trí giữa lượt gõ. |
| `give` | Liên và Nhi | Hai người cùng giữ sách từ khung 22 đến 28. Nhi giữ sách khi bà rút tay. |

Mỗi cảnh có 48 khung hình ở 24 khung/giây. Video duyệt dùng 24 khung lẻ trong cùng hai giây, ở 500 × 400 px và 12 khung/giây. Muốn xem khung chẵn, mở tệp Blender. Chọn cảnh **Edit • Tên nhân vật** để sửa xương và các kênh biến dạng tay. Trong cảnh chính, các vật chuyển động cùng các đối tượng gốc như `Cup`, `Stick.L`, `Stick.R`, `Cover`, `Key.L0` và `Book`.

## Dùng lại đạo cụ

Mở Blender, chọn **File → Append → props.blend → Collection** và chọn `EV.Prop.tea`, `EV.Prop.sticks`, `EV.Prop.read`, `EV.Prop.type` hoặc `EV.Prop.give`. Mỗi collection là tư thế tĩnh ở khung ảnh mẫu, có cả các vật phụ cùng bộ. Bật Overlays để xem các mũi tên định vị cổ tay. Khi di chuyển cả bộ, dùng collection instance để giữ nguyên vị trí tương đối giữa các vật và mũi tên.

Trong `sockets.json`, mỗi điểm đặt có tọa độ theo mét tính từ gốc collection và góc xoay quaternion theo thứ tự W, X, Y, Z. Hậu tố L và R theo bên trái và phải của nhân vật. Số 1 chỉ người thứ nhất, số 2 chỉ người nhận trong cảnh trao sách. Điểm đặt mô tả cả hai cổ tay, kể cả tay nghỉ. Đây là mốc để căn tư thế. Khi chuyển sang Buddy, cần đổi trục theo tư thế gốc, căn lại các ngón và kiểm tra tiếp xúc trên bộ xương Buddy.

## Dựng lại từ kho

Dùng môi trường của `tools/scene3d/README.md` và FFmpeg có libx264. Chạy tại thư mục gốc với thư mục đích mới.

```sh
.venv/bin/python tools/scene3d/interaction_study.py build/phase11
.venv/bin/python tools/scene3d/prop_library.py build/phase11
.venv/bin/python tools/scene3d/test_interactions.py build/phase11
.venv/bin/python tools/scene3d/interaction_review.py build/phase11
```

Lệnh cuối dựng video, trình xem, trang HTML độc lập và tệp ZIP. Khi đã đủ phim và ảnh, có thể thêm `--package-only`. Dữ liệu phân vai, nhãn và mốc duyệt nằm ở `assets/source/cast-v1/interactions.json`. Hàm chuyển động trong `interactions.py` điều khiển quỹ đạo vật và cổ tay. Chỉnh mốc duyệt không đổi thời gian chuyển động.

Để thử riêng một nhân vật khác, dùng `.venv/bin/python tools/scene3d/interaction_study.py build/try tea --actors phuc --draft`. Các cảnh cá nhân đặt kích thước đạo cụ và bàn theo chiều cao người dùng. Sách trao tay có kích thước cố định 26 × 18,8 cm. Khi đổi cặp nhân vật cần kiểm tra lại tầm với, khoảng cách đứng và tư thế ngón cái.

## Phạm vi kiểm tra

Kiểm tra tầm với của 11 bộ xương cho bốn động tác cá nhân. Năm cảnh mẫu được kiểm tra riêng sau khi mở lại với script tắt. Phép đo gồm vị trí cổ tay, khoảng cách từ lưới tay đến thành cốc, hai đầu đũa so với viên thức ăn, ngón trỏ so với điểm trên bìa, phím đang nhấn và hai mặt phẳng của sách trong phạm vi hình chữ nhật. Dung sai 1 mm chỉ áp dụng cho lúc đỡ sách. Các phép đo không bao quát mọi giao cắt giữa ngón tay, vật và quần áo. Chưa chạy mô phỏng vật lý hay tích hợp ứng dụng.
