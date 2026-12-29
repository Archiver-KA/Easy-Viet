# Easy Viet · Điều kiện phát hành v1.0

**Chưa đủ điều kiện phát hành.** Mốc đối chiếu ngày 29/12/2026 là [main 5801108](https://github.com/Archiver-KA/Easy-Viet/commit/58011088472ad23d93766a1382b492aac24f0ef0) sau [#13](https://github.com/Archiver-KA/Easy-Viet/pull/13), [#14](https://github.com/Archiver-KA/Easy-Viet/pull/14) và [#15](https://github.com/Archiver-KA/Easy-Viet/pull/15). Web đã chạy cục bộ. Chưa nghiệm thu staging, nội dung phát hành, thanh toán thật, iOS hoặc Android.

Tài liệu này theo dõi việc còn mở và bằng chứng đóng việc. [Spec 41](specs/41_implementation_dependency_plan.md) quy định thứ tự triển khai. Các đặc tả được dẫn ở từng dòng quyết định hành vi. Việc gộp mã không cấp quyền triển khai, xuất bản hoặc thay đổi schema.

## Phạm vi cần nghiệm thu

| Phạm vi | Node | Buổi | Slide | Mục từ |
|---|---:|---:|---:|---:|
| [v1.0](specs/13_curriculum_syllabus_v1.0.md) | 7 FREE + 12 PRO | 170 | 1.020 | 315 FREE + 1.045 PRO |
| [Toàn bộ giáo trình](../content/sources/07_Master_Curriculum_Nodes_A1_to_C2.csv) | 50 | 576 | 3.456 | 4.535 |

API hiện lọc v1.0 và yêu cầu cả node lẫn tuyến đã xuất bản. Kiểm thử đã chuyển 19 node sang dạng văn bản và lựa chọn trong bộ nhớ. 29 bài viết S06 không tính điểm. Chưa có bằng chứng nhập và chạy đủ 19 node từ một gói nội dung đã duyệt. Công cụ kiểm tra xuất bản từ vựng hiện xét toàn bộ danh mục.

## Việc có thể chuẩn bị ngay trong repo

Thứ tự dưới đây ưu tiên rủi ro mất dữ liệu và nội dung chưa đủ điều kiện. Các ô trống đều còn mở.

| Việc | Bước tiếp theo | Bằng chứng để đóng |
|---|---|---|
| [ ] 1. Kiểm duyệt bài và từ | Xuất hàng chờ theo [27](specs/27_vocabulary_catalog_spec.md). Ưu tiên 315 mục FREE, rồi 1.045 mục PRO của v1.0. Đối chiếu các tín hiệu trong [41](specs/41_implementation_dependency_plan.md), nhất là hai đáp án nhiễu trùng ở `node_hn_l3_local_market/P002-S04`. | Lưu quyết định biên tập theo mục. Nếu đổi JSON, có duyệt sư phạm độc lập khớp SHA mới. Chạy lại kiểm tra nội dung và đáp án. |
| [ ] 2. Hợp đồng xuất bản | Đối chiếu [03](specs/03_node_graph_and_slide_schema.txt), [03b](specs/03b_shared_types.ts) với [bộ đọc web](../apps/web/src/server/content.ts). Xác định dữ liệu công khai, đáp án riêng, phiên bản và cách xử lý lượt học đang mở khi đổi bản. | Có schema được duyệt, kiểm tra kiểu và dữ liệu, thử nhập lại cùng bản và quay lui trên DB dùng một lần. Bản lỗi bị từ chối, không lộ đáp án, không mất điểm tốt nhất, lịch ôn hoặc trừ quota lần hai. |
| [ ] 3. Bản địa hóa và giao diện | Rà từng trạng thái web theo [01](specs/01_system_architecture_and_tech_spec.md), [05](specs/05_design_style_guide.md) và [40](specs/40_cross_platform_acceptance_tests.md). Hiện lựa chọn ngôn ngữ dùng cho nghĩa từ, giao diện còn chuỗi tiếng Anh và giọng tham chiếu là miền Bắc. | Có bằng chứng cho EN/JA/KO/ZH, giữ nguyên tiếng Việt đích, kiểm tra ký tự, font, bàn phím, trình đọc màn hình, lịch, biểu đồ, hai giao diện và xoay màn hình. Duyệt ảnh chuẩn và sai số trước khi kết luận khớp hình. |
| [ ] 4. Độ tin cậy web | Lập phép đo cho truy cập đồng thời, hết phiên, ngắt mạng, mất phản hồi, thay phiên bản và cô lập dữ liệu theo [10](specs/10_invariant_and_state_transition.md) và [25](specs/25_runtime_security_performance_retry_resilience.md). | Có giới hạn dịch vụ được duyệt từ số đo, kiểm thử tải và phục hồi đạt. Đối chiếu một biên nhận cho mỗi lượt gửi hợp lệ, tách tài khoản, không tự gửi lại thao tác ghi. Có dấu vết lỗi đã loại dữ liệu nhạy cảm. |

## Việc cần đầu vào hoặc môi trường riêng

| Việc | Đang chờ | Điều kiện nghiệm thu |
|---|---|---|
| [ ] 5. Ngôn ngữ và audio | Chuyên gia duyệt nghĩa, ví dụ, bốn bản dịch và IPA Bắc/Nam. Audio tiếp tục hoãn đến khi có quyết định mở lại, quyền sử dụng và kế hoạch giọng theo [35](specs/35_curriculum_handoff.md). | Có hồ sơ duyệt gắn đúng phiên bản, tài sản thật và kiểm tra `--publish-ready` đạt. Cả 4.535 mục hiện bị chặn. Không seed bản nháp. |
| [ ] 6. Web staging | Cần origin HTTPS, cấu hình Google OAuth và kết nối server riêng qua kho bí mật theo [hướng dẫn web](../apps/web/README.md). [B6](../packages/db/README.md) ghi nhận 18 bảng riêng có RLS tại lần kiểm tra trước. | Kiểm tra cấu hình, sau đó thử đồng ý, hủy, đăng nhập lại, thu hồi phiên và ghi/đọc theo tài khoản trên môi trường được phép. Xác minh quyền DB và khôi phục bản sao. Không chạy lại ba migration hoặc đưa fixture lên Supabase. |
| [ ] 7. Cảnh và tài sản | Chốt metadata camera, giới hạn và bộ mẫu theo [17](specs/17_scene_graph_and_runtime_contract.md), [19](specs/19_svg_asset_compiler_and_pipeline.md) và [37](specs/37_adaptive_viewport_and_2_5d_projection.md). | Manifest có phiên bản, hash và nguồn tài sản. Kiểm tra vẽ và nhận chạm cùng phép biến đổi, Back, xoay, mất tài sản, cache theo người dùng. Đo theo [23](specs/23_rendering_performance_budget.md) và [24](specs/24_renderer_acceptance_tests.md) trước quyết định PixiJS. |
| [ ] 8. Thanh toán | Creem hiện chỉ giả lập trên máy cục bộ. Chờ xác minh hợp đồng nhà cung cấp, liên kết tài khoản, đối soát và đánh giá RevenueCat theo [38](specs/38_platform_adapter_contract.md) và [39](specs/39_build_release_and_store_compliance.md). | Kiểm tra môi trường thử của nhà cung cấp cho mua, gia hạn, sự kiện trùng hoặc đến muộn, đổi nhà cung cấp, hoàn tiền, khôi phục và xung đột chủ sở hữu. Đối chiếu quyền và quota với [10](specs/10_invariant_and_state_transition.md). Giữ thanh toán thật tắt trong khi chờ. |
| [ ] 9. iOS và Android | [Mobile](../apps/mobile/README.md) mới có khung. Chờ kiểm tra tương thích Vite, Capacitor, Xcode, Android và chốt trao đổi phiên native theo [38](specs/38_platform_adapter_contract.md). | Ghi riêng cho mỗi nền tảng phiên bản đã khóa, bản ký và thiết bị thật. Kiểm tra OAuth, lưu và thu hồi phiên, nền/khôi phục, ngang/dọc, mất mạng và quyền mua. Nghiệm thu từng cửa hàng theo [39](specs/39_build_release_and_store_compliance.md). |

## Ghi nhận kiểm thử và quyết định phát hành

- Đã chạy lại cục bộ trên mã của #15 với Node 24.22.3. Đối chiếu GitHub cho thấy nội dung giống mốc main nêu trên. TypeScript và phép chiếu schema đạt. PostgreSQL cục bộ áp dụng ba migration, chạy lần hai không còn thay đổi, không lệch schema và bài SQL kết thúc bằng rollback.
- Web/server đạt 10/10 với bản dựng Next có sẵn, Google và Creem giả lập. Chromium 143 đi qua 54 trạng thái. Bộ UI riêng đạt 864 bố cục, 6 luồng và bài kiểm thử thành phần bài tập ở cả hai chế độ.
- Kiểm thử giáo trình và cấu hình staging đạt 4/4. 50/50 hash sư phạm còn khớp. Các kiểm tra này chưa xác thực thông tin đăng nhập thật, ảnh chuẩn, ngữ âm, khả năng chịu tải hay thiết bị native.

Chạy thủ công từ gốc repo. CI tiếp tục tạm hoãn. Lệnh cuối đang trả mã 1 do thiếu duyệt. Khi xét xuất bản phải trả mã 0.

```sh
node packages/db/project-schema.mjs --check
node --test tools/curriculum/27_review_queue.test.mjs tools/curriculum/30_consistency.test.mjs apps/web/tests/staging.mjs
node tools/workspace/check-content.mjs
node tools/curriculum/27_validate_vocabulary.mjs --complete
node tools/curriculum/27_validate_vocabulary.mjs --publish-ready
```

Các bước dựng và kiểm thử tích hợp nằm tại [web](../apps/web/README.md), [DB](../packages/db/README.md) và [UI](../packages/ui/README.md). Chỉ dùng DB cục bộ tách biệt cho smoke test.

Khi thay đổi một hạng mục, cập nhật dòng tương ứng trong cùng PR. Ghi ngày, SHA, phiên bản nội dung, nền tảng, môi trường, phép thử, kết quả và đường dẫn bằng chứng đã ẩn bí mật. Mở lại mục khi bằng chứng không còn khớp. Trước khi phát hành, ghi riêng quyết định cho web, iOS và Android kèm bản có thể quay lui, kết quả diễn tập phục hồi và các lỗi còn mở. Giữ trạng thái chặn nếu bất kỳ điều kiện áp dụng nào chưa đạt.
