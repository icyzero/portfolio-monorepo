
import numpy as np

# imfit 결과 (convolved, 관측된 그대로)
obs_major = 1.2059933356556405  # arcsec
obs_minor = 1.182296772012147   # arcsec

# 이미지의 restoring beam
beam_major = 0.6086301803588867  # arcsec
beam_minor = 0.47040456533432007 # arcsec

# 가우시안 quadrature subtraction: deconvolved^2 = observed^2 - beam^2
def deconvolve(obs, beam):
    diff_sq = obs**2 - beam**2
    if diff_sq < 0:
        return None  # 소스가 빔보다 작아서 deconvolve 불가 -> 사실상 unresolved
    return np.sqrt(diff_sq)

dec_major = deconvolve(obs_major, beam_major)
dec_minor = deconvolve(obs_minor, beam_minor)

print("=== Deconvolved (빔 효과 제거, 실제 소스 고유 크기) ===")
print(f"Major axis: {dec_major:.4f} arcsec" if dec_major else "Major axis: 계산 불가 (빔보다 작음)")
print(f"Minor axis: {dec_minor:.4f} arcsec" if dec_minor else "Minor axis: 계산 불가 (빔보다 작음)")

distance_pc = 60.0
if dec_major:
    major_au = dec_major * distance_pc
    minor_au = dec_minor * distance_pc
    print(f"\n=== au 환산 (거리 {distance_pc} pc) ===")
    print(f"Major axis (지름): {major_au:.2f} au")
    print(f"Minor axis (지름): {minor_au:.2f} au")
    print(f"반경(major/2): {major_au/2:.2f} au")
