# Explorers: deep links and JSON endpoints

Give a human a link whenever they should look at objects. Agents rarely need to scrape the page; the data behind it comes from the REST/TAP calls described elsewhere.

## Experimental explorer (ALeRCE Labs): `https://explorer-experiment.alerce.online`
This is a FastAPI + htmx rewrite showing **ZTF and LSST together**. Features:
- Light curve with flux/mag, difference/science, apparent/absolute (Planck18) and dereddened (SF11 E(B−V), Fitzpatrick99) views. It overlays forced photometry, the other survey's counterpart (3″), ZTF DR photometry, model fits (SPM, FLEET, TDE tail) and a GP fit.
- Stamps rotated North-up, Aladin sky view and a classifier radar.
- **Classifications come from the multisurvey (new) database for both surveys** (since Dec 2026; before that the explorer read ZTF probabilities from the legacy API). For ZTF the default models are BHRF forced-phot 2.2.0 and the stamp classifiers.
- Periodogram and phase folding, airmass, and the ZTF AVRO packet viewer.
- catsHTM + CDS/NED crossmatch with host redshift, TNS info, a nearby-LSST "mover" check, and CSV export.

### URL grammar
| Goal | URL |
|---|---|
| one object | `/?survey=ztf&oid=ZTF26aaonmha` · `/?survey=lsst&oid=314003014107006318` |
| one object, preselect a detection's stamps | `…&identifier=<candid or measurement_id>` |
| a list (kept in the order given; ≤ 200 oids per link) | `/?survey=lsst&oid=313888627082919999,313893021775560722` |
| survey omitted | guessed from the id: `^ZTF\d{2}[a-z]+$` means ztf, all digits means lsst |
| old style | `/object/{oid}` redirects (302) to `/?survey=…&oid=…`, keeping the query |
| run a search | `/?survey=lsst&classifier=stamp_classifier_rubin_beta_20260421&class_name=SN&probability=0.5&n_det_min=2&firstmjd_min=61350&lastmjd_min=61360&page=1` |
| cone search | `/?survey=ztf&ra=149.9287&dec=0.4184&radius=30` (radius in arcsec) |

Accepted search parameters: `include_legacy, classifier, classifier_version, class_name, probability, n_det_min, n_det_max, firstmjd_min, firstmjd_max, lastmjd_min, lastmjd_max, ra, dec, radius, oids, page, identifier`. Dates are MJD floats.

### Legacy classifiers: `include_legacy=1` (ZTF only, temporary)
- The ZTF search form has an **"Include legacy"** checkbox, and links carry it as `&include_legacy=1`, e.g. `/?survey=ztf&oid=ZTF19abluyxo&include_legacy=1`.
- It **adds** the models of the old classifier database (read from the legacy API `api.alerce.online/ztf/v1`) to the radar picker and the classifier filter, marked "(legacy)" and listed last. Examples: the 2019-era `lc_classifier` (`hierarchical_rf_1.1.0`) and older `stamp_classifier` versions.
- It is purely additive. It never replaces a new-DB model, never changes which objects a search matches, and has no "legacy only" mode. A model present in both databases is shown twice when the versions differ (e.g. BHRF 2.2.0 vs 2.1.0).
- The legacy models are being **retired**. After that the parameter is ignored and old links fall back to the default view.
- New and legacy classifications of the same object can disagree. Report which model and version a class came from.
- A fix so that a fresh `include_legacy=1` deep link also shows the legacy models in the radar on first load was pending on 2026-12-03. The search form already honours it.

### Classifier menus hide the taxonomy branches
The radar picker and the classifier filter list the flat light-curve classifier and its `_top` model, but hide the branch models (`…_periodic`, `…_stochastic`, `…_transient`, including the legacy `lc_classifier_*` branches). Branch models are exactly `flat / top` (see `../classifiers/index.md`), so they add nothing. This is display only: a URL naming a branch classifier still filters.

### JSON endpoints (small server: call sparingly)
| endpoint | returns |
|---|---|
| `GET /api/health` | `{"status":"ok"}` |
| `GET /api/ztf_dr?ra=&dec=&radius=` | ZTF DR light curve in nJy (radius ≤ 60″) |
| `GET /api/lsst_neighbors?ra=&dec=&lastmjd=&exclude_oid=` | LSST detections near a position and time (movers, trails) |
| `GET /api/xmatch_overlay?oid=&survey_id=` | the explorer's catalog crossmatch (SIMBAD, NED, VizieR catalogs) for an object |
| `GET /api/stamp_center?survey=&oid=&candid=` | sky position of a stamp's centre |

Prefer computing the crossmatch yourself with `alerce_ms.catalog_xmatch(ra, dec)`. It uses the same catalogs, radii and cuts, queried directly, which keeps load off the explorer.

## Production explorers
| site | URL forms |
|---|---|
| Multisurvey explorer | `https://lsst.alerce.online/object/{oid}?survey=ztf\|lsst`; list: `https://lsst.alerce.online/?survey=lsst&oid=a,b,c` (add `&classifier=…&page=1` to show a classifier's column; ≤ 200 oids) |
| Legacy ZTF explorer | `https://alerce.online/object/ZTF26aaonmha`; list: `https://alerce.online/?oid=A&oid=B&selectedClassifier=stamp_classifier&ranking=1&count=false&page=1&perPage=20` |

## Helpers
```python
am.explorer_url("ZTF26aaonmha", "ztf")                  # experimental explorer
am.explorer_url(oid, "lsst", site="alerce")             # lsst.alerce.online
am.explorer_list_urls(list_of_oids, "lsst")             # both explorers, whole list
```
CLI: `python scripts/alerce_cli.py link ZTF26aaonmha ZTF20acyxpwi`.

When reporting objects to a user, give a markdown table with a link column. Pass ZTF ids as **names**, not integer oids.
