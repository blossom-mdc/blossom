Image features calculated from the satellite data
===================================================

Sensors:
* Sentinel-1 (S1): SAR (cloud penetrating, lower resolution, higher noise, revisit 6 days of 2 satellite constellation at the equator)
* Sentinel-2 (S2): optical, multispectral (10m resolution, cloud data gaps, well correlated with surface, revisit 5 days of 2 satellite constellation at the equator)

Features:

* NDVI (normalized difference vegetation index): from optical data (NIR - red)/(NIR + red). roughly correlates with Chlorophyll content in plants/"how green
  they are". <0 water, 0-0.2/0.3 barren/no vegetation, >0.4 vegetation, 0.9 very dense vegetation. saturation (for
  high biomass?? at least high biomass in forests)
* NDMI (normalized difference moisture index): SWIR and NIR, for moisture of vegetation. (sometimes also refered to as
  NDWI normalized difference water index, but NDWI refers to another index with different used bands)
* RVI (radar vegetation index): from SAR. not really well established.  for VV/VH data: (4 * VH)/(VV + VH) (in linear scale)
* CR (cross ratio): simple VV/VH (in linear scale, becomes VV - VH in log scale)