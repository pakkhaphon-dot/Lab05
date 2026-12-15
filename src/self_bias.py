"""N-channel JFET DC self-bias solver, units: mA, kOhm, V."""

from math import isfinite

from jfet_model import validate_transfer_params


def drain_current_from_vgs(idss_ma, vp_v, vgs_v):
    """Shockley current in mA for VGS in [VP, 0]; cutoff below VP."""
    error = validate_transfer_params(idss_ma, vp_v)
    if error:
        raise ValueError(error)
    if not isfinite(vgs_v):
        raise ValueError("VGS ต้องเป็นตัวเลขที่จำกัด (V)")
    if vgs_v > 0:
        raise ValueError("VGS > 0 อยู่นอกขอบเขตแบบจำลองนี้")
    if vgs_v <= vp_v:
        return 0.0
    return idss_ma * (1.0 - vgs_v / vp_v) ** 2


def validate_bias_params(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v):
    """Return an error string or None. Units: V, kOhm, mA, V."""
    error = validate_transfer_params(idss_ma, vp_v)
    if error:
        return error
    if not isfinite(vdd_v) or vdd_v <= 0:
        return "VDD ต้องเป็นค่าบวก (V)"
    if not isfinite(rd_kohm) or rd_kohm <= 0:
        return "RD ต้องเป็นค่าบวก (kOhm)"
    if not isfinite(rs_kohm) or rs_kohm <= 0:
        return "RS ต้องเป็นค่าบวก (kOhm)"
    return None


def solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v, tolerance=1e-10, iterations=200):
    """Find the physical self-bias Q-point.

    Solve f(VGS) = ID(VGS) + VGS/RS = 0 for VGS in [VP, 0] by bisection.
    Units: V, kOhm, mA, V (mA*kOhm = V). Returns a dict with status.
    """
    error = validate_bias_params(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)
    if error:
        return {"status": "ERROR", "message": error}

    lo, hi = vp_v, 0.0
    f_lo = drain_current_from_vgs(idss_ma, vp_v, lo) + lo / rs_kohm
    f_hi = drain_current_from_vgs(idss_ma, vp_v, hi) + hi / rs_kohm
    if f_lo * f_hi > 0:
        return {
            "status": "ERROR",
            "message": "ไม่พบรากในช่วง VP <= VGS <= 0 สำหรับค่าที่ป้อน",
        }

    for _ in range(iterations):
        mid = (lo + hi) / 2.0
        f_mid = drain_current_from_vgs(idss_ma, vp_v, mid) + mid / rs_kohm
        if abs(f_mid) < tolerance or (hi - lo) / 2.0 < tolerance:
            lo = hi = mid
            break
        if f_lo * f_mid <= 0:
            hi = mid
            f_hi = f_mid
        else:
            lo = mid
            f_lo = f_mid

    vgsq = (lo + hi) / 2.0
    idq = -vgsq / rs_kohm  # equals Shockley current at the root
    vdsq = vdd_v - idq * (rd_kohm + rs_kohm)
    saturation_ok = vdsq >= vgsq - vp_v

    result = {
        "IDQ_mA": idq,
        "VGSQ_V": vgsq,
        "VDSQ_V": vdsq,
        "region_check": f"VDS ({vdsq:.3f} V) >= VGS - VP ({vgsq - vp_v:.3f} V)",
        "units": {"IDQ": "mA", "VGSQ": "V", "VDSQ": "V"},
    }
    if saturation_ok:
        result["status"] = "VALID"
        result["message"] = "Q-point อยู่ในช่วง Saturation ตามแบบจำลอง Shockley"
    else:
        result["status"] = "WARNING"
        result["message"] = "Model not applicable (not in saturation) — ห้ามสรุปว่าเป็น Q-point ที่เชื่อถือได้"
    return result
