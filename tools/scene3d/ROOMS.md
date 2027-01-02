# Giai đoạn 13 · Thư viện nội thất

Mở `index.html` trong gói ZIP để tìm theo tên tiếng Việt có hoặc không dấu, tra kích thước và đối chiếu vị trí giữa hai phòng. Kích thước trong trình xem tính bằng cm, gồm cả lá cây, dây đèn và vật trang trí. Ảnh thu nhỏ được phóng riêng cho từng món. Dấu chấm là vị trí chiếu từ cảnh 3D, có thể nằm sau vật khác.

![Thư viện 24 mẫu](../../assets/reference/rooms-v1/catalog.png)

## Dùng trong Blender 4.4

Giải nén cả gói. Để `library.blend`, `bookshop.blend` và `buddy.blend` cạnh nhau. Hai cảnh liên kết tới `//library.blend`. Mở lại cảnh sau khi sửa thư viện để nhận thay đổi. Muốn tạo biến thể độc lập, dùng Append thay cho Link.

Trong Blender, thêm thư mục này vào **Preferences → File Paths → Asset Libraries**. Tìm `EV.Room.` trong Asset Browser. Mỗi collection có ảnh thu nhỏ, tên tiếng Việt trong mô tả, thẻ nguồn, kiểu đặt và trục Z hướng lên. Để lấy một món đúng tỉ lệ, dùng collection gốc. Các bản trưng bày trong cảnh tổng hợp đã đổi tỷ lệ cho vừa ô ảnh.

| Cảnh | Mẫu riêng biệt | Số lần đặt | Tổng ba tệp WebP |
| --- | ---: | ---: | ---: |
| [Hiệu sách Mầm](../../assets/reference/rooms-v1/bookshop.png) | 19 | 24 | 83.612 byte |
| [Góc học của Buddy](../../assets/reference/rooms-v1/buddy.png) | 23 | 25 | 79.972 byte |

Hai cảnh dùng chung 18 mẫu. Thư viện gồm 5 mẫu từ bản sao Buddy V7, 5 mẫu từ lớp học và 14 mẫu do Studio dựng cho bộ phòng. Giữ rig Buddy riêng với bộ xương người. Mỗi phòng xuất một tư thế tĩnh. Atlas RGBA 1728 × 3072 chứa ba dải cao 1024 px gồm phòng, nhân vật và cụm tiền cảnh. Chồng ba dải tại cùng gốc rồi lấy vùng x từ 312 đến trước 1416 để được ảnh duyệt 1104 × 1024. Các WebP giữ nguyên khung 1728 × 1024. Bóng tiếp xúc ở hai lớp trong suốt là mô phỏng.

## Tạo bố cục từ dữ liệu

Trong kho Easy Viet, sửa `assets/source/studio-v1/rooms.json`. Bản trong ZIP dùng để tham khảo. `room_parts.py` định nghĩa mẫu, `inventory.json` ghi kết quả đo theo mét sau khi áp dụng hình học. Mỗi bản ghi có mã collection, nguồn, kiểu đặt và hai góc hộp bao. Nếu có, `surface` chứa tâm X, Y, cao độ Z và chiều rộng, chiều sâu vùng đặt vật an toàn. Bàn tròn dùng hình vuông nội tiếp.

Khai báo vật đỡ trước đồ vật. `at` dùng mét và `yaw` dùng độ quanh Z. Khi có `on`, tọa độ được tính trong hệ của vật đỡ và lớp hiển thị kế thừa theo cha. Đồ đặt trên mặt phẳng có độ lệch Z bằng 0. Đồ treo tường dùng X ngang và Z cao tính từ chân tường. Ví dụ sau tạo một cụm có thể xoay cả bàn cùng sách và cốc.

```json
[
  {"id":"tea","asset":"table","at":[0.1,0.2,0],"yaw":90,"layer":"front"},
  {"id":"reading","asset":"stack","on":"tea","at":[-0.13,-0.06,0]},
  {"id":"cup","asset":"mug","on":"reading"}
]
```

Mỗi phòng cần sàn ở gốc, nhân vật, nền và cụm tiền cảnh. Công cụ kiểm tra vật đỡ, giới hạn mặt đặt, sàn và lề ảnh. Vẫn cần duyệt giao nhau giữa hai món độc lập, vật che khuôn mặt và các bóng tiếp xúc. Thay đổi kích thước trong Blender cần cập nhật nguồn dựng và đo lại trước khi xuất hàng loạt.

## Dựng lại từ kho

Dùng Python 3.11 và môi trường ghim trong `tools/scene3d/requirements.lock`. Chạy từ thư mục gốc, mỗi lệnh trong tiến trình riêng.

```sh
.venv/bin/python tools/scene3d/room_library.py build/rooms
.venv/bin/python tools/scene3d/room_scenes.py build/rooms
.venv/bin/python tools/scene3d/test_rooms.py build/rooms -v
.venv/bin/python tools/scene3d/room_review.py build/rooms --bundle
```

Thêm `--only buddy` hoặc `--only bookshop` ở bước dựng phòng để xuất lại riêng một cảnh. Thêm `--draft` vào bước đó để xem nháp trước khi render đủ lớp. Lệnh cuối cần đủ hai cảnh. Tệp HTML và ZIP nằm cạnh thư mục kết quả. Bộ tham khảo được lưu ở `assets/reference/rooms-v1`. Tất cả chỉ phục vụ sản xuất hình ảnh ngoại tuyến.
