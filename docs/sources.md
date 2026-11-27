# Sources to fetch (Discover step, LISTING ONLY, nothing downloaded)

2026-11-27. Sizes are from HTTP headers or the publisher's page (HEAD requests / page reads only). Public, no accounts. Martin approved downloads in principle; each needs his yes with filename, source and size (this list is for one batch yes). Downloads go to `data/raw/` (git-ignored), each in its own empty folder, checksum recorded in `docs/sources.lock.txt` after fetching. Total if all are fetched: about 97 MB.

| # | What | Why | URL | File | Size | Licence / terms |
|---|------|-----|-----|------|------|-----------------|
| 1 | QPROP 1.22 (Drela, MIT) | external check: open propeller/motor code | http://web.mit.edu/drela/Public/web/qprop/qprop1.22.tar.gz | `qprop1.22.tar.gz` | 216,183 B | GPL (source, build locally with gfortran; not redistributed) |
| 2 | XROTOR 7.55 source (Drela) | external check: ducted-capable rotor code | http://web.mit.edu/drela/Public/web/xrotor/Xrotor7.55.tar.tgz | `Xrotor7.55.tar.tgz` | 350,829 B | GPL. (Page also lists a 7.69 Windows exe; not wanted.) |
| 3 | XFOIL 6.99 source (Drela) | independent 2D polars for the referee | https://web.mit.edu/drela/Public/web/xfoil/xfoil6.99.tgz | `xfoil6.99.tgz` | 4,515,991 B | GPL |
| 4 | UIUC Propeller Database, full zip (Selig et al.) | measured static thrust/power, held-out split | https://m-selig.ae.illinois.edu/props/download/UIUC-propDB.zip | `UIUC-propDB.zip` | 90,906,721 B | No licence text on the page; public, free to use with the citation the page gives. Small-scale props: extrapolation to 2 m is flagged |
| 5 | Caradonna and Tung, "Experimental and analytical studies of a model helicopter rotor in hover", NASA TM-81232 | published rotor hover data (tip pressures, thrust) | https://ntrs.nasa.gov/api/citations/19820004169/downloads/19820004169.pdf | `19820004169.pdf` | 2,334,139 B | NASA NTRS, public use permitted (determination GOV_PUBLIC_USE_PERMITTED) |
| 6 | Pereira, "Hover and wind-tunnel testing of shrouded rotors for improved micro air vehicle design", UMD thesis 2008 | published ducted-rotor hover data | https://hdl.handle.net/1903/8752 (file `umi-umd-5771.pdf`, via api.drum.lib.umd.edu item 1399b5c2-9272-42ba-977d-d8a2f5481118) | `umi-umd-5771.pdf` | 9,923,320 B | UMD DRUM; no licence field stated. Use for reading and citation, not redistribution |
| 7 | Abrego and Bulaga, "Performance Study of a Ducted Fan System" (NASA Ames, 2002) | published large-ish ducted-fan data | https://ntrs.nasa.gov/api/citations/20020052231/downloads/20020052231.pdf | `20020052231.pdf` | 414,044 B | NASA NTRS, public |
| 8 | "Performance Study and CFD Predictions of a Ducted Fan System" (NASA, 2002) | same fan, CFD comparison | https://ntrs.nasa.gov/api/citations/20020052417/downloads/20020052417.pdf | `20020052417.pdf` | 288,581 B | NASA NTRS, public |
| 9 | EMRAX 228 datasheet v1.7 | motor catalogue point (mass, torque, efficiency) | https://emrax.com/wp-content/uploads/2026/08/EMRAX_228_datasheet_v1.7.pdf | `EMRAX_228_datasheet_v1.7.pdf` | 650,760 B | Manufacturer datasheet, public; used as data for R7 evidence, not redistributed |
| 10 | EMRAX 268 datasheet v1.7 (version C) | same, larger | https://emrax.com/wp-content/uploads/2026/08/EMRAX_268_datasheet_v1.7_version-C.pdf | `EMRAX_268_datasheet_v1.7_version-C.pdf` | 893,098 B | same |
| 11 | EMRAX 208 datasheet v1.7 | same, smaller | https://emrax.com/wp-content/uploads/2026/08/EMRAX_208_datasheet_v1.7.pdf | `EMRAX_208_datasheet_v1.7.pdf` | 632,013 B | same |
| 12 | EMRAX 348 datasheet v1.7 | same, largest | https://emrax.com/wp-content/uploads/2026/08/EMRAX_348_datasheet_v1.7.pdf | `EMRAX_348_datasheet_v1.7.pdf` | 553,798 B | same |

Gaps, not yet sourced:
- **Gearbox catalogue:** no public datasheet with mass and efficiency identified yet. Baseline is direct drive; a gearbox list comes with a later request.
- **Other motors** (frameless axial-flux from other makers) and **2 m class propeller data:** none found; the 2 m scale stays extrapolated (flagged).
- **Airfoil polars** beyond XFOIL output: none needed yet.
- Not wanted: APC performance files (`PE0-FILES_WEB-202602.zipx`) are small commercial props; add only if the UIUC set proves too thin.

Notes: the first four rows are source code or datasets that will be built or read by our own scripts, so each goes through its own checksum and unpack in a fresh empty folder (never run from inside it). Pages were read only to get filenames and sizes. NASA rows: citation `NASA TM-81232` (row 5).
