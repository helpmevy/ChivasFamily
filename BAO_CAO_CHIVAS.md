# Chivas English · Báo cáo bàn giao

Ứng dụng tĩnh cho điện thoại và máy tính. Mã nguồn nằm trong kho helpmevy/ChivasFamily trên nhánh main. Bản mới thay thế cả trang chính lẫn trang con grape. Không cần máy chủ Python khi dùng qua GitHub Pages. Tiến độ học lưu trên máy và có thêm một bản trên Cloudflare.

## Truy cập

1. Tại kho Webapp-English, dùng **Push origin** của GitHub Desktop hoặc chạy `git push origin main`. Không cần tạo website mới. Kiểm tra mục Actions để biết khi nào GitHub Pages triển khai thành công.
2. Mở [Chivas English](https://helpmevy.github.io/ChivasFamily/) hoặc [đường dẫn /grape/ cũ](https://helpmevy.github.io/ChivasFamily/grape/). Dấu hiệu nhận biết bản mới là hình chùm nho tím và giao diện kính màu oải hương.
3. App tự tải bản mới ở nền, rồi đổi sang khi chưa ai chạm vào màn hình hoặc khi app bị ẩn đi. Số phiên bản và nút **Kiểm tra bản mới** nằm trong Cài đặt. Nội dung và giao diện tự cập nhật, riêng biểu tượng ngoài màn hình chính có thể đổi chậm hơn. App cài bằng Chrome trên Android và Fire là gói WebAPK, biểu tượng nằm trong gói. Bản Chrome mới có thể hỏi xác nhận đổi biểu tượng, hãy chọn OK, không chọn Gỡ cài đặt. Chrome 138 trên Fire mặc định không hỏi và giữ biểu tượng cũ. Khi đó bật tạm `chrome://flags/#pwa-update-dialog-for-icon`, bấm Update tại `chrome://webapks`, mở app và chọn OK, rồi đóng app chờ khoảng một phút. Tiến độ nằm trong Chrome, không nằm trong gói. **Trên iPhone, không xóa biểu tượng cũ để thêm lại**: app trên màn hình chính có vùng lưu trữ riêng, xóa đi là mất tiến độ. Đừng xóa dữ liệu trang.
4. Để xem thử trước khi push, mở PowerShell trong thư mục dự án, chạy `python -m http.server 8080 --bind 127.0.0.1` rồi vào [bản xem thử trên máy](http://127.0.0.1:8080/). Dùng Ctrl+C để dừng. Không mở bằng cách nhấp đúp index.html vì ứng dụng đọc JSON qua HTTP.

## Học một unit

- **Từ vựng** — nghe giọng Heart, tự nhớ nghĩa, chạm Xem nghĩa và đánh dấu từ đã nhớ. Thẻ số hiển thị cách viết tiếng Anh. Bấm Luyện viết để nghe rồi gõ lại.
- **Bài đọc** — chọn bài, nghe, tua, đổi tốc độ (0.75×, 1×, 1.25×, 1.5×) hoặc ẩn chữ để nghe trước. Bấm Đọc xong để ghi tiến độ.
- **Kiểm tra** — mỗi lượt có 4 câu nghe chọn đáp án, 4 câu điền từ theo bài đọc và 4 câu nghe viết. Mỗi câu đúng được một điểm. Có thể quay lại trước khi chấm, xem đáp án, điểm từng kỹ năng và làm lại với bộ câu hỏi ngẫu nhiên.
- **Prompt AI** — sau khi học, sao chép prompt của cả unit, dán vào ứng dụng AI và bật voice. Prompt bao gồm toàn bộ từ và bài đọc, hướng dẫn giáo viên AI trò chuyện với người Việt, bắt lỗi và cho thử lại. AI chỉ có thể đánh giá phát âm khi nhận được âm thanh. Chivas English không thu âm hay tự gửi bài cho dịch vụ khác. Tab này không đóng góp vào điểm, ngày học hoặc tiến độ.
- **Tiến độ** — mỗi mục từ đã nhớ, bài đã đọc và lần hoàn thành kiểm tra đầu tiên của unit tính một bước. Điểm từng lần và ngày học lưu trên máy và trên Cloudflare. Số ngày là tổng số ngày học, không phải chuỗi liên tiếp.

## Người học và lưu tiến độ trên mạng

- Mở app là vào học ngay. Tiến độ ghi trên máy trước, vài giây sau gửi một bản lên Cloudflare. Không có mạng vẫn học bình thường, có mạng lại thì app tự gửi bù.
- Khi chỉ có một người học, app không hỏi mật khẩu. Vào **Cài đặt → Thêm người học** thì mỗi người mới cần tên và mật khẩu riêng. Mỗi người có tiến độ riêng, không trộn vào nhau. Người học đầu tiên giữ nguyên tiến độ đang có.
- Muốn học tiếp trên máy khác, đặt tên và mật khẩu trong Cài đặt rồi chọn **Đăng nhập tài khoản đã có** ở máy kia. Hai máy cùng học một tài khoản thì phần học của cả hai được gộp lại.
- Khi máy hỏng mà chưa đặt mật khẩu, mở tệp `Khoi-phuc-tien-do-Chivas.html` trong `Documents\Chivas-English-sao-luu` trên máy tính của gia đình và quét mã trong đó bằng máy mới. Đường dẫn ấy mở được mọi tài khoản, không đưa vào Git và không gửi cho người lạ.
- Kho nằm ở Worker `chivas-english-progress`, mã nguồn trong `cloud/`. Mỗi tài khoản giữ bản mới nhất và 30 bản theo ngày. Kho chỉ nhận yêu cầu từ trang của app. Mật khẩu được băm, sai 10 lần phải đợi 10 phút. Khi sửa mã, chạy `wrangler deploy` trong thư mục đó. Mã bí mật ADMIN đặt bằng `wrangler secret put ADMIN`, đổi mã thì phải làm lại tệp khôi phục.

## Dữ liệu và âm thanh

| Phạm vi | Mục từ | Bài đọc |
| --- | ---: | ---: |
| Unit 1–11, 13, 14 | 656 | 150 |
| Unit 12, 15–20 | 265 | 70 |
| Tổng | 921 | 220 |

Một số từ trùng giữa các unit dùng chung MP3. 1.049 tệp Kokoro af_heart đang dùng, 48 kbps mono, tổng 65,54 MB, khoảng 182 phút. Trình duyệt chỉ tải MP3 được chọn và vài mục kế tiếp, không tải mô hình. App mở được khi không có mạng. Bài, từ và ảnh đã mở một lần thì dùng lại được ngay, phần chưa mở cần Internet. Không dùng video hoặc giọng mặc định của điện thoại.

Từ 25/12/2026, 220 bài đọc được đọc từng câu: nghỉ 0,6 giây sau mỗi câu, 0,9 giây ở cuối mỗi trang sách, nghỉ ngắn ở dấu phẩy, trung bình khoảng 150 từ một phút. Dòng xuống hàng giữa cụm từ vì hết trang in thì đọc liền, dòng thơ trọn ý mới nghỉ. Tệp của cách đọc cũ vẫn để trong thư mục heart để máy đang mở bản cũ không bị mất tiếng, có thể xóa ở lần cập nhật sau.

Cùng ngày đã sửa chữ ở 12 bài. Năm bài bị PDF in lặp dòng, đã đối chiếu lại với sách: Green (U04), The Kitchen và My Lamp (U09), The Zoo (U11), Inside My School (U13). Bảy bài có lỗi chép tự động: Button, Zip, Snap, and Tie! (U12), Making a Garden (U16), The Firefly (U17), Camping in the Snow (U18), The Loveliest Stink và In the City (U19), Helping a Neighbor (U20).

Sau đó đã rà lại toàn bộ 52 bài trước đây chép tự động từ âm thanh ở U12 và U15–U20, dựa trên bộ video và MP3 gốc của GrapeSEED:

- 26 bài ở U12, U18, U19, U20 nay theo đúng phụ đề in trong video chính thức, đã đọc lại bằng nhận dạng chữ để so từng từ. Riêng Thanks! (U12) có chữ in trong hình nên so bằng mắt. Nhãn nguồn là Phụ đề video. Chữ "Those" ở Camping in the Snow và "Something" ở The Loveliest Stink khớp với phụ đề.
- 26 bài còn lại không có video cùng lời: Millie’s Ring Thing và Yesterday, Today, and Tomorrow (U12) cùng 24 bài ở U15, U16, U17. Đã sửa từ sai nghĩa, tách lời thoại, thêm ngoặc kép và viết hoa tên riêng. Chỗ nghi ngờ được đối chiếu bằng bộ nhận dạng giọng nói của Windows trên bản ghi gốc. Nhãn nguồn là Bản chép từ âm thanh, đã rà soát. Vài chữ hoặc dấu câu vẫn có thể khác sách, nhất là câu chuyện dài.
- Các từ sửa theo nghĩa vì bản ghi có nhạc, nghe không chắc: "wash and dry him", "These are some other friends", "Its name is Mac" (U16), "But chew it carefully" (U17), "the hay in Grandfather’s wagon", "Caw, caw!" (U15).
- Are You Happy? (U12) được thêm câu "When are you glad?" còn thiếu.

Bảy unit bổ sung mang nhãn partial. Danh sách từ chưa được xác minh đầy đủ và còn thiếu Basic Reader. Trong 70 bài bổ sung, 26 bài là bản chép từ âm thanh đã rà soát nhưng chưa có sách hay phụ đề để đối chiếu. Các nguồn được ghi trong dữ liệu từng unit. Nghĩa tiếng Việt và tên chủ đề tiếng Anh là phần biên soạn thêm. Việc tạo đủ MP3 không xác nhận từng câu trong bản chép hay cách đọc mọi từ đều chính xác.

## Kiểm thử

- Đã đối chiếu chỉ mục nội dung, nghĩa của từng thẻ, hai manifest, số phiên bản và toàn bộ đường dẫn âm thanh bằng `python -B -X utf8 tools/check_app.py`. Đã giải mã và đo cả 220 bài đọc mới: quãng nghỉ sau từng câu, tốc độ, độ to. Sau lần rà chữ, 54 bài được đọc lại và đo lại: 47 bài đổi chữ hoặc dấu câu, 7 bài cũ bị nghỉ sai sau "Mr.", "Mrs.".
- Câu hỏi "Điền từ theo bài đọc" nay cắt câu đúng ở lời thoại và tên có "Mr.", "Mrs.". Đã chạy hết thẻ từ, bài đọc, luyện tập và bài kiểm tra của 20 unit trên bản sao tiến độ 24/12/2026: không lỗi, không mất tiến độ.
- Đã thử bằng Edge trên Windows với cửa sổ mô phỏng điện thoại và máy tính. Kiểm tra mở 20 unit, tạo đề, copy toàn bộ prompt, giữ câu trả lời sau khi tải lại, chấm 11/12, làm lại, tìm kiếm, phát giọng ở Unit 1 và Unit 20. Ngày 24/12/2026 đã thử thêm trên Fire HD 10 thật qua cáp USB: bố cục màn hình ngang, bài kiểm tra, âm thanh và tốc độ cuộn. Chưa thử trên iPhone hay điện thoại Android thật.
- Ngày 25/12/2026 đã thử bằng Edge với cửa sổ cỡ Fire và điện thoại: mở hết 921 thẻ, 220 bài đọc và 720 câu luyện tập, kiểm tra; nâng cấp từ bản cũ với bản lưu tiến độ ngày 24/12 và so từng chữ; thêm người học, đổi mật khẩu; hai máy cùng học khi mất mạng; mở app không có mạng; cập nhật khi bản mới lên dở dang. Bản này chưa thử trực tiếp trên máy Fire.

## Bảo trì

- Chỉnh giao diện tại `ui/app.js`, `ui/style.css`. Phần người học và lưu trên mạng ở `ui/sync.js`, phần mở app không cần mạng ở `sw.js`. Sau mỗi thay đổi trong ui, index.html, pictures, heart/index.json hoặc Extracted, chạy `python -B tools/build.py`. Lệnh này gói bài học vào `ui/data.json`, chép index.html sang grape và đóng số phiên bản mới. Nếu bỏ qua, các máy không nhận được bản mới. Hook tự chạy bước này khi commit.
- Tiến độ nằm trong localStorage, khóa `chivasEnglish1`, và gắn với địa chỉ trang. Người học thêm vào dùng khóa `chivasEnglish1.` kèm mã riêng, danh sách người học ở `chivasEnglishUsers`. Không đổi khóa, địa chỉ GitHub Pages, hay `id`, `start_url`, `scope` trong manifest.
- Hiệu ứng kính vẽ bằng gradient. Chỉ thanh trên cùng và thanh điều hướng của điện thoại dùng `backdrop-filter`, để cuộn mượt trên Fire. Không thêm blur vào thẻ hoặc danh sách.
- Biểu tượng là `ui/grape-*.png`, ảnh trang chủ là `ui/grape-hero.webp`, hình 20 unit là `ui/units.webp`. Khi thay biểu tượng, đặt tên tệp mới để thiết bị tải lại. Các tệp `chivas-*.png`, `meadow.webp`, `topics.webp` thuộc bản cũ và không còn được dùng.
- Dữ liệu chính là `Extracted/Uxx/data.json` cho 20 unit hiện tại. Bổ sung nghĩa trong `ui/meanings.json` và cập nhật Markdown nếu sửa dữ liệu. Giữ thứ tự cũ khi có thể vì tiến độ đang lưu theo vị trí. Nếu thêm unit thứ 21, cập nhật danh sách chủ đề, hình minh họa và số unit trong `heart.py`, `build.py`, `check_app.py`.
- Riêng tại repo trên máy hiện tại, hook `.git/hooks/pre-commit` chạy khi commit có thay đổi của app. Nếu có data.json, hook gọi `tools/heart.py --staged` để tạo MP3 còn thiếu và thêm vào commit. Sau đó hook gọi `tools/build.py` để đóng số phiên bản. Hook dừng lại nếu còn thay đổi của app chưa được chọn vào commit. Hook cần Python và bộ giọng trong `%LOCALAPPDATA%\ChivasEnglish\voice`. Nếu công cụ commit bỏ qua Git hooks, tự chạy hai lệnh trên và thêm heart, ui/data.json, index.html, grape/index.html, sw.js vào commit. Hook không được sao chép khi clone repo.
- Trên máy mới, cài kokoro-onnx 0.6.1 và lameenc 1.9.0. Tải kokoro-v1.0.int8.onnx và voices-v1.0.bin từ [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), đặt biến KOKORO_DIR trỏ tới thư mục chứa hai tệp. Chạy tools/heart.py từ gốc dự án. Chỉ cần thực hiện nếu thay đổi nội dung phát âm. Nếu muốn đổi cách đọc bài, sửa `SPEED`, `REST`, `PAGE`, `HOLD` và tăng `STYLE` trong heart.py để các máy tải tệp mới.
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
