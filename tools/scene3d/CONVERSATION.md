# Giai đoạn 10 · Một khay bánh

Mở `index.html` sau khi giải nén. Chọn câu để phát từ đầu lượt nói. Dùng các mốc để dừng ở một cử chỉ, hai nút mũi tên để tiến lùi từng khung. Video dài 6 giây, 24 khung/giây. `conversation.mp4` có phụ đề tiếng Việt. `clean.mp4` và `conversation.srt` dùng khi cần chỉnh phụ đề riêng.

![Minh chỉ chiếc bánh có mứt](../../assets/reference/conversation-v1/conversation.png)

| Khung | Chi tiết cần đối chiếu |
| --- | --- |
| 6–39 | Minh nói “Cho mình khay này nhé.” Ngón trỏ hướng vào bánh từ khung 20 đến 31. |
| 38–53 | Vy gật đầu. Minh thu tay xong ở khung 47. |
| 48–79 | Vy nói “Vâng, của bạn đây.” Đoạn trao khay bắt đầu ở khung 61. |
| 92–101 | Cả hai cùng đỡ khay. Từ khung 102, Vy mở tay. |
| 113–133 | Minh nói “Cảm ơn bạn.” Vy mỉm cười và gật đầu. |

## Chỉnh trong Blender 4.4

Mở `conversation.blend`, chọn cảnh **Tiệm bánh • Hội thoại**. Xem đường đi của **Tray** hoặc chuyển sang **Edit • Minh** và **Edit • Vy** để sửa từng nhân vật. Bật Overlays rồi chọn bộ xương trong Pose Mode. Ngón trỏ duỗi khi ba ngón còn lại chuyển từ `Curl` sang `Fold`. Chuyển động đầu, mắt, lông mày, nụ cười, miệng và lưỡi được lưu trong các kênh riêng. Giữ cả collection khi dùng lại chuyển động.

Trong `cast-minh.blend`, cả 11 người diễn cùng nhịp đầu và nét mặt của vai Minh. Các cảnh riêng có mốc nói, nghe và gật đầu. Bản Blender giữ chiều cao từng người. Ảnh `cast-minh.png` căn theo tâm và bán kính đầu để dễ so sánh. Các nhân vật trong thư viện giữ tay ở tư thế nghỉ. Khi thay người trao hoặc nhận, cần đặt lại khay, tầm với và hướng cổ tay theo vóc dáng.

## Dữ liệu và giới hạn

Sửa `assets/source/cast-v1/conversation.json` trong kho rồi dựng lại. Mốc đầu tiên là 1. Mỗi âm tiết trong `beats` có khung bắt đầu và kết thúc. Biên độ mở miệng lên cao nhất ở giữa nhịp. `look` và `point.window` dùng bốn mốc vào, giữ, bắt đầu thu và kết thúc. `nod` dùng ba mốc đầu, đỉnh và cuối. `wrist` và `target` tính bằng mét trong hệ tọa độ cảnh. `transferStart` dịch cùng lúc chuyển động khay và tay của hai người.

Đây là lời thoại mẫu tự đặt để duyệt hình, chưa thu âm. Khẩu hình ước lượng theo âm tiết, chưa căn theo âm vị hay bản ghi. Cảnh này đứng riêng với ứng dụng, bài học và Buddy V7.

## Dựng lại từ kho Easy Viet

Dùng môi trường Python trong `tools/scene3d/README.md` và FFmpeg có libx264, libass cùng phông DejaVu Sans. Chạy tại thư mục gốc và chọn thư mục đầu ra mới.

```sh
.venv/bin/python tools/scene3d/conversation_cast.py build/phase10
.venv/bin/python tools/scene3d/conversation_study.py build/phase10
.venv/bin/python tools/scene3d/conversation_study.py build/phase10 --package
.venv/bin/python -m unittest discover -s tools/scene3d
```

Lệnh đầu nhận thêm `--role vy` để đối chiếu vai Vy trong một thư mục khác. Lệnh thứ hai nhận `--stills` để bỏ qua video. Đóng gói cần bản dựng đầy đủ và vai Minh. Lệnh thứ ba xuất `build/phase10/index.html`, `build/phase10.html` độc lập và `build/phase10.zip`.

Kiểm tra trong `test_conversation.py` mở lại tệp cảnh khi tắt script, xét từng khung về lượt nói, bước dịch cổ tay và tiếp xúc với hai mặt phẳng khay. Dung sai 1 mm áp dụng cho đỉnh lưới bàn tay trong hình chữ nhật của khay khi đỡ. Hướng chỉ dùng trục ngón trỏ so với điểm đích, dung sai 15 mm. Phép đo chưa bao quát mọi va chạm giữa ngón, trang phục, bánh và mép bo.
