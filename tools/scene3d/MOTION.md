# Giai đoạn 3 · Lần đầu gặp cô Lan

> Tài liệu lưu cho giai đoạn 3. Trình phát hiện tại dùng [giai đoạn 4](PERFORMANCE.md).

![Alex chào cô Lan](../../assets/reference/cafe-v1/phase3/poster.webp)

[Blender 4.4](../../assets/reference/cafe-v1/cafe-motion.blend) · [Chào hỏi](../../assets/reference/cafe-v1/phase3/hello.mp4) · [Mời cà phê](../../assets/reference/cafe-v1/phase3/offer.mp4) · [Quyết định kỹ thuật](../../docs/adr/ADR-009-cafe-motion-trial.md)

## Chỉnh chuyển động

Trong Blender, mở cảnh **Café** và nhấn Space để xem. Đổi sang **Edit • co_lan** hoặc **Edit • alex** để chỉnh từng bộ xương trong Pose Mode. Bật Overlays nếu cần xem xương. Các cảnh cùng tham chiếu một collection cho mỗi nhân vật. Thay đổi trong cảnh chỉnh sửa sẽ hiện ở cảnh chính. Lưu bản riêng nếu chỉnh bằng tay vì quy trình tự động dựng lại từ mã nguồn.

| Khung hình | Diễn xuất | Tệp trên web |
| --- | --- | --- |
| 1–72 | Alex chào trước, cô Lan đáp lại. Hai người chớp mắt, gật đầu và thay đổi khẩu hình. | hello.mp4 · 3 giây |
| 73–132 | Cô Lan đưa ly về phía Alex rồi thu tay. Alex gật đầu. | offer.mp4 · 2,5 giây |

Mỗi bộ xương có 13 xương. Các bộ phận gắn cứng theo xương để giữ hình khối của mô hình thu nhỏ. Mắt và miệng dùng keyframe riêng. Khẩu hình mô phỏng nhịp nói, chưa đồng bộ âm vị. Cô Lan cầm ly sẵn từ đầu. Ly dùng lại hình học của mẫu cà phê sữa đá trong [cảnh quán](CAFE.md), bỏ đế lót và gắn vào Hand.R. Vai và cẳng tay xoay bù nhau để ly giữ thẳng. Chưa có động tác lấy ly trên bàn hay chuyển ly sang tay Alex.

## Dựng lại

Dùng [môi trường studio](README.md) và FFmpeg 7.1.5 có libx264 trên máy dựng. Tại thư mục gốc, chạy trong tiến trình Python riêng với thư mục đích mới.

```sh
.venv/bin/python -m unittest discover -s tools/scene3d
.venv/bin/python tools/scene3d/motion.py build/cafe-motion
```

Công cụ kiểm tra bài FREE và thứ tự người nói. Cycles dựng quán một lần rồi dựng hai người trên nền trong suốt với cùng camera trực giao. Ảnh ghép được mã hóa H.264 YUV420p, 720 × 432, 24 hình/giây, không có âm thanh. Tệp cafe.mp4 chứa toàn bộ 132 khung. Các ảnh actors-12, actors-50 và actors-98 dùng để kiểm tra riêng nhân vật.

Sau khi duyệt, cập nhật cafe-motion.blend trong assets/reference/cafe-v1 và ba tệp poster.webp, hello.mp4, offer.mp4 trong assets/reference/cafe-v1/phase3. Trình phát chỉ xuất hiện khi máy chủ trả về node_sg_l1_cafe_intro, FREE, P001-S01, IntroSceneSlide. Hai nút điều khiển một video. Người học có thể bỏ qua cả hai. Chuyển thẻ trình duyệt sẽ tạm dừng. Khi lỗi phát, ảnh tĩnh, lời thoại và nút Continue vẫn dùng được.

## Thử trên web

Dùng thiết lập workspace của [ứng dụng web](../../apps/web/README.md). Chạy bản build tại loopback rồi mở terminal thứ hai để chạy kiểm thử. Đặt EV_UI_TOOLS tới thư mục có playwright-core 1.57.0 và CHROMIUM tới chương trình Chromium. Có thể đặt EV_SHOTS tới thư mục ảnh kiểm thử.

```sh
pnpm --filter @easy-viet/web typecheck
pnpm --filter @easy-viet/web build
pnpm --filter @easy-viet/web exec next start --hostname 127.0.0.1 -p 3128
# Terminal 2
node apps/web/tests/cafe-motion.mjs
```

Bài thử dùng trình phát thật và tệp media thật trên máy cục bộ. Playwright chặn API bằng dữ liệu mẫu trong trình duyệt. Không kết nối cơ sở dữ liệu. Kết quả chỉ áp dụng cho phía trình duyệt, chưa đánh giá xác thực, dịch vụ học tập, mạng di động hay thiết bị thật.

### Kết quả một lần chạy

Chromium 156.0.8078.79 chạy headless trên Linux với GPU tắt và viewport 390 × 844. Mỗi clip chạy ba lượt xen kẽ. Đo từ khi gọi click tới callback đầu của requestVideoFrameCallback. Đọc số khung từ getVideoPlaybackQuality khi nhận ended.

| Tệp | Dung lượng (byte) | Khung đầu từng lượt (ms) | Khung bị bỏ qua / tổng |
| --- | ---: | --- | ---: |
| poster.webp | 34.266 | Chỉ tải ảnh khi mở bước đầu | — |
| hello.mp4 | 186.683 | 43, 26, 41 | 0 / 216 |
| offer.mp4 | 172.321 | 37, 35, 47 | 0 / 180 |

Ở lần chạy này, không có yêu cầu MP4 trước khi bấm. Thử riêng lỗi tải tại 320 × 568, bàn phím và đổi clip khi đang phát tại 1280 × 900, cùng chế độ tối và giảm chuyển động. Hai nút media không gửi đáp án. Sau Continue, trình phát được gỡ ở bước hai. Tốc độ 24 hình/giây của video không đo tốc độ vẽ giao diện.
