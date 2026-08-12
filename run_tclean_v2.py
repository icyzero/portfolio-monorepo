
from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_cleaned_v2',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    interactive=False
)
print("완료: tclean_cleaned_v2.image 생성됨")
