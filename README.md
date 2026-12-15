# Lab 05 — JFET Analyzer (ENG29 2121)

โปรเจกต์เดี่ยวภาษา Python สำหรับวิเคราะห์ **N-channel JFET** แบบ DC ตามแบบจำลอง Shockley:
- **Transfer Characteristic:** \(I_D = I_{DSS}(1 - V_{GS}/V_P)^2\) ในช่วง \(V_P \le V_{GS} \le 0\)
- **Self-Bias Q-point:** แก้สมการร่วมกับ \(V_{GS} = -I_D R_S\) ด้วย bisection แล้วตรวจเงื่อนไข Saturation \(V_{DS} \ge V_{GS} - V_P\)

**ระบบหน่วยที่ใช้ทั้งโปรแกรม:** \(I_{DSS}, I_D\) = mA · \(V_P, V_{GS}, V_{DD}, V_{DS}\) = V · \(R_D, R_S\) = kΩ (mA × kΩ = V)

## โครงสร้างไฟล์

```
Lab05/
├── README.md
├── jfet_analyzer.ipynb        # Notebook แยก cell: Transfer (Step 5) → Self-Bias (Step 6)
├── src/
│   ├── jfet_model.py          # validate_transfer_params, drain_current, transfer_curve
│   ├── self_bias.py           # validate_bias_params, solve_self_bias
│   └── plot_validation.py     # สคริปต์สร้าง validation_cases.png
├── docs/
│   ├── ideas.md               # Before AI (แนวคิดของนักศึกษา) + AI Review
│   ├── design.md              # Problem Statement, FR/NFR/AC, Data Contract, Diagram, Approval
│   └── validation.md          # ตารางทดสอบ J1–J6 + การคำนวณอ้างอิง
└── outputs/
    ├── transfer_curve.png     # กราฟ ID (mA) vs VGS (V)
    └── validation_cases.png   # กราฟแสดงจุด J1–J6 + Q-point (VALID/WARNING)
```

## Demo เพิ่มเติม (ไม่ใช่งานหลักที่ส่ง)
เปิด `jfet_calculator.html` ใน browser — พิมพ์ค่า `IDSS, VP, VGS, VDD, RD, RS` แล้วกด **คำนวณ + แสดงกราฟ** จะได้กราฟ Transfer + จุด Q + ตารางผล J1–J6 ทันที (ไม่ต้องติดตั้งอะไร) ไฟล์นี้เป็น demo เพิ่มเติม **นอก Scope เดิมของ Lab05** (ไม่ใช่ Flask/Web App ที่ใช้ส่งอาจารย์)

## การติดตั้ง

ต้องการ Python 3.12+ และ `matplotlib` (ใช้พล็อตกราฟ):

```powershell
python --version
python -m pip install matplotlib
```

ไม่จำเป็นต้องใช้ Pandas, SciPy, Flask, ngspice หรือ Unit Test Framework สำหรับ Lab นี้

## วิธีรัน

### แบบ Notebook (แนะนำ — ตรวจทีละส่วนตามใบงาน)
เปิด `jfet_analyzer.ipynb` ด้วย Jupyter แล้วรัน cell ตามลำดับ:
1. import + ตั้งค่า `IDSS`, `VP`
2. ตรวจจุดสำคัญ (`VGS=0, -2, VP`)
3. สร้างชุดข้อมูล + พล็อตกราฟ Transfer (`outputs/transfer_curve.png`)
4. ทดลองเปลี่ยน `IDSS=12` (กราฟต้องเปลี่ยนจริง)
5. Step 6: รัน `solve_self_bias()` เคส J4 (VDD=15 V) และ J5 (VDD=6 V)

หรือรันคำสั่งด้านล่างเพื่อตรวจผลแบบเร็ว (ไม่เปิด Notebook):

```powershell
cd C:\Users\B6828141\Documents\GitHub\Lab05
python -c "import sys; sys.path.insert(0,'src'); from self_bias import solve_self_bias; print(solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0))"
```

## ตัวอย่าง Input / Output

### Transfer (IDSS = 8 mA, VP = −4 V)
| VGS (V) | ID (mA) | หมายเหตุ |
|---|---|---|
| 0 | 8.000 | ID = IDSS |
| −2 | 2.000 | Shockley |
| −4 | 0.000 | Cutoff |

### Self-Bias (VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V)
```
IDQ   = 2.000 mA
VGSQ  = -2.000 V
VDSQ  = 9.000 V
status = VALID (VDS 9.000 V >= VGS-VP 2.000 V)
```

### เปลี่ยน VDD = 6 V (เคส J5)
```
IDQ   = 2.000 mA
VGSQ  = -2.000 V
VDSQ  = 0.000 V
status = WARNING: Model not applicable (not in saturation)
```

## ข้อจำกัดของแบบจำลอง
- ใช้ได้เฉพาะช่วง \(V_P \le V_{GS} \le 0\); \(V_{GS} > 0\) หรือ \(V_P \ge 0\) → Error
- ตรวจ Saturation ด้วย \(V_{DS} \ge V_{GS} - V_P\); ถ้าไม่ผ่านแสดง WARNING แทนการอ้างผลว่าเป็น Q-point ที่เชื่อถือได้
- เป็นแบบจำลอง DC แบบอุดมคติสำหรับการเรียน ไม่ใช่ค่าจริงของอุปกรณ์ทุกสภาวะ

## หลักฐานการตรวจสอบ
ดู `docs/validation.md` สำหรับตาราง J1–J6 (Input → Expected → Observed → PASS/FAIL) และการคำนวณด้วยมือเปรียบเทียบผลลัพธ์
