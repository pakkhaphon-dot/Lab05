# JFET Analyzer — Software Design (Step 3–4)

## Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าที่กำลังเรียนวิชาอิเล็กทรอนิกส์มีปัญหาในการคำนวณกระแส \(I_D\) และจุดทำงาน Q-point ของวงจร N-channel JFET ด้วยมือ เนื่องจากต้องใช้หลายสมการร่วมกันและอาจเลือกคำตอบที่ไม่เป็นไปได้ทางฟิสิกส์ได้ โปรแกรมนี้จึงช่วยคำนวณ Transfer Characteristic และ Self-Bias, แสดงกราฟและตารางผลลัพธ์, พร้อมตรวจสอบช่วงการทำงานและแจ้งเตือนเมื่อแบบจำลอง Shockley ใช้ไม่ได้ เพื่อให้ผู้ใช้เข้าใจผลลัพธ์และตรวจสอบได้ง่ายขึ้น

(ผู้ใช้: นักศึกษาวิศวกรรมไฟฟ้า · ปัญหา: คำนวณด้วยมือซับซ้อน/เลือก root ผิด · ประโยชน์: คำนวณ+ตรวจสอบได้เร็วขึ้น)

## Functional Requirements (FR)
- **FR-01:** รับ \(I_{DSS}, V_P\) และช่วง \(V_{GS}\) → คำนวณ \(I_D\) ด้วย Shockley แล้วสร้างชุดข้อมูล Transfer Curve
- **FR-02:** รับ \(V_{DD}, R_D, R_S, I_{DSS}, V_P\) → แก้ Self-Bias หา \(I_{DQ}, V_{GSQ}, V_{DSQ}\) และตรวจ Operating Region
- **FR-03:** แสดงกราฟ \(I_D\) (mA) vs \(V_{GS}\) (V) พร้อมหน่วย/ชื่อแกน และตารางผลลัพธ์
- **FR-04:** ตรวจ input ผิดช่วง/โมเดลไม่ครอบคลุม → แจ้ง Error หรือ WARNING แทนผลสำเร็จ

## Non-functional Requirements (NFR)
- **NFR-01:** หน่วยชัดเจนทุกค่าที่แสดง (mA, kΩ, V) และไม่ผสมหน่วยโดยไม่แปลง
- **NFR-02:** เมื่อ input ผิดหรือโมเดลใช้ไม่ได้ ต้องแจ้ง Error/Warning แทนการอ้างผลสำเร็จ
- **NFR-03:** โค้ดแยกฟังก์ชันสั้น ๆ อธิบาย input/output ได้ และรันซ้ำได้จาก Input ปัจจุบันใน Notebook

## Acceptance Criteria (AC)
- **AC-01:** \(I_{DSS}=8, V_P=-4, V_{GS}=0\) → \(I_D=8\ \text{mA}\) (เท่ากับ \(I_{DSS}\))
- **AC-02:** \(V_{GS}=V_P=-4\) → \(I_D \approx 0\) (cutoff)
- **AC-03:** \(V_{GS}=-2\) → \(I_D=8(1-(-2)/(-4))^2=2\ \text{mA}\) (ตรวจ Shockley)
- **AC-04:** \(V_{DD}=15, R_D=2, R_S=1, I_{DSS}=8, V_P=-4\) → ได้ \(I_{DQ}, V_{GSQ}, V_{DSQ}\) ที่อยู่ช่วง \(V_P \le V_{GSQ} \le 0\) และผ่าน \(V_{DS} \ge V_{GS}-V_P\) (status Valid)
- **AC-05:** เปลี่ยน \(V_{DD}=6\) (คอื่นเหมือน AC-04) → แสดง WARNING: Model not applicable แทนการอ้าง Q-point ที่เชื่อถือได้
- **AC-06:** \(V_P \ge 0\) หรือ \(V_{GS}>0\) → แจ้ง Error message (อยู่เหนือขอบเขตโมเดล N-channel)

## Out-of-Scope
- ยังไม่ทำการวิเคราะห์วงจรแบบ AC Analysis
- ยังไม่รองรับการวิเคราะห์ MOSFET เพราะเป็นอุปกรณ์คนละประเภทกับ JFET
- ยังไม่สร้าง GUI หรือหน้าต่างโปรแกรมที่มีปุ่มควบคุมต่าง ๆ
- ยังไม่เชื่อมต่อกับโปรแกรมจำลองวงจร SPICE
- ยังไม่รองรับการวิเคราะห์วงจร JFET ที่มีความซับซ้อนหลายตัวหรือหลายสเตจ
- ยังไม่ใช้ Web framework/Flask (ใบงานไม่บังคับ)

## Input / Output Contract
- ระบบหน่วยที่เลือก: mA, kΩ, V (mA × kΩ = V)
- Input: \(I_{DSS}\) (mA, > 0), \(V_P\) (V, < 0 สำหรับ N-channel), \(V_{GS}\) (V, ช่วงวิเคราะห์ \(V_P \le V_{GS} \le 0\)), \(V_{DD}\) (V, > 0), \(R_D\) (kΩ, > 0), \(R_S\) (kΩ, > 0)
- Output: ตารางข้อมูล Transfer, กราฟ \(I_D\) (mA) vs \(V_{GS}\) (V), ค่า \(I_{DQ}, V_{GSQ}, V_{DSQ}\), สถานะ Valid/Warning/Error พร้อมหน่วย
- กรณีให้คำตอบไม่ได้อย่างน่าเชื่อถือ: \(V_{GS} > 0\) หรือ \(V_P \ge 0\) หรือ input ผิดช่วง → Error; \(V_{DS} < V_{GS} - V_P\) → WARNING: Model not applicable (not in saturation)

## Architecture Diagram
ใช้ Mermaid แทน `diagram-design` (skill ไม่พร้อมใน session นี้; ใบงานอนุญาตให้ใช้ Mermaid ได้)

```mermaid
flowchart LR
    A[User Input<br/>IDSS, VP, VGS, VDD, RD, RS<br/>mA / V / kΩ] --> B[Validate<br/>ช่วงค่า + หน่วย]
    B -->|ผ่าน| C[Transfer Model<br/>Shockley: ID = IDSS(1-VGS/VP)^2]
    B -->|ผ่าน| D[Self-Bias Solver<br/>VGS = -ID·RS<br/>เลือก physical root]
    B -->|ผิดช่วง| E[Error Message]
    C --> F[Transfer Curve<br/>ID mA vs VGS V]
    D --> G[Q-point + Region Check<br/>IDQ, VGSQ, VDSQ]
    G --> H{VDS >= VGS - VP ?}
    H -->|ใช่| I[Result<br/>ตาราง + กราฟ + Q จุดบนกราฟ]
    H -->|ไม่| J[WARNING<br/>Model not applicable]
    F --> I
    E --> K[Student Verify<br/>validation.md]
    I --> K
    J --> K
```

คำอธิบายหน้าที่โมดูล:
- **User Input:** ป้อนค่าผ่าน cell ใน Jupyter Notebook (แก้ตัวแปรได้โดยตรง)
- **Validate:** ตรวจหน่วย (mA/kΩ/V) และช่วงค่า (IDSS>0, VP<0, VDD>0, RD/RS>0, VGS ช่วง VP<=VGS<=0); ถ้าผิดส่ง Error
- **Transfer Model:** ฟังก์ชันคำนวณ \(I_D = I_{DSS}(1-V_{GS}/V_P)^2\) เฉพาะช่วง \(V_P \le V_{GS} \le 0\); \(V_{GS} \le V_P\) → cutoff; ใช้ loop/array สร้างชุดข้อมูล
- **Self-Bias Solver:** แก้สมการร่วม Shockley กับ \(V_{GS}=-I_D R_S\) แล้วเลือกเฉพาะรากที่ \(V_P \le V_{GSQ} \le 0\)
- **Region Check:** ตรวจ \(V_{DS} \ge V_{GS}-V_P\); ผ่าน → Result, ไม่ผ่าน → WARNING
- **Result/Plot:** ตารางผลลัพธ์ + กราฟ \(I_D\) (mA) vs \(V_{GS}\) (V) พร้อมจุด Q บนกราฟ
- **Student Verify:** นักศึกษาบันทึก Input → Expected → Observed → PASS/FAIL ใน `docs/validation.md`

## Design approval
**Design reviewed and approved by me** — ผมตรวจแล้วว่า Diagram สอดคล้องกับ FR-01 ถึง FR-04, หน่วยเป็น mA/kΩ/V ตลอดระบบ, และมีการแยก Transfer กับ Self-Bias เป็นโมดูลอิสระทำให้รัน/ตรวจทีละส่วนได้ตามที่ต้องการ (เลือกโครงสร้างนี้เพราะ Notebook แยก cell ได้ชัดเจนและสอดคล้องกับ plan ของใบงาน)

## Design approval
(รอ Step 4)
