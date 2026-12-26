# Easy Việt — Kho từ vựng chuẩn, lô biên soạn 01

**Ngày:** 2026-12-26. **Trạng thái:** bản nháp biên soạn; chưa nghiệm thu ngôn ngữ, chưa seed, chưa publish. Chương trình 50 node, 4.535 mục từ mới theo CSV 07 đã duyệt. Kho thực tế tại [27_vocabulary_catalog.csv](27_vocabulary_catalog.csv). Không tạo hàng giữ chỗ để đạt số lượng.

## 1. Nguồn sự thật và ranh giới

- `07_Master_Curriculum_Nodes_A1_to_C2.csv` quyết định node, cấp, chỉ tiêu mục từ mới; `04_MVP_Content_and_Asset_Matrix.csv` quyết định chỉ tiêu phiên; `13b_curriculum_syllabus_full.md` quyết định phân bổ từ mới từng phiên. Kho này là nguồn dữ liệu **biên soạn** cho từ/cụm và nghĩa; số học là số dẫn xuất. Không thay graph, taxonomy runtime, quyền, quota hay FSRS.
- Dữ liệu từ tiếng Việt dùng NFC, chữ thường, viết cách nhất quán. Một đơn vị từ/cụm + nghĩa có đúng một `vocab_id`, một `introduced_in_node_id`. Giữ mọi ID đã biết/đã phát hành. Tra cứu catalog và dữ liệu DB được phép trước khi thêm. Đến giai đoạn DB, nếu ID từ hiện có khác, đối chiếu và giữ ID đã phát hành; không tạo ID mới để thay thế hoặc gộp dữ liệu đang sử dụng. Công cụ offline không truy cập DB.
- Đơn vị nhiều âm tiết (ví dụ cà phê) và cụm cố định có chức năng giao tiếp (ví dụ ít đá) có thể là mục học, nhưng không thêm tùy tiện mọi tổ hợp tự do. Số mục tính theo lexical item + sense, không theo âm tiết. Mục homograph phải phân biệt nghĩa bằng sense_key và usage_note; không tự động sinh nghĩa mới từ mọi bản dịch. Từ cũ xuất hiện trong câu/bài khác là tái sử dụng, không có dòng khai sinh mới. Từ trong câu ví dụ chưa xuất hiện catalog chỉ là tiếp nhận ngữ cảnh, không tự thành thẻ.
- Giữ `voc_caphe_suada` từ sample 03; sample tham chiếu nó trong node `node_sg_l1_cafe_intro`. Chọn node đó làm điểm giới thiệu (P008) và tái sử dụng trong node gọi cà phê. Đây là quyết định biên soạn, không xác nhận DB đã có record/owner. Không đổi ID mẫu.
- Lô này đưa `ly`/ `cốc` và `thìa`/ `muỗng` vào các mục học phân biệt hình thức, có liên kết `variant_of` để đối chiếu. Không coi hai cách viết giống hệt nhau với cùng nghĩa là hai mục; nếu là alias chính tả thì ghi usage_note, không tạo ID khác. Liên kết này là metadata biên soạn, không thêm quan hệ DB hoặc đường tạo thẻ riêng.
- Bản dịch EN/JA/KO/ZH là giải thích theo nghĩa cụ thể; từ xưng hô, tiểu từ, món Việt, khác biệt vùng cần chú giải chức năng, không ánh xạ máy móc. Câu ví dụ gốc tiếng Việt tự soạn; toàn bộ bản dịch và giải thích cần người có chuyên môn duyệt. Không áp một chuẩn giọng cho mọi phương ngữ.

## 2. Data dictionary

| Trường CSV | Mục đích / mapping |
|---|---|
| vocab_id | ID duy nhất, ASCII, giữ ổn định; map VocabItem.id khi đã duyệt |
| introduced_in_node_id | Node duy nhất giới thiệu; map introducedInNodeId |
| cefr_level | Cấp của node tại thời điểm giới thiệu, không phải định cấp tuyệt đối cho mọi nghĩa |
| session_plan_id | Mã kế hoạch node_id/Pnnn theo 13b, không phải ID persisted hoặc đường unlock |
| word_vi | Dạng từ/cụm NFC |
| sense_key | Mã nghĩa ASCII ổn định cho chính mục này |
| entry_type | noun, verb, adjective, adverb, particle, pronoun, numeral, determiner, classifier, expression, verb_phrase, adjective_phrase, fixed_phrase, other; loại theo chức năng trong ví dụ |
| meaning_vi | Giải nghĩa tiếng Việt, phân biệt với câu ví dụ |
| meaning_en/ja/ko/zh | Bản giải thích 4 ngôn ngữ; projection sang meaningJson.en/ja/ko/zh khi đã duyệt |
| example_vi | Câu Việt có ngữ cảnh, chứa dạng mục từ; tự soạn |
| tone_pattern | Chuỗi danh tính dấu thanh chính tả theo âm tiết (NGANG/HUYEN/SAC/HOI/NGA/NANG), nối dấu gạch; không phải đường cao độ hay kết quả ASR |
| ipa_segmental | Phiên âm âm đoạn rộng bản nháp, chưa bổ sung cao độ; không dùng thay IPA chuẩn |
| ipa_full | IPA đầy đủ đã kiểm định, để trống khi draft; chỉ dùng làm VocabItem.ipa sau duyệt |
| reference_dialect | Giọng tham chiếu cho phiên âm/âm thanh đích, lô đầu NORTHERN; không nói rằng từ chỉ dùng ở vùng đó |
| ipa_status | DRAFT_UNVERIFIED hoặc VERIFIED |
| audio_url | URL audio chính thức; trống khi chưa có |
| audio_status | MISSING hoặc VERIFIED; VERIFIED đòi URL thật được xác minh |
| review_status | DRAFT_UNREVIEWED hoặc REVIEWED; chỉ REVIEWED sau kiểm chuyên môn tiếng Việt/bản dịch và ví dụ |
| review_reference | Mã hoặc liên kết hồ sơ người duyệt, ngày, ngữ âm và nguồn/giọng/license audio; bắt buộc khi REVIEWED |
| variant_of | ID mục từ form khác dùng để đối chiếu; tùy chọn, không là schema quan hệ DB hoặc trigger FSRS |
| usage_note | Chú giải nghĩa, register, vùng, vai giao tiếp, biến thể, ngoại lệ |

Không biến CSV này trực tiếp thành VocabItem khi chưa đủ `ipa_full`, verified audio, bản dịch và review. Projection `tonePattern` sang convention hiện tại của runtime cần đối chiếu từ schema thật; không âm thầm đổi format đang sử dụng. `meaning_vi`, `example_vi`, `sense_key`, `session_plan_id` và metadata kiểm định là trường biên soạn ngoài persisted schema hiện tại. Không tự ý thêm cột DB.

Phiên âm âm đoạn là dự thảo biên soạn, biểu diễn rộng theo cấu trúc âm tiết và phương án âm vị tham chiếu Hà Nội; không suy diễn tất cả coda, nói tự nhiên, thanh điệu hay biến thể là giống nhau. Tài liệu ngữ âm tham chiếu: James P. Kirby, *Vietnamese (Hanoi Vietnamese)*, Journal of the International Phonetic Association (2011), [bài minh họa](https://www.phonetik.uni-muenchen.de/~jkirby/docs/kirby2011vietnamese.pdf). Bài này là nguồn phương pháp, không chứng minh từng IPA draft trong CSV. Cần đối chiếu từng từ, giọng, người nói, thanh và audio trước VERIFIED. Không chế tác đường cao độ, không tạo URL giả. Không sử dụng âm thanh chưa được phép. Dùng quy trình TTS đã thống nhất trong dự án khi đủ thông tin và kiểm định.

## 3. Tiến độ lô 01

| Node | Cấp | Chỉ tiêu | Đã soạn | Còn lại |
|---|---|---:|---:|---:|
| `node_sg_l1_cafe_intro` | A1 | 68 | 68 | 0 |
| `node_sg_l2_order_coffee` | A1 | 76 | 76 | 0 |
| `node_pre_alphabet_tones` | PRE_A1 | 18 | 18 | 0 |
| `node_pre_spelling_telex` | PRE_A1 | 17 | 17 | 0 |
| **Toàn chương trình** | | **4.535** | **179** | **4.356** |

23 phiên học được phân bổ đúng quota theo 13b; cả 4 node đã đủ số dòng từ mới, nhưng 0 mục đã có review độc lập, 0 IPA đầy đủ VERIFIED, 0 audio VERIFIED. Không đếm đủ quota như đã publish hoặc đã đạt CEFR. Các node còn lại chưa có mục trong catalog; 3 checkpoint giữ 0 mục từ mới.

## 4. Quy trình tiếp tục và kiểm định

1. Chọn node có outcome và chỉ tiêu trong master. Đọc các node đã biên soạn; truy vấn từ/cụm/sense và từ liên quan, đối chiếu DB/reference IDs trước khi phát hành. Tái sử dụng ID đã có.
2. Duyệt danh sách đề xuất theo phiên, ưu tiên độ hữu dụng, độ phủ chủ đề, độ khó và tính tự nhiên. Chia theo nghĩa cụ thể, loại mục, vùng và chức năng; không lấp quota bằng từ hiếm không có lý do sư phạm. Chỉnh đề xuất trước khi gán ID; ID đã phát hành bất biến.
3. Biên soạn nghĩa tiếng Việt + 4 bản dịch + câu ví dụ; kiểm tra bản dịch và tránh diễn giải văn hóa chung chung. Điều kiện học tiên quyết dựa trên CSV graph, không tạo khóa mới.
4. Điền danh tính thanh chính tả, IPA đầy đủ đã đối chiếu với giọng tham chiếu, audio hợp pháp đã xác minh và hồ sơ người duyệt. Duyệt status từng mục; audio và phiên âm chưa xác minh tiếp tục để trống.
5. Chạy validator offline sau mỗi lô; phát hiện duplicate IDs/surface+sense, quan hệ variant vô hiệu, node/cấp/phiên không tồn tại, checkpoint, vượt quota, sai số lượng/nhãn thanh, thiếu bản dịch. Kiểm tra ngôn ngữ có người duyệt không thể thay bằng script.
6. Khi đủ 4.535 mục theo chỉ tiêu, chạy `--complete`; trước publish chạy `--publish-ready`, kiểm tra dữ liệu thật, locale, audio, asset, DB, và FSRS. Không seed draft. Mở rộng thêm node/phiên chỉ sau quyết định curriculum có phiên bản; validator lô này khóa 50 node/4.535 theo phiên bản đã duyệt và cần cập nhật có kiểm soát khi chuẩn thay đổi.

```sh
node Vietslide/Docs/27_validate_vocabulary.mjs
node Vietslide/Docs/27_validate_vocabulary.mjs --complete
node Vietslide/Docs/27_validate_vocabulary.mjs --publish-ready
```

Lệnh đầu kiểm tra lô đang làm, cho phép phần chưa soạn. Hai lệnh cuối **phải fail** trong lô 01. Logic kiểm tra CSV được chạy trong môi trường JavaScript công cụ khi biên soạn (179 dòng, 0 lỗi); wrapper Node local chưa chạy do workspace không khả dụng. Không xác nhận build/runtime/DB.

## 5. Lô tiếp theo

Tiếp tục theo thứ tự prerequisite và release MVP: các node A1 làm quen phố cổ, gọi phở, Hội An, thời gian/hẹn gặp trước khi triển khai giao tiếp A2–B2; kiểm tra quota từng node và không tạo lại các mục như chào, ly, cốc, người bán, số đếm. Khi từ mới không còn hữu dụng đủ quota, ghi nhận để chuyên gia cân đối, không tự thay chỉ tiêu approved.
