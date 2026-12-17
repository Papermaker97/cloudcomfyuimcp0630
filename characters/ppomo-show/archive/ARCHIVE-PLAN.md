# Ppomo · 윈터쇼 아카이빙 키트

마감: 설치 12/17 · 전시 12/18–19 · 노션 제출 이번 주 일요일(12/20)까지

---

## 1. 촬영 리스트 (전시 중에 이것만 찍으면 됨)

**사진** (폰 세로·가로 둘 다, 밝을 때)
- [ ] 부스 전체: 모니터 + 아이패드 + 간판 PPOMO 글자, 사람 없이 1장, 사람 있을 때 1장
- [ ] 뽀모 실물 클로즈업: 손바닥 위, 얼굴판 정면, 측면 (반투명 느낌 나게 뒤에 빛)
- [ ] 누르는 손 클로즈업 (얼굴 안 나오게)
- [ ] 화면 4단계: 머리 위 뽀모 / FOMO 고르기 / 3-2-1 / 카드+QR (화면만 찍어도 됨)
- [ ] 관람객이 폰으로 QR 찍는 장면
- [ ] 카드 결과물 5~6장 (FOMO 색 다 다르게; 관람객 동의 받은 것만)
- [ ] 스컬 모듈 내부 (XIAO, BMP280, 배터리) — 설치 전에 오늘 찍기

**영상**
- [ ] 15초 세로 (릴스/숏츠): 손 누름 → 화면 뽀모 커짐 → FOMO 고르기 → 카드. 이게 제일 중요
- [ ] 30–60초 가로: 부스 전경 + 한 명이 처음부터 끝까지 하는 장면 (사용법 영상 = 아이패드 `video/howto.mp4`)
- [ ] 관람객 반응 짧은 컷 몇 개 (동의 받고)

**데이터 (매일 밤)**
- [ ] 키오스크에서 S → CSV 저장 (12/18, 12/19 각각)
- [ ] 설문 응답 수 확인
- [ ] Cloudinary 카드 수 확인

동의 문구(말로): "Can I use a photo of you playing for my project documentation?"

---

## 2. SNS 초안 (사진 넣고 숫자만 채우면 됨)

**Instagram (@ppomoisreal)**
> Ppomo is real. ✦
> A squishy companion that holds your FOMO.
> Squeeze it, and it puffs up on your head. Pick what gave you FOMO, take a photo card home.
> [N] people squeezed Ppomo [N] times at the ITP Winter Show 2026.
> It's all about the pressure.
> #ITPWinterShow #ppomo #fomo #squishy #physicalcomputing

**LinkedIn**
> At the NYU ITP Winter Show, I showed Ppomo: a cast-silicone squeeze toy with a pressure sensor inside, paired with an AI companion.
> FOMO is hard to measure because nobody opens an app when it hits. But people already squeeze things when they're anxious. Ppomo turns that squeeze into data, and the agent follows up later: "You squeezed me a lot on Tuesday at 2pm. What happened?"
> Over two days, [N] visitors squeezed it [N] times and picked their FOMO. The most common: [type].
> Built with: cast silicone, XIAO nRF52840 + BMP280, Web Bluetooth, three.js, MediaPipe.
> [link]

**X / Twitter**
> Made a squishy that holds your FOMO 🫧
> Squeeze → it puffs up on your head → pick your FOMO → photo card.
> [N] squeezes at the ITP Winter Show. It's all about the pressure.
> [video]

---

## 3. 노션 제출 구조 (제출용, 영어)

1. **Ppomo** — one line + hero video
2. **Concept** — FOMO is invisible; Ppomo gives it a body. Why a squishy (fidget + character attachment), why an agent (it notices, then asks)
3. **How it works** — sensor pipeline diagram, 6 FOMO types, kiosk flow (4 steps)
4. **Making** — casting, skull module, sign printing, kiosk + 3D jelly
5. **Winter Show** — photos, video, numbers: visitors, squeezes, FOMO picks by type, survey results
6. **What we learned** — what people did / didn't understand, what broke
7. **Next** — the companion agent, carry-everyday version
8. **References**

필요한 것: CSV 2개, 설문 결과, 사진 10장, 영상 2개 → 주면 숫자·차트는 내가 채움.

---

## 4. AI 에이전트 관련 연락 메일 초안

> Subject: Ppomo — a squishy that collects FOMO (looking for feedback on the agent)
>
> Hi [name],
> I'm [your name], a student at NYU ITP. I just showed Ppomo at the Winter Show: a squeeze toy with a pressure sensor that logs moments of anxiety, so an AI companion can follow up later ("You seemed stressed on Tuesday at 2pm. What happened?").
> [N] people tried it over two days. I'm now designing the agent side and would love 20 minutes of your feedback on [specific: how it should ask / data privacy / the research method].
> Short video: [link]
> Thank you,
> [your name]

받는 사람 목록(누구한테 왜)만 정해주면 사람별로 맞춰 고쳐줄게.
