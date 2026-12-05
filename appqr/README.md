# Kho App QR – nhomtoan.com/appQR

Thư mục này là **nguồn app** của trang <https://nhomtoan.com/appQR>. Website (plugin App QR ≥ 1.3.0) tự đọc `index.json`
mỗi giờ và kéo app mới / app có phiên bản mới về. Không cần ai tải lên tay.

```
appqr/
  index.json              ← website đọc file này (tạo bằng: python3 _tools/build.py index)
  IDEAS.md                ← sổ ý tưởng: mọi app đã làm + ý tưởng đã loại (CHỐNG TRÙNG LẶP)
  _tools/                 ← build.py (setup/check/apk/index), gen.py, sign.py
  <slug>/meta.json        ← thông tin app
  <slug>/app.html         ← toàn bộ app trong MỘT file HTML
  <slug>/icon.png         ← 512×512 PNG
  <slug>/app.apk          ← vỏ Android (tạo bằng build.py apk <slug>)
```

## Quy tắc một app

**slug**: chữ thường không dấu, số, gạch ngang, 2–40 ký tự, không trùng app có sẵn (xem `index.json`, `IDEAS.md`, và các app plugin riêng `radio`, `chai-thu`, `the-nho`, `chia-tien` – không có thư mục ở đây).

**meta.json**
```json
{"name":"Tên ngắn ≤24 ký tự","tag":"Một dòng mô tả","file":"Ten-Khong-Dau","ver":"1.0.0","cat":"hoc-tap|tien-ich|giai-tri|ket-noi",
 "color":"#màu chính","bg":"#màu nền nhạt","order":100,
 "desc":"2–3 câu: app làm gì, cho ai.","feat":["3–4 điểm nổi bật ngắn"]}
```

**app.html** – một file, tự chạy, giao diện tiếng Việt, ưu tiên điện thoại (rộng 360–430px), ≤ 120 KB.
- Biến website tự thay khi phát hành: `{{API}}` (…/wp-json/aq/v1/), `{{HOME}}`, `{{ASSETS}}` (thư mục chứa icon.png của app), `{{SELF}}` (…/a/<slug>/), `{{V}}`, `{{HUB}}` (…/appQR).
- Trong `<head>` nên có: `<link rel="manifest" href="{{SELF}}manifest.json">`, `<link rel="icon" href="{{ASSETS}}icon.png">`.
- **Bắt buộc** có đúng một chỗ quảng cáo `<!--AQ_AD-->` ở vị trí không che nội dung (thường là cuối trang, trong một khung tĩnh ngoài vùng JS vẽ lại). Website chèn mã quảng cáo vào đó.
- Chỉ được nạp font Google Fonts. **Không** nạp script ngoài, không eval, không theo dõi người dùng, không thu thập thông tin cá nhân, không đăng nhập.
- Dữ liệu lưu `localStorage` với tiền tố riêng của app (vd `slug_`). Bọc trong try/catch.
- Cần chia sẻ dữ liệu giữa người dùng (bộ thẻ, nhóm…)? Dùng kho chung:
  - `POST {{API}}doc` body `{"app":"<slug>","data":{...}}` → `{ok,id,key,ver}` (id 7 ký tự để đọc, key để sửa)
  - `GET {{API}}doc/<id>` → `{ok,app,data,ver}`
  - `POST {{API}}doc/<id>` body `{"key":"…","ver":N,"data":{...}}` → `{ok,ver}` hoặc 409 `{conflict:true,data,ver}` (gộp rồi gửi lại)
  - Dữ liệu ≤ 300 KB/tài liệu. Link chia sẻ dạng `{{SELF}}#…` đặt id/key trong dấu `#`.
- Cầu nối Android (chỉ có khi chạy trong APK, luôn kiểm tra `window.NTApp` trước): `NTApp.speakLang(text,'vi-VN'|'en-US')`, `NTApp.speak(text)`, `NTApp.hasVi()`, `NTApp.isSpeaking()`, `NTApp.stop()`, `NTApp.share(text)`, `NTApp.openUrl(url)`. Trên trình duyệt dùng `speechSynthesis`, `navigator.share`, clipboard.
- **Game (cat giai-tri) BẮT BUỘC có phòng chơi cùng bạn bè** (thầy chốt 05/12): `python3 _tools/aqroom.py <slug>` chèn khối dùng chung, rồi gọi `AQRoom.init({app,title,color,unit,lower,fmt,start(seed),menu})` trước lệnh mở menu; nút menu có chữ "Chơi cùng bạn bè" → `AQRoom.open()`; ván phòng dùng nội dung sinh từ `AQRoom.seed()` (giống nhau cho mọi người), không ghi kỷ lục/thử thách ngày; hết ván gọi `AQRoom.report(diem)`; thoát giữa ván gọi `AQRoom.cancel()`. Kiểm bằng `python3 _tools/test_room.py <slug> [--patch x.json] [--play "js"]` → phải ĐẠT. Mẫu: cau-ca-ao-lang.
- Nút/link "← Thêm app" về `{{HUB}}` là tùy chọn, nên có ở góc nhỏ.

**An toàn – KHÔNG làm** (website công khai, có trẻ em dùng, Nghị định 147/2024 về mạng xã hội):
- Không có chỗ người lạ đăng nội dung công khai, chat, bình luận, kết bạn (chia sẻ bằng mã/link riêng thì được).
- Không cờ bạc/cá cược, không nội dung người lớn, bạo lực, không thuốc/liều dùng, không lời khuyên đầu tư/chẩn đoán y tế, không giả mạo thương hiệu, không dùng nhân vật/hình ảnh có bản quyền.
- Số liệu "sự thật" (giá, luật, lịch thi…) dễ lỗi thời → tránh, hoặc để người dùng tự nhập.

## Quy trình phát hành (tác vụ tự động làm theo)
```bash
cd appqr
python3 _tools/build.py setup
python3 _tools/build.py check <slug>      # phải ✅, xem ảnh /tmp/appqr-<slug>.png
python3 _tools/build.py apk <slug>
python3 _tools/build.py index
# thêm dòng vào IDEAS.md, rồi git add/commit/push
```
Sửa app đã có: tăng `ver` trong meta.json (website chỉ kéo lại khi ver đổi). Vỏ APK không cần làm lại khi chỉ sửa app.html.
