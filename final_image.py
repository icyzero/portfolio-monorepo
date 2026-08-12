
from casatools import image
import matplotlib.pyplot as plt
import numpy as np

ia = image()
ia.open('outputs/final/tclean_multiscale_fine.image')
img = np.squeeze(ia.getchunk())
ia.close()

center = img.shape[0]//2
zoom = 60
crop = img[center-zoom:center+zoom, center-zoom:center+zoom]

plt.figure(figsize=(8,7))
im = plt.imshow(crop, cmap='inferno', origin='lower')
plt.colorbar(im, label='Flux (Jy/beam)')
plt.title('TW Hya - Final CLEAN Image (ALMA Band 7)\nmultiscale, scales=[0,3,7], threshold=8mJy')
plt.xlabel('Pixel (RA direction)')
plt.ylabel('Pixel (Dec direction)')
plt.tight_layout()
plt.savefig('images/final_image.png', dpi=150, bbox_inches='tight')
print('저장 완료: images/final_image.png')
