# Chivas English · Báo cáo bàn giao

Ứng dụng tĩnh cho điện thoại và máy tính. Mã nguồn nằm trong kho helpmevy/ChivasFamily trên nhánh main. Bản mới thay thế cả trang chính lẫn trang con grape. Không cần máy chủ Python khi dùng qua GitHub Pages.

## Truy cập

1. Tại kho Webapp-English, dùng **Push origin** của GitHub Desktop hoặc chạy `git push origin main`. Không cần tạo website mới. Kiểm tra mục Actions để biết khi nào GitHub Pages triển khai thành công.
2. Mở [Chivas English](https://helpmevy.github.io/ChivasFamily/) hoặc [đường dẫn /grape/ cũ](https://helpmevy.github.io/ChivasFamily/grape/). Dấu hiệu nhận biết bản mới là hình chùm nho tím và giao diện kính màu oải hương.
3. Trên điện thoại, đóng hẳn app rồi mở lại khi bản mới đã lên. Nếu còn thấy bản cũ, tải lại trang trong trình duyệt. Nội dung và giao diện tự cập nhật, riêng biểu tượng ngoài màn hình chính có thể đổi chậm hơn. Trên Android, Chrome tự đổi biểu tượng, có thể mất một vài ngày. **Trên iPhone, không xóa biểu tượng cũ để thêm lại**: app trên màn hình chính có vùng lưu trữ riêng, xóa đi là mất tiến độ. Đừng xóa dữ liệu trang.
4. Để xem thử trước khi push, mở PowerShell trong thư mục dự án, chạy `python -m http.server 8080 --bind 127.0.0.1` rồi vào [bản xem thử trên máy](http://127.0.0.1:8080/). Dùng Ctrl+C để dừng. Không mở bằng cách nhấp đúp index.html vì ứng dụng đọc JSON qua HTTP.

## Học một unit

- **Từ vựng** — nghe giọng Heart, tự nhớ nghĩa, chạm Xem nghĩa và đánh dấu từ đã nhớ. Thẻ số hiển thị cách viết tiếng Anh. Bấm Luyện viết để nghe rồi gõ lại.
- **Bài đọc** — chọn bài, nghe, tua, đổi tốc độ hoặc ẩn chữ để nghe trước. Bấm Đọc xong để ghi tiến độ.
- **Kiểm tra** — mỗi lượt có 4 câu nghe chọn đáp án, 4 câu điền từ theo bài đọc và 4 câu nghe viết. Mỗi câu đúng được một điểm. Có thể quay lại trước khi chấm, xem đáp án, điểm từng kỹ năng và làm lại với bộ câu hỏi ngẫu nhiên.
- **Prompt AI** — sau khi học, sao chép prompt của cả unit, dán vào ứng dụng AI và bật voice. Prompt bao gồm toàn bộ từ và bài đọc, hướng dẫn giáo viên AI trò chuyện với người Việt, bắt lỗi và cho thử lại. AI chỉ có thể đánh giá phát âm khi nhận được âm thanh. Chivas English không thu âm hay tự gửi bài cho dịch vụ khác. Tab này không đóng góp vào điểm, ngày học hoặc tiến độ.
- **Tiến độ** — mỗi mục từ đã nhớ, bài đã đọc và lần hoàn thành kiểm tra đầu tiên của unit tính một bước. Điểm từng lần và ngày học lưu bằng localStorage, không đồng bộ giữa thiết bị. Số ngày là tổng số ngày học, không phải chuỗi liên tiếp.

## Dữ liệu và âm thanh

| Phạm vi | Mục từ | Bài đọc |
| --- | ---: | ---: |
| Unit 1–11, 13, 14 | 656 | 150 |
| Unit 12, 15–20 | 265 | 70 |
| Tổng | 921 | 220 |

Một số từ trùng giữa các unit dùng chung MP3. 1.049 tệp Kokoro af_heart, 48 kbps mono, tổng 52,59 MB, khoảng 146 phút. Trình duyệt chỉ tải MP3 được chọn, không tải mô hình. App cần Internet khi truy cập GitHub Pages. Không dùng video hoặc giọng mặc định của điện thoại.

Bảy unit bổ sung mang nhãn partial. Danh sách từ chưa được xác minh đầy đủ và còn thiếu Basic Reader. Trong 70 bài bổ sung có 52 bản chép âm thanh tự động cần rà soát. Các nguồn được ghi trong dữ liệu từng unit. Nghĩa tiếng Việt và tên chủ đề tiếng Anh là phần biên soạn thêm. Việc tạo đủ MP3 không xác nhận từng câu trong bản chép hay cách đọc mọi từ đều chính xác.

## Kiểm thử

- Đã đối chiếu chỉ mục nội dung, nghĩa của từng thẻ, hai manifest và toàn bộ đường dẫn âm thanh bằng `python -B tools/check_app.py`. Đã giải mã toàn bộ MP3 và so thời lượng với độ dài văn bản.
- Đã thử bằng Edge trên Windows với cửa sổ mô phỏng điện thoại và máy tính. Kiểm tra mở 20 unit, tạo đề, copy toàn bộ prompt, giữ câu trả lời sau khi tải lại, chấm 11/12, làm lại, tìm kiếm, phát giọng ở Unit 1 và Unit 20. Ngày 24/12/2026 đã thử thêm trên Fire HD 10 thật qua cáp USB: bố cục màn hình ngang, bài kiểm tra, âm thanh và tốc độ cuộn. Chưa thử trên iPhone hay điện thoại Android thật.
- Cả hai URL công khai trả HTTP 200 cho bản cũ khi kiểm tra. Bản mới chỉ được triển khai sau khi push. Thời điểm cập nhật phụ thuộc GitHub Pages và bộ nhớ đệm của thiết bị.

## Bảo trì

- Chỉnh giao diện tại `ui/app.js`, `ui/style.css`. Hai tệp `index.html` và `grape/index.html` dùng chung tài nguyên. Giữ hai tệp giống nhau khi sửa trang khởi động.
- Tiến độ nằm trong localStorage, khóa `chivasEnglish1`, và gắn với địa chỉ trang. Không đổi khóa, địa chỉ GitHub Pages, hay `id`, `start_url`, `scope` trong manifest.
- Hiệu ứng kính vẽ bằng gradient. Chỉ thanh trên cùng và thanh điều hướng của điện thoại dùng `backdrop-filter`, để cuộn mượt trên Fire. Không thêm blur vào thẻ hoặc danh sách.
- Biểu tượng là `ui/grape-*.png`, ảnh trang chủ là `ui/grape-hero.webp`, hình 20 unit là `ui/units.webp`. Khi thay biểu tượng, đặt tên tệp mới để thiết bị tải lại. Các tệp `chivas-*.png`, `meadow.webp`, `topics.webp` thuộc bản cũ và không còn được dùng.
- Dữ liệu chính là `Extracted/Uxx/data.json` cho 20 unit hiện tại. Bổ sung nghĩa trong `ui/meanings.json` và cập nhật Markdown nếu sửa dữ liệu. Giữ thứ tự cũ khi có thể vì tiến độ đang lưu theo vị trí. Nếu thêm unit thứ 21, cập nhật danh sách chủ đề, hình minh họa và số unit trong công cụ tạo giọng, kiểm tra và bản hook cục bộ.
- Riêng tại repo trên máy hiện tại, hook `.git/hooks/pre-commit` chạy khi có thay đổi data.json đã stage. Nó đọc dữ liệu được stage, tạo MP3 còn thiếu, thêm MP3 và heart/index.json vào commit. Hook cần Python và bộ giọng trong `%LOCALAPPDATA%\ChivasEnglish\voice`. Nếu công cụ commit bỏ qua Git hooks, chạy `python -B tools/heart.py` và thêm thư mục heart vào commit. Có thể tắt tự động bằng cách đổi tên pre-commit. Hook không được sao chép khi clone repo.
- Trên máy mới, cài kokoro-onnx 0.6.1 và lameenc 1.9.0. Tải kokoro-v1.0.int8.onnx và voices-v1.0.bin từ [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), đặt biến KOKORO_DIR trỏ tới thư mục chứa hai tệp. Chạy tools/heart.py từ gốc dự án. Chỉ cần thực hiện nếu thay đổi nội dung phát âm.
- 13 PDF nguồn trong Teacher Manuals được giữ trên máy và bỏ qua khi thêm Git. Dữ liệu bài học, Markdown và MP3 đưa vào Git sẽ có thể được truy cập khi xuất bản. Kiểm tra quyền chia sẻ tài liệu trước khi push.
- Thiết kế sử dụng phông Nunito và biểu tượng Lucide lưu cục bộ. Giấy phép kèm trong thư mục ui. Minh họa được tạo riêng cho ứng dụng.

[Hướng dẫn nguồn xuất bản của GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Cập nhật học bằng hình ảnh

Tại **Từ vựng**, chọn một trong bốn chế độ.

1. **Thẻ từ** hiển thị ảnh, cách viết và IPA. Chạm loa để nghe giọng Heart. Tự đoán nghĩa trước khi chạm Xem nghĩa. Chọn Đã nhớ hoặc Chưa nhớ để cập nhật tiến độ và sang thẻ tiếp theo.
2. **Nghe chọn ảnh** phát giọng khi chạm Nghe. Chọn một trong bốn hình.
3. **Ảnh chọn từ** yêu cầu chọn một trong bốn từ.
4. **Ảnh viết từ** yêu cầu gõ từ tiếng Anh cho hình đã cho.

Mỗi lượt luyện ảnh có 8 câu và chấm điểm riêng. Có thể xem đáp án, nghe lại và làm lại. Bài kiểm tra unit vẫn có 12 câu, trong đó có 6 câu dùng ảnh ở các lượt mới. Những bài kiểm tra cũ đang làm vẫn giữ đề đã lưu.

Có 839 ảnh WebP, tổng 10,59 MB cho 921 mục từ. 652 ảnh nguồn GrapeSEED được tối ưu và 187 minh họa được tạo bổ sung. Trang chủ không gọi ảnh thẻ. Mở thẻ chỉ tải ảnh hiện tại và tối đa hai ảnh kế tiếp, sau đó dùng bộ nhớ đệm trình duyệt. Các nhóm từ đối chiếu hoặc thẻ có chữ gợi ý được lọc khỏi bộ đề ảnh. Tranh minh họa khái niệm trừu tượng có thể có nhiều cách hiểu. Phiên âm Mỹ được tạo từ CMUdict và bổ sung thủ công, chưa được chuyên gia rà soát từng mục.

Khi thêm từ, cập nhật ui/ipa.json và ui/pictures.json cùng với ui/meanings.json. Đặt ảnh tương ứng trong pictures và thêm mã ảnh vào exclude nếu ảnh lộ đáp án. Chạy python -B -X utf8 tools/check_app.py trước khi phát hành.
