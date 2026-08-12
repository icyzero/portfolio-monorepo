
from casatasks import tclean

tclean(
    vis='data/twhya_calibrated.ms',
    field='5',
    imagename='tclean_masked_v2',
    imsize=512,
    cell='0.1177arcsec',
    niter=10000,
    threshold='0.008Jy',
    weighting='natural',
    specmode='mfs',
    deconvolver='hogbom',
    usemask='user',
    mask='circle[[256pix,256pix],45pix]',
    interactive=False
)
print("완료: tclean_masked_v2.image 생성됨")
