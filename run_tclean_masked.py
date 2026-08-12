
from casatasks import tclean

# 이미지 중심(pixel 256,256) 기준 반경 20픽셀 원형 마스크
# 소스가 zoom(60,60) 부근에 있었으므로, imsize=512의 중심 부근에 해당
tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_masked',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    deconvolver='hogbom',
    usemask='user',
    mask='circle[[256pix,256pix],20pix]',
    interactive=False
)
print("완료: tclean_masked.image 생성됨")
