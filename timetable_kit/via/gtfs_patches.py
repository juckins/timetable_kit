# via/gtfs_patches.py
# Part of timetable_kit
# Copyright 2022, 2023 Nathanael Nerode.  Licensed under GNU Affero GPL v.3 or later.
"""Patch known errors in VIA GTFS.

This should be reviewed every time VIA releases a new GTFS.

Change Log:
2026-11-30  C.Juckins  Add per-station stop_times hour-shift patch support and fix
                       Vancouver (VCVR) +1 hour offset.  To be honest, I cannot 
                       tell if the source GTFS data is incorrect or if there is
                       other code in timetable_kit that needs to be updated.  This
                       should be considered a temporary fix until Nathanael can take
                       a look at the Canada timezones and station times. 
"""

import pandas as pd

from timetable_kit.debug import debug_print
from timetable_kit.feed_enhanced import FeedEnhanced


def _shift_gtfs_timestr(timestr: str, delta_hours: int) -> str:
    """Shift a GTFS HH:MM:SS timestr (including >= 24:00:00) by delta_hours."""
    if pd.isna(timestr) or str(timestr).strip() == "":
        return timestr
    hours, mins, secs = [int(x) for x in str(timestr).strip().split(":")]
    total_seconds = (hours + delta_hours) * 3600 + mins * 60 + secs
    if total_seconds < 0:
        raise ValueError(
            f"Shifted GTFS time became negative: {timestr} + {delta_hours}h"
        )
    out_hours, rem = divmod(total_seconds, 3600)
    out_mins, out_secs = divmod(rem, 60)
    return f"{out_hours:02d}:{out_mins:02d}:{out_secs:02d}"


def patch_feed(feed: FeedEnhanced) -> FeedEnhanced:
    """Take an VIA feed and patch it for known errors.

    Return another feed.
    """

    new_feed = feed.copy()

    # Per-station stop_times hour shifts (keyed by stop_code).
    # Use positive integers (+1) when VIA's GTFS time is too early, or negative (-1)
    # when too late.  Optionally include "trip_id" (e.g. "112") to restrict the shift
    # to a single trip; omit "trip_id" (or set to None) to apply to all trips at that stop.
    stop_time_hour_fixes: dict[str, dict[str, object]] = {
        "VCVR": {"hours": 1},
        "MSNH": {"hours": 1},
        "ABBO": {"hours": 1},
        "AGAS": {"hours": 1},
        "CHIL": {"hours": 1},
        "KATZ": {"hours": 1},
        "HOPE": {"hours": 1},
        "NBND": {"hours": 1},
        "BBAR": {"hours": 1},
        "ASHN": {"hours": 1},
        "KAMN": {"hours": 1},
        "CLWT": {"hours": 1},
        "BLUE": {"hours": 1},
        "VLMT": {"hours": 1},
        "JASP": {"hours": 1},
        "HINT": {"hours": 1},
        "EDSN": {"hours": 1},
        "EVAN": {"hours": 1},
        "EDMO": {"hours": 1},
        "VKNG": {"hours": 1},
        "WAIN": {"hours": 1},
        "RVRS": {"hours": 1},
        "PLPX": {"hours": 1},
        "WNPG": {"hours": 1},
        "ELMA": {"hours": 1},
        "BRTL": {"hours": 1},
        "OPHR": {"hours": 1},
        "WNTB": {"hours": 1},
        "RCLK": {"hours": 1},
        "COPE": {"hours": 1},
        "MLCH": {"hours": 1},
        "OTTM": {"hours": 1},
        "MNKI": {"hours": 1},
        "RDDT": {"hours": 1},
        "FARL": {"hours": 1},
        "CNYK": {"hours": 1},
        "RLRX": {"hours": 1},
        "RCHN": {"hours": 1},
        "SLKT": {"hours": 1},
        "SAVL": {"hours": 1},
        "FLTL": {"hours": 1},
        "ALWB": {"hours": 1},
    }

    stop_code_to_id: dict[str, str] = {}

    # Wheelchair access for VIA:
    # VIA uses "0" way too often: consider changing it to "2" (no access)
    new_stops = new_feed.stops
    assert new_stops is not None  # Silence MyPy
    for index in new_stops.index:
        stop_code = str(new_stops.loc[index, "stop_code"]).strip()
        stop_id = str(new_stops.loc[index, "stop_id"]).strip()
        stop_code_to_id[stop_code] = stop_id

        # PARE has been fixed on 2023-01-19 !
        # if new_stops.loc[index, "stop_code"] == "PARE":
        # Parent (PARE) station on Jonquiere line is listed as wheelchair accessible
        # because the platform is accessible,
        # but VIA's station info says it's not possible to board the train in a wheelchair.
        # Oh come on, VIA.
        #    new_stops.loc[index, "wheelchair_boarding"] = 0
        #    debug_print(1, "Patched stop PARE"),
        if stop_code == "CHUR":
            # Note that Churchill may have the same problem as Parent (unclear).
            debug_print(1, "Warning, Churchill wheelchair status questionable")
        # We have checked VIA's website: Thompson really has a wheelchair lift (as does Winnipeg).
        # We have checked VIA's website: Prince George, Prince Rupert, & Terrace really have wheelchair lifts.

    # And update with revised stops table
    new_feed.stops = new_stops

    # Apply per-station stop_times hour adjustments if configured
    if stop_time_hour_fixes and new_feed.stop_times is not None:
        new_stop_times = new_feed.stop_times.copy()
        for stop_code, cfg in stop_time_hour_fixes.items():
            if stop_code not in stop_code_to_id:
                debug_print(
                    1, f"Warning: patch stop_code {stop_code} not found in stops"
                )
                continue

            target_stop_id = stop_code_to_id[stop_code]
            delta_hours = int(cfg["hours"])  # type: ignore[arg-type]
            target_trip_id = cfg.get("trip_id")

            mask = new_stop_times["stop_id"].astype(str).str.strip() == target_stop_id
            if target_trip_id is not None:
                mask = mask & (
                    new_stop_times["trip_id"].astype(str).str.strip()
                    == str(target_trip_id).strip()
                )

            matched_count = int(mask.sum())
            if matched_count == 0:
                debug_print(
                    1,
                    f"Warning: no stop_times rows matched {stop_code} "
                    f"(stop_id={target_stop_id}, trip_id={target_trip_id})",
                )
                continue

            new_stop_times.loc[mask, "arrival_time"] = new_stop_times.loc[
                mask, "arrival_time"
            ].apply(lambda s: _shift_gtfs_timestr(s, delta_hours))
            new_stop_times.loc[mask, "departure_time"] = new_stop_times.loc[
                mask, "departure_time"
            ].apply(lambda s: _shift_gtfs_timestr(s, delta_hours))
            debug_print(
                1,
                f"Patched {matched_count} stop_times row(s) at {stop_code} by {delta_hours:+d}h",
            )

        new_feed.stop_times = new_stop_times

    return new_feed
