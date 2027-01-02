# Giáo án và dàn cảnh 3D

Mở `index.html` trong gói xuất và chọn **Bài học** để xem thoại từng phiên. Chọn **Nhân vật** để lọc theo diễn viên. Xem [bàn giao Studio](STUDIO.md) để tra đạo cụ và lịch dựng. Ảnh đứng từ bộ mẫu 3D giai đoạn 6 và ảnh ngồi từ giai đoạn 16 dùng để đối chiếu tỉ lệ.

## Phân vai

- Minh là người học xuyên suốt các chuyến đi. Cô Hạnh bán cà phê, Vy nhận ca ở phiên 5 bài tính tiền. Khi gặp lại cùng nhân vật, dùng đúng mã rig và chiều cao trong `assets/source/studio-v1/people.json`.
- Trong tình huống đóng vai, một người có thể diễn nhiều vai. Đọc cả cột vai và mã nhân vật. Chẳng hạn, Khôi đọc văn học, còn nhân viên tên Khôi trong bài họp dự án do một người lớn đóng. Tên riêng nhắc đến trong truyện không tự sinh thêm rig.
- Mi và Bin tham gia cảnh gia đình cùng người lớn. Hai đoạn ngắn ở P006 và P008 bài Tết là thoại phụ để dàn dựng, không thuộc câu hỏi tính điểm. Kênh `huong_dan` là lời dẫn ngoài hình, không gán diễn viên thứ 12.
- Khóa truy vết lời thoại là mã bài, mã phiên, mã slide và thứ tự lượt từ 1. Với chợ nổi và trái cây, những câu lặp nguyên văn trong cùng phiên lấy người nói từ S01. Ở lò kẹo dừa P001-S01, Minh hỏi và Hạnh giải thích.

## Nguồn và quy trình

1. Chỉnh `content/sources/13c_scene_cast.json` theo mã bài. `cast` nối vai gốc với rig. `focus` đặt đạo cụ chính theo chủ đề. `sessions` ghi ngoại lệ, vai phụ và quy tắc xưng hô. Câu mồi dùng cho giáo án, không chèn vào bài thi.
2. Khai báo đạo cụ tại `13d_prop_briefs.json`. Dùng cùng mã cho vật thể tái sử dụng. Chỉ dẫn `anchor` mô tả điểm cần thiết kế, chưa phải tọa độ đã đo. Tham chiếu Blender chỉ là mẫu đối chiếu hình học, cần kiểm lại kích thước và tiếp xúc với tay. Chữ, giá tiền, giờ và số liệu thay theo bài, tách khỏi mô hình.
3. Chạy từ gốc kho mã với Python 3.11 trở lên. Dùng `--sync` khi cập nhật ma trận 04 và giáo án 13b. Lệnh không tham số kiểm tra hai tài liệu này. Chọn thư mục xuất mới.

```sh
python tools/curriculum/scene_plan.py --sync
python tools/curriculum/scene_plan.py --out ../giao-an-3d
python -m unittest discover -s tools/curriculum -p "test_*.py"
pnpm check:content
for file in ../giao-an-3d/nodes/*.json; do node tools/curriculum/28_validate_lesson_content.mjs "$file" || exit 1; done
```

`cast.csv` ghi số phiên và lượt thoại chính. `sessions.csv` ghi vai, bối cảnh và đạo cụ từng phiên. `dialogue.csv` chứa lời thoại slide theo thứ tự nguồn. `props.csv` ưu tiên vật dùng ở nhiều bài, sau đó đến số phiên trọng tâm. Cột reference trỏ tới bộ sưu tập trong `assets/reference/`. Khi trống, kiểm tra thư viện trước khi dựng mới. Cột roomBoundsMm ghi khung bao X × Y × Z của mẫu nội thất theo milimét. Chiều cao cả ghế bao gồm lưng tựa. Khi chọn tư thế, dùng cao độ mặt ngồi theo giai đoạn 16. Cột motionStudy chỉ tới bộ động tác mẫu, không tự gán chuyển động cho cả bài. Một vật dùng làm nền có thể không có phiên trọng tâm.

`nodes/` trong gói xuất là bản chuyển thể chưa duyệt. Không chép đè lên JSON đã ký duyệt trong kho mã. Các thay đổi về vai và tên đi cùng lời thoại, đề bài, lựa chọn và phản hồi. Cần duyệt sư phạm độc lập theo tài liệu 29 trước khi thay nội dung ứng dụng hoặc sản xuất giọng. Kiểm tra tự động không cấp phê duyệt.
