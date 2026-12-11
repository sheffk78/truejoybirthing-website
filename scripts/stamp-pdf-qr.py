#!/usr/bin/env python3
"""Stamp the Joyful Birth Plan PDF with an app-download QR + caption.

NON-DESTRUCTIVE REWRITE (2026-12-11) of the Sep-4-stamp machinery.

    python3 scripts/stamp-pdf-qr.py

The OLD implementation (pypdf PdfWriter.merge_page + reportlab) re-serialized
the whole file and injected a NON-EMBEDDED Helvetica font entry — the exact
damage that garbled the birth-plan PDF for some viewers (incident
2026-12-11, fixed by restoring the clean original in e156416e).

This rewrite adds NO font objects and NO content re-serialization:
  * QR + caption are composited into ONE RGBA raster (caption drawn into the
    pixels with the site's own Source Sans 3 face).
  * The raster rides in an /SMask'd image XObject placed by a single `cm/Do`
    content operator on the LAST page only.
  * The stamp page is merged with literal `qpdf --overlay` (qpdf rewrites
    structure losslessly; it does not re-encode content streams).
  * The file is replaced only after the FULL verify battery passes:
    pdffonts identical to original, page count stable, pages 1..N-1 render
    pixel-identical, page N pixel-identical outside the stamp rectangle,
    QR decodes at 150dpi from the stamped file.
  * Idempotent: skips if the stamp QR already decodes from the last page.

Requires: qrcode, pillow, pikepdf, fontTools+brotli (woff2->ttf), qpdf,
poppler (pdftoppm/pdffonts), opencv-python.
"""
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pikepdf
import qrcode
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from pikepdf import Array, Dictionary, Name
from pypdf import PdfReader

URL = 'https://truejoybirthing.com/app?src=pdf-qr'
CAPTION = 'Build your plan in the app'
FONT_SRC = 'public/fonts/source-sans-3-latin.woff2'

PDF_PT = 612.0, 792.0          # page size (pt)
DPI = 300.0
PT = DPI / 72.0                # px per pt

# Stamp block (pt, PDF coords, bottom-left anchored): x 40..128, y 30..116.
# Old stamp drawn QR 72x72 at (48,42), caption baseline y=38 — kept identical.
STAMP_X0, STAMP_Y0 = 40.0, 30.0
STAMP_W, STAMP_H = 88.0, 86.0
QR_PT = 72.0                   # QR square size on page


def _pt_to_px(pt: float) -> int:
    return int(round(pt * PT))


def build_stamp_png(ttf_path: Path) -> Image.Image:
    """QR + caption composited into one RGBA raster, transparent outside."""
    w_px = _pt_to_px(STAMP_W)
    h_px = _pt_to_px(STAMP_H)
    qr_px = _pt_to_px(QR_PT)

    # QR matrix -> PIL raster directly (no qrcode image classes; deterministic)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       border=2, box_size=1)
    qr.add_data(URL)
    qr.make(fit=True)
    matrix = qr.get_matrix()  # rows incl. quiet zone
    base = Image.new('L', (len(matrix), len(matrix)), 255)
    px = base.load()
    for r, row in enumerate(matrix):
        for ccell, dark in enumerate(row):
            if dark:
                px[ccell, r] = 0
    qr_img = base.resize((qr_px, qr_px),
                         Image.Resampling.NEAREST).convert('RGBA')  # opaque card

    stamp = Image.new('RGBA', (w_px, h_px), (0, 0, 0, 0))
    # QR top-left inside stamp rect: x = (48-40)pt, y measured from raster top
    # (raster top = y 116pt): QR top 114pt -> (116-114)pt below raster top.
    qr_x = _pt_to_px(48.0 - STAMP_X0)
    qr_y = _pt_to_px((STAMP_Y0 + STAMP_H) - 114.0)
    stamp.alpha_composite(qr_img, (qr_x, qr_y))

    draw = ImageDraw.Draw(stamp)
    font = ImageFont.truetype(str(ttf_path), _pt_to_px(6.5))
    cx = _pt_to_px(84.0 - STAMP_X0)                       # caption centre x (old script)
    baseline_px = _pt_to_px((STAMP_Y0 + STAMP_H) - 38.0)  # caption baseline (old script)
    bbox = draw.textbbox((0, 0), CAPTION, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # PIL textbbox y is measured from top; place so BASELINE lands on baseline_px.
    draw.text((cx - tw // 2, baseline_px - th - bbox[1]), CAPTION,
              font=font, fill=(89, 89, 89, 255))          # 0.35 gray, like old stamp
    return stamp


def split_rgba(img: Image.Image) -> tuple[bytes, bytes]:
    """RGB bytes + gray alpha bytes (SMask pair)."""
    arr = np.asarray(img, dtype=np.uint8)
    rgb = arr[:, :, :3].tobytes()
    alpha = arr[:, :, 3].tobytes()
    return rgb, alpha


def build_stamp_pdf(stamp_png: Image.Image, out_path: Path) -> None:
    """One blank-ish PDF page carrying only the stamp image XObject.

    No fonts, no text operators — the caption lives inside the raster.
    """
    w_px, h_px = stamp_png.size
    # PDF paints raster rows top-row-first into the mapped rect (verified
    # empirically 2026-12-11: the earlier FLIP_TOP_BOTTOM "compensation"
    # vertically mirrored the stamp — caption read backwards, QR displaced;
    # caught by Jeff, who saw reversed text above the QR). Author the raster
    # in reading order (QR top, caption below) and embed it AS-IS.
    rgb_f, alpha_f = split_rgba(stamp_png)

    pdf = pikepdf.new()
    # NOTE: no manual /Filter here — streams carry raw bytes and pikepdf's
    # save-time compression encodes them correctly (declaring FlateDecode on
    # uncompressed data makes viewers silently skip the image).
    smask = pikepdf.Stream(pdf, alpha_f, Dictionary(
        Type=Name.XObject, Subtype=Name.Image, Width=w_px, Height=h_px,
        ColorSpace=Name.DeviceGray, BitsPerComponent=8,
    ))
    image = pikepdf.Stream(pdf, rgb_f, Dictionary(
        Type=Name.XObject, Subtype=Name.Image, Width=w_px, Height=h_px,
        ColorSpace=Name.DeviceRGB, BitsPerComponent=8,
        SMask=pdf.make_indirect(smask),
    ))

    x0, y0 = STAMP_X0, STAMP_Y0
    content = f'q {STAMP_W:.2f} 0 0 {STAMP_H:.2f} {x0:.2f} {y0:.2f} cm /Im0 Do Q'.encode()
    page = pdf.make_indirect(Dictionary(
        Type=Name.Page,
        MediaBox=Array([0, 0, PDF_PT[0], PDF_PT[1]]),
        Resources=Dictionary(XObject=Dictionary(Im0=image)),
        Contents=pdf.make_stream(content),
    ))
    pdf.pages.append(pikepdf.Page(page))
    pdf.save(str(out_path))


def render(pdf_path: Path, first: int, last: int, dpi: int, td: Path) -> list[Path]:
    td.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ['pdftoppm', '-f', str(first), '-l', str(last), '-r', str(dpi),
         '-png', str(pdf_path), str(td / 'pg')],
        check=True, capture_output=True)
    return sorted(td.glob('pg-*.png'))


def crop_stamp_gray(png_path: Path, dpi: int, flip: bool = False) -> np.ndarray:
    """Crop the stamp rectangle from a rendered page (top-left px coords)."""
    im = np.asarray(Image.open(png_path).convert('L'))
    sc = dpi / 72.0
    top = int((PDF_PT[1] - (STAMP_Y0 + STAMP_H)) * sc)
    bottom = int((PDF_PT[1] - STAMP_Y0) * sc)
    left = int(STAMP_X0 * sc)
    right = int((STAMP_X0 + STAMP_W) * sc)
    return im[top:bottom, left:right]


def qr_from_page(png_path: Path, dpi: int) -> str:
    det = cv2.QRCodeDetector()
    gray = crop_stamp_gray(png_path, dpi)
    big = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC) \
        if dpi <= 100 else gray
    val, _, _ = det.detectAndDecode(big)
    return val


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def verify(original: Path, stamped: Path, td: Path, ttf_path: Path) -> None:
    # 1. fonts: stamped font table must equal original's MINUS object IDs
    #    (qpdf renumbers objects when the overlay is appended; a NEW font ROW
    #    — name/type/embedding like the Sep-4 non-embedded Helvetica — still
    #    fails this check)
    fo = subprocess.run(['pdffonts', str(original)], capture_output=True, text=True).stdout
    fs = subprocess.run(['pdffonts', str(stamped)], capture_output=True, text=True).stdout
    strip_ids = lambda t: '\n'.join(' '.join(l.split()[:-2]) for l in t.splitlines())
    assert strip_ids(fo) == strip_ids(fs), \
        f'font table changed:\n--- original\n{fo}\n--- stamped\n{fs}'

    # 2. page count stable
    assert len(PdfReader(str(stamped)).pages) == len(PdfReader(str(original)).pages)

    # 3. pages 1..N-1 render pixel-identical
    n = len(PdfReader(str(original)).pages)
    ro = render(original, 1, n - 1, 100, td / 'r_orig')
    rs = render(stamped, 1, n - 1, 100, td / 'r_stamp')
    for a, b in zip(ro, rs):
        oa, ob = np.asarray(Image.open(a).convert('L')), np.asarray(Image.open(b).convert('L'))
        assert oa.shape == ob.shape, f'{a.name} render size differs'
        assert np.array_equal(oa, ob), f'{a.name} pixels differ from original!'

    # 4. page N identical OUTSIDE the stamp rect
    o_last = render(original, n, n, 150, td / 'r_orig_last')[-1]
    s_last = render(stamped, n, n, 150, td / 'r_stamp_last')[-1]
    oa = np.asarray(Image.open(o_last).convert('L')).astype(int)
    sa = np.asarray(Image.open(s_last).convert('L')).astype(int)
    assert oa.shape == sa.shape
    sc = 150 / 72.0
    top = int((PDF_PT[1] - (STAMP_Y0 + STAMP_H)) * sc)
    bottom = int((PDF_PT[1] - STAMP_Y0) * sc)
    left = int(STAMP_X0 * sc)
    right = int((STAMP_X0 + STAMP_W) * sc)
    mask = np.ones(oa.shape, bool)
    mask[top:bottom, left:right] = False
    diff = np.abs(oa - sa)
    assert (diff[mask] == 0).all(), \
        f'{int((diff[mask] > 0).sum())} px outside stamp rect changed!'

    # 5. QR decodes at 150dpi (screen-realistic)
    val = qr_from_page(s_last, 150)
    assert val == URL, f'QR decode mismatch: {val!r}'

    # 5b. ORIENTATION GATE — the rendered stamp's ink mask must match the
    #     raster AS AUTHORED and must match the vertically-MIRRORED raster
    #     clearly worse. Catches any mirror/flip deterministically.
    #     (Jeff 2026-12-11 caught the mirrored caption on the live file; the
    #     QR decodes at any rotation, so decode-only checks cannot catch it.)
    stamp_png2 = build_stamp_png(ttf_path)
    crop_img = crop_stamp_gray(s_last, 150)
    ink = crop_img < 200
    rmask = (np.asarray(stamp_png2)[:, :, 3] > 128) & \
            (np.asarray(stamp_png2.convert('L')) < 200)
    rmask_direct = np.asarray(Image.fromarray(rmask.astype(np.uint8) * 255)
                              .resize((crop_img.shape[1], crop_img.shape[0]),
                                      Image.Resampling.NEAREST)) > 128
    rmask_flip = np.asarray(Image.fromarray(np.flipud(rmask).astype(np.uint8) * 255)
                            .resize((crop_img.shape[1], crop_img.shape[0]),
                                    Image.Resampling.NEAREST)) > 128
    xor_direct = int((ink ^ rmask_direct).sum())
    xor_flip = int((ink ^ rmask_flip).sum())
    print(f'  orientation gate: xor_direct={xor_direct} xor_mirrored={xor_flip} '
          f'(ink={int(ink.sum())})')
    assert xor_direct < xor_flip * 0.5, \
        f'stamp orientation mismatch: direct xor {xor_direct} vs mirrored xor {xor_flip} — stamp renders mirrored!'
    # fidelity is renderer/AA-dependent; 50% is generous vs the ~35% ragged-edge
    # baseline measured at 150dpi — catches gross misplacement, not AA noise
    assert xor_direct < 0.5 * int(ink.sum()), \
        f'stamp render does not match authored raster (xor {xor_direct} of {int(ink.sum())} ink px)'

    # 6. text extraction unchanged (caption is raster, not text)
    to = subprocess.run(['pdftotext', str(original), '-'], capture_output=True, text=True).stdout
    ts = subprocess.run(['pdftotext', str(stamped), '-'], capture_output=True, text=True).stdout
    assert to == ts, 'extractable text changed!'

    # 7. qpdf structural check passes
    chk = subprocess.run(['qpdf', '--check', str(stamped)], capture_output=True, text=True)
    combined = (chk.stdout + chk.stderr).lower()
    assert chk.returncode == 0 and 'no syntax or stream encoding errors' in combined, \
        f'qpdf --check failed: {chk.stdout} {chk.stderr}'

    # 8. pypdf (the consumer class that broke in the incident) parses happily
    _ = PdfReader(str(stamped)).pages[n - 1].extract_text()


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    src = root / 'public' / 'true-joy-birth-plan.pdf'
    if not src.exists():
        print(f'missing {src}')
        return 1

    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)

        ttf = td / 'font.ttf'
        f = TTFont(str(root / FONT_SRC))
        f.flavor = None
        f.save(str(ttf))

        # idempotency: QR already on last page?
        n = len(PdfReader(str(src)).pages)
        last_png = render(src, n, n, 150, td / 'idem')[-1]
        if qr_from_page(last_png, 150) == URL:
            print(f'already stamped, skipping: {src}')
            return 0

        original_copy = td / 'original.pdf'
        original_copy.write_bytes(src.read_bytes())

        stamp_png = build_stamp_png(ttf)
        stamp_pdf = td / 'stamp.pdf'
        build_stamp_pdf(stamp_png, stamp_pdf)

        # qpdf overlays the stamp page onto the LAST page of the primary;
        # page count preserved. Output written to temp, swapped in only on pass.
        stamped = td / 'stamped.pdf'
        subprocess.run(
            ['qpdf', str(original_copy), '--overlay', str(stamp_pdf),
             '--to=%d' % n, '--',
             str(stamped)],
            check=True, capture_output=True)
        assert len(PdfReader(str(stamped)).pages) == n, 'page count changed'

        verify(original_copy, stamped, td, ttf)

        src.write_bytes(stamped.read_bytes())
        print(f'stamped + verified -> {src}')
        print(f'  original md5 {md5(original_copy)}')
        print(f'  stamped  md5 {md5(src)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
