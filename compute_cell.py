"""
최대 baseline 길이(파장 단위)로부터 적절한 cell size 계산.
Nyquist 기준: cell = beam_FWHM / 5 정도가 관례.
"""
from casatools import table
import numpy as np

vis = 'data/twhya_calibrated.ms'
freq_hz = 372.5e9
c = 2.99792458e8
wavelength = c / freq_hz

tb = table()
tb.open(vis)
uvw = tb.getcol('UVW')
field_id = tb.getcol('FIELD_ID')
tb.close()

mask = field_id == 5
u = uvw[0][mask]
v = uvw[1][mask]

baseline_len = np.sqrt(u**2 + v**2)  # meters
max_baseline = baseline_len.max()
max_baseline_lambda = max_baseline / wavelength

# 각분해능(빔 FWHM) 근사: 1.22 * lambda / B_max (라디안) -> arcsec
beam_fwhm_rad = 1.22 / max_baseline_lambda
beam_fwhm_arcsec = beam_fwhm_rad * 206265

# Nyquist 샘플링: 빔의 1/5 정도를 cell로 사용하는 게 관례
cell_arcsec = beam_fwhm_arcsec / 5

print(f"최대 baseline: {max_baseline:.1f} m = {max_baseline_lambda:.0f} lambda")
print(f"예상 빔 FWHM: {beam_fwhm_arcsec:.4f} arcsec")
print(f"권장 cell size: {cell_arcsec:.4f} arcsec")
