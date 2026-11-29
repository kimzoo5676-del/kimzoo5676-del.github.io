"""볼트의 마스터 포트폴리오 HTML 두 판(CE 터미널 · SW IntelliJ)을 사이트 페이지(infra.html · backend.html)로 옮긴다.

PDF와 같은 HTML을 그대로 쓰고, 이미지 경로만 사이트 안(assets/ce · assets/sw)으로 바꾼다.
글꼴은 PDF용 로컬 TTF 대신 웹 글꼴(Pretendard · JetBrains Mono)을 불러온다.
사용: python3 tools/build_site.py   (볼트 경로는 VAULT 환경 변수로 바꿀 수 있다)
"""
import os, re, shutil, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.environ.get('VAULT', os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/my-vault/04_지원'))
CE = os.path.join(VAULT, '마스터 포트폴리오 CE')
SW = os.path.join(VAULT, '마스터 포트폴리오 SW')

FONTS = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">'
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&display=swap">')

VIEW_CSS = r'''
/* ── 사이트 보기: PDF 쪽의 바깥 여백은 잘라내고, 창(.win)을 둥근 카드 그대로 화면 폭에 맞춘다. 쪽 사이는 G만큼 띄운다 ── */
html{background:#e6e8ec;scroll-behavior:smooth;scroll-snap-type:y proximity;scroll-padding-top:68px}
body{margin:0;background:#e6e8ec}
.sv-bar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:14px;height:52px;padding:0 20px;background:rgba(255,255,255,.94);
  backdrop-filter:saturate(1.4) blur(8px);border-bottom:1px solid #d9dce2;font-family:Pretendard,sans-serif}
.sv-bar a{color:#1e1f22;text-decoration:none}
.sv-bar .me{font-weight:800;font-size:15px;letter-spacing:-.01em;margin-right:auto}
.sv-sw{display:flex;border:1px solid #c9ced8;border-radius:8px;overflow:hidden}
.sv-sw a{font:600 12.5px/1 "JetBrains Mono",monospace;padding:9px 14px;color:#4a4d55}
.sv-sw a.on{background:#1e1f22;color:#fff}
.sv-pdf{font:600 13px/1 Pretendard,sans-serif;padding:9px 14px;border:1px solid #c9ced8;border-radius:8px;background:#fff}
.sv-pages{display:flex;flex-direction:column;gap:16px;padding:16px 16px 48px}
.sv-slot{position:relative;width:100%;height:720px;flex:none;overflow:hidden;scroll-snap-align:start;box-shadow:0 2px 14px rgba(20,24,33,.12)}
.sv-slot>section.page{position:absolute;left:0;top:0;transform-origin:0 0;background:transparent!important}
.sv-slot .tab{cursor:pointer}
@media print{.sv-bar{display:none}.sv-pages{padding:0;gap:0}.sv-slot{width:auto;height:auto;overflow:visible;box-shadow:none;border-radius:0!important}.sv-slot>section.page{position:static;transform:none!important}}
'''

VIEW_JS = r'''
<script>
(function(){
  const slots=[...document.querySelectorAll('.sv-slot')];
  // 쪽마다 창의 위치 · 크기(변형 전 값)를 재 둔다
  const box=slots.map(el=>{const w=el.querySelector('.win')||el.firstElementChild;
    const r=parseFloat(getComputedStyle(w).borderTopLeftRadius)||0;
    return w===el.firstElementChild?{x:0,y:0,w:w.offsetWidth,h:w.offsetHeight,r:r}:{x:w.offsetLeft,y:w.offsetTop,w:w.offsetWidth,h:w.offsetHeight,r:r};});
  function fit(){
    const vw=document.documentElement.clientWidth-32;  /* 양옆 16px */
    slots.forEach((el,i)=>{const b=box[i],s=vw/b.w;
      el.style.height=(b.h*s)+'px';el.style.borderRadius=(b.r*s)+'px';
      el.firstElementChild.style.transform='scale('+s+') translate('+(-b.x)+'px,'+(-b.y)+'px)';});
  }
  addEventListener('resize',fit);fit();
  // 탭(목차) 누르면 그 장의 첫 쪽으로
  const first={};
  slots.forEach(el=>{const on=el.querySelector('.tab.on');if(on){const k=on.textContent.trim();if(!(k in first))first[k]=el;}});
  document.querySelectorAll('.sv-slot .tab').forEach(t=>t.addEventListener('click',()=>{
    const el=first[t.textContent.trim()];if(el)window.scrollTo({top:el.getBoundingClientRect().top+scrollY-68,behavior:'smooth'});
  }));
})();
</script>
'''


def bar(active, pdf, pdf_label):
    sw = ''.join('<a href="%s.html"%s>%s</a>' % (k, ' class="on"' if k == active else '', v) for k, v in (('infra', 'INFRA'), ('backend', 'BACKEND')))
    return ('<header class="sv-bar"><a class="me" href="index.html">김주우</a><nav class="sv-sw">%s</nav>'
            '<a class="sv-pdf" href="%s" download>%s</a></header>') % (sw, pdf, pdf_label)


def copy_refs(text, src_root, prefix_map):
    """text 안의 src="..." · href="..."(SVG <image>) 중 prefix_map 앞부분으로 시작하는 파일을 사이트로 복사하고 경로를 바꾼다"""
    def rep(m):
        attr, p = m.group(1), html.unescape(m.group(2))
        for old, new in prefix_map:
            if p.startswith(old):
                rel = p[len(old):]
                src = os.path.normpath(os.path.join(src_root, old, rel))
                dst = os.path.join(ROOT, new, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if os.path.exists(src):
                    shutil.copy2(src, dst)
                else:
                    print('  없는 파일:', src)
                return '%s="%s%s"' % (attr, new, rel)
        return m.group(0)
    return re.sub(r'\b(src|href)="([^"]+)"', rep, text)


def convert(src_html, src_root, prefix_map, active, title, pdf, pdf_label, out):
    s = open(src_html, encoding='utf-8').read()
    s = re.sub(r'@font-face\{[^}]*\}\s*', '', s)            # PDF용 로컬 TTF 제거
    s = copy_refs(s, src_root, prefix_map)
    head_end = s.index('</head>')
    s = s[:head_end] + FONTS + '<style>' + VIEW_CSS + '</style>' + s[head_end:]
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(<section class="page[^"]*"[^>]*>.*?</section>)', r'<div class="sv-slot">\1</div>', s, flags=re.S)
    body = s.index('<body')
    body_end = s.index('>', body) + 1
    s = s[:body_end] + bar(active, pdf, pdf_label) + '<main class="sv-pages">' + s[body_end:]
    s = s.replace('</body>', '</main>' + VIEW_JS + '</body>')
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(s)
    print('→', out, s.count('class="sv-slot"'), '쪽')


if __name__ == '__main__':
    for d in ('assets/ce', 'assets/sw'):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    convert(os.path.join(CE, 'ce-terminal.html'), CE, [('assets/', 'assets/ce/')],
            'infra', 'INFRA · 김주우 포트폴리오', 'pdf/kimjoowoo-infra-portfolio.pdf', 'Cloud Engineer PDF', 'infra.html')
    convert(os.path.join(SW, 'sw-intellij.html'), SW, [('../마스터 포트폴리오 CE/assets/', 'assets/ce/'), ('assets/', 'assets/sw/')],
            'backend', 'BACKEND · 김주우 포트폴리오', 'pdf/kimjoowoo-sw-portfolio.pdf', 'Software Engineer PDF', 'backend.html')
