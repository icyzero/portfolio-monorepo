from casatools import image
import numpy as np
import matplotlib.pyplot as plt

ia = image()

def load_casa_image(path):
    ia.open(path)
    data = ia.getchunk()  # shape 보통 (nx, ny, npol, nchan)
    ia.close()
    return np.squeeze(data)

tclean_dirty = load_casa_image('tclean_dirty.image')
tclean_cleaned = load_casa_image('tclean_cleaned.image')
manual_dirty = np.load('data_arrays/dirty_image_manual.npy')

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

def show(ax, img, title):
    center_x, center_y = img.shape[0]//2, img.shape[1]//2
    zoom = min(60, center_x, center_y)
    crop = img[center_x-zoom:center_x+zoom, center_y-zoom:center_y+zoom]
    im = ax.imshow(crop, cmap='inferno', origin='lower')
    ax.set_title(title)
    plt.colorbar(im, ax=ax, fraction=0.046)

show(axes[0], manual_dirty, 'Manual Dirty Image (어제)')
show(axes[1], tclean_dirty, 'tclean niter=0 (오늘)')
show(axes[2], tclean_cleaned, 'tclean CLEANed (오늘)')

plt.tight_layout()
plt.savefig('images/comparison_three.png', dpi=150, bbox_inches='tight')
print("저장 완료: comparison_three.png")
