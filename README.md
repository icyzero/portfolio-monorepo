# Radio Astronomy Software Portfolio

A summer of building radio astronomy software from three different 
angles: a custom telescope control architecture, real hardware signal 
acquisition, and standard interferometric imaging on public archival 
data.

## [telescope-simulator/](./telescope-simulator)
A Python-based radio telescope control system — command lifecycle 
management, event-driven observability, and an SDR signal processing 
pipeline, built and refactored over ~150 commits (May–August 2026). 
Includes a data integrity audit (Day 146–149) that traced a set of 
astrophysical claims back through the pipeline to an unconnected 
synthetic data source, and a subsequent hardware verification process 
that isolated the true limiting factor (missing LNA) for real 21cm 
hydrogen-line detection.

## [casa-analysis/](./casa-analysis)
Interferometric imaging of public ALMA Science Verification data 
(TW Hya, Band 7) using CASA — from raw UV coverage through a 
from-scratch dirty beam/image implementation, standard `tclean` 
parameter debugging (deconvolver choice, mask size, multiscale 
stability), to a literature-grounded quantitative validation of the 
final source size.

---

Both projects share a common thread: treating a result as provisional 
until it survives direct verification — whether that means tracing a 
signal back to its hardware origin, or reconciling a measurement 
against independent literature values.
