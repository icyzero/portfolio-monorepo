
"""
Dirty Image 계산
UV 그리드에 실제 visibility 값(DATA 컬럼)을 얹어서 역FFT -> dirty image.
dirty_beam.py와 동일한 그리드 설정을 재사용해 두 결과를 비교 가능하게 함.
"""
from casatools import table
import matplotlib.pyplot as plt
import numpy as np

vis = 'data/twhya_calibrated.ms'
freq_hz = 372.5e9
c = 2.99792458e8
wavelength = c / freq_hz

# ---------- UVW + DATA 함께 읽기 ----------
tb = table()
tb.open(vis)
uvw = tb.getcol('UVW')            # (3, nrows)
field_id = tb.getcol('FIELD_ID')
data = tb.getcol('DATA')          # (npol, nchan, nrows), complex
flag = tb.getcol('FLAG')          # (npol, nchan, nrows), bool - True면 사용 불가
tb.close()

target_field = 5
mask = field_id == target_field

u = uvw[0][mask]
v = uvw[1][mask]
data_t = data[:, :, mask]         # (npol, nchan, nrows_target)
flag_t = flag[:, :, mask]

print(f"DATA shape (npol, nchan, nrows): {data_t.shape}")

# 채널 평균 (continuum 이미지처럼 취급) — flag된 채널은 제외
# 두 편광(XX, YY 등) 평균도 같이 -> Stokes I 근사
data_avg = np.ma.masked_array(data_t, mask=flag_t)
vis_per_row = data_avg.mean(axis=(0, 1))  # (nrows_target,) complex, flagged 값 자동 제외
valid_vis = ~np.ma.getmaskarray(vis_per_row)

u_v = u[valid_vis]
v_v = v[valid_vis]
vis_v = np.array(vis_per_row[valid_vis])

print(f"유효 visibility row 수: {len(vis_v)}")

# 켤레 대칭: (u,v)의 visibility는 V, (-u,-v)의 visibility는 conj(V)
u_all = np.concatenate([u_v, -u_v])
v_all = np.concatenate([v_v, -v_v])
vis_all = np.concatenate([vis_v, np.conj(vis_v)])

u_lambda = u_all / wavelength
v_lambda = v_all / wavelength

# ---------- 그리드 설정 (dirty_beam.py와 동일하게) ----------
grid_size = 512
uv_max = max(np.abs(u_lambda).max(), np.abs(v_lambda).max()) * 1.1

vis_grid = np.zeros((grid_size, grid_size), dtype=np.complex128)
weight_grid = np.zeros((grid_size, grid_size), dtype=np.float64)

u_idx = ((u_lambda + uv_max) / (2 * uv_max) * grid_size).astype(int)
v_idx = ((v_lambda + uv_max) / (2 * uv_max) * grid_size).astype(int)

valid = (u_idx >= 0) & (u_idx < grid_size) & (v_idx >= 0) & (v_idx < grid_size)
u_idx = u_idx[valid]
v_idx = v_idx[valid]
vis_valid = vis_all[valid]

# 같은 셀에 여러 visibility가 떨어지면 누적 후 평균 (natural weighting 근사)
np.add.at(vis_grid, (v_idx, u_idx), vis_valid)
np.add.at(weight_grid, (v_idx, u_idx), 1.0)

nonzero = weight_grid > 0
vis_grid[nonzero] /= weight_grid[nonzero]

# ---------- FFT로 dirty image 계산 ----------
dirty_image = np.fft.ifftshift(np.fft.ifft2(np.fft.fftshift(vis_grid)))
dirty_image = np.real(dirty_image)  # 물리적으로 실수부가 밝기(intensity)에 대응
np.save('data_arrays/dirty_image_manual.npy', dirty_image)

# ---------- 시각화 ----------
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

center = grid_size // 2
zoom = 60

im0 = axes[0].imshow(
    weight_grid[center-zoom:center+zoom, center-zoom:center+zoom],
    cmap='gray', origin='lower'
)
axes[0].set_title('UV Sampling (weight per cell), zoomed')
plt.colorbar(im0, ax=axes[0])

im1 = axes[1].imshow(
    dirty_image[center-zoom:center+zoom, center-zoom:center+zoom],
    cmap='inferno', origin='lower'
)
axes[1].set_title('Dirty Image, zoomed center')
plt.colorbar(im1, ax=axes[1], label='Flux (arbitrary units)')

plt.tight_layout()
plt.savefig('images/dirty_image.png', dpi=150, bbox_inches='tight')
np.save('data_arrays/dirty_image_manual.npy', dirty_image)
print("저장 완료: images/dirty_image.png")
