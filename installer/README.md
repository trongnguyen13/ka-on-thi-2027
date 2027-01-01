# Cài KA cho học sinh

Từ 3.4.0, Windows và macOS dùng KA-2027-Codex.zip có đủ 8 skill, bao gồm ka-toan. Gói ngoại tuyến cũng có đủ 8 skill. Riêng KA-2027.zip giữ 7 skill để trình mở cũ tiếp tục nhận học liệu. Chạy bộ cài mới một lần để nâng trình mở và dùng --verify-skills để xác minh cả skill lẫn kho đề.

## Windows

**[Tải bộ cài Windows mới nhất](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/Cai-KA.exe)** · [Xem bản phát hành](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest)

1. Dùng Windows 10 hoặc 11 với .NET Framework 4.8. Tải tệp ở trên, mở và nhấn **Cài đặt**. Không cần quyền quản trị, Git hay Python. Ứng dụng không cài Codex thay em.
2. Mở **KA On thi 2027** trên màn hình nền. Chọn **Ôn theo bài** hoặc **Làm đề kiểm tra**. Nếu không có lối tắt, nhấn Windows + R và nhập `%LOCALAPPDATA%\KA-On-Thi-2027\KA.exe`.
3. Nếu dùng Codex, mở lại ứng dụng và gõ `$ka-assistant`. Nếu KA thông báo có tên trùng, nhấn **Mở thư mục KA** rồi chọn chính thư mục đó làm dự án trong Codex. Nếu có hai bản cùng tên, chọn skill thuộc dự án KA.
4. Muốn dùng ChatGPT, bấm **Mở thư mục KA** rồi mở `ChatGPT\Gia-su-2027.txt`. Chức năng **Lưu qua Python** cần Python 3.10 trở lên.

Bộ cài chưa được ký số. Hãy dùng liên kết của đúng kho `trongnguyen13/ka-on-thi-2027`. So sánh kết quả lệnh PowerShell dưới đây trong thư mục tải xuống với dòng Cai-KA.exe trong SHA256SUMS.txt của **cùng bản**. Nếu khác, dừng cài. Khi máy trường không cho chạy EXE, dùng KA-2027-Codex.zip để học thủ công.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\Cai-KA.exe
```

[Nhờ ChatGPT Desktop hoặc Codex cài đặt](../INSTALL.md). Đối số --install chỉ dùng khi người sử dụng đã yêu cầu cài qua trợ lý. Chế độ này cài bản được nhúng, tải đề và kiểm tra tệp mà không mở giao diện. Dùng --update để nâng cấp hoặc sửa tệp đề và --verify-papers để xác minh tại chỗ. Mã thoát 0 là thành công, 1 là lỗi tệp hoặc cài đặt, 2 là đối số không hợp lệ, 3 là KA đang mở.

## MacBook · Intel và Apple Silicon

Dùng [hướng dẫn cho ChatGPT Desktop hoặc Codex](../INSTALL.md) để cài qua liên kết kho. Bản Mac dùng công cụ sẵn có của macOS, không cần cài Git, Python hoặc trình quản lý gói. Bộ cài chưa được ký bằng Developer ID. Không bỏ qua cảnh báo bảo mật. Nếu máy trường chặn, dùng bản ZIP thủ công.

- Bộ cài `Cai-KA.command` tạo ứng dụng **KA On thi 2027** trong `~/Library/Application Support/KA-On-Thi-2027` và liên kết trên Desktop. Nếu không thấy biểu tượng, trong Finder nhấn ⇧⌘G rồi dán đường dẫn thư mục trên. Mở ứng dụng, chọn **Ôn theo bài**, **Làm đề kiểm tra** hoặc **Mở thư mục KA**.
- Mỗi lần mở, ứng dụng kiểm tra bản ổn định và tự cập nhật nếu có bản mới. Khi không kết nối được GitHub, vẫn có thể chọn bài. Các tệp học nằm trong `current/KA`. Đây cũng là thư mục cần mở trong Codex nếu máy có skill trùng tên.
- Bộ cài kiểm tra SHA-256, tên tệp, dung lượng, cấu trúc và đủ tám skill trước khi thay bản. KA so sánh với bản đang dùng, dừng khi thấy tệp đã sửa hoặc thêm và hoàn tác nếu gặp lỗi ghi. Không đặt tệp cá nhân trong thư mục do KA quản lý. Nếu ứng dụng báo còn thư mục `.busy` sau sự cố mất điện, giữ nguyên các bản sao trong `.work.*` và kiểm tra lại trước khi cài tiếp.
- Để gỡ, sao lưu bài thi trước. Xem dòng thứ hai của `current/installed.txt`. Chỉ với `user`, kiểm tra và bỏ đúng 8 thư mục KA đã cài trong `~/.agents/skills`. Với `project`, giữ nguyên các skill bên ngoài KA. Bỏ liên kết trên Desktop và thư mục cài riêng trên Mac. Không xóa dữ liệu trình duyệt hoặc `~/KA-2027/Bai-kiem-tra`.

## Cập nhật và dữ liệu

- KA kiểm tra bản **Latest** trên GitHub Releases khi mở lối tắt trên cả hai hệ điều hành. Trên Windows, KA còn kiểm tra khi chạy bộ cài và khi bấm **Kiểm tra cập nhật**. Mở trực tiếp Codex, HTML hoặc Mo-KA.cmd sẽ không kích hoạt kiểm tra. Không cài tác vụ nền. Trình khởi động tự giữ nguyên, nếu sau này chính bộ cài thay đổi, xem ghi chú phát hành.
- Trên Windows, gói học và tệp trạng thái ở `%LOCALAPPDATA%\KA-On-Thi-2027`. Các skill được cài ở `%USERPROFILE%\.agents\skills\ka-*`. Khi có thư mục cùng tên từ trước trong .agents hoặc .codex, KA cài riêng cả 8 skill vào `KA\.agents\skills` trong gói. [Hướng dẫn vị trí skill Codex](https://developers.openai.com/codex/skills/).
- Giữ bài tự soạn và tệp bổ sung ngoài các thư mục cài đặt. Nếu một tệp do KA quản lý bị sửa, KA giữ nguyên và báo đường dẫn. Hãy lưu riêng thay đổi, đối chiếu với bản đã cài, sau đó khôi phục tệp về đúng bản gốc trước khi cập nhật lại.
- KA tải gói KA-2027-Codex.zip của phiên bản cao hơn, kiểm tra SHA-256 do GitHub trả về, tên tệp và cấu trúc trước khi cài. Không đổi phiên bản khi mất mạng hoặc gói lỗi. Khi có lỗi ghi trong quá trình cập nhật, KA thử trả lại các tệp đã thay. Không tắt máy khi đang cập nhật. Mở lại Codex và trang học sau khi cập nhật.
- Việc kiểm tra phiên bản chỉ liên hệ GitHub để đọc thông tin phát hành và tải gói. Lịch sử không đi kèm. Chế độ Python lưu ở `%USERPROFILE%\KA-2027\Bai-kiem-tra`. Chế độ ngoại tuyến lưu theo trình duyệt. Nếu chuyển từ bản ZIP, đổi cách mở hoặc đổi máy, **Sao lưu tất cả lượt của em** ở bản cũ rồi **Nhập bản sao** ở bản mới.
- Để gỡ, đóng KA, sao lưu bài làm, bỏ lối tắt và thư mục cài đặt. Chỉ khi KA đã cài cho tài khoản cá nhân, kiểm tra rồi bỏ đúng tám thư mục do KA cài trong `~/.agents/skills`. Không xóa thư mục chứa các skill khác hoặc dữ liệu học sinh.

## Dành cho người phát hành

Trước mỗi đợt phát hành, đối chiếu [nguồn theo môn](../ChatGPT/Cap-nhat.txt) và các văn bản thay thế của đúng năm. Xem lại các thông báo mới trước khi ra đề. Kiểm tra riêng số liệu, phạm vi vùng, tên bài và mẫu thi. Với thay đổi nội dung, cập nhật cả bài, câu luyện, đáp án, ngân hàng đề và hai bản hướng dẫn Cap-nhat.txt và cap-nhat.md. Giữ mã cũ trong lịch sử. Chỉ đổi mốc rà soát sau khi đối chiếu nguồn. Đặt ngày nhắc lại trong hai tệp HTML sau khoảng 30 ngày.

Cập nhật nhãn phiên bản trong hai trang HTML cùng với mã phát hành. Bài kiểm tra tự động so khớp nhãn và hai tệp hướng dẫn. Phát hành bản sửa phần mềm không tự gia hạn ngày kiểm chứng kiến thức.

Trên Windows có Git, GitHub CLI đã đăng nhập tài khoản được phép phát hành và .NET Framework 4.8, hãy cập nhật nội dung, kiểm tra rồi commit và push lên nhánh main. Trong thư mục kho, chạy một lệnh với số phiên bản **mới cao hơn**.

```powershell
.\installer\publish.cmd v1.1.1
```

Lệnh trên **công khai bản phát hành ngay** cho học sinh. Script kiểm tra thư mục làm việc và commit trên main, đóng gói tệp từ HEAD, biên dịch bộ cài, thử cài trong thư mục tạm và tạo GitHub Release mới. Mẫu ghi chú nằm ở [RELEASE.md](RELEASE.md). Hãy sửa trước khi commit nếu cần mô tả thay đổi. Các commit thường, bản nháp và bản thử nghiệm không kích hoạt cập nhật.

Để chỉ biên dịch và kiểm tra tại máy, chạy lần lượt hai lệnh sau. Không cần phát hành trong bước này.

```powershell
.\installer\build.cmd v1.1.1
.\installer\test.cmd
```

Sau khi phát hành, dùng `.\installer\test.cmd live` trên đúng bản vừa biên dịch để mô phỏng máy cài phiên bản cũ tải về và xác minh gói thật. Các tệp trong `output` không cần commit. Giữ nguyên tên tài sản `Cai-KA.command`, `Cai-KA.exe` và `KA-2027-Codex.zip`. Nếu có lỗi học liệu, phát hành bản sửa với số cao hơn. Bản đã cài không tự hạ cấp.


## Kiểm tra phòng thi Toán THPT

Với môi trường phát triển có Python, Playwright và Edge, chạy `python -B installer/test_math.py` từ gốc dự án. Bài thử dùng thư mục tạm và trình duyệt riêng. Kiểm tra 19 chủ đề, tính giờ, điểm thành phần, tải lại bài dở, lịch sử, bản sao, chế độ ngoại tuyến và lưu qua KA.py. Học sinh không cần cài công cụ kiểm thử.


## Kiểm thử macOS

Trên macOS, chạy `/bin/bash installer/test_mac.sh` ở gốc dự án. Thử trong thư mục cá nhân tạm, mô phỏng bản phát hành, dựng ứng dụng và lối tắt thật, kiểm tra cài lại, cập nhật, giữ nguyên khi lỗi và không hạ cấp. GitHub Actions chạy trên cả Apple Silicon và Intel. Khi phát hành, kiểm tra thêm bộ cài công khai khớp mã nguồn và cài từ GitHub trong tài khoản tạm.

## Kiểm tra ChatGPT Desktop

`python -B installer/test_math.py` kiểm tra thêm các mã mở phòng THPT (TM, TV, TA, TS, TD), từng phần Bộ Công an (CV, CA, CS, CD), LOG, lời nhắn khởi động, lọc hồ sơ, tóm tắt và truy vấn Python. `KA.py --room TM` mở trang chọn Toán trong chế độ Python. `KA.py --progress` nhận một mã qua đầu vào chuẩn và trả JSON tổng hợp, có thể thêm mã phòng để giới hạn kết quả. Các bài thử không đăng nhập hoặc thay đổi tài khoản ChatGPT.

Khi kiểm tra thủ công trên ChatGPT Desktop, dùng mã giả và cuộc trò chuyện riêng, xác nhận công cụ có quyền dùng máy. Thử các câu trong [hướng dẫn](../ChatGPT/KA-Desktop.txt), kiểm tra phòng thi dừng ở màn hình chọn môn. Từ chối quyền để kiểm tra cách chuyển sang học bằng tệp.

## Kho đề gốc năm môn

Từ 3.3, hai trình mở dùng ChatGPT/De-goc.txt làm danh mục SHA-256. GitHub Actions tự tạo lại sau khi thay kho đề. Kiểm tra bằng `python -I -B installer/paper_index.py`. Lần đầu lấy đề trong KA-2027-Offline.zip. Những lần sau chỉ tải tệp khác mã băm từ commit cố định. Tệp đề do KA quản lý có chỉnh sửa được giữ trong Paper-backups trên Windows hoặc Paper-backup.* trên Mac trước khi sửa. Phiên bản cũ cần chạy bộ cài mới với --install một lần để thay trình mở. Lệnh --verify-papers kiểm tra tệp trên đĩa, không cần mạng.

Bản ZIP nhẹ giữ danh sách tệp cũ. Trang Kiem-tra.html?goc tải từng đề theo mã commit cố định và kiểm tra SHA-256 trước khi đọc. Bản KA-2027-Offline.zip có thêm De-goc.html cùng De-Toan, De-Van, De-Anh, De-Su và De-Dia. Khi đẩy đề lên main, [KA iPad](../pwa/README.md#thêm-hoặc-sửa-đề) tự tạo hai danh mục HTML và chỉ mục trước khi phát hành. Lấy commit đồng bộ của bot về trước khi đóng gói máy tính. Khi làm việc cục bộ, sau khi commit dữ liệu đề có thể chạy `python pwa/catalog.py --write` để tạo lại toàn bộ danh mục.

Trước khi phát hành, chạy `python -B installer/test_originals.py` và `python -B installer/test_subjects.py`. Lệnh publish cũng chạy cả hai. Đối chiếu hai danh mục, các mã câu tạm tách trong held-math.txt và held-subjects.txt, ảnh, lời giải, thời lượng và cách tính điểm. Chạy thêm `python -B installer/test_original_room.py` với Playwright và Chrome để thử lưu, chấm và mở lại bài.

Giữ mã câu trong danh sách chờ cho đến khi giáo viên duyệt chính xác bản đề, đáp án và lời giải được đề xuất. Lưu phiếu duyệt riêng với mã đề, mã câu, phiên bản, căn cứ, ngày và người duyệt. Không đưa thông tin cá nhân lên GitHub. Sau khi duyệt, đồng bộ gói đề, danh mục, danh sách chờ và các kiểm thử. Không phục hồi nguyên gói cũ. Kiểm tra điểm tối đa, lịch sử, số câu và hướng dẫn trước khi xuất bản.
