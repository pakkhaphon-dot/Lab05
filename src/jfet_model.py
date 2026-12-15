"""N-channel JFET DC transfer model (Shockley), units: mA and V."""

from math import isfinite


def validate_transfer_params(idss_ma, vp_v):
    """Check transfer-model inputs. Returns an error string or None."""
    if not isfinite(idss_ma) or idss_ma <= 0:
        return "IDSS ต้องเป็นค่าบวกและเป็นตัวเลขที่จำกัด (mA)"
    if not isfinite(vp_v) or vp_v >= 0:
        return "VP ต้องเป็นค่าลบสำหรับ N-channel JFET (V)"
    return None


def drain_current(idss_ma, vp_v, vgs_v):
    """Return ID (mA) at VGS (V); raises ValueError for out-of-scope VGS."""
    error = validate_transfer_params(idss_ma, vp_v)
    if error:
        raise ValueError(error)
    if not isfinite(vgs_v):
        raise ValueError("VGS ต้องเป็นตัวเลขที่จำกัด (V)")
    if vgs_v > 0:
        raise ValueError("VGS > 0 อยู่นอกขอบเขตแบบจำลองนี้ (N-channel JFET)")
    if vgs_v <= vp_v:
        return 0.0  # cutoff approximation
    return idss_ma * (1.0 - vgs_v / vp_v) ** 2


def transfer_curve(idss_ma, vp_v, points=41):
    """Build [VGS, ID] samples over vp_v <= VGS <= 0 with a loop."""
    error = validate_transfer_params(idss_ma, vp_v)
    if error:
        raise ValueError(error)
    if not isinstance(points, int) or points < 2:
        raise ValueError("points ต้องเป็นจำนวนเต็ม >= 2")
    step = -vp_v / (points - 1)
    rows = []
    for i in range(points):
        vgs = vp_v + i * step
        if i == points - 1:
            vgs = 0.0  # guard against floating-point drift
        rows.append((vgs, drain_current(idss_ma, vp_v, vgs)))
    return rows
