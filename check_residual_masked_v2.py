from casatools import image
import matplotlib.pyplot as plt
import numpy as np

ia = image()
ia.open('tclean_masked_v2.residual')
residual = np.squeeze(ia.getchunk())
ia.close()

center = residual.shape[0]//2
zoom = 60
crop = residual[center-zoom:center+zoom, center-zoom:center+zoom]

plt.figure(figsize=(7,6))
plt.imshow(crop, cmap='inferno', origin='lower')
plt.colorbar(label='Flux (residual)')
plt.title('Residual after CLEAN (mask r=45px, hogbom)')
plt.savefig('images/residual_masked_v2.png', dpi=150, bbox_inches='tight')
print("저장 완료: residual_masked_v2.png")
print(f"Residual RMS: {np.std(residual):.6f}")
print(f"Residual max: {np.max(np.abs(residual)):.6f}")
