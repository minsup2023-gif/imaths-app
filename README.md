# MV Minsup – kiểu gốc (tranh bóng đổ điện ảnh, cairo + cv2)
Mẫu: MV "Chỗ thủng không tên" (https://youtu.be/c7HxddH_YF8). Thầy chốt 17/12/2026: giữ kiểu này.
- art.py: vẽ các lớp cảnh bằng cairo (bóng đổ, bầu trời, đạo cụ theo lời bài).
- render.py: dựng 1920x1080 30fps, chia 3 đoạn song song, chữ karaoke Lora theo mốc từng chữ, hạt phim + vignette, ghép + mux nhạc.
- lyrics.txt: định dạng "chữ@giây … ~giây_kết_thúc" mỗi dòng 1 câu.
Mỗi bài mới: viết lại bộ cảnh trong art.py/render.py theo hình ảnh trong lời bài (12–18 cảnh), giữ cách dựng.
