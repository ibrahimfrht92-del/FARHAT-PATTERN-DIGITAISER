"""Calibration of a bounded planar workspace from operator-supplied evidence."""

import cv2 as cv
import numpy as np

from sampling import sampling

UNIT_MM = {"mm": 1, "cm": 10, "in": 25.4}
METHODS = {"grid", "manual", "scale", "free"}


def _points(rows, minimum, shape, width, height, scale):
    if not isinstance(rows, list) or not minimum <= len(rows) <= 40:
        raise ValueError("Add the required reference points / أضف نقاط القياس المطلوبة")
    a = np.asarray(rows, dtype=np.float64)
    if a.shape != (len(rows), 4) or not np.isfinite(a).all():
        raise ValueError("Invalid reference coordinates / إحداثيات مرجعية غير صالحة")
    image, world = a[:, :2], a[:, 2:] * scale
    if (np.any(image < 0) or np.any(image >= shape[::-1]) or np.any(world < 0)
            or np.any(world > [width, height])):
        raise ValueError("Reference outside workspace / نقطة مرجعية خارج المساحة")
    if len(np.unique(image, axis=0)) != len(image) or len(np.unique(world, axis=0)) != len(world):
        raise ValueError("Duplicate reference / مرجع مكرر")
    return image, world


def _project(points, matrix):
    homogeneous = np.c_[points, np.ones(len(points))] @ matrix.T
    if np.any(np.abs(homogeneous[:, 2]) < 1e-10):
        raise ValueError("Unstable projection / إسقاط غير مستقر")
    return homogeneous[:, :2] / homogeneous[:, 2, None]


def rectify_alternative(gray, method, data):
    if method == "free":
        h, w = gray.shape
        return gray, dict(method=method, units="px", board=dict(width=w, height=h), px_mm=1,
                          warnings=["unscaled"], profile=None, detected={}, held=[])
    unit = UNIT_MM.get(data.get("units"))
    spacing = float(data.get("spacing", 0)) if method == "grid" else 1
    if not unit or not np.isfinite(spacing) or spacing <= 0:
        raise ValueError("Choose known units and spacing / أدخل الوحدة والمسافة المعروفتين")
    scale = unit * spacing
    width, height = [scale * float(data[k]) for k in ("width", "height")]
    if not all(10 <= v <= 10000 for v in (width, height)):
        raise ValueError("Workspace size outside limits / أبعاد المساحة خارج الحدود")
    src, dst = _points(data.get("fit"), 2 if method == "scale" else 4, gray.shape, width, height, scale)
    held, reference = _points(data.get("checks"), 2, gray.shape, width, height, scale)
    if set(map(tuple, src)) & set(map(tuple, held)) or set(map(tuple, dst)) & set(map(tuple, reference)):
        raise ValueError("Verification points must be independent / نقاط التحقق يجب أن تكون مستقلة")
    if max(np.linalg.norm(v-reference[0]) for v in reference[1:]) < .15 * min(width, height):
        raise ValueError("Separate the verification points / باعد بين نقاط التحقق")
    if method == "scale":
        if data.get("already_rectified") is not True:
            raise ValueError("Confirm an already rectified image / أكّد أن الصورة مصححة مسبقًا")
        source_centre, target_centre = src.mean(axis=0), dst.mean(axis=0)
        a, b = src-source_centre, dst-target_centre
        factor = float(np.sum(a*b)/np.sum(a*a))
        if not np.isfinite(factor) or factor <= 0:
            raise ValueError('Invalid scale direction / اتجاه المقياس غير صالح')
        x, y = target_centre-factor*source_centre
        matrix = np.array([[factor,0,x],[0,factor,y],[0,0,1]])
    else:
        coverage = cv.contourArea(cv.convexHull(dst.astype("float32"))) / (width * height)
        if coverage < .33:
            raise ValueError("Spread points around the workspace / وزّع النقاط حول مساحة العمل")
        matrix, _ = cv.findHomography(src, dst, method=0)
    if matrix is None or not np.isfinite(matrix).all() or abs(np.linalg.det(matrix)) < 1e-15:
        raise ValueError("Degenerate reference geometry / توزيع المراجع غير صالح")
    err_fit = np.linalg.norm(_project(src, matrix)-dst, axis=1)
    err_check = np.linalg.norm(_project(held, matrix)-reference, axis=1)
    uncertainty = data.get('uncertainty_mm')
    if uncertainty is not None:
        uncertainty=float(uncertainty)
        if not np.isfinite(uncertainty) or not 0 <= uncertainty <= 1:
            raise ValueError('Invalid measurement uncertainty / عدم يقين القياس غير صالح')
    if max(err_fit.max(), err_check.max()) + (uncertainty or 0) > 1:
        raise ValueError("Calibration residual exceeds 1 mm / خطأ المعايرة يتجاوز ١ مم")
    field = sampling(matrix, width, height)
    pixels = float(field["maximum"])
    w, h = round(width * pixels), round(height * pixels)
    if max(w, h) > 15000 or w*h > 50_000_000:
        raise ValueError("Rectified image exceeds size limits / الصورة المصححة تتجاوز الحدود")
    inverse = np.linalg.inv(matrix)
    frame = _project(np.array([[0, 0], [width, 0], [width, height], [0, height]]), inverse)
    if np.any(frame < -2) or np.any(frame > np.array(gray.shape[::-1])+1):
        raise ValueError("Workspace extends beyond photograph / مساحة العمل خارج الصورة")
    image = cv.warpPerspective(gray, np.diag([pixels, pixels, 1]) @ matrix, (w, h))
    report = dict(method=method, units="mm", input_unit=data["units"], spacing_mm=scale if method=="grid" else None,
                  board=dict(width=width,height=height), detected={}, held=list(range(len(held))), profile=None,
                  H=matrix.tolist(), px_mm=pixels, sampling=field, warnings=["operator_measurement"],
                  fit_points=np.c_[src,dst].tolist(), check_points=np.c_[held,reference].tolist(),
                  fit_residuals_mm=err_fit.tolist(), check_residuals_mm=err_check.tolist(),
                  fit_rms=float(np.sqrt(np.mean(err_fit**2))), check_rms=float(np.sqrt(np.mean(err_check**2))),
                  check_max=float(err_check.max()), check_mae=float(err_check.mean()),
                  uncertainty_mm=uncertainty, parent_draft=data.get("parent_draft"))
    return image, report


def grid_proposal(gray):
    """Offer an axis-aligned periodic grid only. The operator enters spacing and checks."""
    h, w = gray.shape
    factor = max(1, max(h,w)/1600)
    preview = cv.resize(gray, (round(w/factor),round(h/factor)), interpolation=cv.INTER_AREA) if factor > 1 else gray
    edges = cv.Canny(preview, 45, 120)
    lines = cv.HoughLinesP(edges, 1, np.pi/180, 60,
                          minLineLength=int(min(preview.shape)*.32), maxLineGap=15)
    if lines is None:
        return None
    vertical, horizontal = [], []
    for x,y,u,v in lines.reshape(-1,4):
        if abs(u-x) <= .008*abs(v-y):
            vertical.append((x+u)/2)
        if abs(v-y) <= .008*abs(u-x):
            horizontal.append((y+v)/2)

    def periodic(values):
        groups=[]
        for value in sorted(values):
            if groups and value-groups[-1][-1] <= 4:
                groups[-1].append(value)
            else:
                groups.append([value])
        centres=np.array([np.mean(group) for group in groups])
        gaps=np.diff(centres)
        if len(gaps)<3:
            return None
        step=np.median(gaps)
        if step<9 or np.any(np.abs(gaps-step)>max(2,step*.09)):
            return None
        return float(centres[0]*factor), float(centres[-1]*factor),len(gaps)

    x, y = periodic(vertical), periodic(horizontal)
    if x is None or y is None:
        return None
    x0,x1,cols=x
    y0,y1,rows=y
    if abs((x1-x0)/cols- (y1-y0)/rows) > .1*max((x1-x0)/cols,(y1-y0)/rows):
        return None
    return dict(width=cols,height=rows,fit=[[x0,y0,0,0],[x1,y0,cols,0],[x1,y1,cols,rows],[x0,y1,0,rows]])
