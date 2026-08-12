
"""
UV Coverage Visualization
Measurement Set의 UVW 컬럼을 직접 읽어서 UV 평면 커버리지를 시각화합니다.
"""
from casatools import table
import matplotlib.pyplot as plt
import numpy as np

vis = 'data/twhya_calibrated.ms'

# UVW 컬럼 읽기 (단위: meters)
tb = table()
tb.open(vis)
uvw = tb.getcol('UVW')  # shape: (3, nrows) -> u, v, w
field_id = tb.getcol('FIELD_ID')
tb.close()

u = uvw[0]
v = uvw[1]

# TW Hya (field 5)만 필터링 — 과학 타겟 관측 데이터만 보기 위함
target_field = 5
mask = field_id == target_field
u_target = u[mask]
v_target = v[mask]

print(f"전체 row 수: {len(u)}")
print(f"TW Hya (field {target_field}) row 수: {len(u_target)}")

# UV 좌표는 대칭이므로 (u,v)와 (-u,-v) 둘 다 표시 (복소켤레 baseline)
plt.figure(figsize=(8, 8))
plt.scatter(u_target, v_target, s=1, alpha=0.3, color='steelblue')
plt.scatter(-u_target, -v_target, s=1, alpha=0.3, color='steelblue')
plt.xlabel('u (meters)')
plt.ylabel('v (meters)')
plt.title('UV Coverage — TW Hya (ALMA Band 7)')
plt.axis('equal')
plt.grid(alpha=0.3)
plt.savefig('images/uv_coverage.png', dpi=150, bbox_inches='tight')
print("저장 완료: uv_coverage.png")
