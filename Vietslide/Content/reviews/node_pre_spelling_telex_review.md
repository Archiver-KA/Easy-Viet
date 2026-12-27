# Review sư phạm — node_pre_spelling_telex

- Người duyệt: agent AI `/root/foundation_review`.
- Thời điểm: 2026-12-26 22:39 UTC.
- Quyết định: **Chấp thuận nội dung biên soạn và thiết kế hoạt động PRE_A1 tiếng Việt** để tiếp tục quy trình xuất bản, không cần chữ ký người thật.
- Phiên bản duyệt: SHA-256 `b7ba1a5a85f08ad8c46d77197473831008af82cef0084637d274923a171a61f0` của `Vietslide/Content/node_pre_spelling_telex.json`.

## Nội dung đã review

Đối chiếu mục tiêu c/k/q, g/gh, ng/ngh và gõ Telex với syllabus; kiểm tra 3 phiên, 18 slide, 17 ID từ đúng catalog. Bản đầu lặp câu hỏi theo số bước và lẫn bài của node trước; đã thay bằng nhiệm vụ nhận diện chữ đầu, chọn chính tả, áp dụng phím dấu và sửa chuỗi. Sửa chuỗi **cửa** thành `cuwar` (c + uw + a + r), phân biệt với `cuar` tạo **của**. Bổ sung `aa`, `aw`, `ee`, `dd`, `s/f/r/x/j`, ví dụ `nghir`, `cowf`, `dduax`, `sachs`, `chuwx` và bài tự luyện `tieengs Vieetj` → **tiếng Việt** ngoài renderer.

Tên khối của P001–P003 đã đối chiếu đúng từng hàng trong syllabus.
Slide cuối P003 là SummaryScore không chấm điểm; bài sách/chữ được giữ như phần thực hành mở rộng ở slide trước.

`node Vietslide/Docs/28_validate_lesson_content.mjs Vietslide/Content/node_pre_spelling_telex.json` đạt với 0 lỗi và 6 cảnh báo: từ **chữ** xuất hiện như thuật ngữ trong lời hướng dẫn trước phiên giới thiệu mục từ, không phải đáp án được kiểm tra trước khi dạy.

## Phạm vi chấp thuận

Đây là thiết kế hoạt động chọn đáp án và tự luyện; cần đối chiếu bằng bộ gõ Telex thật khi triển khai tương tác nhập chữ. Chưa xác nhận audio, ảnh, bản dịch hoặc ánh xạ runtime. Nếu văn bản hoặc đáp án thay đổi, chạy kiểm tra và review lại phiên bản mới.
