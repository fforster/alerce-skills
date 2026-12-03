"""Claims added on 2026-12-03 after the experimental explorer moved ZTF classifications to the multisurvey (new)
database and added the opt-in legacy-classifier toggle (explorer/index.md, classifiers/index.md)."""
import pytest
import requests

from conftest import API

pytestmark = pytest.mark.live
EXP = "https://explorer-experiment.alerce.online"
T = 60
OID = "ZTF19abluyxo"


def test_classifier_list_unfiltered_carries_integer_survey_ids():
    """Claim: without survey_id the list holds both surveys, tagged 0 (ZTF) / 1 (LSST); with it, one survey."""
    rows = requests.get(f"{API}/classifier_api/classifiers", timeout=T).json()
    assert {r["survey_id"] for r in rows} == {0, 1}
    lsst = requests.get(f"{API}/classifier_api/classifiers", params=dict(survey_id="lsst"), timeout=T).json()
    assert lsst and {r["survey_id"] for r in lsst} == {1}


def test_new_and_legacy_databases_hold_different_ztf_models():
    new = requests.get(f"{API}/probability_api/probability", params=dict(oid=OID, survey_id="ztf"), timeout=T).json()
    old = requests.get(f"https://api.alerce.online/ztf/v1/objects/{OID}/probabilities", timeout=T).json()
    assert "lc_classifier_BHRF_forced_phot" in {r["classifier_name"] for r in new}
    assert "lc_classifier" in {r["classifier_name"] for r in old}
    assert "lc_classifier" not in {r["classifier_name"] for r in new}


def _get(path, **params):
    r = requests.get(f"{EXP}{path}", params=params, timeout=T)
    assert r.ok, (path, r.status_code)
    return r.text


def test_explorer_search_form_has_legacy_toggle_and_hides_branches():
    plain = _get("/htmx/search_objects/", survey="ztf")
    legacy = _get("/htmx/search_objects/", survey="ztf", include_legacy=1)
    assert 'id="include-legacy"' in plain
    assert legacy.count("(legacy)") > plain.count("(legacy)")
    assert "forced_phot_transient" not in plain and "forced_phot_transient" not in legacy


def test_explorer_probability_panel_adds_legacy_only_on_request():
    plain = _get("/htmx/probability", oid=OID, survey_id="ztf")
    legacy = _get("/htmx/probability", oid=OID, survey_id="ztf", include_legacy=1)
    assert "BHRF_forced_phot" in plain and "(legacy)" not in plain
    assert "(legacy)" in legacy and "BHRF_forced_phot" in legacy


def test_explorer_deep_link_with_include_legacy_loads():
    assert "include_legacy=1" in _get("/", survey="ztf", oid=OID, include_legacy=1)
