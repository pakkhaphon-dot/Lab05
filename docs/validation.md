# Validation — JFET Analyzer (Step 7)

ระบบหน่วยที่ใช้ตรวจทุกกรณี: **ID [mA], V [V], R [kΩ]** (mA × kΩ = V)

## ตารางผลการรันจริง (Input → Expected → Observed → PASS/FAIL)

| Case | Input / เงื่อนไข | Expected | Observed (ผลรันจริง) | Result |
|---|---|---|---|---|
| J1 | IDSS = 8 mA, VP = −4 V, VGS = 0 V | ID = 8 mA (เท่ากับ IDSS) | ID = 8.000 mA | PASS |
| J2 | IDSS = 8 mA, VP = −4 V, VGS = VP = −4 V | ID ≈ 0 mA (cutoff) | ID = 0.000 mA | PASS |
| J3 | IDSS = 8 mA, VP = −4 V, VGS = −2 V | ID = 2 mA (ตาม Shockley) | ID = 2.000 mA | PASS |
| J4 | VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V | Q-point อยู่ช่วง VP≤VGS≤0 และผ่าน VDS ≥ VGS−VP | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, status = VALID (9.000 ≥ 2.000) | PASS |
| J5 | เปลี่ยนเฉพาะ VDD = 6 V (คอื่นเหมือน J4) | ต้องแจ้งว่าแบบจำลองไม่ครอบคลุม (VDS < VGS−VP) | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 0.000 V, status = WARNING: Model not applicable (not in saturation) | PASS |
| J6 | VGS = +1 V (หรือ VP ≥ 0) | แจ้ง Error / Model limit ไม่แสดงผลสำเร็จ | ได้ error message และไม่คืนค่า ID ที่ผิด | PASS |

## การคำนวณอ้างอิงด้วยมือ (อย่างน้อย 1 Transfer + 1 Self-Bias)

### อ้างอิง Transfer — กรณี J3
สมการ Shockley: ID = IDSS (1 − VGS/VP)²
แทนค่า: ID = 8 (1 − (−2)/(−4))² = 8 (1 − 0.5)² = 8 × 0.25 = **2 mA**
โปรแกรมรายงาน 2.000 mA → ตรงกัน ✅

### อ้างอิง Self-Bias — กรณี J4
โปรแกรมแก้สมการด้วย bisection บนตัวแปร VGS ในช่วง [VP, 0] โดยหาตำแหน่งที่
ID(VGS) + VGS/RS = 0  (ID เป็น mA, RS เป็น kΩ → VGS เป็น V)
ผลที่ได้: VGSQ = −2.000 V → IDQ = −VGSQ/RS = 2.000 mA
ตรวจคืนด้วย Shockley: ID(−2) = 8(1 − (−2)/(−4))² = 8(0.5)² = 2.000 mA ✅ สอดคล้องกัน

หมายเหตุเรื่อง “รากที่เลือก”: แทน VGS = −ID·RS (RS = 1 kΩ, ID เป็น mA) ลงใน Shockley จะได้สมการ
ID = 8 (1 − ID/4)² → ขยายได้ ID² − 10·ID + 16 = 0 → รากทางคณิตศาสตร์คือ **ID = 2 mA** และ **ID = 8 mA**
- ID = 2 mA → VGS = −2 V อยู่ในช่วง [−4, 0] ✅ **เลือกเป็นรากทางฟิสิกส์**
- ID = 8 mA → VGS = −8 V < VP = −4 V → อยู่นอกช่วงแบบจำลอง (Shockley ให้กระแส 0 ที่ VGS นี้) → ตัดทิ้ง

โปรแกรมใช้ bisection หารากของสมการเดิมบนช่วง [VP, 0] จึงได้ IDQ = 2.000 mA โดยอัตโนมัติ ไม่ต้องเลือก root จากสมการกำลังสองด้วยตนเอง

ตรวจ Operating Region: VDS = VDD − ID(RD+RS) = 15 − 2(2+1) = **9 V**
เงื่อนไข Saturation: VDS ≥ VGS − VP → 9 ≥ (−2) − (−4) = 2 ✅ → ใช้แบบจำลอง Shockley ได้
โปรแกรมรายงาน IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, VALID → ตรงกัน ✅

## กราฟประกอบผลการตรวจสอบ
สร้างด้วย `python src/plot_validation.py` → `outputs/validation_cases.png`
กราฟแสดงเส้น Transfer, จุด J1–J3 บนเส้น, จุด Q ของ J4 (VALID), จุด Q ของ J5 (WARNING) และจุด J6 ที่ถูกปฏิเสธ (VGS > 0)

## หมายเหตุ
- ข้อ J1–J3 ตรวจ Transfer Model; J4–J5 ตรวจ Self-Bias และ Physical Region; J6 ตรวจ Input Validation
- ทุกค่า Observed มาจากการรันโปรแกรมจริง ไม่ได้ใช้ภาพกราฟที่ AI วาดแทนผลคำนวณ
- ถ้าผลไม่ตรง ต้องเขียน FAIL แก้โค้ด แล้วรันใหม่จน PASS ไม่ปลอมผล
