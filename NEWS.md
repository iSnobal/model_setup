# News

Highlights model component changes per release. This is not a comprehensive list
and each linked release note should be consulted for a full list of changes.

## 20261218

### AWSM

Major changes:

* Add Zarr (Icechunk) as output format for PySnobal in [#48](https://github.com/iSnobal/awsm/pull/48)
* Clean up the command line interface and support runs shorter than one day in [#49](https://github.com/iSnobal/awsm/pull/49)
* Use the SMRF compression settings for the NetCDF output and write with multiple cores in [#47](https://github.com/iSnobal/awsm/pull/47)
* Write the log file to `awsm.log` in the run folder in [#49](https://github.com/iSnobal/awsm/pull/49)
* Remove outdated docs and scripts in [#50](https://github.com/iSnobal/awsm/pull/50)

#### Breaking changes

Renamed command line option. The short version `-sd` is unchanged.

```text
--start_date -> --single_day
```

#### New ini file parameters

```text
[files]
init_type: zarr_out (new option)

[awsm system]
output_format: netcdf|zarr
zarr_store: pysnobal.zarr (Default)
```

#### Release notes

<https://github.com/iSnobal/awsm/releases/tag/20261218>

### SMRF

* Switch NetCDF output to the faster `blosc_zstd` compression with multi-core support in [#93](https://github.com/iSnobal/smrf/pull/93)
* Keep output files open for the whole run to reduce the number of small writes in [#93](https://github.com/iSnobal/smrf/pull/93)
* HRRR - Skip loading the first forecast hour when all variables come from the sixth hour in [#92](https://github.com/iSnobal/smrf/pull/92)

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20261218>

### PySnobal

_None_

### TopoCalc

_None_

## 20261124

Upgrades all components to Python 3.14 and NumPy 2.

### Breaking changes

AWSM and SMRF require Python 3.14 or later. Existing conda environments need to be re-created.

### AWSM

* Upgrade to Python 3.14 and update test "gold" files in [#44](https://github.com/iSnobal/awsm/pull/44)

#### Release notes

<https://github.com/iSnobal/awsm/releases/tag/20261124>

### SMRF

* Upgrade to Python 3.14 and all dependent libraries in [#87](https://github.com/iSnobal/smrf/pull/87)
* Update to Pandas 3.1 and speed up HRRR loading and gridded interpolation in [#89](https://github.com/iSnobal/smrf/pull/89)
* Integrate the needed parts of the `spatialnc` library and remove it as dependency in [#86](https://github.com/iSnobal/smrf/pull/86)

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20261124>

### PySnobal

* Upgrade to NumPy 2 in [#23](https://github.com/iSnobal/pysnobal/pull/23)
* Improve error messages and show where the error occurred in [#22](https://github.com/iSnobal/pysnobal/pull/22)

#### Release notes

<https://github.com/iSnobal/pysnobal/releases/tag/20261124>

### TopoCalc

* Upgrade to Python 3.14

#### Release notes

<https://github.com/iSnobal/topocalc/releases/tag/20261124>

## 20261022

### AWSM

All updates are related to SMRF changes
Small improvements to the GH actions.

### SMRF

Major changes:

* Combine methods to calculate sati and satw in [#79](https://github.com/iSnobal/smrf/pull/79)
* TopoSplit - switch to bilinear interpolation and fix HRRR overcast zero-dropouts in [#81](https://github.com/iSnobal/smrf/pull/81)
* Albedo config - decay dates - Add check that they are in a current water year in [#80](https://github.com/iSnobal/smrf/pull/80)
* Distribute - Albedo - set albedo to None when sun is down in [#83](https://github.com/iSnobal/smrf/pull/83)

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20261022>

### PySnobal

_None_

### TopoCalc

_None_

## 20260520

### AWSM

_None_

### SMRF

* Add new albedo decay option to support post fire scenarios. [PR#27](https://github.com/iSnobal/smrf/pull/27)

#### Breaking changes

Renamed parameters in `[albedo]` section of the ini file.

```text
[albedo]
date_method_start_decay -> decay_start
date_method_end_decay -> decay_end
```

#### New ini file parameters

```text
[albedo]
post_fire: True|False
post_fire_k_burned: float
```

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20260520>

### PySnobal

_None_

### TopoCalc

_None_

## 20260309

### AWSM

* Updates test "gold" files with TopoCalc changes

### SMRF

* Uses `numexpr` library for thermal calculations
* Add option to allow vegetation adjustments for TopoSplit Longwave and Shortwave. This re-uses the existing `corr_veg` parameter in the corresponding `[thermal]` and `[solar]` ini file section
* Update test "gold" files with TopoCalc changes

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20260309>

### PySnobal

_None_

### TopoCalc

* Improve `skew()` function by using linear interpolation
* Update local topography equations to use [Dozier (2022)](https://doi.org/10.1109/LGRS.2021.3125278)

#### Release notes

<https://github.com/iSnobal/topocalc/releases/tag/20260309>

## 20260126

### AWSM

* PySnobal API updates [PR#30](https://github.com/iSnobal/awsm/pull/30)

### SMRF

_None_

### PySnobal

* Re-activate point execution [PR#11](https://github.com/iSnobal/pysnobal/pull/9)

#### Release notes

<https://github.com/iSnobal/pysnobal/releases/tag/20260126>

### TopoCalc

* Add support of OS X [PR#10](https://github.com/iSnobal/topocalc/pull/10)

## 20251208

### AWSM

* Improve command line interface [PR#24](https://github.com/iSnobal/awsm/pull/24)
* Remove unused config file options [PR#26](https://github.com/iSnobal/awsm/pull/26)

#### Release notes

<https://github.com/iSnobal/awsm/releases/tag/20251208>

### SMRF

* Add HRRR Longwave and Shortwave as forcing input options
[PR#22](https://github.com/iSnobal/smrf/pull/22) and [PR#42](https://github.com/iSnobal/smrf/pull/42)
* Remove option to run SMRF in threaded mode [PR#23](https://github.com/iSnobal/smrf/pull/23)

#### Release notes

<https://github.com/iSnobal/smrf/releases/tag/20251208>

### PySnobal

* Minor logging improvements

### TopoCalc

_None_
