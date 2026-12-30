# Duruş: ergonomic assessment from video

**Score a work task from a phone video, a photo or your own measurements, with 21 established methods. Runs in the browser or on Windows. No account; the video never leaves the device.**

*Türkçe: [README.md](README.md)*

## Three ways to use it

| | |
|---|---|
| **1. Try it** | Open [durus.ysfdurak.com/en](https://durus.ysfdurak.com/en/). Nothing to install. Start from a ready example: **[OWAS](https://durus.ysfdurak.com/en/#ornek-owas)** · **[RULA](https://durus.ysfdurak.com/en/#ornek-rula)** · **[REBA](https://durus.ysfdurak.com/en/#ornek-reba)**. With your own photo: **[OWAS](https://durus.ysfdurak.com/en/#yontem-owas)** · **[RULA](https://durus.ysfdurak.com/en/#yontem-rula)** · **[REBA](https://durus.ysfdurak.com/en/#yontem-reba)**. Links to the other methods are in the "Where to find each method" table on this page. |
| **2. Run it on your own computer** | Either install it from Chrome or Edge (*Install*), or download the [Windows program](https://github.com/ysfdurak/durus-ergonomi/releases/latest). Both work offline and open the same backup file. |
| **3. Set it up for an institution** | [KURULUM.md](KURULUM.md) covers single machines and Intune, SCCM or GPO (it has an English summary; for help write to contact@ysfdurak.com). It is a static site, so it can also be hosted on a department server. |

![Angles step on a sample frame: joints found automatically, trunk 73°, REBA 5 before load and observations are entered](docs/ekran/angles-en.webp)

<sub>Real warehouse footage (Pexels Licence). The score is provisional here; it rises once load and other observations are added.</sub>

## Where to find each method

| Method (click to open it) | From the start screen |
|---|---|
| **[OWAS](https://durus.ysfdurak.com/en/#yontem-owas)** | *Working posture* → *Many postures* → photo or video |
| **[RULA](https://durus.ysfdurak.com/en/#yontem-rula)** | *Working posture* → *Sitting* or *Standing, fixed station* → photo or video |
| **[REBA](https://durus.ysfdurak.com/en/#yontem-reba)** | *Working posture* → the other kinds of work → photo or video |
| **[NIOSH](https://durus.ysfdurak.com/en/#yontem-niosh)** | *Recommended weight limit* |
| **KIM (BAuA):** [lifting, carrying](https://durus.ysfdurak.com/en/#yontem-kim19) · [pushing, pulling](https://durus.ysfdurak.com/en/#yontem-kimpp) | *Lifting, holding, carrying* or *Pushing, pulling* |
| **[OCRA](https://durus.ysfdurak.com/en/#yontem-ocra)** | *Repetitive hand work* |
| [LiFFT](https://durus.ysfdurak.com/en/#yontem-lifft) · [DUET](https://durus.ysfdurak.com/en/#yontem-duet) · [Revised Strain Index](https://durus.ysfdurak.com/en/#yontem-rsi) · [HAL](https://durus.ysfdurak.com/en/#yontem-hal) | *Other methods* → *Show expert methods* |
| [QEC](https://durus.ysfdurak.com/en/#yontem-qec) · [ROSA](https://durus.ysfdurak.com/en/#yontem-rosa) · [Nordic](https://durus.ysfdurak.com/en/#yontem-nmq) · [Liberty Mutual](https://durus.ysfdurak.com/en/#yontem-lmm) · [noise](https://durus.ysfdurak.com/en/#yontem-noise) · [vibration](https://durus.ysfdurak.com/en/#yontem-vib) · [heat](https://durus.ysfdurak.com/en/#yontem-heat) · [lighting](https://durus.ysfdurak.com/en/#yontem-light) | *Other methods* |

If you already have the angles, no photo is needed: pick the kind of work, then *Enter angles manually*.

## What it covers

| Kind of work | Methods |
|---|---|
| Posture, from video or photo | REBA, RULA, OWAS |
| Lifting, carrying, pushing, pulling | NIOSH lifting equation (single and multi-task), KIM-LHC and KIM-PP (BAuA 2019), Liberty Mutual equations, LiFFT |
| Repetitive hand and arm work | OCRA checklist, Revised Strain Index, HAL, DUET |
| Whole-job screening | QEC, Nordic questionnaire |
| Office and workstation | ROSA, working height |
| Environment | Noise, vibration, heat stress (WBGT), lighting |

- Joints are found with MediaPipe Pose on the device. Every point can be dragged, and the tool shows which angle and which score changed.
- Each result lists the table look-ups behind it, so it can be checked by hand.
- Reports come out as Excel or PDF.

## Using it in a course

- Students can work on the same clip, mark the points separately and compare scores. That makes observer differences visible.
- *Try a scenario* changes one input, such as the load, and shows the effect on the score.
- Schools may use it free of charge under the licence below.

## How far it has been checked

- REBA and RULA tables are compared cell by cell with published tables, and 12 published worked examples (REBA, RULA, NIOSH) run as automated tests.
- OWAS action categories match a published list of 252 codes.
- **Angles read from a photo** were compared with angles computed from several cameras (Stanford OpenCap open data, two people, 805 frames). The average difference was 5° for the trunk, 6° for the elbow and 10° for the knee. For the upper arm it was 5° from the side and 16° from the front. The side views come from only one of the two people, so this is early evidence.
- **Not yet done:** a comparison with expert or laboratory measurements on real workplace images, and a test of neck and wrist angles on real video. Trunk rotation and standing on one leg are not scored automatically; the user marks them. Treat the scores as decision support.

Corrections are welcome: open an [issue](https://github.com/ysfdurak/durus-ergonomi/issues) or write to contact@ysfdurak.com.

## Related tools

[Video Work Study: time study from video](https://github.com/ysfdurak/video-zaman-etudu/blob/main/README.en.md) · [İvme: suggestions and kaizen](https://github.com/ysfdurak/ivme-oneri-kaizen) · [Destek Merkezi: workforce support](https://github.com/ysfdurak/destek-merkezi) · [Emanet: key-person dependency](https://github.com/ysfdurak/emanet) · [all projects](https://github.com/ysfdurak)

## About

Yusuf Durak, an industrial engineer working in warehouse operations, set the scope and chose the methods. The code was written with AI (Claude) and is covered by automated tests.

[PolyForm Shield 1.0.0](LICENSE.md): free for individuals, schools and companies in their own work. Selling it or offering a competing product needs written permission.
