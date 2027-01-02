# Giai đoạn 8 · Trao khay bánh

Mở `index.html` trong thư mục đã giải nén. Nút **Chuyển động** cho phép phát chậm hoặc chọn một trong năm mốc. Trong **Khuôn mặt**, chọn **Nhìn khay**, **Mỉm cười** và **Mẫu cũ** để đối chiếu Vy và Minh. Hai ảnh cũ lấy từ đợt dựng chính diện giai đoạn 6. Ánh sáng, tư thế và trang phục của Vy có khác biệt giữa hai lần dựng.

Trong kho mã, tệp mẫu nằm ở `assets/reference/exchange-v1`. Video `exchange.mp4` dài 3 giây, 24 khung/giây, không có âm thanh. Ảnh toàn cảnh `exchange.png` và cận tay `grip.png` cùng lấy ở khung 37. Ảnh chân dung lấy ở khung 28 và 68, xoay cả nhân vật về máy quay để thấy rõ nét mặt.

## Diễn xuất

| Khung | Vy | Minh |
| --- | --- | --- |
| 1–21 | Nâng khay mời bánh | Đưa hai tay ra |
| 22–31 | Giữ khay ngang | Luồn các ngón xuống và khép ngón cái |
| 32–41 | Cùng giữ khay | Cùng giữ khay |
| 42–52 | Mở ngón cái, rút tay | Đưa khay về phía mình |
| 53–72 | Hạ tay và mỉm cười | Gật đầu, giữ khay |

Mở `exchange.blend` bằng Blender 4.4. Trong cảnh **Bánh mì • Vy & Minh**, chọn **Tray** để xem quỹ đạo. Cả ba chiếc bánh và tấm lót đều theo đối tượng này. Chọn cảnh **Edit • Vy** hoặc **Edit • Minh** để sửa nhân vật, bật Overlays và chọn `Rig.vy` hoặc `Rig.minh` trong Pose Mode. Tay có một xương ngón cái và một xương chung cho bốn ngón. Mỗi ngón trong nhóm có thêm một shape key `Curl` để thay đổi độ cong riêng. Xương và hình dạng đã có khung khóa. Sau khi thay đổi quỹ đạo trong mã, dựng lại để khớp bàn tay với khay.

Hai mẫu dùng lại 19 xương và các mốc cơ thể ở giai đoạn 7. Đường hàm, màu má trên bề mặt, lông mày, mí mắt, lọn tóc và kính được chỉnh cho góc gần. Khi nhân vật nhìn xuống, đầu và mắt cùng đổi hướng. Nụ cười và lông mày thay đổi theo nhịp khác nhau giữa hai người.

## Dựng lại từ kho Easy Viet

Dùng môi trường của `tools/scene3d/README.md` và FFmpeg có libx264. Chạy từ thư mục gốc. Chọn thư mục mới để tránh ghi đè bản dựng đã duyệt.

```sh
.venv/bin/python tools/scene3d/bakery_study.py build/exchange
.venv/bin/python tools/scene3d/exchange_review.py build/exchange
.venv/bin/python -m unittest discover -s tools/scene3d
```

Lệnh đầu tạo cảnh Blender, video và sáu ảnh PNG. Thêm `--stills` nếu chỉ cần ảnh và tệp Blender. Lệnh thứ hai cần đủ video và ảnh, chép hai ảnh đối chiếu giai đoạn 6 từ kho, rồi xuất `build/exchange/index.html`, `build/exchange.html` và `build/exchange.zip`.

`test_exchange.py` mở lại cảnh đã lưu, kiểm tra mí mắt, nụ cười và đo khoảng cách từ lưới bàn tay sau biến dạng tới hai mặt phẳng của khay trong 72 khung. Dung sai 1 mm tính tại các đỉnh bên trong hình chữ nhật giới hạn khay. Phép đo này chưa bao quát mép bo tròn, tiếp xúc giữa các ngón hay va chạm với trang phục. Cảnh chỉ dùng để duyệt ngoại tuyến theo ADR-013.
