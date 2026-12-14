blossom 🌷 
==========

Blossom is a research project to estimate the biomass of pastures using remote sensing data, especially using Sentinel-1 SAR backscatter data.
The acronym stands for Biomass in Landscapes Observed via Satellite Sensing of Meadows.

## Snakemake with apptainer

```shell
apptainer exec \
   --bind=/home/trossbe/dev/blossom-public:/blossom \
   --bind=/home/trossbe/scratch/blossom:/data \
   --workdir=/blossom \
   docker://ghcr.io/blossom-mdc/blossom:0.3 \
   poetry run snakemake \
    --cores 4 \
    -q rules \
    --snakefile /blossom/Snakefile all_figures
```
