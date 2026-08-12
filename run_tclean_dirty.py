from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_dirty',
    imsize=512,
    cell='0.1177arcsec',     # <- 위에서 계산한 값으로 교체하세요
    niter=0,
    weighting='natural',
    specmode='mfs',
    interactive=False
)
print("완료: tclean_dirty.image 생성됨")
