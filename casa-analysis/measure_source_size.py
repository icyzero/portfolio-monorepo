
"""
imfit()으로 최종 CLEAN 이미지의 중심 소스에 2D 가우시안 피팅.
FWHM(major/minor axis)을 arcsec 단위로 얻고, 거리 환산해 au로 변환.
"""
from casatasks import imfit
import numpy as np

imagename = 'outputs/final/tclean_multiscale_fine.image'

# 중심 소스 주변 영역으로 피팅 범위 제한 (pixel box)
# imsize=512 기준 중심(256,256) 근방 +-60px 박스
box = '196,196,316,316'

result = imfit(
    imagename=imagename,
    box=box
)

comp = result['results']['component0']

# 피팅된 형태(shape) 정보 - deconvolved(빔 효과 제거된) 값 사용
shape = comp['shape']
major = shape['majoraxis']  # dict: {'value':..., 'unit':...}
minor = shape['minoraxis']
pa = shape['positionangle']

print("=== imfit 결과 (convolved, 관측된 그대로) ===")
print(f"Major axis: {major['value']:.4f} {major['unit']}")
print(f"Minor axis: {minor['value']:.4f} {minor['unit']}")
print(f"Position angle: {pa['value']:.2f} {pa['unit']}")

# deconvolved 결과 (빔 크기를 뺀, 실제 소스 고유 크기)
if 'deconvolved' in result['results']['component0']:
    dshape = result['results']['component0']['deconvolved']['shape']
    dmajor = dshape['majoraxis']
    dminor = dshape['minoraxis']
    print("\n=== Deconvolved (빔 효과 제거, 실제 소스 크기) ===")
    print(f"Major axis: {dmajor['value']:.4f} {dmajor['unit']}")
    print(f"Minor axis: {dminor['value']:.4f} {dminor['unit']}")

# ---------- Step 2: 거리 환산 (au) ----------
distance_pc = 60.0  # TW Hya 거리 근사값

def arcsec_to_au(arcsec, distance_pc):
    return arcsec * distance_pc  # 1 au = 1 arcsec at 1 pc (정의상)

major_arcsec = major['value'] if major['unit'] == 'arcsec' else None
if major_arcsec is not None:
    major_au = arcsec_to_au(major_arcsec, distance_pc)
    minor_au = arcsec_to_au(minor['value'], distance_pc)
    print(f"\n=== au 환산 (거리 {distance_pc} pc 가정) ===")
    print(f"Major axis: {major_au:.2f} au")
    print(f"Minor axis: {minor_au:.2f} au")
    print(f"반경(major/2): {major_au/2:.2f} au")

print("\n전체 결과 딕셔너리는 아래 참고:")
print(result['results']['component0'].keys())

print("\n=== 추가 확인 ===")
print("ispoint:", comp['ispoint'])
print("\n전체 component0 내용:")
import json
print(json.dumps(comp, indent=2, default=str))
