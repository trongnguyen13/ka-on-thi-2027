# KA trên iPad

Mở [KA Ôn thi 2027](https://trongnguyen13.github.io/ka-on-thi-2027/) bằng Safari. Chọn **Chia sẻ → Thêm vào Màn hình chính → Thêm**. Bật **Mở dưới dạng ứng dụng web** nếu thấy tùy chọn này.

## Trước khi mất mạng

1. Mở biểu tượng **KA 2027** khi có mạng. Dùng cùng biểu tượng cho những lần sau vì Safari và ứng dụng có thể lưu riêng.
2. Vào **Ngoại tuyến**. Chờ thông báo góc tự học và đề KA tự tạo đã sẵn sàng. Chọn từng môn hoặc tải tất cả. Giữ ứng dụng ở phía trước. Nếu bị ngắt, chọn **Tải tiếp**. Kho v3.4.0 có 516 tệp, khoảng 197 MB trước khi nén, chưa kể dữ liệu ứng dụng và bài làm.
3. Thử bật chế độ máy bay, mở lại ứng dụng rồi chọn **Tất cả đề gốc**. Chọn **Chỉ xem đề đã tải** để lọc. Một số đề có câu chờ duyệt hoặc phần tự luận cần tự đối chiếu.
4. Nhập cùng mã học sinh mỗi lần thi. Đồng hồ vẫn chạy khi rời đề. Vào **Lịch sử** để xem bài đã nộp hoặc làm tiếp. Điểm và mã học sinh chỉ lưu trên thiết bị. Mã học sinh dùng để phân nhóm, không bảo vệ dữ liệu trên máy dùng chung.

**Lưu ý** Ứng dụng có thể mất dữ liệu khi iPad dọn bộ nhớ, khi xóa ứng dụng hoặc xóa dữ liệu trang web. Với đề KA tự tạo, vào **Lịch sử → Đề KA tự tạo → Sao lưu tất cả lượt của em** để có tệp nhập lại. Với đề gốc, chọn **Tải lịch sử** để lưu báo cáo. Báo cáo này không dùng để khôi phục bài làm.

Trong **Học cùng ChatGPT**, chọn gia sư và bài để đọc tài liệu ngay cả khi mất mạng. Khi có mạng, em có thể sao chép lời nhắn kèm bài học để dán vào ChatGPT. Nếu ChatGPT không đọc được liên kết, tải tài liệu gia sư và đính kèm vào cuộc trò chuyện. Bản web không chạy Codex CLI hoặc cài skill trên iPad.

## Nhận cập nhật

Mở trang chủ KA khi có mạng. Nếu chỉ có một cửa sổ KA và không có bài thi hay lượt tải đang chạy, trang chủ tự chuyển sang bản mới. Nếu còn cửa sổ khác, hãy lưu bài rồi đóng các cửa sổ đó. Khi nâng từ bản iPad ban đầu, có thể cần đóng hết KA rồi mở lại một lần. Không xóa biểu tượng hoặc xóa dữ liệu.

Mục **Ngoại tuyến** hiển thị 10 ký tự đầu của mã commit đang dùng. KA tự tải đề mới cho môn đã tải trọn bộ và tải bản sửa của đề từng mở riêng. Bài làm được giữ trên thiết bị. KA không tự chấm lại bài đã nộp khi đáp án thay đổi.

## Phát hành tự động

Mỗi lần đẩy lên `main`, [KA iPad](https://github.com/trongnguyen13/ka-on-thi-2027/actions/workflows/ka-ipad.yml) kiểm tra học liệu, dựng trang và kiểm thử ngoại tuyến trên Chromium và WebKit. Nếu bước dựng hoặc kiểm thử lỗi, GitHub giữ nguyên trang đang hoạt động. Chọn lượt chạy để xem lỗi, sửa trên `main` hoặc dùng **Run workflow** để chạy lại khi cần. GitHub Pages dùng nguồn **GitHub Actions**. Nhánh `gh-pages` lưu bản cũ và không còn là nguồn phát hành.

- Khi sửa gia sư, cập nhật `.agents/skills/ka-*/SKILL.md` và tài liệu Markdown trong `references/`. Hộp **Học cùng ChatGPT** lấy từng bài từ tiêu đề dạng `### T01 · …` trong `kho-kien-thuc.md`. Tệp **Kho ChatGPT** tổng hợp các tệp văn bản trong `ChatGPT/`. Nội dung trang **Góc tự học** và đề tự tạo vẫn lấy từ hai tệp HTML tương ứng.
- Khi thêm hoặc sửa đề gốc, chỉ cần cập nhật tệp đề theo hướng dẫn bên dưới.
- Chỉ thư mục `output/ka-web` được đưa lên Pages. Không cần đẩy thư mục `output`, cài token cá nhân hoặc tạo bản phát hành GitHub Release.

## Thêm hoặc sửa đề

Trên GitHub, mở thư mục môn và sửa tệp hiện có hoặc dùng **Add file → Upload files**. Lưu thay đổi vào `main` hoặc hợp nhất pull request vào `main`. Mỗi tệp dùng cấu trúc KA như các tệp cùng môn, bắt đầu bằng `window.KA_PAPER=`, theo sau là một đối tượng JSON và dấu chấm phẩy. Không đưa mã chạy khác vào tệp.

| Môn | Thư mục | Ví dụ tên tệp | Giá trị id |
|---|---|---|---|
| Toán | De-Toan | M301.js | M301 |
| Ngữ văn | De-Van | V101.js | V101 |
| Tiếng Anh | De-Anh | A201.js | A201 |
| Lịch sử | De-Su | S201.js | S201 |
| Địa lí | De-Dia | D101.js | D101 |

Mã gồm chữ cái của môn và ba chữ số. Toán còn nhận hậu tố B. Dùng mã chưa có cho đề mới. Để sửa đáp án hoặc lời giải, giữ nguyên mã đề và mã câu. Đặt `title` và `minutes` trong tệp để đổi tên và thời lượng. Với đề thiếu tên, KA giữ tên cũ hoặc đặt tên theo môn và mã. Tệp Word, PDF và ảnh rời cần chuyển thành đề KA trước. Quy trình không tự xóa đề cũ hoặc tự kiểm chứng độ chính xác chuyên môn của đáp án.

Sau khi kiểm thử thành công, GitHub Actions tự ghi [danh mục tra cứu](../Danh-muc-de.md), hai danh mục trong HTML, chỉ mục `ChatGPT/De-goc.txt` và danh sách câu chờ duyệt vào `main` nếu có thay đổi. Mã bản web là mã commit chứa đề trước bước ghi tự động. Nếu dùng Git trên máy, lấy commit của bot bằng `git pull --ff-only` khi nhánh cục bộ còn sạch trước lần sửa tiếp theo. Bộ cài máy tính đã phát hành vẫn giữ phiên bản cũ cho đến lần đóng gói tiếp theo.

## Kiểm tra ở máy phát triển

Từ thư mục gốc của kho, dùng Python 3.10 trở lên để dựng trang. Bộ kiểm thử dùng Playwright cho Python với Chromium và WebKit.

```powershell
python -X utf8 pwa/test_catalog.py
python -X utf8 pwa/catalog.py
python -X utf8 pwa/build.py --zip
python -X utf8 pwa/test_web.py
python -X utf8 pwa/test_update.py
```

Đặt biến môi trường `KA_FULL_TEST=yes` nếu muốn thử tạm dừng và tải đủ 516 tệp. Bộ kiểm thử cục bộ tắt máy chủ trước khi mở lại bài. Ảnh kiểm thử nằm trong `output/`. Gói triển khai là `output/KA-iPad.zip`. Chỉ phục vụ nội dung thư mục `output/ka-web/` qua HTTPS hoặc localhost. Không mở HTML trực tiếp từ ứng dụng Tệp.

Sau khi GitHub báo triển khai thành công, có thể thử URL thật.

```powershell
python -X utf8 pwa/test_web.py https://trongnguyen13.github.io/ka-on-thi-2027/
```

Bài làm dùng IndexedDB và tiến độ tự học dùng localStorage, tách riêng với bộ nhớ đệm đề.
