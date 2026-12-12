# 스컬 리서치: 비슷한 도구들은 어떻게 디자인됐나

2026-12-12. 출처는 맨 아래에 있어요. 특허와 판매 페이지 기준이고, 직접 분해해서 확인한 건 아니에요.

## 1. 스컬의 정의

뽀모의 두개골이에요. 말랑한 실리콘 몸(살) 안에 들어가는 단단한 껍데기 하나예요.

| # | 기능 | 내용 |
|---|---|---|
| A | 마개 | 앞의 얼굴판(v5.1)이 몸 입구를 막아요. 테두리가 실리콘 가장자리를 덮고, 손톱 홈으로 누구나 뽑을 수 있어요 |
| B | 밀봉 | 공기가 새지 않아요 |
| C | 잠금 | 쥘 때 생기는 공기압(약 9 N)에도 안 빠져요. 그래도 손으로는 빠져야 해요 |
| D | 수납 | BMP280, XIAO, 배터리, 전선까지 들어가요 |
| E | 내부 고정 | USB를 꽂아도 보드가 안 밀려요 |
| F | 충전 | USB-C가 뒤쪽 표면에 있어요. 빼서 바로 꽂아요 |
| G | 압력 감지 | 뒤통수 숨구멍으로 몸속 압력이 센서까지 와요 |
| H | 수리 | 뒤 뚜껑이 딸깍 열리고 닫혀요 |
| I | 형태 | 얼굴부터 정수리, 둥근 뒤통수까지 이어지는 두개골 모양 |

한 줄로 하면: **말랑한 몸 안에 넣었다 뺐다 하는, 단단한 전자 부품 캡슐**이에요.

## 2. 가장 비슷한 제품: "말랑한 몸 + 빼낼 수 있는 단단한 전자 모듈"

똑같은 제품은 못 찾았어요. 구조가 가장 가까운 것들은 이래요.

| 제품 | 형태 | 모듈은 어떻게 들어 있나 | 뽀모에 주는 힌트 |
|---|---|---|---|
| 핑크퐁 노래하는 인형 | 천 인형 + 사운드박스 | 사운드박스를 빼고 인형을 빨아요 | 모듈은 밀봉된 하나의 덩어리, 몸은 주머니 |
| 실리콘 동물 무드등 (오리, 고래 등) | 실리콘 껍데기 + 단단한 LED 코어 | 실리콘을 벗기고 코어를 꺼내요. 코어에 USB-C와 배터리가 있어요 | **말랑한 쪽이 단단한 코어의 가장 넓은 곳을 넘어가 감싸서 잡아요.** 충전 단자는 코어에 있어요 |
| Squegg (스마트 악력볼) | 실리콘 커버 + 센서 | 실리콘이 센서를 감싸고, 케이블로 2시간 충전해요 | 쥐는 힘을 재는 실리콘 제품의 실제 사례 |
| Nike 밴드 + 모듈 특허 | 밴드에 주머니 | 주머니 입구로 모듈을 넣고 빼요. 센서 쪽에 구멍이 있어요 | 주머니에 "센서용 구멍"을 따로 둬요. 뽀모 숨구멍과 같은 생각 |
| Bond Touch | 실리콘 스트랩 + 모듈 | 금속 탭을 당기면 스트랩이 빠져요 | 빼는 손잡이를 따로 만들어요. 뽀모 손톱 홈과 같은 생각 |

**공통점**
- 전자 부품은 단단한 캡슐 하나에 다 넣어요.
- 말랑한 몸은 주머니 역할만 해요.
- **말랑한 쪽 입구가 단단한 캡슐의 가장 넓은 곳보다 작아요.** 그래서 늘어나서 넘어간 뒤 오므라들며 잡아요.
- 충전 단자는 캡슐에 있어요. 빼서 충전해요.

## 3. 기능별로 비슷한 도구

### A, B, C: 마개, 밀봉, 잠금

| 도구 | 형태 | 원리 | 뽀모에 쓸 점 |
|---|---|---|---|
| 실험실 고무마개 | 원뿔처럼 좁아지는 모양 | 원뿔이라 구멍 크기가 조금 달라도(약 1.6 mm) 막혀요. 일자로 꽉 끼면 넣고 빼기가 어렵다고 특허에 적혀 있어요 | 얼굴 쪽 밀봉부는 살짝 원뿔로 해요. 꽉 끼우는 것만으로 버티면 빼기가 힘들어요 |
| 고무 그로밋 (스냅인) | 가운데 홈 + 양쪽 턱 | **홈의 폭 = 판 두께.** 턱이 구멍을 넘어가서 반대편에 걸려요 | **스컬 = 그로밋을 뒤집은 것.** 얼굴판 테두리(바깥 턱)와 스컬의 볼록한 부분(안쪽 턱) 사이 홈에 실리콘 입구가 끼어요. 홈 폭은 입구 실리콘 두께에 맞춰야 해요 |
| 이어폰 이어팁 (에어팟 프로 등) | 노즐에 오목한 링 홈 | 실리콘 팁 입구가 홈에 딸깍 들어가서 고정돼요. 모양을 맞춰서 돌아가지도 않아요 | 위와 같아요. 딸깍 들어가는 느낌이 생기고, 뺄 때는 당기면 빠져요 |
| 실리콘 무드등 껍데기 | 코어가 껍데기 입구보다 큼 | 껍데기가 늘어나서 감싸요 | 위와 같아요 |

**결론:** 잠금은 볼록한 부분만으로는 부족해요. **"바깥 턱(얼굴판) + 홈 + 안쪽 턱(볼록한 부분)"으로 입구 실리콘을 앞뒤에서 물어야** 해요. 그로밋이랑 이어팁이 모두 이 방식이에요.
- v10~v12에는 안쪽 턱이 0.8 mm밖에 없었어요. 그래서 빠졌어요.

### D, E: 수납과 내부 고정

| 방법 | 형태 | 출처 |
|---|---|---|
| 보드 홈(슬롯)이나 받침 | 보드 가장자리가 홈에 끼워져요 | OpenAT 설계 가이드 |
| 스냅 팔로 보드 누르기 | 팔 길이 6–13 mm, 걸쇠 각도 70도 이상 | OpenAT 설계 가이드 |
| 나사 기둥 위에 띄우기 | 보드 아래에 공간이 생겨요 (전선, 패드용) | OpenAT 설계 가이드 |
| 내부 프레임(트레이) | 부품을 프레임에 다 고정하고, 프레임을 통째로 껍데기에 넣어요 | 일반 제품 방식. 이번 검색에서 직접 출처는 못 찾았어요 |

**결론:** 일반 제품처럼 **내부 트레이**에 보드를 네 모서리 홈으로 끼워요.
- USB를 꽂는 힘은 트레이가 받아요.
- 트레이는 뒤 뚜껑이 눌러서 고정해요.

### H: 딸깍 뚜껑

| 방법 | 형태 | 출처 |
|---|---|---|
| 캔틸레버 스냅 | 가장 흔한 방식이에요. 건전지 뚜껑이 대표적인 예예요 | Wikipedia |
| U자 캔틸레버 | 건전지 문이나 커버에 맞아요 | JLC3DP 가이드 |
| 다시 열 수 있는 스냅 | 누르는 레버나 핀 구멍이 있어야 열려요 | Wikipedia |

**결론:** 뒤 뚜껑은 U자 스냅 2개와 핀으로 누르는 해제 구멍으로 해요.

### G: 압력 감지

| 도구 | 원리 | 출처 |
|---|---|---|
| 공기식 악력계 (Baseline, Jamar) | 밀봉된 말랑한 공기주머니를 쥐면 압력이 올라가고, 게이지로 읽어요 | 판매처, 논문 |
| 혈압계 커프 | 말아서 공기를 넣고 쥐면 악력을 잴 수 있어요. 신뢰도가 좋다는 1992년 연구가 있어요 | 논문 |
| 쥐는 힘에 반응하는 기기 (Squish) | 내부 공기압 센서로 쥐는 세기를 읽어요 | 판매 페이지 |
| DIY 포옹 인형 | 압력 센서를 튜브로 인형 속 삑삑이에 연결해요 | 블로그 |

**결론:** 뽀모 방식(밀봉된 몸 + 공기압 센서)은 검증된 원리예요.
- **밀봉이 생명이에요.** 공기가 새면 측정이 안 돼요.
- 센서는 숨구멍으로 몸속 공기와만 이어지면 돼요.

### I: 두개골 모양

- 모듈을 두개골 모양으로 만든 제품은 못 찾았어요.
- 다만 무드등과 이어팁처럼 **가장 넓은 곳이 입구보다 큰 둥근 캡슐**은 많아요. 이마 뒤가 부풀고 뒤통수가 둥근 형태가 잠금 기능과 그대로 맞아요.

## 4. 뽀모 스컬에 적용할 것 (요약)

1. **그로밋 방식 잠금:** 얼굴판 테두리(바깥 턱) + 홈 + 이마 뒤 볼록한 부분(안쪽 턱)이 입구 실리콘을 물어요.
   - 홈 폭은 입구 실리콘 두께에 맞춰요. **실측이 필요해요.**
   - 안쪽 턱은 입구보다 확실히 커야 해요. 1 mm가 아니라 몇 mm 단위로요.
2. **얼굴 쪽은 살짝 원뿔:** 밀봉과 넣고 빼기를 쉽게 해요.
3. **내부 트레이:** 보드를 네 모서리 홈에 끼우고, 배터리 칸, 센서 받침, 전선 홈을 둬요. USB 힘은 트레이가 받아요.
4. **뒤 뚜껑:** U자 스냅 2개 + 핀 해제 구멍.
5. **충전:** 무드등처럼 캡슐에 USB-C를 두고, 빼서 충전해요 (지금 방식 유지).
6. **숨구멍:** Nike 주머니 특허처럼 센서 쪽에만 구멍을 내요. 나머지는 밀봉해요.

## 출처

- [Plush toy with sound-emitting container (US11813547B2)](https://patents.google.com/patent/US11813547)
- [Pinkfong singing plush (removable sound box)](https://www.walmart.com/ip/Pinkfong-Singing-Plush-Toy-11-Stuffed-Animal-Toys-Interactive-Musical-Baby-Toys-for-Toddlers-Pinkfong-Gifts-for-Boys-Girls/2048106831)
- [Plush toy heart beat module guide](https://www.alibaba.com/product-insights/plush-toy-heart-beat-module.html)
- [Duck silicone night light (removable silicone wrapper)](https://www.lowes.com/pd/ZXQJRAQ-2-Pack-LED-Duck-Night-Light-3-Level-Dimmable-Touch-Lamp-Rechargeable-Silicone-Squishy-Light-for-Nursery-Bedroom-Decor/105750426)
- [Globe whale rechargeable night light](https://canadiantire.ca/en/pdp/globe-electric-led-colour-changing-whale-rechargeable-night-light-0529681p.html)
- [Otter silicone night light](https://www.hktdc.com/event/hklightingfairae/en/product/1Z03PIKWS)
- [Squegg](https://www.trendhunter.com/trends/squegg), [Squegg store listing](https://store.entrepreneur.com/sales/squegg-digital-dynamometer-grip-strengthener-mint)
- [Athletic band with removable module (US9521868B2)](https://patents.google.com/patent/US9521868)
- [Bond Touch silicone band](https://bond-touch.com/products/silicone-band)
- [Tapered and flanged rubber stopper (patent 4544074)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4544074)
- [Laboratory stoppers information](https://www.globalspec.com/learnmore/labware_scientific_instruments/clinical_research_labware/laboratory_stoppers)
- [Essentra: a guide to rubber grommets](https://www.essentracomponents.com/en-gb/news/guides/a-guide-to-rubber-grommets)
- [Heyco thermoplastic rubber grommets](https://www.mouser.co.za/new/heyco/heyco-ul-thermoplastic-rubber-grommets/)
- [Kent rubber grommet (groove = panel thickness)](https://www.kent-automotive.com/products/rubber-grommet-5-16-id-52653)
- [Ear tips patent (US11582549)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11582549)
- [SoundGuys: finding ear tips](https://www.soundguys.com/finding-earbud-tips-17148)
- [OpenAT: capturing a PCB](https://makersmakingchange.github.io/OpenAT_Design_Guide/Design_Elements_For_3D_Printed_Parts/Capturing-A-PCB.html)
- [Snap-fit (Wikipedia)](https://en.wikipedia.org/wiki/Snap-fit)
- [JLC3DP: snap fit design](https://jlc3dp.com/blog/snap-fit-design)
- [Formlabs: snap-fit enclosures](https://formlabs.com/blog/designing-snap-fit-enclosures/)
- [Pneumatic grip dynamometer](https://www.topendsports.com/testing/products/grip-dynamometer/pneumatic.htm)
- [Baseline pneumatic squeeze dynamometer](https://rehabmart.com/product/baseline-pneumatic-squeeze-dynamometer-21938.htm)
- [Thin-bulb digital grip sensor (MDPI Sensors)](https://mdpi.com/1424-8220/24/17/5768/htm)
- [Squish (air pressure sensors)](https://www.wellandgood.com/?p=1158855)
- [Hug-sensing Parihug toy](https://beckystern.com/2023/11/27/hug-sensing-iot-parihug-toy-w-xyla-foxlin/)
