# Giai đoạn 12 · Lớp học mùa nắng

![Cô Vy chỉ bảng, Nam giơ tay và Nhi mở sách](../../assets/reference/classroom-v1/classroom.png)

Mở `web/index.html` trong bộ tệp đã giải nén. Chọn **Ảnh gốc 3D** và **Cảnh 2,5D** để đối chiếu khung 23. Kéo trên cảnh, tắt từng lớp, kéo thanh thời gian hoặc nhấn **Phát**. Nút **Đặt lại** trả ba lớp về vị trí gốc. Tệp HTML độc lập nhúng sẵn mọi ảnh, phù hợp để chuyển cho người duyệt. Bản tệp rời chỉ lấy ba ảnh của kích thước đang chọn khi mở.

Trong Blender 4.4, mở `classroom.blend` ở cảnh **Lớp học mùa nắng**. Các cảnh **Edit** dùng chung nhân vật với cảnh chính. Đổi tư thế trong cảnh Edit sẽ tác động tới cảnh chính. Khi đổi động tác, cần cập nhật cả chuyển động que chỉ và sách. Tệp `demo.mp4` giữ khung đầu thêm 0,5 giây và khung cuối thêm 1,5 giây để dễ xem.

## Kết quả

| Ảnh ba lớp | Tổng WebP | Sai số RGB trung bình / 255 |
| --- | ---: | ---: |
| 552 × 512 | 52.328 byte | 2,296 |
| 828 × 768 | 104.580 byte | 1,727 |
| 1104 × 1024 | 146.550 byte | 1,446 |

Dùng 828 px làm mặc định để xem chi tiết bàn tay, bìa sách và khuôn mặt trên màn hình nhỏ. Nếu cần giữ ngân sách ảnh dưới 70 kB, chọn 552 px. Dung lượng trên chỉ tính ba WebP tĩnh. Sai số được đo sau giải mã và ghép lớp, đối chiếu với ảnh Blender trực tiếp thu về cùng kích thước. Ảnh ghép PNG gốc có sai số trung bình 0,225.

Cảnh dài 48 khung ở 24 hình/giây. Trình xem thay lớp giữa bằng 24 khung lẻ ở 12 hình/giây. Mọi kích thước dùng chung dải chuyển động 828 px, thêm 697.452 byte. Riêng vùng ảnh giải mã RGBA 8 bit cần 18.450.432 byte, khoảng 17,6 MiB. Nên tải theo yêu cầu và tránh giữ nhiều hoạt cảnh trong bộ nhớ cùng lúc.

Trong `benchmark.json`, mỗi cấu hình chạy một lượt 3 giây trên Chromium headless, tắt GPU, DPR 1, khung nhìn 390 × 930 và 1100 × 930. Sau khi giải mã, vừa phát vừa dịch hai lớp cho nhịp gọi requestAnimationFrame 58,7–60,0 Hz và P95 giữa hai lần gọi 16,7–16,8 ms. Có thể đo lại bằng nút **Thử chuyển động trong 3 giây**. Các số này chưa đo thời gian tải, số khung thực sự hiển thị, điện năng hoặc hiệu năng điện thoại thật.

## Cách ghép

- `atlas.png` là RGBA 1728 × 3072. Cắt theo chiều dọc tại y = 1024 và 2048. Ghép từ trên xuống lần lượt phòng học, nhóm nhân vật cùng bàn ghế và kệ sách tiền cảnh tại (0, 0). Lấy vùng [312, 0, 1416, 1024) sau ghép để có `classroom.png`. Camera trực giao cố định.
- `web/review.json` lưu từng hộp [trái, trên, phải, dưới) bằng pixel trong khung của kích thước tương ứng. WebP đã bỏ viền trong suốt. Đặt góc trái trên theo hộp trước khi đổi tỷ lệ toàn cảnh. Dải chuyển động gồm 6 cột × 4 hàng, đọc từ trái qua phải, mỗi ô 528 × 364 px có lề trong suốt.
- Khi kéo, nhóm giữa dịch tối đa ±4 px ngang và ±2 px dọc, kệ trước ±11 và ±5 px ở 1104 px. Quy đổi theo tỉ lệ khung khi hiển thị. Bóng tiếp xúc được tách từ chênh lệch giữa hai lượt render sàn. Vùng tách bóng phụ thuộc bố cục này. Ánh sáng gián tiếp và bóng xa vẫn cố định. Khi di chuyển bàn, chân người hoặc đổi camera, cần hiệu chỉnh vùng bóng và xuất lại. Cảnh chỉ hỗ trợ dịch nhẹ.

## Dựng lại từ kho Easy Viet

Dùng môi trường Python 3.11 của Studio 3D và `tools/scene3d/requirements.lock`. Chạy từng bước từ thư mục gốc trong tiến trình riêng. Giữ tệp trung gian ở thư mục build.

```sh
.venv/bin/python tools/scene3d/classroom.py build/classroom
.venv/bin/python tools/scene3d/classroom_render.py build/classroom
.venv/bin/python tools/scene3d/classroom_export.py build/classroom
.venv/bin/python tools/scene3d/classroom_review.py build/classroom
.venv/bin/python tools/scene3d/test_classroom.py build/classroom -v
```

Thêm `--draft` vào bước đầu để lấy ảnh nháp. Bước render có thể nhận danh sách lượt cần thay, gồm `reference static active front floor motion`. Thêm `--bundle` ở bước tạo trình xem để xuất thêm MP4 qua FFmpeg có libx264 và gói ZIP. Đo lại nếu thay ảnh hoặc trình xem. Tệp benchmark chỉ ghi nhận lần thử thủ công. Các tệp tham khảo ở `assets/reference/classroom-v1`. Không thay đổi bài học, giọng nói, Buddy hay ứng dụng.
