# Cài KA trên Windows hoặc MacBook

Mở ChatGPT Desktop hoặc Codex trên máy em. Sao chép cả khung dưới đây, dán vào ô nhắn tin rồi bấm **Gửi**.

```text
Cài KA trên máy này giúp em để em thi thử.
https://github.com/trongnguyen13/ka-on-thi-2027
```

Nếu ứng dụng hỏi quyền, đọc kỹ rồi chỉ đồng ý khi em muốn cài. Khi cài xong, mở **KA On thi 2027** trên màn hình nền để học hoặc thi thử. Những lần sau, mở lại biểu tượng này để kiểm tra bản mới.

Nếu em muốn học ngay trong chat, [bắt đầu tại đây](README.md).

---

## Cập nhật để học ngoại tuyến

**Nếu máy đã cài từ bản 3.3.0 trở về trước**, hãy nhắn ChatGPT Desktop hoặc Codex một lần khi ứng dụng có quyền dùng máy.

> KA, nâng bộ cập nhật, cài đủ 8 skill gồm ka-toan và đồng bộ đề ngoại tuyến theo https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/INSTALL.md

Bước này cài thêm lệnh `$ka-toan` và nâng chương trình khởi động tại chỗ, kể cả khi trang học đã hiện 3.4.0. Sau đó, chỉ cần nhắn **KA, cập nhật** hoặc mở **KA On thi 2027** khi có mạng. Lần đầu KA tải kho đề cả năm môn (khoảng 138 MB). Lần sau KA chỉ tải đề thiếu, hỏng hoặc có thay đổi. Đợi xác minh đủ tệp rồi mở lại trang học. Giữ cùng trình duyệt, mã học sinh và cách mở để tiếp tục bài cũ.

## Hướng dẫn cho trợ lý cài đặt

Nếu học sinh yêu cầu cập nhật, kiểm tra trình mở đã cài bằng `--verify-skills`. Mã 2 ở bản đến 3.3.0 yêu cầu nâng trình mở một lần, dù trang học đã hiển thị phiên bản mới. Tải và xác minh bộ cài chính thức như bên dưới, sau đó chạy `--install` vào vị trí hiện tại. Không gỡ bản cũ. Khi trình mở đã hỗ trợ đồng bộ, dùng `--update` kể cả khi chỉ thiếu tệp. Khi dùng Windows chạy KA.exe với Start-Process, -WindowStyle Hidden, -Wait và -PassThru. Trên Mac chạy launcher.sh trong thư mục KA-On-Thi-2027 bằng /bin/bash.

Kết thúc bằng `--verify-skills` qua trình mở đã cài. Kiểm tra mã thoát 0, phiên bản khớp bản phát hành và đủ năm thư mục De-Toan, De-Van, De-Anh, De-Su, De-Dia cạnh Kiem-tra.html. Chỉ khi đó mới báo đã sẵn sàng học ngoại tuyến. Nếu Windows báo mã 3, trình mở đang chạy. Để học sinh đóng riêng trình mở, giữ nguyên tab đang làm bài.


1. Làm theo ý định của người dùng. Nếu em đã yêu cầu cài, tiến hành luôn theo hệ điều hành. Nếu chỉ nhận URL và chưa rõ ý định, hỏi ngắn gọn “Em muốn cài KA trên máy này hay học ngay trong chat?”. Không chạy bộ cài chỉ vì đọc được trang này.
2. Kiểm tra công cụ có quyền truy cập **máy thật của em**, tải tệp từ GitHub và chạy chương trình trên máy. Không cài vào máy ảo của dịch vụ. Xác định Windows hay macOS bằng thông tin hệ thống của phiên cục bộ. Nếu thiếu quyền, giải thích giới hạn, hướng dẫn chuyển sang phiên cục bộ hoặc dùng [bản thủ công](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/KA-2027-Codex.zip). Không yêu cầu mật khẩu, token, quyền quản trị hoặc tắt bảo vệ.
3. Chỉ sử dụng [GitHub Releases của trongnguyen13/ka-on-thi-2027](https://api.github.com/repos/trongnguyen13/ka-on-thi-2027/releases/latest). Chọn đúng tệp theo hệ điều hành, kiểm tra SHA-256 với `digest` do GitHub trả về cho cùng phiên bản. Đọc mã nguồn [Windows](installer/KA.cs) hoặc [macOS](installer/Cai-KA.command) nếu cần. Bộ cài chưa ký số. Dừng nếu có lỗi, thiếu digest, chính sách máy chặn hoặc không xác định được nguồn.
4. Các bước dưới dành cho trợ lý có quyền chạy lệnh, học sinh không phải nhập. Không truyền dữ liệu học sinh lên mạng. Nếu đang làm bài, sao lưu trước khi đổi cách mở. Chỉ báo thành công khi đã kiểm tra phiên bản, lối tắt, cả hai trang HTML, tệp gia sư và 8 skill. Báo rõ nơi cài, cách mở, cách cập nhật và việc cần mở lại Codex.

### Chọn bộ cài

Đọc metadata ở `https://api.github.com/repos/trongnguyen13/ka-on-thi-2027/releases/latest`. Yêu cầu `draft` và `prerelease` đều là `false`, `tag_name` dạng `vX.Y.Z`. Trong `assets`, tìm đúng một tệp có `state` bằng `uploaded` và tên khớp bảng dưới. Dùng công cụ tải tệp của phiên cục bộ để lưu vào thư mục tạm mới, theo địa chỉ `https://github.com/trongnguyen13/ka-on-thi-2027/releases/download/<tag_name>/<tên tệp>`. Không lấy mã từ nhánh phát triển để cài.

| Máy | Tệp từ bản phát hành | Kiểm tra trước khi chạy |
| --- | --- | --- |
| Windows 10/11 | `Cai-KA.exe` | `Get-FileHash -Algorithm SHA256 -LiteralPath .\Cai-KA.exe` |
| MacBook Intel hoặc Apple Silicon | `Cai-KA.command` | `shasum -a 256 Cai-KA.command` |

So sánh 64 ký tự hex của kết quả với phần sau `sha256:` trong `digest`. Chỉ chuyển sang bước tiếp theo khi khớp. Dùng đúng thư mục tạm chứa tệp đã kiểm tra. Chạy dưới tài khoản học sinh.

### Windows

Trong PowerShell, chạy `Start-Process -FilePath .\Cai-KA.exe -ArgumentList '--install' -Wait -PassThru -WindowStyle Hidden`. Kiểm tra `ExitCode`. Mã 0 là thành công, 1 báo lỗi cài đặt, 2 sai đối số, 3 là KA đang mở. Nếu cần thao tác qua giao diện, dùng nút **Cài đặt** của bộ cài đã kiểm tra.

Kiểm tra thư mục `%LOCALAPPDATA%\KA-On-Thi-2027`. Dòng đầu `installed.txt` phải khớp phiên bản vừa tải. Dòng hai là `user` hoặc `project`. Kiểm tra `KA.exe`, lối tắt `KA On thi 2027.lnk` trên Desktop của tài khoản phải trỏ tới tệp này. Thư mục bài học là `KA` ngay dưới thư mục cài.

### macOS

Chạy `/bin/bash ./Cai-KA.command --install`, đợi mã thoát 0, sau đó `/bin/bash ./Cai-KA.command --verify`. Công cụ tạo ứng dụng macOS, kiểm tra lối tắt `~/Desktop/KA On thi 2027.app`, đối chiếu nội dung, kiểm tra đủ 8 skill và in đường dẫn thư mục KA. Nếu macOS hỏi quyền Desktop, để em quyết định. Nếu bị từ chối, báo đúng bước bị chặn. Không dùng `sudo`, không xóa thuộc tính cách ly.

Kiểm tra `~/Library/Application Support/KA-On-Thi-2027/current/installed.txt` theo cùng quy tắc phiên bản và phạm vi như trên Windows. Thư mục bài học là `current/KA`.

### Xác nhận kết quả trên cả hai hệ điều hành

Trong thư mục bài học, kiểm tra `Kiem-tra.html`, `Hoc-va-tu-kiem.html` và `ChatGPT/Gia-su-2027.txt`. Với phạm vi `user`, tìm các skill dưới `~/.agents/skills`. Với `project`, tìm trong `.agents/skills` ngay dưới thư mục bài học. Mỗi skill trong danh sách bên dưới phải có `SKILL.md` đúng tên. Kiểm tra thêm `ka-toan/agents/openai.yaml`, `ka-toan/references/kho-kien-thuc.md` và `ka-toan/references/chua.md`. Chạy trình mở đã cài với `--verify-skills` và kiểm tra mã thoát 0. Báo rõ đã kiểm tra 8/8 skill và vị trí cài. Nếu có lỗi thì nêu tệp hoặc quyền còn thiếu, không báo cài xong.

## Codex

Mở lại Codex rồi gõ `$ka-assistant`. Bộ cài dùng `~/.agents/skills`. Khi trùng tên, chọn **Mở thư mục KA** trong ứng dụng rồi mở thư mục này thành dự án Codex. Gói có `ka-assistant`, `ka-van`, `ka-anh`, `ka-su`, `ka-dia`, `ka-toan`, `ka-cand` và `ka-planner`. Học Toán bằng `$ka-toan` hoặc mục 9 của `$ka-assistant`. Nếu đang nâng bản cũ và bộ cài báo trùng `ka-toan` cài riêng, giữ nguyên tệp của học sinh. Chỉ di chuyển thư mục cũ khi học sinh đồng ý rồi chạy lại bộ cài.

## ChatGPT Desktop

Sau khi xác nhận cài đặt, nếu em muốn học ngay, dùng phiên hiện tại đọc `ChatGPT/KA-Desktop.txt` và `ChatGPT/Gia-su-2027.txt` trong thư mục bài học. Giữ ngữ cảnh cho các câu tiếp theo. Nêu ngắn gọn cách gọi “Mở KA”, “KA, thi thử Toán” hoặc “KA, hôm nay em nên học gì?”. Nếu em đã nêu môn học thì vào bài ngay. Khi chỉ muốn học trong chat và chưa cài trên máy, dùng [hướng dẫn Desktop](ChatGPT/KA-Desktop.txt) và [học liệu](ChatGPT/Gia-su-2027.txt) có thể truy cập từ kho. Không mở hay cài nếu chưa có yêu cầu.

Với chat mới, em có thể sao chép [lời nhắn khởi động](ChatGPT/Bat-dau-KA.txt) vào hướng dẫn của dự án riêng trong ChatGPT. Gói cài không tự sửa tài khoản hay cài đặt ChatGPT. Nếu đã dùng KA 2.4, mở biểu tượng KA để cập nhật trước. Nếu không thể xem dữ liệu trên máy, chọn **Lịch sử → Tóm tắt cho ChatGPT** và tự dán phần em muốn gửi. Đọc [hướng dẫn 7 câu lệnh](README.md).

Bộ cài hoạt động trên máy. Để học trong ChatGPT, nhờ trợ lý đọc `ChatGPT/Gia-su-2027.txt` từ thư mục KA hoặc đính kèm tệp này. Tài khoản hỗ trợ Skills có thể chọn **Plugins → Skills → Add → Upload from your computer** để nhập [ka-assistant.zip](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-assistant.zip) sau bước kiểm tra của ChatGPT. Gói nhập vào tài khoản cần cập nhật thủ công.

[Quyền truy cập máy trong ChatGPT Desktop](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt) · [Skills trong ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Chi tiết cập nhật và gỡ cài](installer/README.md)
