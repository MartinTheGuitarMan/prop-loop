# Sources manifest

Downloaded 2026-11-27 on Martin's yes ("Yes, download all 12", relayed by the Hub session), exactly the 12 files of `docs/sources.md`. `curl --fail`, no cookies or logins. Each file is in its own folder `data/raw/NN/` (git-ignored). Every size matched the listed size exactly (0% difference). Nothing was built or run.

| # | File | Bytes | SHA-256 | Source URL |
|---|---|---|---|---|
| 01 | qprop1.22.tar.gz | 216183 | 0c30cf6382fb0964e0dde41943c5b63ca6735c71cc55c48f47bca05f47f72a91 | http://web.mit.edu/drela/Public/web/qprop/qprop1.22.tar.gz |
| 02 | Xrotor7.55.tar.tgz | 350829 | 7bee104afa0f81ce6ca7ce2205f65943b5e3650105507363f1a628bbca3a075b | http://web.mit.edu/drela/Public/web/xrotor/Xrotor7.55.tar.tgz |
| 03 | xfoil6.99.tgz | 4515991 | 5c0250643f52ce0e75d7338ae2504ce7907f2d49a30f921826717b8ac12ebe40 | https://web.mit.edu/drela/Public/web/xfoil/xfoil6.99.tgz |
| 04 | UIUC-propDB.zip | 90906721 | 089b66db10391b9a3ad53aac1b95fa63d24bb7130f0dc1e6a4e7d971c5645995 | https://m-selig.ae.illinois.edu/props/download/UIUC-propDB.zip |
| 05 | 19820004169.pdf | 2334139 | 16c14789a5f65892b4ffb4e3628872723195c930f96680068ead7375e57208d2 | https://ntrs.nasa.gov/api/citations/19820004169/downloads/19820004169.pdf |
| 06 | umi-umd-5771.pdf | 9923320 | dc38a95d4469d39bfbd465af901f66229fa2f5981f0b671870eb8f9638b728e8 | https://api.drum.lib.umd.edu/server/api/core/bitstreams/2b593975-29d9-46cd-ba47-831debce6eef/content |
| 07 | 20020052231.pdf | 414044 | 13172eb1ef90912ef9c64dd59845081950b33bbae9bb903dd75e859b01805435 | https://ntrs.nasa.gov/api/citations/20020052231/downloads/20020052231.pdf |
| 08 | 20020052417.pdf | 288581 | 2420d85e5c1d89ebda1418e135e40b961d0a8c279a939207164b56febbe66f0c | https://ntrs.nasa.gov/api/citations/20020052417/downloads/20020052417.pdf |
| 09 | EMRAX_228_datasheet_v1.7.pdf | 650760 | 32bb74d1a946dfd299e25aff99074e5685c1c55b1f9e091e2499985d4fa18849 | https://emrax.com/wp-content/uploads/2026/08/EMRAX_228_datasheet_v1.7.pdf |
| 10 | EMRAX_268_datasheet_v1.7_version-C.pdf | 893098 | a3c527667ddcaafd3f49be6f06599cf2316fca12d60e8fe5b7f789e9f6f532ab | https://emrax.com/wp-content/uploads/2026/08/EMRAX_268_datasheet_v1.7_version-C.pdf |
| 11 | EMRAX_208_datasheet_v1.7.pdf | 632013 | 486aa445a99f624b7b9f6e57dba855a4e33b7b96db66c5c1df0d94b8df513e68 | https://emrax.com/wp-content/uploads/2026/08/EMRAX_208_datasheet_v1.7.pdf |
| 12 | EMRAX_348_datasheet_v1.7.pdf | 553798 | 2313015231a501492a95a729ce9668c27733b0696b34050d09b6ec3f4d25aa84 | https://emrax.com/wp-content/uploads/2026/08/EMRAX_348_datasheet_v1.7.pdf |

Notes:
- Row 06: my first attempt used a wrong placeholder URL and got HTTP 400 (no data stored, folder removed). The correct bitstream id was read from the DRUM API for the listed handle 1903/8752 (item file `umi-umd-5771.pdf`, 9,923,320 B listed by the API).
- The three tarballs (01-03) were unpacked into `01/x`, `02/x`, `03/x`. From the UIUC zip only `README.txt` was extracted (`04/x`). Nothing executed.
- Licence text: the Drela tarballs carry the GPL notice in each source file header only; there is no separate COPYING file. The UIUC README has no licence text, only a pointer to the web page and its citation request. Rows 07-08 (NASA) PDFs are 6 pages each, so likely short papers, not full reports. Nothing else of note.

| 13a | NASA TN D-4142, Gamse and Mort 1967, 7-foot ducted propeller wind-tunnel investigation (NTRS 19670025554) | https://ntrs.nasa.gov/api/citations/19670025554/downloads/19670025554.pdf | `data/raw/13/19670025554.pdf` | 4,761,535 B | sha256 a8b120b0a28eeed2bafe440c58ab1bae49e6d46b31093e410f68be213942e384 | downloaded 2026-11-28 with Martin's yes ("Yes, download both") |
| 13b | NASA TN D-3122, Mort 1965, 4-foot ducted fan performance (NTRS 19660002851) | https://ntrs.nasa.gov/api/citations/19660002851/downloads/19660002851.pdf | `data/raw/13/19660002851.pdf` | 652,880 B, 20 pages | sha256 ed05089bd5e3ebcda608d7316ed12bc38ef564ffed05b25d5b44af17f34536f2 | downloaded 2026-11-28 with Martin's yes |
