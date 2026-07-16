import os
import sys
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_PATH = PROJECT_ROOT / "src" / "dashboard.py"
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "qa_edge_cases"

sys.path.insert(0, str(PROJECT_ROOT / "src"))
import dashboard  # noqa: E402


def section(title):
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {label}")
    return condition


def assert_no_exceptions(at, step):
    if at.exception:
        print(f"  [FAIL] Exception during '{step}':")
        for e in at.exception:
            print(f"    {e.value}")
    else:
        print(f"  [PASS] No exceptions during '{step}'")


def main():
    os.chdir(FIXTURE_DIR)

    at = AppTest.from_file(str(DASHBOARD_PATH))
    at.run()
    assert_no_exceptions(at, "initial load")
    check("Default role is Patient", at.sidebar.selectbox[0].value == "Patient")
    check("Default state is MN", at.sidebar.selectbox[1].value == "MN")

    # ---------------- State filter ----------------
    section("STATE FILTER (national dataset)")
    subheaders = [s.value for s in at.subheader]
    check(
        "Default MN state filter excludes the WI hospital from the Patient view",
        "CROSS BORDER HOSPITAL" not in subheaders,
    )

    at.sidebar.selectbox[1].set_value("All States").run()
    assert_no_exceptions(at, "switch state filter to All States")
    subheaders = [s.value for s in at.subheader]
    check(
        "'All States' includes the WI hospital",
        "CROSS BORDER HOSPITAL" in subheaders,
    )

    at.sidebar.selectbox[1].set_value("WI").run()
    assert_no_exceptions(at, "switch state filter to WI")
    subheaders = [s.value for s in at.subheader]
    check(
        "Filtering to WI shows only the WI hospital",
        subheaders == ["CROSS BORDER HOSPITAL"],
    )

    at.sidebar.selectbox[1].set_value("MN").run()
    assert_no_exceptions(at, "reset state filter to MN")

    # ---------------- Researcher ----------------
    section("RESEARCHER VIEW")
    at.sidebar.selectbox[0].set_value("Researcher").run()
    assert_no_exceptions(at, "switch to Researcher")

    counties = at.sidebar.multiselect[0].options
    ownerships = at.sidebar.multiselect[1].options
    check("County filter includes single-hospital county ISANTI", "ISANTI" in counties)
    check("Ownership filter lists raw 'Proprietary' value", "Proprietary" in ownerships)
    check(
        "Ownership filter lists raw 'Veterans Health Administration' value",
        "Veterans Health Administration" in ownerships,
    )

    full_count = len(at.dataframe[0].value)
    check(
        "BUG CHECK: default view shows 11/12 rows, not 12 — the 0.0-rated hospital is "
        "silently excluded by the default 1-5 slider even though 'include unrated' is on",
        full_count == 11,
    )

    at.sidebar.multiselect[0].set_value(["ISANTI"]).run()
    assert_no_exceptions(at, "filter by ISANTI county")
    isanti_rows = at.dataframe[0].value
    check("ISANTI filter returns exactly 1 hospital", len(isanti_rows) == 1)
    check(
        "ISANTI filter returns SOLO COUNTY HOSPITAL",
        len(isanti_rows) == 1 and isanti_rows.iloc[0]["Facility Name"] == "SOLO COUNTY HOSPITAL",
    )
    at.sidebar.multiselect[0].set_value([]).run()

    at.sidebar.checkbox[0].set_value(False).run()
    assert_no_exceptions(at, "exclude unrated")
    no_unrated = at.dataframe[0].value
    check(
        "Excluding unrated drops the 2 NaN-rated hospitals (11 -> 9)",
        len(no_unrated) == 9,
    )
    check(
        "Excluding unrated ALSO drops the 0.0-rated hospital (default slider is 1-5)",
        "ZERO RATING HOSPITAL" not in no_unrated["Facility Name"].values,
    )

    at.sidebar.checkbox[0].set_value(True).run()
    with_unrated = at.dataframe[0].value
    check(
        "BUG CHECK: with 'include unrated' ON, the 0.0-rated hospital is still missing "
        "(0 is treated as 'rated but out of slider range', not as unrated)",
        "ZERO RATING HOSPITAL" not in with_unrated["Facility Name"].values,
    )

    at.sidebar.radio[0].set_value("No").run()
    assert_no_exceptions(at, "emergency filter = No")
    no_er = at.dataframe[0].value
    check(
        "Emergency='No' filter excludes the hospital with missing Emergency Services data",
        "EMPTY EMERGENCY HOSPITAL" not in no_er["Facility Name"].values,
    )
    at.sidebar.radio[0].set_value("All").run()

    check("Download button is present", len(at.get("download_button")) == 1)

    # ---------------- Healthcare Worker ----------------
    section("HEALTHCARE WORKER VIEW")
    at.sidebar.selectbox[0].set_value("Healthcare Worker").run()
    assert_no_exceptions(at, "switch to Healthcare Worker")

    # Facility IDs from tests/fixtures/qa_edge_cases/data/processed/hospitals_clean.csv
    LAKEVIEW_DULUTH_ID = 900002
    PRAIRIE_CREEK_ID = 900003
    SOLO_COUNTY_ID = 900004
    VETERANS_MEMORIAL_ID = 900007
    SUNSET_FOR_PROFIT_ID = 900008

    options = at.multiselect[0].options
    lakeview_label_count = sum(1 for label in options if label.startswith("LAKEVIEW REGIONAL HOSPITAL"))
    check(
        "FIX CHECK: 3 duplicate-named hospitals each get their own dropdown entry (disambiguated by city)",
        lakeview_label_count == 3,
    )
    check(
        "Duplicate-named entries are disambiguated by city in the dropdown label",
        "LAKEVIEW REGIONAL HOSPITAL (DULUTH)" in options
        and "LAKEVIEW REGIONAL HOSPITAL (ROBBINSDALE)" in options
        and "LAKEVIEW REGIONAL HOSPITAL (ST. CLOUD)" in options,
    )

    at.multiselect[0].set_value([LAKEVIEW_DULUTH_ID, SOLO_COUNTY_ID]).run()
    assert_no_exceptions(at, "select duplicate-named hospital (Duluth) + solo county hospital")
    headers = [s.value for s in at.subheader]
    check("Comparison shows 2 columns", len(headers) == 2)
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "FIX CHECK: selecting the Duluth entry resolves to Duluth, not the first "
        "same-named match (Robbinsdale)",
        "DULUTH" in markdown_text and "ROBBINSDALE" not in markdown_text,
    )

    at.multiselect[0].set_value([VETERANS_MEMORIAL_ID, SUNSET_FOR_PROFIT_ID]).run()
    assert_no_exceptions(at, "select VA + proprietary hospitals")
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "Raw ownership values shown as-is in comparison (no friendly relabeling here)",
        "Veterans Health Administration" in markdown_text and "Proprietary" in markdown_text,
    )

    at.multiselect[0].set_value([PRAIRIE_CREEK_ID]).run()
    check("Selecting only 1 hospital shows the 'select at least 2' info message", len(at.info) == 1)

    # ---------------- Patient ----------------
    section("PATIENT VIEW")
    at.sidebar.selectbox[0].set_value("Patient").run()
    assert_no_exceptions(at, "switch to Patient")

    at.text_input[0].set_value("lakeview").run()
    assert_no_exceptions(at, "search 'lakeview'")
    subheaders = [s.value for s in at.subheader]
    check(
        "Card search (unlike the comparison view) surfaces all 3 duplicate-named hospitals",
        subheaders.count("LAKEVIEW REGIONAL HOSPITAL") == 3,
    )

    at.text_input[0].set_value("55008").run()
    assert_no_exceptions(at, "search ZIP 55008")
    subheaders = [s.value for s in at.subheader]
    check("ZIP search finds SOLO COUNTY HOSPITAL", subheaders == ["SOLO COUNTY HOSPITAL"])

    at.text_input[0].set_value("prairie creek").run()
    assert_no_exceptions(at, "search unrated hospital")
    markdown_text = " ".join(m.value for m in at.markdown)
    check("Unrated hospital card shows 'Not yet rated'", "Not yet rated" in markdown_text)

    at.text_input[0].set_value("empty emergency").run()
    assert_no_exceptions(at, "search hospital with missing Emergency Services")
    check(
        "FIX CHECK: hospital with MISSING (NaN) Emergency Services shows an 'ER status "
        "unknown' info badge, not a 'No ER' warning",
        len(at.info) == 1 and len(at.warning) == 0 and len(at.success) == 0,
    )

    at.text_input[0].set_value("no phone hospital").run()
    assert_no_exceptions(at, "search hospital with missing phone")
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "FIX CHECK: missing phone number is omitted from the card instead of showing literal 'nan'",
        "nan" not in markdown_text.lower(),
    )

    at.text_input[0].set_value("veterans memorial").run()
    markdown_text = " ".join(m.value for m in at.markdown)
    check("VA ownership relabeled to 'Public (VA)'", "Public (VA)" in markdown_text)

    at.text_input[0].set_value("sunset for-profit").run()
    markdown_text = " ".join(m.value for m in at.markdown)
    check("Proprietary ownership relabeled to 'For-profit'", "For-profit" in markdown_text)

    at.text_input[0].set_value("zero rating").run()
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "0.0 rating renders as 5 hollow stars (not 'Not yet rated')",
        "☆☆☆☆☆" in markdown_text,
    )

    # ---------------- Patient result truncation (unit check) ----------------
    section("PATIENT RESULT TRUNCATION (unit check)")
    over_limit = pd.DataFrame({"x": range(60)})
    display, truncated = dashboard.truncate_for_display(over_limit)
    check(
        f"{len(over_limit)} rows truncates to {dashboard.PATIENT_RESULTS_LIMIT} with truncated=True",
        len(display) == dashboard.PATIENT_RESULTS_LIMIT and truncated,
    )

    under_limit = pd.DataFrame({"x": range(10)})
    display, truncated = dashboard.truncate_for_display(under_limit)
    check(
        "10 rows (under the limit) are returned untruncated",
        len(display) == 10 and not truncated,
    )

    section("DONE")


if __name__ == "__main__":
    main()
