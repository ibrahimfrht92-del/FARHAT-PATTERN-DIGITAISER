# V1.1.1 synthetic fine-feature results

84 paired camera frames, identical SHA-256 per pair. All geometric errors are in mm.
A frame passes only if every feature passes every applicable error check at 1 mm, the hole count matches and, for the single-notch frames, the full boundary passes.

|Fixture|Frames|Before rejected|After rejected|Before passed|After passed|
|---|---|---|---|---|---|
|fill|12|0|0|7|9|
|direct|12|0|0|9|12|
|cut|12|0|0|12|12|
|sensor|24|22|1|0|19|
|small|24|16|5|0|1|

## 1250 × 500 mm control with 8 mm hole and 10 mm deep V

Full HD includes internal boundaries. Outer HD excludes holes. A detached tip can give a misleading full HD if it is treated as a hole. Depth and opening are measurements. Tip error is Euclidean distance.

### fill

|px|V width|Before full HD|After full HD|Before outer HD|After outer HD|After depth|After opening|After tip error|After hole HD|Result|
|---|---|---|---|---|---|---|---|---|---|---|
|3600|2|4.808|1.192|4.808|1.192|8.814|1.671|1.192|0.355|fail|
|3600|4|0.761|0.402|0.761|0.402|9.667|3.577|0.360|0.355|pass|
|3600|8|0.626|0.439|0.402|0.439|9.533|7.696|0.439|0.355|pass|
|3600|12|0.626|0.414|0.402|0.414|10.331|11.719|0.414|0.355|pass|
|4800|2|3.954|1.560|3.954|1.560|8.469|1.590|1.560|0.345|fail|
|4800|4|2.272|0.503|2.272|0.503|9.536|3.582|0.503|0.345|pass|
|4800|8|0.598|0.428|0.423|0.428|9.892|7.618|0.189|0.345|pass|
|4800|12|0.598|0.428|0.423|0.428|10.248|11.693|0.295|0.345|pass|
|6200|2|1.741|1.418|4.217|1.418|8.594|1.565|1.418|0.340|fail|
|6200|4|0.741|0.455|0.741|0.455|9.586|3.556|0.441|0.340|pass|
|6200|8|0.648|0.455|0.456|0.455|9.862|7.626|0.209|0.340|pass|
|6200|12|0.648|0.456|0.456|0.456|9.892|11.962|0.184|0.340|pass|

### direct

|px|V width|Before full HD|After full HD|Before outer HD|After outer HD|After depth|After opening|After tip error|After hole HD|Result|
|---|---|---|---|---|---|---|---|---|---|---|
|3600|2|1.444|0.465|1.444|0.465|9.572|1.988|0.288|0.380|pass|
|3600|4|0.702|0.465|0.702|0.465|9.951|3.962|0.317|0.380|pass|
|3600|8|0.825|0.463|0.825|0.463|10.064|7.954|0.390|0.380|pass|
|3600|12|0.587|0.622|0.465|0.622|10.331|11.947|0.622|0.380|pass|
|4800|2|1.824|0.392|1.824|0.392|9.679|2.028|0.230|0.366|pass|
|4800|4|0.936|0.392|0.936|0.392|9.964|4.000|0.321|0.366|pass|
|4800|8|0.652|0.392|0.500|0.392|10.012|8.010|0.362|0.366|pass|
|4800|12|0.686|0.556|0.686|0.556|10.249|11.994|0.556|0.366|pass|
|6200|2|0.940|0.387|0.940|0.387|9.806|1.990|0.269|0.370|pass|
|6200|4|0.777|0.387|0.777|0.387|9.917|4.002|0.298|0.370|pass|
|6200|8|0.670|0.387|0.458|0.387|9.994|7.990|0.342|0.370|pass|
|6200|12|0.670|0.387|0.564|0.387|10.003|11.980|0.352|0.370|pass|

### cut

|px|V width|Before full HD|After full HD|Before outer HD|After outer HD|After depth|After opening|After tip error|After hole HD|Result|
|---|---|---|---|---|---|---|---|---|---|---|
|3600|2|0.861|0.664|0.861|0.664|10.615|2.408|0.664|0.355|pass|
|3600|4|0.626|0.580|0.514|0.580|10.520|4.405|0.580|0.355|pass|
|3600|8|0.725|0.585|0.725|0.585|10.521|8.460|0.585|0.355|pass|
|3600|12|0.813|0.471|0.813|0.471|10.403|12.554|0.471|0.355|pass|
|4800|2|0.598|0.536|0.423|0.536|10.533|2.482|0.536|0.345|pass|
|4800|4|0.598|0.542|0.423|0.542|10.533|4.347|0.542|0.345|pass|
|4800|8|0.750|0.553|0.750|0.553|10.533|8.430|0.553|0.345|pass|
|4800|12|0.598|0.479|0.563|0.479|10.453|12.554|0.479|0.345|pass|
|6200|2|0.648|0.592|0.456|0.592|10.578|2.418|0.592|0.340|pass|
|6200|4|0.648|0.601|0.456|0.601|10.578|4.373|0.601|0.340|pass|
|6200|8|0.690|0.598|0.690|0.598|10.578|8.443|0.598|0.340|pass|
|6200|12|0.648|0.475|0.556|0.475|10.453|12.548|0.475|0.340|pass|

## Stage diagnosis for 2 mm V

Depth from the adjacent edge, measured on the binary contour, the refined trace and the fitted geometry. Source depth is the last dark pixel centre in the 4500 raster relative to the design edge. The analytic controls have no prior raster.

|Fixture|px|Source depth|Binary|Old refined|Old fit|New refined|New fit|Last supported row|Old holes|New holes|
|---|---|---|---|---|---|---|---|---|---|---|
|fill|3600|8.000|5.455|5.164|4.784|8.778|8.814|8.815|1|1|
|fill|4800|8.000|5.874|6.026|5.775|8.434|8.469|8.470|1|1|
|fill|6200|8.000|5.510|5.753|5.540|8.557|8.594|8.595|2|1|
|cut|3600|10.000|10.185|10.186|10.082|10.597|10.615|10.616|1|1|
|cut|4800|10.000|10.145|10.249|10.246|10.498|10.533|10.534|1|1|
|cut|6200|10.000|10.193|10.147|10.148|10.542|10.578|10.579|1|1|
|direct|3600|analytic|8.057|8.266|7.947|9.505|9.572|9.573|1|1|
|direct|4800|analytic|7.829|7.882|7.707|9.622|9.679|9.680|1|1|
|direct|6200|analytic|8.583|8.786|8.363|9.766|9.806|9.807|1|1|

## Independent sensor sweep

Smallest tested size that passed for every returned view and every larger tested size in the main sweep. This is an empirical lower end of the passing series. Rejected views have no measurements and remain failures in the frame table. Sampling is the lower singular value at each feature, in source px/mm. Worst errors include only that passing series.

|px|Views returned / tested|Feature|Local px/mm range|Min tested pass|Worst HD|Worst depth|Worst opening or diameter|Worst tip or centre|
|---|---|---|---|---|---|---|---|---|
|3600|8/8|v|1.579–1.841|1.500|0.619|0.693|0.051|0.619|
|3600|8/8|slot|1.617–1.853|1.000|0.385|0.145|0.046|0.395|
|3600|8/8|acute|1.564–1.821|1.500|0.608|0.686|0.091|0.608|
|3600|8/8|hole|1.576–1.820|1.500|0.453|—|0.174|0.380|
|4800|8/8|v|2.105–2.455|1.000|0.667|0.868|0.049|0.667|
|4800|8/8|slot|2.155–2.470|1.000|0.394|0.061|0.036|0.397|
|4800|8/8|acute|2.085–2.428|1.000|0.714|0.902|0.062|0.714|
|4800|8/8|hole|2.102–2.427|1.000|0.503|—|0.203|0.443|
|6200|7/8|v|2.720–3.171|1.000|0.500|0.643|0.027|0.500|
|6200|7/8|slot|2.784–3.190|1.000|0.381|0.039|0.039|0.386|
|6200|7/8|acute|2.693–3.137|1.000|0.522|0.638|0.040|0.522|
|6200|7/8|hole|2.714–3.135|1.000|0.433|—|0.121|0.372|

### Feature passes out of all eight attempted poses

Column headings are opening widths or hole diameters in mm. Both an absent contour and a rejected view count against the numerator. The 0.5 and 0.75 mm controls were rendered together in a separate stress sweep.

|px|Feature|.5|.75|1.0|1.5|2.0|3.0|4.0|6.0|8.0|12.0|
|---|---|---|---|---|---|---|---|---|---|---|---|
|3600|v|0|0|5|8|8|8|8|8|8|8|
|3600|slot|0|7|8|8|8|8|8|8|8|8|
|3600|acute|0|0|7|8|8|8|8|8|8|8|
|3600|hole|0|0|7|8|8|8|8|8|8|8|
|4800|v|0|4|8|8|8|8|8|8|8|8|
|4800|slot|7|7|8|8|8|8|8|8|8|8|
|4800|acute|0|5|8|8|8|8|8|8|8|8|
|4800|hole|0|5|8|8|8|8|8|8|8|8|
|6200|v|2|5|7|7|7|7|7|7|7|7|
|6200|slot|5|5|7|7|7|7|7|7|7|7|
|6200|acute|2|5|7|7|7|7|7|7|7|7|
|6200|hole|3|5|7|7|7|7|7|7|7|7|

### Warnings and rejected frames

* sensor flagged 23/23 returned frames. 5/5 failed features had a flag within 11 mm of the nominal mouth or hole centre.
  * 6200 phase 7 rejected. Paper or bright object at board edge. Reposition and retake.

* small flagged 19/19 returned frames. 85/85 failed features had a flag within 11 mm of the nominal mouth or hole centre.
  * 3600 phase 1 rejected. Unresolved fine feature. Inspect mask and retake / راجع التفاصيل الدقيقة وأعد التصوير
  * 4800 phase 3 rejected. Unresolved fine feature. Inspect mask and retake / راجع التفاصيل الدقيقة وأعد التصوير
  * 6200 phase 4 rejected. Unresolved fine feature. Inspect mask and retake / راجع التفاصيل الدقيقة وأعد التصوير
  * 6200 phase 5 rejected. Unresolved fine feature. Inspect mask and retake / راجع التفاصيل الدقيقة وأعد التصوير
  * 6200 phase 7 rejected. Paper or bright object at board edge. Reposition and retake.

* fill flagged 12/12 returned frames. 3/3 failed features had a flag within 11 mm of the nominal mouth or hole centre.

* cut flagged 12/12 returned frames. No individual feature failed.

* direct flagged 12/12 returned frames. No individual feature failed.

Proximity checks only associate flags with separated controls. A flag is a request to inspect the paper. It does not validate its shape or dimensions.
