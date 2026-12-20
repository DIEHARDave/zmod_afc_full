#!/usr/bin/env python3
"""Remove AFC's records from Moonraker's lane_data namespace.

AFC writes one lane_data record per tool (T0, T1, ...) and clears them only
when it starts. After AFC is removed nothing clears them, so screens, slicers
and PrintWarden keep showing lanes that no longer exist (the T1 kept eight
after an 8-lane unit). Only AFC's records go: a T<n> key whose "lane" is that
same number, or that carries AFC's "extruder_index". Other writers' records
(HelixScreen and Kiln lane1.., LaneTag) stay.

    clear_afc_lane_data.py [MOONRAKER_URL]    default http://127.0.0.1:7125

Python 3.5+, standard library only.
"""
import json
import re
import sys
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


def is_afc_record(key, value):
    m = re.match(r"T(\d+)$", key)
    if not m or not isinstance(value, dict):
        return False
    return "extruder_index" in value or str(value.get("lane")) == m.group(1)


def main():
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:7125").rstrip("/")
    item = base + "/server/database/item?namespace=lane_data"
    try:
        records = json.loads(urlopen(item, timeout=5).read().decode())["result"]["value"]
    except HTTPError as e:
        if e.code == 404:  # no lane_data namespace: nothing to remove
            print("No lane records in Moonraker")
            return 0
        raise
    gone = []
    for key in sorted(records, key=lambda k: (len(k), k)):
        if is_afc_record(key, records[key]):
            urlopen(Request(item + "&key=" + quote(key), method="DELETE"), timeout=5)
            gone.append(key)
    print("Removed AFC's lane records: " + ", ".join(gone) if gone else "No AFC lane records in Moonraker")
    return 0


if __name__ == "__main__":
    sys.exit(main())
