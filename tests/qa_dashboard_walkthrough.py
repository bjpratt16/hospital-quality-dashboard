import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_PATH = PROJECT_ROOT / "src" / "dashboard.py"
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "qa_edge_cases"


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

    names = at.multiselect[0].options
    lakeview_count_in_options = names.count("LAKEVIEW REGIONAL HOSPITAL")
    check(
        "BUG CHECK: 3 duplicate-named hospitals collapse into 1 dropdown entry",
        lakeview_count_in_options == 1,
    )

    at.multiselect[0].set_value(["LAKEVIEW REGIONAL HOSPITAL", "SOLO COUNTY HOSPITAL"]).run()
    assert_no_exceptions(at, "select duplicate-named hospital + solo county hospital")
    headers = [s.value for s in at.subheader]
    check("Comparison shows 2 columns", len(headers) == 2)
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "BUG CHECK: comparison always resolves 'LAKEVIEW REGIONAL HOSPITAL' to the FIRST "
        "match (Robbinsdale), even though Duluth/St. Cloud share the name",
        "ROBBINSDALE" in markdown_text and "DULUTH" not in markdown_text,
    )

    at.multiselect[0].set_value(["VETERANS MEMORIAL HOSPITAL", "SUNSET FOR-PROFIT HOSPITAL"]).run()
    assert_no_exceptions(at, "select VA + proprietary hospitals")
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "Raw ownership values shown as-is in comparison (no friendly relabeling here)",
        "Veterans Health Administration" in markdown_text and "Proprietary" in markdown_text,
    )

    at.multiselect[0].set_value(["PRAIRIE CREEK CLINIC HOSPITAL"]).run()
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
    has_warning = len(at.warning) == 1
    has_success = len(at.success) == 0
    check(
        "BUG CHECK: hospital with MISSING (NaN) Emergency Services is labeled 'No ER' "
        "(warning badge), indistinguishable from a confirmed 'No ER'",
        has_warning and has_success,
    )

    at.text_input[0].set_value("no phone hospital").run()
    assert_no_exceptions(at, "search hospital with missing phone")
    markdown_text = " ".join(m.value for m in at.markdown)
    check(
        "BUG CHECK: missing phone number renders as literal 'nan' text on the card",
        "nan" in markdown_text.lower(),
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

    section("DONE")


if __name__ == "__main__":
    main()
