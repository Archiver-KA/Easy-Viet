# Review sư phạm — node_pre_spelling_telex

- Người duyệt: agent AI `/root/foundation_review`.
- Thời điểm: 2026-12-26 22:39 UTC.
- Quyết định: **Chấp thuận nội dung biên soạn và thiết kế hoạt động PRE_A1 tiếng Việt** để tiếp tục quy trình xuất bản, không cần chữ ký người thật.
- Phiên bản duyệt: SHA-256 `0c2733c27bb2d0c608c875c3f168e7a87da469217f00581329e19cb7ff3dae7e` của `content/lessons/nodes/node_pre_spelling_telex.json`.

## Nội dung đã review

Đối chiếu mục tiêu c/k/q, g/gh, ng/ngh và gõ Telex với syllabus; kiểm tra 3 phiên, 18 slide, 17 ID từ đúng catalog. Bản đầu lặp câu hỏi theo số bước và lẫn bài của node trước; đã thay bằng nhiệm vụ nhận diện chữ đầu, chọn chính tả, áp dụng phím dấu và sửa chuỗi. Sửa chuỗi **cửa** thành `cuwar` (c + uw + a + r), phân biệt với `cuar` tạo **của**. Bổ sung `aa`, `aw`, `ee`, `dd`, `s/f/r/x/j`, ví dụ `nghir`, `cowf`, `dduax`, `sachs`, `chuwx` và bài tự luyện `tieengs Vieetj` → **tiếng Việt** ngoài renderer.

Tên khối của P001–P003 đã đối chiếu đúng từng hàng trong syllabus.
Slide cuối P003 là SummaryScore không chấm điểm; bài sách/chữ được giữ như phần thực hành mở rộng ở slide trước.

`node tools/curriculum/28_validate_lesson_content.mjs content/lessons/nodes/node_pre_spelling_telex.json` đạt với 0 lỗi và 6 cảnh báo: từ **chữ** xuất hiện như thuật ngữ trong lời hướng dẫn trước phiên giới thiệu mục từ, không phải đáp án được kiểm tra trước khi dạy.

## Phạm vi chấp thuận

Đây là thiết kế hoạt động chọn đáp án và tự luyện; cần đối chiếu bằng bộ gõ Telex thật khi triển khai tương tác nhập chữ. Chưa xác nhận audio, ảnh, bản dịch hoặc ánh xạ runtime. Nếu văn bản hoặc đáp án thay đổi, chạy kiểm tra và review lại phiên bản mới.

### Kiểm tra lại sau khi phân bố vị trí đáp án

Agent AI `/root/b2_review_scoring` đã đối chiếu phiên bản trước và sau điều chỉnh thứ tự lựa chọn. Đề bài, đáp án, nội dung các phương án, phản hồi, điểm và lời thoại trùng khớp. Vị trí đáp án hiện phân bổ 5/5/4. Validator 28 báo 0 lỗi và 6 cảnh báo. SHA-256 ở đầu hồ sơ áp dụng cho bản đã kiểm tra lại.
