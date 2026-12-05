#!/usr/bin/env python3
"""Chèn/cập nhật khối phòng chơi chung (aqroom.js) vào app.html: python3 _tools/aqroom.py <slug>..."""
import sys,os,re
T=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(T)
js=open(os.path.join(T,'aqroom.js'),encoding='utf-8').read().strip()
block='<script id="aqroom">\n'+js+'\n</script>\n'
for slug in sys.argv[1:]:
    f=os.path.join(ROOT,slug,'app.html');h=open(f,encoding='utf-8').read()
    if '<script id="aqroom">' in h:
        h=re.sub(r'<script id="aqroom">.*?</script>\n',lambda m:block,h,flags=re.S)
    else:
        i=h.find('<script>',h.find('<body'))
        if i<0: print('không thấy <script> trong body:',slug);continue
        h=h[:i]+block+h[i:]
    open(f,'w',encoding='utf-8').write(h);print('ok',slug)
