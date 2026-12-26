# Easy Việt — Kho từ vựng — giai đoạn từ và IPA

**Ngày:** 2026-12-26. **Trạng thái:** đủ chỉ tiêu hình thức từ/cụm từ và IPA nháp Bắc và Nam; chưa nghiệm thu ngôn ngữ, chưa seed, chưa publish. Dừng toàn bộ tạo audio; không mở lại trong giai đoạn này. Chương trình 50 node, 4.535 mục từ mới theo CSV 07 đã duyệt. Kho thực tế tại [27_vocabulary_catalog.csv](27_vocabulary_catalog.csv). Không tạo hàng giữ chỗ để đạt số lượng.

## 1. Nguồn sự thật và ranh giới

- `07_Master_Curriculum_Nodes_A1_to_C2.csv` quyết định node, cấp, chỉ tiêu mục từ mới; `04_MVP_Content_and_Asset_Matrix.csv` quyết định chỉ tiêu phiên; `13b_curriculum_syllabus_full.md` quyết định phân bổ từ mới từng phiên. Kho này là nguồn dữ liệu **biên soạn** cho từ/cụm và nghĩa; số học là số dẫn xuất. Không thay graph, taxonomy runtime, quyền, quota hay FSRS.
- Dữ liệu từ tiếng Việt dùng NFC, viết cách nhất quán, giữ chữ hoa tên riêng; đối chiếu trùng không phân biệt hoa thường. Một đơn vị từ/cụm có đúng một `vocab_id`, một `introduced_in_node_id`. Giữ mọi ID đã biết/đã phát hành. Tra cứu catalog và dữ liệu DB được phép trước khi thêm. Đến giai đoạn DB, nếu ID từ hiện có khác, đối chiếu và giữ ID đã phát hành; không tạo ID mới để thay thế hoặc gộp dữ liệu đang sử dụng. Công cụ offline không truy cập DB.
- Đơn vị nhiều âm tiết (ví dụ cà phê) và cụm cố định có chức năng giao tiếp (ví dụ ít đá) có thể là mục học, nhưng không thêm tùy tiện mọi tổ hợp tự do. Trong giai đoạn này số mục tính theo hình thức từ/cụm duy nhất, không theo âm tiết; nghĩa mới chưa được biên soạn không được suy diễn từ `pending`. Mục homograph phải phân biệt nghĩa bằng sense_key và usage_note; không tự động sinh nghĩa mới từ mọi bản dịch. Từ cũ xuất hiện trong câu/bài khác là tái sử dụng, không có dòng khai sinh mới. Từ trong câu ví dụ chưa xuất hiện catalog chỉ là tiếp nhận ngữ cảnh, không tự thành thẻ.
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
| sense_key | Mã nghĩa ASCII ổn định cho mục đã biên soạn nghĩa; `pending` là trạng thái chưa biên soạn nghĩa (không phải một nghĩa thật) |
| entry_type | noun, verb, adjective, adverb, particle, pronoun, numeral, determiner, classifier, expression, verb_phrase, adjective_phrase, fixed_phrase, other; loại theo chức năng trong ví dụ |
| meaning_vi | Giải nghĩa tiếng Việt, phân biệt với câu ví dụ |
| meaning_en/ja/ko/zh | Bản giải thích 4 ngôn ngữ; projection sang meaningJson.en/ja/ko/zh khi đã duyệt |
| example_vi | Câu Việt có ngữ cảnh, chứa dạng mục từ; tự soạn |
| tone_pattern | Chuỗi danh tính dấu thanh chính tả theo âm tiết (NGANG/HUYEN/SAC/HOI/NGA/NANG), nối dấu gạch; không phải đường cao độ hay kết quả ASR |
| ipa_segmental | Phiên âm âm đoạn rộng bản nháp, chưa bổ sung cao độ; không dùng thay IPA chuẩn |
| ipa_tonal_draft | IPA rộng gồm âm đoạn và ký hiệu thanh theo âm tiết; chưa kiểm định, không dùng làm IPA đã nghiệm thu |
| ipa_southern_segmental | IPA âm đoạn rộng giọng Nam, tham chiếu Sài Gòn/TP.HCM, bản nháp |
| ipa_southern_tonal_draft | IPA âm đoạn và ký hiệu thanh giọng Nam theo từng âm tiết, bản nháp |
| ipa_southern_full | IPA giọng Nam đã kiểm định, để trống khi draft |
| ipa_southern_status | DRAFT_UNVERIFIED hoặc VERIFIED, độc lập với ipa_status của giọng Bắc |
| ipa_full | IPA đầy đủ đã kiểm định, để trống khi draft; chỉ dùng làm VocabItem.ipa sau duyệt |
| reference_dialect | Giọng tham chiếu cho phiên âm/âm thanh đích, giữ NORTHERN cho các trường IPA cũ; các trường ipa_southern_* luôn tham chiếu SOUTHERN; không nói rằng từ chỉ dùng ở vùng đó |
| ipa_status | DRAFT_UNVERIFIED hoặc VERIFIED |
| audio_url | URL audio chính thức; trống khi chưa có |
| audio_status | `DEFERRED` cho toàn bộ 4.535 mục giai đoạn này; URL trống. `MISSING`/`VERIFIED` dành cho quy trình sau khi được cho phép mở lại; VERIFIED đòi URL thật được xác minh |
| review_status | DRAFT_UNREVIEWED hoặc REVIEWED; chỉ REVIEWED sau kiểm chuyên môn tiếng Việt/bản dịch và ví dụ |
| review_reference | Mã hoặc liên kết hồ sơ người duyệt, ngày, ngữ âm và nguồn/giọng/license audio; bắt buộc khi REVIEWED |
| variant_of | ID mục từ form khác dùng để đối chiếu; tùy chọn, không là schema quan hệ DB hoặc trigger FSRS |
| usage_note | Chú giải nghĩa, register, vùng, vai giao tiếp, biến thể, ngoại lệ |

Không biến CSV này trực tiếp thành VocabItem khi chưa đủ `ipa_full`, verified audio, bản dịch và review. Projection `tonePattern` sang convention hiện tại của runtime cần đối chiếu từ schema thật; không âm thầm đổi format đang sử dụng. `meaning_vi`, `example_vi`, `sense_key`, `session_plan_id` và metadata kiểm định là trường biên soạn ngoài persisted schema hiện tại. Không tự ý thêm cột DB.

Phiên âm âm đoạn là dự thảo biên soạn, biểu diễn rộng theo cấu trúc âm tiết và phương án âm vị tham chiếu Hà Nội; không suy diễn tất cả coda, nói tự nhiên, thanh điệu hay biến thể là giống nhau. Tài liệu ngữ âm tham chiếu: James P. Kirby, *Vietnamese (Hanoi Vietnamese)*, Journal of the International Phonetic Association (2011), [bài minh họa](https://www.phonetik.uni-muenchen.de/~jkirby/docs/kirby2011vietnamese.pdf). Bài này là nguồn phương pháp, không chứng minh từng IPA draft trong CSV. Cần đối chiếu từng từ, giọng, người nói, thanh và audio trước VERIFIED. Ký hiệu thanh quy ước trong IPA nháp: ngang ˧, huyền ˧˩, sắc ˧˥, hỏi ˨˩˦, ngã ˧ˀ˥, nặng ˨˩ʔ; âm tiết kết thúc tắc dùng sắc ˦˥ hoặc nặng ˨˩. Đây là biểu diễn âm vị rộng, không phải số đo cao độ hay phiên âm hẹp. Từ có gạch nối được tách theo âm tiết. Không tạo đường cao độ, audio hoặc URL giả. Audio được hoãn theo yêu cầu; không gọi TTS hay thay đổi tài sản âm thanh hiện có.

## IPA miền Nam — quy ước biên soạn

- Tham chiếu cách phát âm Sài Gòn/TP.HCM, không đại diện mọi biến thể miền Nam. Các trường IPA cũ (Bắc) và `tone_pattern` chính tả giữ nguyên; không đổi ID, nghĩa, phiên hoặc quota.
- Ký hiệu rộng, quy tắc nhất quán từ chính tả: d/gi/v dùng /j/ (biến thể lựa chọn), r dùng /ɣ/, tr /ʈ/, s /ʂ/, ch /c/, qu /w/. Âm cuối n/t sau nhóm nguyên âm trung tâm và sau thường chuyển về ŋ/k; nh/ch về n/t với biến đổi nguyên âm; một số vần có âm cuối kép môi–ngạc mềm. Chi tiết quy tắc nằm trong hàm `southern` của validator. Đây là lựa chọn mô hình biên soạn, không khẳng định mọi người nói đều dùng các âm này.
- Thanh ngã/hỏi có cùng ký hiệu ˦˨˦, nhưng dấu chính tả vẫn phân biệt. Quy ước gần đúng: ngang ˧˧, huyền ˨˩, sắc ˧˥, nặng ˨˩˨; ở âm tiết tắc cuối sắc ˦˥ và nặng ˨˩. Không coi đây là số đo F0 hay phiên âm hẹp.
- Tài liệu tham chiếu phương pháp: [Phạm & McLeod (2016), *Consonants, vowels and tones across Vietnamese dialects*](https://pubmed.ncbi.nlm.nih.gov/27172848/); [*Stress and phrasal prominence in tone languages: The case of Southern Vietnamese*](https://www.cambridge.org/core/journals/journal-of-the-international-phonetic-association/article/stress-and-phrasal-prominence-in-tone-languages-the-case-of-southern-vietnamese/13F3BF93FCA2C9BD365B2AC012C35B7D); [*The Vietnamese Language*, mục đặc điểm âm vị miền Nam](https://thanhvietcao.github.io/others/files/Vietnamese_LOTW_2025.pdf); [bảng vần Sài Gòn, tổng quan](https://en.wikipedia.org/wiki/Vietnamese_phonology#Table_of_Saigon_finals). Các nguồn mô tả hệ thống, không xác nhận từng mục từ.
- Đủ 4.535 mục giọng Nam; mọi mục có IPA âm đoạn, bản có thanh và nhãn chưa kiểm định. Không tạo audio; review độc lập vẫn bắt buộc, đặc biệt tên riêng, từ mượn và biến thể vùng. Validator kiểm tra tính đầy đủ và nhất quán của quy tắc, không thay thế thẩm định ngôn ngữ. `--publish-ready` yêu cầu cả hai IPA đã được kiểm định, không phải điều kiện merge tài liệu biên soạn vào main.

## 3. Tiến độ giai đoạn từ và IPA

| Cấp | Chỉ tiêu | Từ/cụm + IPA nháp | Còn lại |
|---|---:|---:|---:|
| PRE_A1 | 35 | 35 | 0 |
| A1 | 500 | 500 | 0 |
| A2 | 650 | 650 | 0 |
| B1 | 800 | 800 | 0 |
| B2 | 850 | 850 | 0 |
| C1 | 875 | 875 | 0 |
| C2 | 825 | 825 | 0 |
| **Tổng** | **4.535** | **4.535** | **0** |

- 47 node dạy từ đạt chỉ tiêu; 3 checkpoint có 0 mục mới. 573 phiên có từ mới, 3 phiên không có từ mới; toàn bộ 576 phiên theo 13b đạt hạn mức từ.
- 179 mục cũ giữ ID, nội dung nghĩa/bản dịch/ví dụ và IPA âm đoạn; bổ sung IPA có thanh dạng nháp Bắc và Nam. 4.356 mục mới chỉ có hình thức từ/cụm, IPA âm đoạn và IPA có thanh Bắc và Nam, nhãn thanh, node, cấp và phiên; không điền bản dịch, nghĩa, câu ví dụ hoặc loại từ giả.
- Toàn bộ 4.535 mục: IPA Bắc/Nam `DRAFT_UNVERIFIED`, audio `DEFERRED`, review `DRAFT_UNREVIEWED`; 0 IPA Bắc/Nam đã kiểm định, 0 audio được tạo, 0 mục nghiệm thu. Đủ quota không đồng nghĩa đủ chất lượng ngôn ngữ hoặc sẵn sàng học/publish.

## 4. Quy trình và kiểm định

1. Thêm hoặc sửa hình thức từ/cụm theo outcome, quota của node/phiên; đối chiếu catalog trước khi sinh ID. Từ cũ tái sử dụng, không khai sinh lần nữa. Giữ ID đã phát hành; không thay graph hoặc quota tự động.
2. Kiểm tra chọn từ theo chủ đề, nghĩa tiềm năng, độ khó, tần suất và tính tự nhiên; phân biệt dạng vùng, văn phong, từ đơn/ghép/cụm cố định. Danh sách hiện là bản biên soạn cần chuyên gia rà soát; phân bổ phiên theo quota không chứng minh đã phù hợp tuyệt đối với nội dung từng phiên.
3. Kiểm định IPA từng mục, giọng tham chiếu và ngoại lệ; đối chiếu với chuyên gia. Không tự gán `VERIFIED` và không điền `ipa_full` cho bản nháp. Không làm audio trong giai đoạn này.
4. Nghĩa, loại từ, bốn bản dịch và ví dụ chỉ làm ở giai đoạn được phê duyệt tiếp theo; tách sense theo nghĩa và giữ liên kết variant hợp lệ. Không biến `pending` thành nghĩa giả. Audio tiếp tục hoãn cho tới khi người quản lý dự án chỉ đạo mở lại.
5. Chạy validator offline; kiểm tra trùng ID, trùng hình thức/ý nghĩa, node/cấp/phiên, checkpoint, quota, danh tính thanh, số âm tiết IPA, ký hiệu thanh, trạng thái và URL audio. `--complete` chỉ kiểm tra đầy đủ định lượng; `--publish-ready` vẫn đòi tất cả nghĩa, IPA, audio và review đã nghiệm thu. Không seed bản nháp.
6. Mở rộng bằng phiên bản curriculum được phê duyệt; cập nhật các nguồn định lượng và validator có kiểm soát trước khi thêm node, không tạo lại mục cũ.

```sh
node Vietslide/Docs/27_validate_vocabulary.mjs
node Vietslide/Docs/27_validate_vocabulary.mjs --complete
node Vietslide/Docs/27_validate_vocabulary.mjs --publish-ready
```

Kết quả kiểm tra logic JS trên nội dung CSV với cả hai giọng: `--complete` đạt (4.535 mục, 0 lỗi); `--publish-ready` không đạt đúng dự kiến. Chưa chạy wrapper Node local do workspace không khả dụng; không xác nhận runtime/DB.
