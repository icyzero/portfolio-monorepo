
from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_multiscale_fine',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    deconvolver='multiscale',
    scales=[0, 3, 7],
    interactive=False
)
print("완료: tclean_multiscale_fine.image 생성됨")
