# Review sư phạm — node_sg_l1_cafe_intro

- Người duyệt bản hiện tại: agent AI `/root/c2_debate` (review độc lập sau bổ sung lời thoại).
- Thời điểm review bản hiện tại: 2026-12-27 17:30 UTC.
- Quyết định: **Chấp thuận nội dung sư phạm tiếng Việt** của phiên bản dưới đây để tiếp tục quy trình xuất bản, không cần ký duyệt của người thật.
- Phiên bản được duyệt: SHA-256 `389e9401d29f8be90fb27535fad39e3d53c02bc83fe06f3a03fea8b699fa5d98` của `content/lessons/nodes/node_sg_l1_cafe_intro.json`. Nếu văn bản hoặc đáp án thay đổi, chạy kiểm tra và review lại bản thay đổi.

## Phạm vi review

Đối chiếu mục tiêu A1 và phân bổ P001–P008 trong syllabus, quota 8 phiên/48 slide/68 từ trong hai CSV nguồn, catalog từ, lời thoại, câu hỏi, lựa chọn, đáp án, phản hồi và vai xưng hô. Đây là review nội dung tiếng Việt và ý đồ hoạt động; không xác nhận bản dịch, file ảnh, file âm thanh hay tính tương thích trực tiếp với slide runtime.

## Sửa trong lượt review

- Giữ cô Lan và Alex đúng vai trong các cảnh về anh Nam hoặc bạn ngang vai; sửa các câu đáp `em/chị` lệch quan hệ cô–cháu.
- Đổi bài ôn đầu P005 sang cấu trúc đã học ở P004, rồi giới thiệu lời nhờ giúp ở scene tiếp theo.
- Sửa câu hỏi về chỗ ngồi để đáp án hỏi đúng thông tin cần biết; sửa bài xin phép hỏi và bài diễn đạt điều chưa hiểu.
- Sửa P007 để câu hỏi, lời thoại, đáp án và từ tham chiếu cùng tình huống; điều chỉnh lời đáp sau khi được cảm ơn.
- Giữ P008 nhận diện vai khách/người bán/nhân viên và chữ trên biển quán; không biến mục `cà phê sữa đá` thành bài gọi món của node con.

## Kết quả kiểm tra và phần việc tiếp theo

`node tools/curriculum/28_validate_lesson_content.mjs` đạt: 8 phiên, 48 slide, 68 ID từ mới đúng catalog, không có lỗi. Bộ kiểm tra còn 25 cảnh báo về từ xuất hiện trong lời thoại trước phiên giới thiệu chính thức; các trường hợp là tiếp nhận trong ngữ cảnh, không dùng làm mục tiêu kiểm tra trước khi dạy. Giữ danh sách này để rà khi dựng slide và thu âm.

Trước khi phát hành toàn bộ sản phẩm, cần hoàn thành bản dịch, asset, audio, manifest và ánh xạ các hoạt động chọn đáp án sang contract runtime. Bước review này không đóng chặn biên soạn các node tiếp theo. Quyết định chấp thuận ở trên chỉ áp dụng cho nội dung sư phạm tiếng Việt đã băm SHA-256, không chứng nhận các thành phần sản xuất còn thiếu là đã hoàn tất.

### Kiểm tra lại sau khi phân bố vị trí đáp án

Agent AI `/root/b2_review_scoring` đã đối chiếu phiên bản trước và sau điều chỉnh thứ tự lựa chọn. Đề bài, đáp án, nội dung các phương án, phản hồi, điểm và lời thoại trùng khớp. Vị trí đáp án hiện phân bổ 13/13/12. Validator 28 báo 0 lỗi và 25 cảnh báo. SHA-256 ở đầu hồ sơ áp dụng cho bản đã kiểm tra lại.

### Review bổ sung sau hoàn thiện lời thoại

Bổ sung xưng hô và từ mới trong cảnh; sửa chuỗi hỏi thăm, chỉ chỗ ngồi và lời đáp sau khi được giúp cho tự nhiên ở mức A1. Đã đối chiếu lượt lời, câu hỏi và đáp án trong các phiên có thay đổi; không phát hiện mâu thuẫn còn lại ở phần bổ sung. Validator 28 đạt 0 lỗi, 10 cảnh báo về từ tiếp nhận trước phiên giới thiệu; audit 32 xác nhận 0 mục từ mới thiếu trong lời thoại/tương tác của node này. Các cảnh báo sequencing không phải lỗi chặn biên soạn. Chấp thuận bản JSON theo SHA-256 ở đầu hồ sơ; asset, bản dịch, audio và runtime vẫn thuộc các bước sản xuất tiếp theo.
