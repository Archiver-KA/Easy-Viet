# Review sư phạm — node_sg_l2_order_coffee

- Người duyệt: agent AI `/root/a1_review_remaining`.
- Quyết định: **Chấp thuận nội dung sư phạm tiếng Việt**; bản review trước đã lỗi thời và được thay thế.
- SHA-256 JSON đã duyệt: `33f8472b4c9802551479ad4c28feff81a84b064a451142b5008e2b2cdfc32c2b`.

Đã đối chiếu syllabus 13b, ma trận 04 và catalog 27: 9 phiên, 54 slide, 76 mục từ mới. Đã sửa P005-S04 và P009-S04 để lượt thoại chứa đúng món được hỏi (trà nóng thêm; trà mang đi), giữ alignment prompt–đáp án và tiếng Việt A1 tự nhiên. Không thêm từ mới. SummaryScoreSlide cuối node là báo cáo, không tự chấm.

Validator 28 đạt 0 lỗi; còn 16 cảnh báo sequencing, được chấp nhận như incidental/receptive use. Audio, ảnh và runtime mapping vẫn chưa được xác nhận.

### Kiểm tra lại sau khi phân bố vị trí đáp án

Agent AI `/root/b2_review_scoring` đã đối chiếu phiên bản trước và sau điều chỉnh thứ tự lựa chọn. Đề bài, đáp án, nội dung các phương án, phản hồi, điểm và lời thoại trùng khớp. Vị trí đáp án hiện phân bổ 15/15/14. Validator 28 báo 0 lỗi và 16 cảnh báo. SHA-256 ở đầu hồ sơ áp dụng cho bản đã kiểm tra lại.
