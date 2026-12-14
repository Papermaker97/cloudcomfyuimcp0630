import html, pathlib, re
ROOT = pathlib.Path('/home/user/cloudcomfyuimcp0630/characters')
SRC = ROOT / 'ppomo-icm/final-presentation/source'
INO = ROOT / 'ppomo-sensor-mprls/squeeze-amount-ble/ppomo_squeeze_ble_bmp280/ppomo_squeeze_ble_bmp280.ino'
OUT = ROOT / 'ppomo-icm/final-presentation/ppomo-icm-presentation.html'

# Script: (time, title, cue_kr, english lines, code refs)
SCRIPT = [
 ("0:00–0:25", "Intro", "스페이스 누르지 말고 정면 상태로 시작",
  ["Hi, I'm Jinsung. This is Ppomo, a squishy toy I cast in transparent silicone. It wobbles when you shake it, squishes when you squeeze it, and puffs up when you keep squeezing.",
   "My question was: <b>how far can an interactive 3D squish simulation go inside p5.js?</b> p5.js is not a 3D tool, so I didn't build real 3D. The physics is 2D, and the rendering fakes the third dimension."],
  []),
 ("0:25–1:05", "1. Form", "마우스로 뽀모를 드래그해서 천천히 돌리기",
  ["Ppomo was modeled in Blender with metaballs, so its body is really a cluster of spheres. I rebuilt that cluster as 2D circles: head, cheeks, ears, belly, butt and feet.",
   "<i>[drag]</i> When I rotate it, every circle's position, size and front-to-back order changes. The circles melt into each other with a smooth minimum, so they read as one body. There's no GLB file and no image frames. It's all drawn by code."],
  ["168–172 project()", "173–193 parts()", "217 smooth union"]),
 ("1:05–1:35", "2. Material", "돌리던 걸 멈추고 하이라이트 가리키기",
  ["There's no real refraction either. The translucency is painted pixel by pixel: a darker rim, a bright highlight, a soft crescent, and a reflection under the belly. I borrowed that from glass-sphere painting tutorials.",
   "The face plate is opaque cream, so it reads as a separate, solid part."],
  ["223–247 per-pixel shading", "253–287 plate()"]),
 ("1:35–3:20", "3. Two algorithms (core)", "1 누르기 → 스페이스 꾹 → 놓기 → 2 누르기 → V 누르기 → 스페이스 꾹 → 놓기 → 스페이스 여러 번 탭",
  ["The physics mixes three motions: wobble, squash and inflate. I tried two ways to build them.",
   "<i>[press 1]</i> Attempt one is <code>scale()</code>. Squash the whole thing, with sx times sy equal to one so the area stays the same. <i>[hold Space]</i> Watch the eyes: they flatten into ovals too, because the same transform hits the face plate. Silicone and the rigid plate look exactly the same.",
   "<i>[press 2, then V]</i> Attempt two is springs. These 32 dots are <code>p5.Vector</code>s around the outline. Each one has a position, a velocity and its own spring.",
   "Every frame, the target radius is one, plus internal pressure, plus the squeeze, plus a little sway. Hooke's law pulls the point toward that target, and a damping of 0.86 decides how many times it wobbles.",
   "<i>[hold Space, release]</i> Now the body spreads sideways but the eyes stay round. When I let go, it overshoots and settles.",
   "<i>[tap Space several times]</i> Each squeeze adds air, and a longer hold adds more. The pressure follows the air smoothly, so Ppomo keeps growing: first the cheeks, then the belly, then the butt. At 100% you hear a chime. If you stop for three seconds, the air slowly leaks out.",
   "So I chose springs: different parts recover at different speeds, and the wobble keeps going around the rigid plate."],
  ["343–348 scale mode", "17–38 class Spring", "30–34 spring + damping", "39–57 press / release", "53 air per squeeze", "59–69 step()", "61 leak after 3 s", "174 cheeks → belly → butt", "305–318 V guide"]),
 ("3:20–4:15", "4. Final interaction", "C 누르기 → 얼굴 인식될 때까지 기다리기 → 고개 기울이기/돌리기 → 스페이스 꾹",
  ["<i>[press C]</i> With the webcam, ml5 FaceMesh finds my face and puts Ppomo on top of my head. It follows where I am, how I tilt my head, and which way I turn.",
   "<i>[squeeze]</i> And when Ppomo puffs, my cheeks puff too. The sketch pushes the video pixels outward around my cheek points.",
   "At the Winter Show, the input is the real silicone Ppomo. A pressure sensor inside sends hPa over Bluetooth, and anything above 3 hPa counts as a squeeze. Here in the Web Editor I use Space, because the editor's frame blocks Web Bluetooth."],
  ["427–451 cameraFrame()", "366–381 cheek warp", "455–472 BLE feed (3 / 1.5 hPa)", "160 BLE only outside the editor"]),
 ("4:15–4:50", "What didn't work + close", "R 눌러서 리셋하고 마무리",
  ["It isn't perfect. Small creases stay near the feet, the face plate can look detached in profile, and the spring ring only approximates pressure. It doesn't keep 3D volume.",
   "But that was the point: to find where faking 3D in p5.js works and where it breaks. Thank you. Come squeeze Ppomo at the Winter Show!"],
  []),
]

LINEMAP = [
 ("1–4", "헤더 주석: 조작키 (Space, 드래그, 1/2, R, V, C, M, Z)"),
 ("5–13", "전역 변수: N=32 스프링, air / pressure / squeeze, 회전값 yaw·pitch, 화면 크기 W×H"),
 ("17–38", "<b>class Spring</b>: p5.Vector 위치·속도·가속도, 목표 반지름(30), 후크의 법칙(32), 감쇠 0.86(33)"),
 ("39–47", "beginPress: 누르기 시작, 카운트 +1, 스프링에 충격, 효과음 (압력이 클수록 높은 음)"),
 ("48–57", "endPress: 놓을 때 공기 추가 (53: 오래 누를수록 더 많이), 100%면 차임(54)"),
 ("59–69", "step(): 1초에 60번 실행. 3초 쉬면 공기 빠짐(61), pressure가 air를 따라감(62), 찌그러짐 진동(66–67), 스프링 업데이트(68)"),
 ("70–78", "press / resetToy (R 키)"),
 ("79–84", "choose(): Scale ↔ Springs 모드 전환"),
 ("85–99", "소리: 오디오 잠금 해제, tone() 오실레이터"),
 ("100–163", "setup(): UI 넣기, 캔버스, 픽셀 버퍼, 드래그 회전(122–138), 키 입력(143–158), 블루투스 버튼(160–162)"),
 ("166–172", "project(): 3D 좌표(mm)를 회전해서 2D로 투영"),
 ("173–193", "parts(): 몸을 이루는 원들 (머리, 배, 엉덩이, 볼, 귀, 발). 174: 압력에 따라 볼 → 배 → 엉덩이 순서로 부풂"),
 ("196–249", "paintBody(): 스프링 반지름으로 픽셀 변형(200–205), smooth min으로 원 합치기(217), 하이라이트용 높이(220), 픽셀별 셰이딩·반투명 색(223–247)"),
 ("253–287", "plate(): 단단한 크림색 얼굴판, 눈 깜빡임, 볼터치, 입"),
 ("288–304", "shadowAt(): 바닥 그림자 + 발 접촉 그림자"),
 ("305–318", "showRing(): V 키, 32개 스프링 점 표시"),
 ("319–356", "draw(): 물리 고정 스텝(322), 카메라 포즈(323), 크기·위치, Scale 모드의 scale()(343–348), 몸·귀·얼굴판 그리기(350–353)"),
 ("357–362", "updateMeter(): 횟수와 % 게이지"),
 ("365–382", "Cheek: 압력만큼 사용자 볼 픽셀을 바깥으로 부풀림"),
 ("383–426", "ml5 FaceMesh 로드, 카메라 켜기/끄기 (C 키)"),
 ("427–451", "cameraFrame(): 거울 영상, 머리 위치·기울기·돌림 계산(444–448), 부드럽게 따라가기(449)"),
 ("453–473", "feed(): 센서 hPa 받기, 0점 보정(464), 3 hPa 이상 = 누름(465), 1.5 미만 = 놓음(469)"),
 ("474–496", "bluetooth(): Nordic UART로 'Ppomo' 기기 연결"),
 ("498–523", "ears(): 귀를 몸 위에 그리기, 뒤쪽 귀는 흐리게"),
 ("526–580", "PPOMO_CSS: 버튼·게이지 스타일"),
 ("581–601", "PPOMO_UI: 버튼과 게이지 HTML"),
 ("602–606", "visitRange(): 픽셀 반복 도우미"),
]

HILITE = {30, 31, 32, 33, 34, 53, 61, 62, 174, 217, 220, 343, 344, 345, 346, 347, 348, 465, 469}
SECTION_STARTS = {17: "class Spring", 39: "press / release", 59: "step()", 100: "setup()", 168: "project / parts",
                  196: "paintBody()", 253: "plate()", 305: "showRing()", 319: "draw()", 365: "camera + cheeks",
                  453: "sensor (BLE)", 500: "ears()", 526: "CSS / UI"}

def listing(text, hl=set(), marks={}):
    rows = []
    for i, line in enumerate(text.rstrip('\n').split('\n'), 1):
        cls = ' class="hl"' if i in hl else ''
        mark = f'<span class="mark">{marks[i]}</span>' if i in marks else ''
        rows.append(f'<tr{cls}><td class="n">{i}</td><td class="c">{mark}{html.escape(line) or " "}</td></tr>')
    return '<table class="code">' + ''.join(rows) + '</table>'

sk = (SRC / 'sketch.js').read_text()
nlines = sk.count('\n') + (0 if sk.endswith('\n') else 1)

script_html = ''
for t, title, cue, lines, refs in SCRIPT:
    refs_html = ''.join(f'<span class="ref">{r}</span>' for r in refs)
    script_html += f'''<section class="beat"><div class="head"><span class="time">{t}</span><h3>{title}</h3></div>
<div class="cue">시연: {cue}</div>{''.join(f'<p>{l}</p>' for l in lines)}
{f'<div class="refs">sketch.js 줄: {refs_html}</div>' if refs else ''}</section>'''

words = sum(len(re.sub('<[^>]+>', '', l).split()) for _, _, _, ls, _ in SCRIPT for l in ls)

doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>Ppomo ICM final presentation</title>
<style>
@page {{ size: A4; margin: 16mm 14mm 16mm 14mm; }}
body {{ font-family: 'NanumGothic', sans-serif; color:#2b2433; font-size:10.5pt; line-height:1.5; margin:0; }}
h1 {{ font-size:22pt; margin:0 0 4pt; letter-spacing:-.5pt; }}
h2 {{ font-size:14pt; margin:18pt 0 8pt; padding-bottom:4pt; border-bottom:2px solid #e8b7c6; break-after:avoid; }}
h3 {{ font-size:12pt; margin:0; }}
.sub {{ color:#6b5d78; margin:0 0 10pt; }}
.box {{ background:#fbf3f6; border-radius:8px; padding:8pt 11pt; margin:6pt 0; }}
.box ul {{ margin:3pt 0; padding-left:16pt; }}
.beat {{ border-left:3px solid #e8b7c6; padding:2pt 0 2pt 10pt; margin:0 0 11pt; break-inside:avoid; }}
.beat .head {{ display:flex; gap:9pt; align-items:baseline; }}
.time {{ font-family:'NanumGothicCoding',monospace; font-weight:bold; color:#b0506f; font-size:10pt; }}
.beat p {{ margin:4pt 0; font-size:11pt; }}
.cue {{ background:#efe9f8; color:#4f3a78; font-size:9.5pt; padding:3pt 8pt; border-radius:5px; margin:4pt 0; display:inline-block; }}
.refs {{ font-size:8.5pt; color:#6b5d78; margin-top:4pt; }}
.ref {{ display:inline-block; background:#fff; border:1px solid #e3d6e6; border-radius:4px; padding:0 4pt; margin:1pt 3pt 1pt 0; font-family:'NanumGothicCoding',monospace; }}
code {{ font-family:'NanumGothicCoding',monospace; background:#f3edf5; padding:0 3pt; border-radius:3px; }}
table.map {{ border-collapse:collapse; width:100%; font-size:9.5pt; }}
table.map td {{ border-bottom:1px solid #eee3ea; padding:3pt 5pt; vertical-align:top; }}
table.map td:first-child {{ font-family:'NanumGothicCoding',monospace; white-space:nowrap; color:#b0506f; font-weight:bold; width:62pt; }}
table.code {{ border-collapse:collapse; width:100%; font-family:'NanumGothicCoding',monospace; font-size:7.4pt; line-height:1.38; }}
table.code td {{ padding:0 4pt; vertical-align:top; }}
table.code td.n {{ color:#a597ae; text-align:right; width:24pt; border-right:1px solid #e3d6e6; user-select:none; }}
table.code td.c {{ white-space:pre-wrap; word-break:break-all; }}
table.code tr.hl td {{ background:#fde6ee; }}
.mark {{ float:right; font-family:'NanumGothic',sans-serif; font-size:7pt; color:#fff; background:#b0506f; border-radius:3px; padding:0 4pt; margin-left:6pt; }}
.pb {{ break-before:page; }}
.note {{ font-size:9pt; color:#6b5d78; }}
</style></head><body>
<h1>Ppomo · ICM Final</h1>
<p class="sub">3D Squish Simulation in p5.js — 5분 발표 대본 + 코드 (줄 번호)</p>
<div class="box"><b>발표 전 체크</b><ul>
<li>p5 에디터 스케치 <code>JinsungKim/sketches/zzo_aRIQc</code> 열고 ▶ 실행, 화면 한 번 클릭(소리 잠금 해제)</li>
<li>카메라 권한 미리 허용 (C를 한 번 켰다 끄기: FaceMesh 로딩에 시간이 걸림)</li>
<li>시작은 Springs 모드, 0% 상태 (R)</li>
<li>조작키: <b>Space</b> 꾹/탭 = 누르기, <b>드래그</b> = 회전, <b>1</b> Scale, <b>2</b> Springs, <b>V</b> 스프링 점, <b>C</b> 카메라, <b>R</b> 리셋, <b>M</b> 소리</li>
</ul></div>
<p class="note">대본 낭독 분량 약 {words}단어 (보통 속도로 약 3분 40초) + 시연 동작 ≈ 4분 50초. 시간이 모자라면 “2. Material”을 빼면 30초가 줄어요.</p>
<h2>발표 대본</h2>
{script_html}
<h2 class="pb">sketch.js 줄 번호 지도</h2>
<p class="note">p5 웹 에디터의 최신 버전 기준 (2026-12-14에 가져옴), 총 {nlines}줄. 줄 번호는 에디터 왼쪽 숫자와 같아요.</p>
<table class="map">{''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in LINEMAP)}</table>
<h2>index.html · style.css</h2>
<p class="note">p5.js 1.11.3을 CDN에서 불러오고, ml5는 카메라를 켤 때 sketch.js가 따로 불러와요(391–392줄).</p>
<p><b>index.html</b></p>{listing((SRC / 'index.html').read_text())}
<p><b>style.css</b></p>{listing((SRC / 'style.css').read_text())}
<h2 class="pb">sketch.js 전체 ({nlines}줄)</h2>
<p class="note">분홍 줄 = 발표에서 설명하는 핵심 줄. 오른쪽 라벨 = 구역 시작.</p>
{listing(sk, HILITE, SECTION_STARTS)}
<h2 class="pb">부록: 센서 펌웨어 ppomo_squeeze_ble_bmp280.ino (101줄)</h2>
<p class="note">XIAO nRF52840 + BMP280. 1초에 50번 “평소보다 몇 hPa 높은지”를 USB와 블루투스(이름 Ppomo)로 보냄. 웹 에디터 시연에서는 안 쓰이고, 스케치의 feed()(455–472줄)가 이 값을 받아요.</p>
<table class="map">
<tr><td>37–51</td><td>센서 객체, hPa 읽기, 50 Hz 주기(43), 1 hPa 미만 = 안 누름(44), 0점 따라가기 속도(45)</td></tr>
<tr><td>53–71</td><td>setup: 센서 찾기 0x77/0x76(59), 못 찾으면 빨간불 빠르게 깜빡(60–63), 1초 동안 평소 압력 학습(69–71)</td></tr>
<tr><td>73–85</td><td>블루투스: 이름 “Ppomo”, Nordic UART, 계속 광고</td></tr>
<tr><td>88–101</td><td>loop: 읽기 → 평소와의 차이(94) → 0점 보정(95) → 빨간불(96) → USB·블루투스로 전송(98–100)</td></tr>
</table>
{listing(INO.read_text(), {94, 95, 98, 99, 100})}
</body></html>'''
OUT.write_text(doc)
print('words', words, 'lines', nlines)
