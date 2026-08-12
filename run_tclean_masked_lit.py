# 문헌값 기준 반경: 1.1 arcsec / 0.1177 arcsec/px ≈ 9.3px, 여유 두고 12px로 설정

from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_masked_lit',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    deconvolver='hogbom',
    usemask='user',
    mask='circle[[256pix,256pix],12pix]',
    interactive=False
)
print("완료: tclean_masked_lit.image 생성됨")
