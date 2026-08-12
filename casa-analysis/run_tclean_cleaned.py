from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_cleaned',
    imsize=512,
    cell='0.1177arcsec',     # <- Step 1과 동일하게 맞추세요
    niter=1000,
    weighting='natural',
    specmode='mfs',
    interactive=False
)
print("완료: tclean_cleaned.image 생성됨")
