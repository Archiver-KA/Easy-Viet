# Giai đoạn 4 · Cô Lan trao ly cà phê cho Alex

![Cô Lan và Alex](../../apps/web/public/scenes/cafe-v2/poster.webp)

[Blender 4.4](../../assets/reference/cafe-v1/cafe-performance.blend) · [Thư viện động tác](../../assets/reference/cafe-v1/gestures.blend) · [Lời chào](../../apps/web/public/scenes/cafe-v2/hello.mp4) · [Trao ly](../../apps/web/public/scenes/cafe-v2/handoff.mp4)

### Dùng lại trong Blender

Mở **Café**, nhấn Space để xem 156 khung hình ở 24 hình/giây. Để chỉnh tư thế, chọn **Edit • co_lan** hoặc **Edit • alex**, bật Overlays và chọn bộ xương tương ứng. Mốc trên timeline chính đánh dấu từng tiếng và bốn thời điểm của động tác trao ly.

Dùng **File → Append → gestures.blend → Action** để lấy từng đoạn độc lập. Trong NLA Editor, thêm các đoạn vào bản sao nhân vật đã bỏ Action toàn cảnh. Mỗi đoạn bắt đầu từ khung 1, chỉ ghi kênh xoay của xương liên quan. Canh điểm bắt đầu của strip theo bảng để dựng lại nhịp của cảnh.

| Action | Khung trong cảnh | Kênh |
| --- | --- | --- |
| Wave.R | 1–39 | Tay phải Alex |
| Wave.L | 33–71 | Tay trái cô Lan |
| Nod • co_lan | 7–24 | Đầu cô Lan |
| Nod • alex | 40–59 | Đầu Alex |
| Give.R | 73–156 | Tay phải cô Lan |
| Receive.L | 73–156 | Tay trái Alex |

Các đoạn dùng tư thế gốc của bộ xương quán cà phê. Chuyển cảnh sang nhân vật khác chiều cao, tư thế gốc hoặc vị trí cần tính lại đường đi của tay. Dùng [handoff.py](handoff.py) và [gestures.py](gestures.py) để tính lại khuỷu tay theo chiều dài xương. Chưa chuyển các Action này sang bộ xương Buddy V7.

Chỉ một ly di chuyển. Hệ tọa độ của cảnh dùng mét. Bàn tay cô Lan giữ thành ly và Alex đỡ đáy. Cả hai cùng giữ từ khung 106 đến hết 115. Ly dừng trong khoảng này rồi theo tay Alex. Các ngón tay giữ tư thế tạo sẵn. Cảnh bắt đầu khi cô Lan đã có ly trong tay.

### Khẩu hình và giọng thử

[performance.json](../../assets/source/cafe-v1/performance.json) khóa SHA-256 của bài, thứ tự người nói và mốc âm tiết. Năng lượng âm thanh được đo theo cửa sổ 1.000 mẫu ở 24 kHz. Độ mở miệng phụ thuộc cường độ của từng khung. Miệng thu hẹp khi nói “cô” và ở cuối vần “ào”, “áu”. Lông mày, chớp mắt và nụ cười chạy trên kênh riêng.

Bản trong Git dùng đường năng lượng đã lưu và video không tiếng. Bản thử có giọng tổng hợp chỉ lưu cục bộ theo [ADR-010](../../docs/adr/ADR-010-cafe-performance.md). Cần duyệt thanh điệu và giọng vùng trước khi dùng cho bài luyện phát âm. Mốc âm tiết được đặt thủ công, cần căn lại nếu bản thu đổi nhịp. Chưa tự nhận diện âm vị.

### Dựng lại

Dùng môi trường [studio](README.md) và FFmpeg 7.1.5 có libx264 như [giai đoạn 3](MOTION.md). Chạy từ thư mục gốc, dùng thư mục đích mới.

```sh
.venv/bin/python -m unittest discover -s tools/scene3d
.venv/bin/python tools/scene3d/performance.py build/cafe-silent
.venv/bin/python tools/scene3d/performance.py build/cafe-local --voices /path/to/recordings
```

Lệnh cuối nhận alex.wav và co_lan.wav, mono PCM16 24 kHz. Alex có 25 khung từ khung 5, cô Lan có 30 khung từ khung 36. Dùng tệp đã cắt theo lượt. Công cụ từ chối tệp quá dài, sai định dạng hoặc im lặng hoàn toàn. Mở cafe-performance.blend để nghe thử với âm thanh đã đóng gói. Video cafe.mp4 gồm lời chào 3 giây và trao ly 3,5 giây. Giữ các đầu ra có giọng thử ngoài Git và thư mục public.

### Thử trên web

Chạy bản build và Playwright theo [hướng dẫn web cục bộ](MOTION.md#thử-trên-web). Để kiểm tra giải mã bản thu trong bài thử riêng, đặt EV_CAFE_PREVIEW tới hello.mp4 của bản cục bộ. Playwright chỉ thay phản hồi media trong lượt đó. Người học tự chọn phát video. Không thay đổi dữ liệu bài, thứ tự câu, chấm điểm hoặc yêu cầu Continue.

Kết quả thử trên Chromium 156.0.8078.79 headless Linux, GPU tắt, loopback, viewport 390 × 844. Playwright dùng API mẫu và trình phát của bản Next build. Mỗi clip công khai chạy ba lượt xen kẽ. Đo từ click tới requestVideoFrameCallback đầu tiên và đọc getVideoPlaybackQuality khi kết thúc.

| Tệp | Byte | Khung đầu từng lượt (ms) | Bỏ qua / tổng số khung |
| --- | ---: | --- | ---: |
| poster.webp | 33.726 | Chỉ tải ảnh khi mở bước | — |
| hello.mp4 | 201.820 | 26, 39, 29 | 0 / 216 |
| handoff.mp4 | 274.773 | 26, 34, 29 | 0 / 252 |

Lượt riêng với giọng thử xác nhận trình duyệt giải mã audio và phát hết clip. Kiểm tra thêm chế độ tối, giảm chuyển động, lỗi tải, đổi clip, bàn phím và Continue ở các kích thước 320 × 568, 390 × 844 và 1280 × 900. Chưa đánh giá phần cứng di động, mạng diện rộng hoặc xác thực với cơ sở dữ liệu thật.
