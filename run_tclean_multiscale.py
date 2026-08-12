
from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_multiscale',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    deconvolver='multiscale',
    scales=[0, 5, 10],   # 가장 큰 스케일을 15->10으로 낮춰 발산 경고 완화
    interactive=False
)
print("완료: tclean_multiscale.image 생성됨")
