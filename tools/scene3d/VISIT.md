# Giai đoạn 15–16 · Hẹn bên hồ

![Vy nâng tách, Minh đặt tay lên bàn](../../assets/reference/visit-v2/visit.png)

Mở [trình xem](../../assets/reference/visit-v2/index.html) sau khi tải tệp về máy. Chọn câu thoại để phát từ đầu câu, đổi tốc độ hoặc tạm dừng rồi dùng hai nút mũi tên để xem từng hình. Phụ đề nằm trong trình xem. [Video](../../assets/reference/visit-v2/visit.mp4) chỉ chứa hình ảnh.

| Khung Blender | Chuyển động cần xem |
| --- | --- |
| 1–40 | Minh bước đến bàn, chào Vy và xoay người trước ghế. |
| 40–60 | Minh hạ người, giữ cả hai đế giày trên sàn. Vy mời Minh ngồi. |
| 61–68 | Minh đặt các đầu ngón tay xuống bàn. Cổ tay áo cách mặt bàn một khoảng nhỏ. |
| 73–105 | Minh cảm ơn Vy. Vy bắt đầu nâng tách bằng hai tay. |
| 111–144 | Vy hạ tách trở lại đế lót. |

## Vy đặt tách trà

Trong trình xem, chọn **So sánh khuỷu tay của Vy** hoặc mở [video chiếu chậm](../../assets/reference/visit-v2/elbows.mp4). Bên trái là [giai đoạn 15](../../assets/reference/visit-v1/visit.blend), bên phải là bản 16. Hai bên dùng cùng vùng camera và đủ 34 khung từ 111 đến 144. Phát ở 12 hình/giây để xem chậm một nửa. Dừng và dùng mũi tên để kiểm tra từng khung.

Trước đây, hướng gập của cánh tay đổi theo độ cao tách để tránh cho tay áo chạm bàn. Khi đặt tách, khuỷu tay vì thế bật lên. Bản 16 giữ hướng gập xuống và hơi ra ngoài trong hệ tọa độ của Vy. Tay áo len thu dần từ khuỷu tới cổ tay. Thay đổi chỉ áp dụng cho Vy trong cảnh này.

Đo tâm khớp khuỷu trong hệ tọa độ nhân vật, quy đổi ra mét theo rig. Từ khung 111 đến 144, mỗi khuỷu hạ khoảng 9,6 cm. Độ lệch ngang lớn nhất so với khung 111 giảm từ 69,9 mm xuống 2,2 mm. Kiểm thử đối chiếu độ cao, tốc độ, độ lệch ngang, khoảng cách tay áo đến mặt bàn và vị trí tách trên đế.

## Dựng lại

Dùng môi trường Python đã khóa phiên bản của [Studio](README.md) với Blender 4.4 và FFmpeg có libx264 để xuất phim. Chạy từ thư mục gốc của kho mã, chọn một thư mục đầu ra mới.

```sh
python tools/scene3d/visit.py /tmp/ev-visit --movie
python tools/scene3d/visit_compare.py /tmp/ev-visit
python tools/scene3d/visit_review.py /tmp/ev-visit --compare
python tools/scene3d/test_visit.py
```

Để dựng video đối chiếu, FFmpeg cần bộ lọc `drawtext` và phông DejaVu Sans. Nếu chỉ cần toàn cảnh, bỏ lệnh `visit_compare.py` và tùy chọn `--compare`. Nếu chỉ cần tệp Blender và ảnh tĩnh, chạy riêng lệnh đầu tiên và bỏ `--movie`. Thêm `--draft` để xem nhanh ở nửa độ phân giải. Bước đóng gói tạo tệp HTML tự chứa và ZIP cạnh thư mục đầu ra. Giữ `library.blend` cạnh `visit.blend` khi di chuyển. Mở cảnh chính để xem chuyển động toàn thân. Hai cảnh Edit lưu rig riêng, đường đi của Minh nằm trên instance trong cảnh chính.

## Hiệu chuẩn

[visit.json](../../assets/source/studio-v1/visit.json) khai báo vị trí ngồi theo mét, góc xoay theo độ, mặt bàn cao 71 cm và ba lượt thoại. Mỗi mốc bắt đầu ở giây `(khung − 1) / 24`. Phim 640 × 448 lấy các khung lẻ, tổng cộng 72 hình. Ảnh tĩnh 1280 × 896 lấy tại khung 111.

Bộ dựng đặt bàn và ghế trong bối cảnh `lotus-day` của giai đoạn 14. Mỗi ghế được điều chỉnh theo độ cao quần sau khi biến dạng. Cổ tay Vy và tách dùng chung quỹ đạo của giai đoạn 11. Khi đổi thông số, dựng lại toàn bộ cảnh và chạy kiểm thử để đối chiếu đế giày, gối, tay áo, đầu ngón tay, mặt ghế và tách. Kiểm tra bằng mắt cả góc khuất và khoảng cách với vật trang trí.

Theo [ADR-020](../../docs/adr/ADR-020-seated-visit.md), đường bước và tầm với hiện được hiệu chỉnh cho Minh và Vy ở bàn này. Các kiểm thử đo những tiếp xúc đã chọn. Chưa có bộ tìm đường hoặc mô phỏng va chạm tổng quát. Ba câu thoại dùng để duyệt nhịp hình, chưa có giọng đọc hay nội dung bài học. Cảnh này được render nguyên khung để kiểm tra che khuất, chưa tách lớp để chạy trong ứng dụng.
