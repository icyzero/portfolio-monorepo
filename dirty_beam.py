"""
Dirty Beam (PSF) 계산
UV 샘플링 함수를 그대로 역FFT하면 dirty beam이 나온다는 원리를 직접 확인.
"""
from casatools import table
import matplotlib.pyplot as plt
import numpy as np

vis = 'data/twhya_calibrated.ms'
freq_hz = 372.5e9  # 관측 주파수 (Hz), listobs에서 확인한 값 기준
c = 2.99792458e8   # 광속 (m/s)
wavelength = c / freq_hz  # 파장 (m)

# ---------- Step 1: UVW 읽고 파장 단위로 정규화 ----------
tb = table()
tb.open(vis)
uvw = tb.getcol('UVW')       # (3, nrows), 단위: meters
field_id = tb.getcol('FIELD_ID')
tb.close()

target_field = 5  # TW Hya 실제 관측 데이터
mask = field_id == target_field
u = uvw[0][mask]
v = uvw[1][mask]

# 켤레 대칭 baseline 포함 (u,v)와 (-u,-v)
u_all = np.concatenate([u, -u])
v_all = np.concatenate([v, -v])

# 파장 단위로 정규화 (lambda 단위 = wavelengths)
u_lambda = u_all / wavelength
v_lambda = v_all / wavelength

print(f"파장: {wavelength*1000:.3f} mm")
print(f"u 범위: {u_lambda.min():.1f} ~ {u_lambda.max():.1f} lambda")
print(f"v 범위: {v_lambda.min():.1f} ~ {v_lambda.max():.1f} lambda")

# ---------- Step 2: 2D 그리드에 매핑 ----------
grid_size = 512
uv_max = max(np.abs(u_lambda).max(), np.abs(v_lambda).max()) * 1.1  # 여유 10%

sampling_grid = np.zeros((grid_size, grid_size), dtype=np.float64)

# u,v를 그리드 인덱스로 변환 (nearest-neighbor)
u_idx = ((u_lambda + uv_max) / (2 * uv_max) * grid_size).astype(int)
v_idx = ((v_lambda + uv_max) / (2 * uv_max) * grid_size).astype(int)

# 그리드 범위 안에 있는 점만 사용
valid = (u_idx >= 0) & (u_idx < grid_size) & (v_idx >= 0) & (v_idx < grid_size)
u_idx = u_idx[valid]
v_idx = v_idx[valid]

# 샘플링 함수: 점이 있으면 1 (겹치는 경우도 1로 유지 — 바이너리 마스크)
sampling_grid[v_idx, u_idx] = 1.0

n_filled = np.sum(sampling_grid > 0)
print(f"채워진 그리드 셀 수: {n_filled} / {grid_size*grid_size} ({100*n_filled/grid_size**2:.2f}%)")

# ---------- Step 3: FFT로 dirty beam 계산 ----------
dirty_beam = np.fft.ifftshift(np.fft.ifft2(np.fft.fftshift(sampling_grid)))
dirty_beam = np.abs(dirty_beam)
dirty_beam_norm = dirty_beam / dirty_beam.max()  # 피크값 1로 정규화 (관례)

# ---------- 시각화 ----------
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# 왼쪽: UV 샘플링 함수
axes[0].imshow(sampling_grid, cmap='gray', origin='lower')
axes[0].set_title('UV Sampling Function')
axes[0].set_xlabel('u (grid index)')
axes[0].set_ylabel('v (grid index)')

# 오른쪽: Dirty Beam (중심부 확대)
center = grid_size // 2
zoom = 60  # 중심에서 +-60 픽셀만 확대해서 보기 (side lobe 잘 보이도록)
im = axes[1].imshow(
    dirty_beam_norm[center-zoom:center+zoom, center-zoom:center+zoom],
    cmap='viridis', origin='lower'
)
axes[1].set_title('Dirty Beam (PSF), zoomed center')
plt.colorbar(im, ax=axes[1], label='Normalized amplitude')

plt.tight_layout()
plt.savefig('images/dirty_beam.png', dpi=150, bbox_inches='tight')
print("저장 완료: images/dirty_beam.png")
