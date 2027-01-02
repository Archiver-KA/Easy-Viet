# Giai đoạn 16 · Tư thế ngồi

Tải [bảng đối chiếu 11 nhân vật](../../assets/reference/seated-v1/index.html) rồi mở trong trình duyệt. Lọc theo động tác, chọn ảnh để phóng lớn hoặc mở dấu cộng để xem kích thước và tên tệp Blender.

## Đổi người và bố trí cảnh

Sao chép [seated.json](../../assets/source/studio-v1/seated.json). Giữ phiên bản 1. Mỗi dòng trong `jobs` tạo một cảnh độc lập. Có thể dùng lại cùng một người nhiều lần với các mã cảnh khác nhau.

```json
{
  "version": 1,
  "stations": {
    "cafe": {"table": [0.94, 0.51, 0.71], "chair": [0.46, 0.38, 0.395]}
  },
  "jobs": [
    {"id": "vy_tra", "actor": "vy", "station": "cafe", "action": "tea", "at": [-0.046, 0.086]}
  ]
}
```

- `table` và `chair` lần lượt ghi bề rộng, chiều sâu và độ cao mặt trên tính từ sàn, theo mét. Kích thước ghế chưa tính đệm nâng.
- `at` đo từ giữa mép bàn phía người ngồi. X dương sang phải theo trục X của cảnh, số thứ hai là khoảng cách vào trong theo hướng −Y. Tách của Vy lệch 46 mm về phía −X và cách mép 86 mm.
- `actor` tham chiếu [hồ sơ nhân vật](../../assets/source/studio-v1/people.json). Mã cảnh chỉ dùng chữ thường ASCII, chữ số và dấu gạch dưới, bắt đầu bằng chữ cái, tối đa 40 ký tự, kể cả hậu tố khi chạy cả bốn động tác.
- `action` chọn chuyển động gốc. Đạo cụ giữ tỉ lệ theo chiều cao nhân vật.

| Động tác | Mốc đặt trên bàn | Chuyển động |
| --- | --- | --- |
| tea | Tâm đế lót | Nâng tách bằng hai tay rồi đặt lại |
| read | Giữa gáy sách | Lật bìa |
| type | Tâm bàn phím | Gõ luân phiên, giữ chỗ cho màn hình |
| sticks | Tâm tô | Gắp thức ăn bằng đũa |

## Dựng và kiểm tra

Dùng môi trường Python của [Studio](README.md), chạy từ gốc kho mã. Chọn thư mục mới hoặc trống. Thêm `--config đường-dẫn.json` vào lệnh dựng để thay mẫu. Nếu đổi vị trí đạo cụ, dựng lại để tay đi theo.

```sh
python tools/scene3d/seated_batch.py /tmp/ev-seated
python tools/scene3d/test_seated.py /tmp/ev-seated
python tools/scene3d/seated_review.py /tmp/ev-seated
python tools/scene3d/seated_batch.py /tmp/ev-sweep --all-actions --no-render
python tools/scene3d/test_seated.py /tmp/ev-sweep
```

Lần đầu giữ đúng hai tọa độ đã nhập. Lần hai giữ X và thay khoảng cách vào bàn theo từng đạo cụ và chiều cao để đối chiếu đủ 44 tổ hợp. Bỏ `--no-render` nếu cần ảnh PNG để tạo bảng xem. Mỗi tệp Blender có 48 khung hình ở 24 fps. Mở cảnh chính để xem bố trí, cảnh Edit để sửa rig. `batch.json` ghi đầu vào sau khi mở rộng. Trong `fits.json`, `at` là vị trí gốc nhân vật trong cảnh, `workspace` là phép tịnh tiến của nhóm đạo cụ, `seat` là độ cao chỗ ngồi sau khi kê, `booster` và `footrest` là chiều cao đệm và bục chân.

Bộ dựng giữ chiều dài xương, gập chân theo chiều sâu ghế, đo mặt quần rồi kê đệm và bục chân khi cần. Tay dùng chung quỹ đạo với đạo cụ. Khi vai cao so với mặt bàn, nhân vật ngồi gần tách hơn và đưa tách ra trước rồi mới hạ xuống. Tư thế vượt tầm với hoặc thiếu chỗ đặt sẽ dừng lô. Hãy kiểm tra lại vị trí và kích thước thay vì kéo dài tay chân.

Kiểm thử mở lại từng tệp, đối chiếu hai cổ tay và tâm đạo cụ ở cả 48 khung, đo ghế, đế giày, khoảng trống đầu gối, kiểm tra tay và tay áo ở 10 khung với dung sai 1 mm. Với tách trà, kiểm tra thêm hai khuỷu khi hạ tách ở khung 32–47. Khi đổi trang phục hoặc đạo cụ, vẫn cần duyệt hình để phát hiện che khuất và va chạm ngoài các mốc đo. Cảnh hai người [Hẹn bên hồ](VISIT.md) giữ dàn dựng riêng. Công cụ chạy ngoại tuyến, chưa xử lý va chạm tổng quát hay di chuyển giữa nhiều bàn.
