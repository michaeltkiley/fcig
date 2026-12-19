"""Fail (exit 1) when the Goldman-style FCI step failed or its CAPE data are stale, so that GitHub emails the repo owner.

Runs as the last step of the Update FCI-G workflow, after the data were committed. The step that builds the index is allowed to
fail without blocking the FCI-G update, which also makes its failures invisible; this makes them visible again.
Usage: python tools/check_cape_status.py <outcome of the Update Goldman-style FCI step: success|failure|...>"""
import json, os, sys

outcome = sys.argv[1] if len(sys.argv) > 1 else "success"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = []
if outcome != "success":
    problems.append(f"the 'Update Goldman-style FCI' step finished with outcome '{outcome}' (see its log)")
try:
    st = json.load(open(os.path.join(HERE, "gs_data.json"))).get("cape_status")
except Exception as e:
    st = None
    problems.append(f"gs_data.json could not be read: {e}")
if st is None and not problems:
    problems.append("gs_data.json has no cape_status (was it written by an older fcig_gs.py?)")
elif st and st["stale"]:
    problems.append(f"CAPE data are stale: newest monthly E10 anchor is for {st['newest_anchor_month']} but "
                    f"{st['expected_through']} should be anchored by now (grace {st['grace_days']} days). multpl and the Shiller "
                    "GitHub CSVs have failed or stopped updating; see CAPE SOURCES in fcig_gs.py for the runbook.")
if problems:
    for m in problems:
        print(f"::error::{m}")
    sys.exit(1)
print("Goldman-style FCI step and CAPE freshness OK:", st)
