from pathlib import Path
import os
import shutil

code_dir = Path("/blossom")
data_dir = Path("/data")
output_dir = data_dir / "outputs-snakemake"
spatial_splits_dir = data_dir / "train-validation-test-biomass-geojson-files" 

os.environ["PYTHONPATH"] = str(code_dir)

timeseries_template_rothamsted = output_dir /  "timeseries-rothamsted-{}.parquet"
labels_file_rothamsted = data_dir / "biomass-measurements" / "Rothamsted_with_Average_DM_by_Date_ALL.csvRows-buffer10-colrenamed-nonan-sourcecol.geojson"

timeseries_template_ruumi = output_dir /  "timeseries-all-buffer10-{}.parquet"
labels_file_ruumi = data_dir / "biomass-measurements" / "2025-08-06-merged_datasets.geojson"

container: "ghcr.io/blossom-mdc/blossom:0.3"

rule extract_timeseries_from_rothamsted_tiles:
    input:
        satellite_tiles_dir = data_dir / "satellite-image-tiles",  # quadkey dir is found automatically
        labels_file = labels_file_rothamsted,
        image_ids_file = data_dir /  "biomass-measurements/2025-12-03-merged-and-Rothamsted_imageids.geojson", # to include the S1 orbit information
        tiles_to_use_file = data_dir / "british_isles_tiles_z10_utm-just-rothamsted.geojson",
        script = code_dir / "ml_dataset/extract_feature_timeseries.py",
        script_era5 = code_dir / "ml_dataset/extract_feature_timeseries_era5.py",
        era5_file = data_dir / "era5-weather-data" / "era5-reanalysis-british-isles-all.nc",
    output:
        str(timeseries_template_rothamsted).format("labels-dem"),
        str(timeseries_template_rothamsted).format("s1-s2_s1"),
        str(timeseries_template_rothamsted).format("s1-s2_s2"),
        str(timeseries_template_rothamsted).format("swi"),
        era5_parquet_file=str(timeseries_template_rothamsted).format("era5"),
    params:
        timeseries_parquet_path_template = str(timeseries_template_rothamsted),
    shell:
        """
        python {input.script} \
            --labels {input.labels_file} \
            --images-dir {input.satellite_tiles_dir} \
            --quadkey-polygons {input.tiles_to_use_file} \
            --s1-image-id-file {input.image_ids_file} \
            --output-pattern {params.timeseries_parquet_path_template} \
            --max-workers {workflow.cores}
        python {input.script_era5} \
            --labels {input.labels_file} \
            --era5 {input.era5_file} \
            --output {output.era5_parquet_file}
        """

rule extract_timeseries_from_ruumi_tiles:
    input:
        satellite_tiles_dir = data_dir / "satellite-image-tiles",  # quadkey dir is found automatically
        labels_file = labels_file_ruumi,
        image_ids_file = data_dir /  "biomass-measurements/2025-12-03-merged-and-Rothamsted_imageids.geojson", # to include the S1 orbit information
        tiles_to_use_file = data_dir / "british_isles_tiles_z10_utm.geojson",
        script = code_dir / "ml_dataset/extract_feature_timeseries.py",
        script_era5=code_dir / "ml_dataset/extract_feature_timeseries_era5.py",
        era5_file=data_dir / "era5-weather-data" / "era5-reanalysis-british-isles-all.nc",
    output:
        str(timeseries_template_ruumi).format("labels-dem"),
        str(timeseries_template_ruumi).format("s1-s2_s1"),
        str(timeseries_template_ruumi).format("s1-s2_s2"),
        str(timeseries_template_ruumi).format("swi"),
        era5_parquet_file=str(timeseries_template_ruumi).format("era5"),
    params:
        timeseries_parquet_path_template = str(timeseries_template_ruumi),
    shell:
        """
        python {input.script} \
            --labels {input.labels_file} \
            --images-dir {input.satellite_tiles_dir} \
            --quadkey-polygons {input.tiles_to_use_file} \
            --s1-image-id-file {input.image_ids_file} \
            --output-pattern {params.timeseries_parquet_path_template} \
            --max-workers {workflow.cores}
        python {input.script_era5} \
            --labels {input.labels_file} \
            --era5 {input.era5_file} \
            --output {output.era5_parquet_file}
        """

rule check_extracted_timeseries:
    input:
        script=code_dir / "notebooks" / "2025-12-03-check-extracted-timeseries-datasets.py",
        _labels=str(timeseries_template_ruumi).format("labels-dem"),
        _s1_timeseries=str(timeseries_template_ruumi).format("s1-s2_s1"),
        _s2_timeseries=str(timeseries_template_ruumi).format("s1-s2_s2"),
        _swi_timeseries=str(timeseries_template_ruumi).format("swi"),
        _era5_timeseries=str(timeseries_template_ruumi).format("era5")
    output:
        "2025-12-03-check-extracted-timeseries-datasets.html"
    shell:
        """
        marimo export html {input.script} -o {output} -- \
            --timeseries-dir {timeseries_template_ruumi.parent}
        """

rule create_single_date_dataset:
    input:
        script=code_dir / "ml_dataset" / "create-single-date-dataset.py",
        s1_timeseries=data_dir / "2025-12-17-outputs-snakemake-cluster" /  "timeseries-{dataset_name}-s1-s2_s1.parquet",
        s2_timeseries=data_dir / "2025-12-17-outputs-snakemake-cluster" /  "timeseries-{dataset_name}-s1-s2_s2.parquet",
        swi_timeseries=data_dir / "2025-12-17-outputs-snakemake-cluster" /  "timeseries-{dataset_name}-swi.parquet",
        era5_timeseries=data_dir / "2025-12-17-outputs-snakemake-cluster" /  "timeseries-{dataset_name}-era5.parquet",
        label_timeseries=data_dir / "2025-12-17-outputs-snakemake-cluster" /  "timeseries-{dataset_name}-labels-dem.parquet",
    output:
        output_dir / "dataset-{dataset_name}-paired-biomass-s1-single-date.parquet",
        output_dir / "dataset-{dataset_name}-paired-biomass-s2-single-date.parquet",
        output_dir / "dataset-{dataset_name}-paired-biomass-s1-s2-single-date.parquet"
    shell:
        """
        python3 {input.script} \
            --s1-input {input.s1_timeseries} \
            --s2-input {input.s2_timeseries} \
            --swi-input {input.swi_timeseries} \
            --era5-input {input.era5_timeseries} \
            --labels-input {input.label_timeseries} \
            --dataset-name {wildcards.dataset_name} \
            --output-dir {output_dir}
        """

rule filter_single_date_dataset:
    input:
        script=code_dir / "notebooks" / "filter-paired-dataset.py",
        dataset=output_dir / "dataset-{dataset}-paired-biomass-{modality}-single-date.parquet",
    output:
        dataset = output_dir / "dataset-{dataset}-paired-biomass-{modality}-single-date-filtered.parquet",
    shell:
        """
        python3 {input.script} \
            --dataset-name {wildcards.dataset} \
            --paired-dataset-input {input.dataset} \
            --paired-dataset-output {output.dataset} \
            --crs epsg:27700 \
            --minimum-field-size-ha 0.1
        """

rule paper_plots:
    input:
        script=code_dir / "notebooks" / "biomass-dataset-statistics.py",
        rothamsted_biomass_csv=data_dir / "2025-11-20 rothamsted data analysis/summary_data.csv",
        rothamsted_field_outlines_file=data_dir / "2025-11-20 rothamsted data analysis/Rothamsted_geometry.geojsonl",
        agrinet_raw=data_dir / "test-training-data/converted-to-geojson/agrinet-data/merged_biomass_data.geojson",
        ruumi_diligent_raw = data_dir / "test-training-data/converted-to-geojson/ruumi-diligent-farmers/diligent_farmers_2025-05-13T11_54_18_merged_biomass_data_fixed.geojson",
        ruumi_unknown_raw=data_dir / "test-training-data/converted-to-geojson/ruumi-farmers-unknown-diligence/ruumi___diligence_unknowndata.geojson",
        merged_dataset=data_dir/"biomass-measurements/2025-11-28-merged_datasets-and-Rothamsted_renamed-source-added-buffer10.geojson",
    output: output_dir / "biomass-dataset-statistics.html"
    shell:
        """
        marimo export html {input.script} \
            -o {output} \
            -- --figures-out-dir {output_dir} \
               --rothamsted-biomass-csv "{input.rothamsted_biomass_csv}" \
               --rothamsted-field-outlines-file "{input.rothamsted_field_outlines_file}" \
               --agrinet-raw-input {input.agrinet_raw} \
               --ruumi-diligent-raw-input {input.ruumi_diligent_raw} \
               --ruumi-unknown-raw-input {input.ruumi_unknown_raw} \
               --merged-datasets-input {input.merged_dataset}
        """

rule plots_gap_distribution:
    input:
        script=code_dir / "notebooks" / "gaps-in-the-timeseries.py",
        s1_timeseries_file = data_dir / "2025-12-17-outputs-snakemake-cluster" / "timeseries-{dataset}-s1-s2_s1.parquet",
        s2_timeseries_file = data_dir / "2025-12-17-outputs-snakemake-cluster" / "timeseries-{dataset}-s1-s2_s2.parquet",
    output:
        notebook = output_dir / "gaps-in-the-timeseries-{dataset}.html",
        gap_distribution_output = output_dir / "figures" / "gap-distribution-{dataset}.pdf",
    shell:
        """
        marimo export html {input.script} \
            -o  {output.notebook} \
            -- --gap-distribution-output {output.gap_distribution_output} \
               --s1-timeseries {input.s1_timeseries_file} \
               --s2-timeseries {input.s2_timeseries_file} \
               --dataset-name {wildcards.dataset}
        """

rule plots_relationship_analysis:
    input:
        script = code_dir / "notebooks" / "relationship-analysis.py",
        s1_bm_dataset=output_dir/ "dataset-{dataset}-paired-biomass-s1-single-date-filtered.parquet",
        s2_bm_dataset=output_dir/ "dataset-{dataset}-paired-biomass-s2-single-date-filtered.parquet",
        s1_s2_bm_dataset=output_dir/ "dataset-{dataset}-paired-biomass-s1-s2-single-date-filtered.parquet",
    output:
        notebook = output_dir / "relationship-analysis-{dataset}.html",
    shell:
        """
        marimo export html {input.script} \
            -o  {output.notebook} \
            -- --paired-s1-dataset {input.s1_bm_dataset} \
               --paired-s2-dataset {input.s2_bm_dataset} \
	       --paired-s1-s2-dataset {input.s1_s2_bm_dataset} \
               --figures-output-dir {output_dir}/figures \
               --dataset-name {wildcards.dataset}
        """

rule plots_feature_distributions:
    input:
        script = code_dir / "notebooks" / "2026-12-09-feature-distributions.py",
        rothamsted_s1 = output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet",
        rothamsted_s2 = output_dir / "dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet",
        rothamsted_s1_s2 = output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
        ruumi_s1 = output_dir / "dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet",
        ruumi_s2 = output_dir / "dataset-all-buffer10-paired-biomass-s2-single-date-filtered.parquet",
        ruumi_s1_s2 = output_dir / "dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
    output:
        notebook = output_dir / "feature-distributions.html",
        figure = output_dir / "figures" / "feature-distributions.pdf",
        statistics = output_dir / "feature-distribution-statistics.csv",
    shell:
        """
        marimo export html {input.script} \
            -o {output.notebook} \
            -- --rothamsted-s1 {input.rothamsted_s1} \
               --rothamsted-s2 {input.rothamsted_s2} \
               --rothamsted-s1-s2 {input.rothamsted_s1_s2} \
               --ruumi-s1 {input.ruumi_s1} \
               --ruumi-s2 {input.ruumi_s2} \
               --ruumi-s1-s2 {input.ruumi_s1_s2} \
               --figures-output-dir {output_dir}/figures \
               --statistics-output {output.statistics}
        """

rule plots_dataset_coverage:
    input:
        script = code_dir / "notebooks" / "2026-12-09-dataset-temporal-coverage.py",
        rothamsted_s1 = output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet",
        rothamsted_s2 = output_dir / "dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet",
        rothamsted_s1_s2 = output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
        ruumi_s1 = output_dir / "dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet",
        ruumi_s2 = output_dir / "dataset-all-buffer10-paired-biomass-s2-single-date-filtered.parquet",
        ruumi_s1_s2 = output_dir / "dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
    output:
        notebook = output_dir / "dataset-coverage.html",
        figures = expand(
            output_dir / "figures" / "{name}.pdf",
            name=["sample-count-month-of-year", "sample-count-timeline-ridge", "ruumi-quadkey-time-heatmap"],
        ),
    shell:
        """
        marimo export html {input.script} \
            -o {output.notebook} \
            -- --rothamsted-s1 {input.rothamsted_s1} \
               --rothamsted-s2 {input.rothamsted_s2} \
               --rothamsted-s1-s2 {input.rothamsted_s1_s2} \
               --ruumi-s1 {input.ruumi_s1} \
               --ruumi-s2 {input.ruumi_s2} \
               --ruumi-s1-s2 {input.ruumi_s1_s2} \
               --figures-output-dir {output_dir}/figures
        """

rule paired_biomass_dataset_statistics:
    input:
        output_dir / "dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet",
        output_dir / "dataset-all-buffer10-paired-biomass-s2-single-date-filtered.parquet",
        output_dir / "dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet",
        output_dir / "dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet",
        output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
        script = code_dir / "notebooks" / "paired-biomass-dataset-statistics.py",
    output:
        notebook = output_dir / "paired-biomass-dataset-statistics.html",
    shell:
        """
        marimo export html {input.script} -o  {output.notebook}
        """

####################
## Dataset splits ##
####################

rule split_ruumi_s1_s2:
    input:
        script = code_dir / "train_test_split" / "ruumi" / "40_ruumi_sar_and_optical" / "split.py",
        dataset = output_dir / f"dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
        geojson_spatial_split_train = spatial_splits_dir / "training.geojson",
        geojson_spatial_split_val = spatial_splits_dir / "validation.geojson",
        geojson_spatial_split_test = spatial_splits_dir / "test.geojson",
    output:
        train = output_dir / "train-ruumi-s1-s2.parquet",
        val = output_dir / "val-ruumi-s1-s2.parquet",
        test = output_dir / "test-ruumi-s1-s2.parquet",
    shell:
        """
        python {input.script} \
            --ml-dataset-path {input.dataset} \
            --split-folder {spatial_splits_dir} \
            --training-file "training.geojson" \
            --validation-file "validation.geojson" \
            --test-file "test.geojson" \
            --output-training-parquet {output.train} \
            --output-validation-parquet {output.val} \
            --output-test-parquet {output.test}
        """

rule split_ruumi_s1_only:
    input:
        script = code_dir / "train_test_split" / "ruumi" / "30_ruumi_only_sar" / "split.py",
        dataset = output_dir / f"dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet",        
        geojson_spatial_split_train = spatial_splits_dir / "training.geojson",
        geojson_spatial_split_val = spatial_splits_dir / "validation.geojson",
        geojson_spatial_split_test = spatial_splits_dir / "test.geojson",
    output:
        train = output_dir / "train-ruumi-s1.parquet",
        val = output_dir / "val-ruumi-s1.parquet",
        test = output_dir / "test-ruumi-s1.parquet",
    shell:
        """
        python {input.script} \
            --ml-dataset-path {input.dataset} \
            --split-folder {spatial_splits_dir} \
            --training-file "training.geojson" \
            --validation-file "validation.geojson" \
            --test-file "test.geojson" \
            --output-training-parquet {output.train} \
            --output-validation-parquet {output.val} \
            --output-test-parquet {output.test}
        """

rule split_rothamsted_s1_only:
    input:
        script = code_dir / "train_test_split" / "rothamsted" / "20_rothamsted_only_sar" / "split.py",
        dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet",
    output:
        train = output_dir / "train-rothamsted-s1.parquet",
        val = output_dir / "val-rothamsted-s1.parquet",
        test = output_dir / "test-rothamsted-s1.parquet",
    shell:
        """
        python {input.script} \
            --ml-dataset-path {input.dataset} \
            --output-train {output.train} \
            --output-val {output.val} \
            --output-test {output.test}
        """

rule split_rothamsted_s1_s2:
    input:
        script = code_dir / "train_test_split" / "rothamsted" / "30_rothamsted_sar_and_optical" / "split.py",
        dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
    output:
        train = output_dir / "train-rothamsted-s1-s2.parquet",
        val = output_dir / "val-rothamsted-s1-s2.parquet",
        test = output_dir / "test-rothamsted-s1-s2.parquet",
    shell:
        """
        python {input.script} \
            --ml-dataset-path {input.dataset} \
            --output-train {output.train} \
            --output-val {output.val} \
            --output-test {output.test}
        """

####################################
## Machine learning
#  * blossom/ml_workflows/rothamsted
#  * blossom/ml_workflows/ruumi
####################################

def get_ml_dataset_paths_rothamsted(wildcards):
    modality_ds_str_dict = {"10_only_sar": "s1", "20_sar_and_optical": "s1-s2"}
    modality_ds_str = modality_ds_str_dict[wildcards.modality]
    inputs = {"train": output_dir / f"train-rothamsted-{modality_ds_str}.parquet",
              "val": output_dir / f"val-rothamsted-{modality_ds_str}.parquet",
              "test": output_dir / f"test-rothamsted-{modality_ds_str}.parquet"}
    return inputs

rule ml_rothamsted:
    # modality is either "10_only_sar" or "20_sar_and_optical"
    input:
        unpack(get_ml_dataset_paths_rothamsted), # adds train, val test paths
        code_dir / "ml_workflows" / "utils.py", # track it as input to rerun after changes
        script = code_dir / "ml_workflows" / "rothamsted" / "{modality}" / "predict.py",
    output:
        output_dir / "ml_rothamsted/{modality}/output/results.csv",
    params:
        output_path=lambda wildcards: str(
            output_dir / f"ml_rothamsted/{wildcards.modality}/output"
            ),
    shell:
        """
        cd ml_workflows/rothamsted/{wildcards.modality}
        echo working directory: $(pwd)
        echo output_path: '{params.output_path}'
        echo {input}
        python {input.script} \
            --train-path {input.train} \
            --val-path {input.val} \
            --test-path {input.test} \
            --output_path {params.output_path}
        """

def get_ml_dataset_paths_ruumi(wildcards):
    modality_ds_str_dict = {"10_only_sar": "s1", "20_sar_and_optical": "s1-s2"}
    modality_ds_str = modality_ds_str_dict[wildcards.modality]
    dataset = "rothamsted"  # transfer evaluation target; was "all-buffer10", i.e. the ruumi data itself

    inputs = {"train": output_dir / f"train-ruumi-{modality_ds_str}.parquet",
              "val": output_dir / f"val-ruumi-{modality_ds_str}.parquet",
              "test": output_dir / f"test-ruumi-{modality_ds_str}.parquet"}
    inputs["rothamsted_full"] = output_dir / f"dataset-{dataset}-paired-biomass-{modality_ds_str}-single-date-filtered.parquet"
    return inputs

rule ml_ruumi:
    # "modality" is either "10_only_sar" or "20_sar_and_optical"
    input:
        unpack(get_ml_dataset_paths_ruumi), # get train, val, test paths
        code_dir / "ml_workflows" / "utils.py", # track it as input to rerun after changes
        script = code_dir / "ml_workflows" / "ruumi" / "{modality}" / "predict.py",
        
    output:
        output_dir / "ml_ruumi/{modality}/output/results.csv",
    params:
        output_path=lambda wildcards: str(
            output_dir / f"ml_ruumi/{wildcards.modality}/output"
            ),
    shell:
        """
        cd ml_workflows/ruumi/{wildcards.modality}
        echo working directory: $(pwd)
        echo output_path: '{params.output_path}'
        python {input.script} \
            --train-path {input.train} \
            --val-path {input.val} \
            --test-path {input.test} \
            --rothamsted-full-path {input.rothamsted_full} \
            --output_path {params.output_path}
        """

ML_RUNS = [(dataset, modality) for dataset in ["ruumi", "rothamsted"] for modality in ["10_only_sar", "20_sar_and_optical"]]
S1_ORBITS = ["all", "ascending", "descending"]

rule ml_density_csvs_for_tables_temporary:
    # TEMPORARY: rule should be removed, after the ML scripts write to correct locations
    # copies the metric csvs of the ML scripts to the flat names that create_performance_tables.py expects
    # S1-only runs try several hyperparameter settings; the one with the lowest validation RMSE per orbit is used.
    input:
        [output_dir / f"ml_{dataset}/{modality}/output/results.csv" for dataset, modality in ML_RUNS],
    output:
        [output_dir / f"density_plot_{dataset}_training_ascending_dataset_{modality}.csv" for dataset, modality in ML_RUNS],
    run:
        import pandas as pd

        for dataset, modality in ML_RUNS:
            run_dir = output_dir / f"ml_{dataset}/{modality}/output"
            results = pd.read_csv(run_dir / "results.csv")
            for orbit in S1_ORBITS:
                if modality == "10_only_sar":
                    trials = results[results["setting"].str.startswith(orbit + "_")]
                    assert len(trials) > 0, ("no trials found", dataset, modality, orbit)
                    hyperparameters = trials.loc[trials["rmse_val"].idxmin(), "setting"][len(orbit) + 1:]
                for split in ["training", "validation", "test", "rothamsted"]:
                    if modality == "10_only_sar":
                        source = run_dir / split / f"density_plot_{orbit}_dataset_{hyperparameters}.csv"
                    else:
                        source = run_dir / f"density_plot_{split}_{orbit}_dataset.csv"
                    if source.exists():  # rothamsted-trained runs have only training and validation
                        shutil.copy(source, output_dir / f"density_plot_{dataset}_{split}_{orbit}_dataset_{modality}.csv")

def copy_best_density_plots(run_dir: Path, orbit: str, splits: list[str]) -> None:
    # S1-only runs try several hyperparameter settings; the one with the lowest validation RMSE is the best one
    import pandas as pd

    results = pd.read_csv(run_dir / "results.csv")
    trials = results[results["setting"].str.startswith(orbit + "_")]
    assert len(trials) > 0, ("no trials found", run_dir, orbit)
    hyperparameters = trials.loc[trials["rmse_val"].idxmin(), "setting"][len(orbit) + 1 :]
    for split in splits:
        source = run_dir / split / f"density_plot_{orbit}_dataset_{hyperparameters}.png"
        assert source.exists(), ("density plot of the best model missing", source)
        short_name = "best" if len(splits) == 1 else f"{split}_best"
        shutil.copy(source, run_dir / f"density_plot_{orbit}_dataset_{short_name}.png")

rule best_density_plot_rothamsted:
    # paper figure: density plot of the best SAR-only Rothamsted model (ascending orbit) on the validation set
    input:
        output_dir / "ml_rothamsted/10_only_sar/output/results.csv",
    output:
        output_dir / "ml_rothamsted/10_only_sar/output/density_plot_ascending_dataset_best.png",
    run:
        copy_best_density_plots(Path(input[0]).parent, "ascending", ["validation"])

rule best_density_plot_rothamsted_sar_optical:
    # paper figure: SAR+optical Rothamsted model (ascending orbit) on the validation set
    # predict.py tries a single hyperparameter setting, so its plot is already the best one
    input:
        # the plot itself is an undeclared side output of ml_rothamsted, so depend on results.csv to trigger that rule
        output_dir / "ml_rothamsted/20_sar_and_optical/output/results.csv",
    output:
        output_dir / "ml_rothamsted/20_sar_and_optical/output/density_plot_validation_ascending_dataset_best.png",
    run:
        shutil.copy(Path(input[0]).parent / "density_plot_validation_ascending_dataset.png", output[0])

rule best_density_plots_ruumi:
    # paper figure: density plots of the best SAR-only ruumi model (ascending orbit) on validation, test and Rothamsted
    input:
        output_dir / "ml_ruumi/10_only_sar/output/results.csv",
    output:
        expand(
            output_dir / "ml_ruumi/10_only_sar/output/density_plot_ascending_dataset_{split}_best.png",
            split=["validation", "test", "rothamsted"],
        ),
    run:
        copy_best_density_plots(Path(input[0]).parent, "ascending", ["validation", "test", "rothamsted"])

rule ml_model_performance_tables:
    input:
        output_dir / "density_plot_ruumi_training_ascending_dataset_10_only_sar.csv",
        output_dir / "density_plot_ruumi_training_ascending_dataset_20_sar_and_optical.csv",
        output_dir / "density_plot_rothamsted_training_ascending_dataset_10_only_sar.csv",
        output_dir / "density_plot_rothamsted_training_ascending_dataset_20_sar_and_optical.csv",
        script = code_dir / "ml_workflows" / "create_performance_tables.py",
    output:
        notebook = output_dir / "ml-performance-tables.html",
    shell:
        """
        marimo export html {input.script} \
            -o  {output.notebook} \
            -- --snakemake-dir {output_dir}
        """

rule ml_plot_rf_timeseries_rothamsted:
    input:
        script = code_dir / "notebooks" / "plot_rf_timeseries.py",
        s1_dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet",
        s1_s2_dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
    output:
        notebook = output_dir / "plot_rf_timeseries.html",
        figure = output_dir / "rf_timeseries_plots_rothamsted.png",
    shell:
        """
        marimo export html {input.script} \
            -o {output.notebook} \
            -- --s1-file {input.s1_dataset} \
            --s1-s2-file {input.s1_s2_dataset} \
            --output-figure {output.figure}
        """

####################################
## Catch-all rules
####################################

rule all_ml:
    input:
        output_dir / "ml_ruumi/10_only_sar/output/results.csv", # and a lot of other files
        output_dir / "ml_ruumi/20_sar_and_optical/output/results.csv", # and a lot of other files
        output_dir / "ml_rothamsted/10_only_sar/output/results.csv",
        output_dir / "ml_rothamsted/20_sar_and_optical/output/results.csv",
        output_dir / "ml-performance-tables.html",
        rules.best_density_plot_rothamsted.output,
        rules.best_density_plot_rothamsted_sar_optical.output,
        rules.best_density_plots_ruumi.output,
        output_dir / "rf_timeseries_plots_rothamsted.png",

rule all_rothamsted:
    # everything that works with the public Rothamsted data only (used by the GitHub Action)
    input:
        output_dir / "ml_rothamsted/10_only_sar/output/results.csv",
        output_dir / "ml_rothamsted/20_sar_and_optical/output/results.csv",
        rules.best_density_plot_rothamsted.output,
        rules.best_density_plot_rothamsted_sar_optical.output,
        output_dir / "rf_timeseries_plots_rothamsted.png",
        output_dir / "relationship-analysis-rothamsted.html",
        output_dir / "gaps-in-the-timeseries-rothamsted.html",
        output_dir / "dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet"

rule all_splits:
    input:
        rules.split_rothamsted_s1_s2.output.train,
        rules.split_rothamsted_s1_only.output.train,
        rules.split_ruumi_s1_only.output.train,
        rules.split_ruumi_s1_s2.output.train

rule all_figures:
    input:
        output_dir / "dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet",
        output_dir/ "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir/ "dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir / "biomass-dataset-statistics.html",
        output_dir / "gaps-in-the-timeseries-rothamsted.html",
        output_dir / "gaps-in-the-timeseries-all-buffer10.html",
        output_dir / "relationship-analysis-rothamsted.html",
        output_dir / "relationship-analysis-all-buffer10.html",
        rules.paired_biomass_dataset_statistics.output,
        rules.plots_feature_distributions.output,
        rules.plots_dataset_coverage.output,


rule all_data_extract:
    input:
        rules.extract_timeseries_from_rothamsted_tiles.output,
        rules.extract_timeseries_from_ruumi_tiles.output,
        output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir / "dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir / "2025-12-16-dataset-all-paired-biomass-s1-single-date-filtered.parquet",
        output_dir / "2025-12-16-dataset-all-paired-biomass-s2-single-date-filtered.parquet",
        output_dir / "2025-12-16-dataset-all-paired-biomass-s1-s2-single-date-filtered.parquet",
        output_dir / "biomass-dataset-statistics.html",
        output_dir / "gaps-in-the-timeseries-rothamsted.html",
        output_dir / "gaps-in-the-timeseries-all-buffer10.html",
        output_dir / "relationship-analysis-rothamsted.html",
        output_dir / "relationship-analysis-all-buffer10.html",

