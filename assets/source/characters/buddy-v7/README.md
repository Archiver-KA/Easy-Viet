# Buddy V7

Bộ nhân vật 3D và phòng mẫu dùng để dựng hoạt hình, thử trang phục và tham khảo chuyển động. Bản HTML chạy độc lập. Easy Viet dùng lại các collection theo [quy trình 3D](../../../../tools/scene3d/README.md).

![Ba bộ trang phục của Buddy](out/Trang_phuc.jpg)

## Mở bản bàn giao

- [Dự án Blender 4.4](out/Buddy7.blend) có rig, biểu cảm, khẩu hình, tủ đồ và hai scene. Chọn **02 • Thử đồ** để xem chân dung.
- [Add-on Blender](out/buddy_room.py) thêm bảng **Buddy** trong thanh bên của 3D View.
- [Bản chơi ngoại tuyến](out/Buddy7.html) có 31 hoạt động. Trên GitHub, chọn **Download raw file** rồi mở tệp đã tải bằng trình duyệt.
- [Video 32 giây](out/Buddy7.mp4) minh họa ba bộ trang phục và hoạt động trong phòng.
- [Hướng dẫn](out/Doc_truoc.txt) và [sổ tay hoạt hình](out/So_tay.txt) giải thích điều khiển, mốc thời gian và giới hạn.
- [Phòng 24 × 24](out/Home_24x24.json) và [phòng tập 36 × 24](out/Gym_36x24.json) dùng chung lưới 30 cm.

## Dựng lại và kiểm tra

Chạy các lệnh từ thư mục này. Tạo bản sao trước khi dựng lại để giữ các chỉnh sửa thủ công trong Blender.

1. Chạy `python pack.py` để ghép mã HTML, CSS và JavaScript. Giữ `out/Buddy7.html` gốc vì nó chứa các ảnh nền, âm thanh, lưới và chuyển động đã đóng gói. Có thể thay các tệp tương ứng trong `base/` hoặc dùng `models.gz` do bước dựng Blender tạo ra.
2. Chạy `python bundle.py` để tạo và kiểm tra `Buddy_V7.zip` từ thư mục `out/`.
3. Dùng Python 3.11 có `bpy` 4.4.0 và NumPy để chạy `python verify.py`. Muốn dựng lại nhân vật từ phòng nền, chạy `python create.py` rồi `python pack.py`. Hai lệnh ghi lại tệp Blender và HTML.
4. Để thử bản chơi, chạy `python customtest.py` trong môi trường Blender ở trên, sau đó mở máy chủ cục bộ bằng `python -m http.server 8367 --bind 127.0.0.1 --directory out`. Trong terminal khác, chạy `python smoke.py` và `python trials.py` với Playwright Python và Chromium ở `/usr/bin/chromium`.
