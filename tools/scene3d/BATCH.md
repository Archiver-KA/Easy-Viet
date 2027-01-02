# Giai đoạn 14 · Xưởng bối cảnh

Giải nén gói và mở `index.html` để kéo đường chia giữa ngày và đêm. Chọn phòng, xem từng thời điểm hoặc tắt từng lớp. Dung lượng hiển thị là tổng số byte của các WebP đang chọn, tính theo 1 kB = 1.000 byte. HTML độc lập đã nhúng các ảnh để dùng ngoại tuyến.

| Bối cảnh | Nhân vật | Ngày | Đêm |
| --- | --- | ---: | ---: |
| Quán trà ven hồ | Minh | [87.640 byte](../../assets/reference/batch-v1/lotus-day.png) | [84.932 byte](../../assets/reference/batch-v1/lotus-night.png) |
| Gác nhỏ ngắm sao | Buddy | [74.398 byte](../../assets/reference/batch-v1/attic-day.png) | [81.194 byte](../../assets/reference/batch-v1/attic-night.png) |
| Hiệu sách phố Hội | Hạnh | [90.230 byte](../../assets/reference/batch-v1/pages-day.png) | [90.476 byte](../../assets/reference/batch-v1/pages-night.png) |

## Tạo lô mới

Chọn **Tạo cấu hình xuất hàng loạt**. Các ô chọn theo thứ tự kiến trúc, nhân vật và bảng màu. Chọn ngày, đêm hoặc cả hai. Bỏ cả hai dấu chọn để bỏ qua phòng đó. Lưu `easy-viet-batch.json`. Trình xem hiển thị các ảnh dựng sẵn. Cần chạy Blender để xem thay đổi trong JSON.

Dùng kho Easy Viet và môi trường Python 3.11 với Blender Python 4.4.0 đã ghim trong `tools/scene3d/requirements.lock`. Đặt JSON vừa tải ở thư mục gốc của kho. Chạy từng bước trong tiến trình riêng. Dùng một thư mục đầu ra mới cho mỗi cấu hình.

```sh
.venv/bin/python tools/scene3d/room_batch.py build/thu --config easy-viet-batch.json --draft
.venv/bin/python tools/scene3d/room_batch.py build/thu --config easy-viet-batch.json
.venv/bin/python tools/scene3d/batch_review.py build/thu --bundle
```

Kết quả nằm trong `build/thu`, `build/thu.html` và `build/thu.zip`. Bỏ `--config` để dùng bộ mẫu ở `assets/source/studio-v1/room-batch.json`. Dùng `--only lotus-night` để dựng một bản cụ thể. Chạy kiểm thử của thư viện và sáu bản tham khảo từ thư mục gốc bằng lệnh sau.

```sh
.venv/bin/python -m unittest discover -s tools/scene3d -p 'test_room*.py' -v
```

## Chỉnh dữ liệu

- `sets` lưu tên, bố cục nền, kiến trúc, bảng màu và vị trí nhân vật. `bookshop` và `buddy` kế thừa từ `rooms.json`. `terrace` giữ sàn cùng hai mốc tường. `pavilion` dùng mốc tường dựng vách gỗ và cảnh hồ, chỉ cho phép treo đèn lồng. `tiles` thêm mái ngói. `gable` thêm đầu hồi, cửa tròn và dây đèn.
- `remove` bỏ các mã đặt sẵn trước khi `add` thêm đồ theo thứ tự vật đỡ trước, vật đặt sau. Để thay một cụm, bỏ cả vật đỡ và con của nó rồi thêm lại. `at` dùng mét và `yaw` dùng độ quanh Z. Khi có `on`, vật kế thừa vị trí, góc xoay và lớp từ vật đỡ. `inventory.json` lưu kích thước và mặt đỡ đo từ thư viện giai đoạn 13.
- `palettes` lưu mã màu RGB sáu ký tự in hoa cho tường, ốp, viền, rèm, ghế, gỗ, mái và nền. `lights` quy định ánh sáng môi trường, ba đèn diện tích, màu trời, đèn ấm và trạng thái bầu trời đêm. `render` chọn các cặp cần dựng. Mỗi cặp có mã duy nhất dạng `tên_phòng-thời_điểm`.
- Thay đổi từng lựa chọn có thể làm vật che mặt hoặc tay. Công cụ kiểm tra vùng đỡ và tâm nhân vật so với hộp bao đồ nội thất trên sàn. Vẫn cần xem ảnh nháp để phát hiện va chạm giữa các vật, tay, quần áo và chi tiết kiến trúc.

## Tệp xuất

Giữ sáu tệp Blender bên cạnh `library.blend` khi di chuyển. Mỗi tệp có camera trực giao và ba nhóm `static`, `active`, `front`. Vật liệu có thể thay đổi trên từng bản sao cục bộ dùng chung lưới. Nguồn Buddy V7 được giữ nguyên.

Mỗi thư mục cảnh chứa `shot.json`, ba WebP 1728 × 1024 và atlas PNG RGBA 1728 × 3072. Chia atlas thành ba dải cao 1024 px và chồng theo thứ tự từ trên xuống tại cùng gốc. Lấy vùng x từ 312 đến trước 1416 để khớp ảnh PNG duyệt 1104 × 1024. Ánh sáng được dựng riêng cho từng thời điểm. Bóng tiếp xúc lớp động được mô phỏng. Các ảnh là khung tĩnh để đối chiếu, chưa tích hợp vào ứng dụng.
