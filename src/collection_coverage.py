"""Coverage of scheduled slots: missing acquisition is never zero air traffic."""
import pandas as pd


def summarize_coverage(entries, start, end, interval_seconds=300):
    records = [e for e in entries if e.get("source_url", "").endswith("/states/all")]
    attempts = pd.DataFrame(records)
    start, end = pd.Timestamp(start).tz_convert("UTC"), pd.Timestamp(end).tz_convert("UTC")
    slots = pd.date_range(start, end, freq=f"{interval_seconds}s", inclusive="left")
    rows = []
    if not attempts.empty:
        attempts["attempt_utc"] = pd.to_datetime(attempts.get("attempted_at_utc", attempts.retrieved_at_utc), utc=True)
        attempts["retrieval_utc"] = pd.to_datetime(attempts.retrieved_at_utc, utc=True)
        attempts["success"] = [e.get("outcome") == "success" or
                               (e.get("status") == 200 and "path" in e) for e in records]
        attempts["empty"] = [bool(success and e.get("state_count") == 0)
                             for e, success in zip(records, attempts.success)]
        attempts["scheduled_slot_utc"] = pd.Series(pd.NaT, index=attempts.index, dtype="datetime64[ns, UTC]")
        attempt_seconds = attempts.attempt_utc.astype("int64") / 1e9
    for slot in slots:
        # Match by request START, with a 90 s startup tolerance, rather than by response time.
        # Legacy logs have no explicit task tag: alignment is evidence, not task-event history.
        candidates = attempts.loc[(attempt_seconds >= slot.value / 1e9 - 5) &
                                  (attempt_seconds < slot.value / 1e9 + 90)] if not attempts.empty else pd.DataFrame()
        if candidates.empty:
            outcome, empty, status = "no_collection", False, None
        else:
            index = candidates.index[candidates.success][0] if candidates.success.any() else candidates.index[0]
            attempts.loc[index, "scheduled_slot_utc"] = slot
            chosen = attempts.loc[index]
            outcome = "successful_response" if chosen.success else (
                "deferred" if chosen.get("outcome") == "deferred" else "failed_request")
            empty, status = bool(attempts.loc[index, "empty"]), chosen.get("status")
        rows.append({"scheduled_utc": slot, "outcome": outcome, "empty_response": empty, "http_status": status})
    coverage = pd.DataFrame(rows, columns=["scheduled_utc", "outcome", "empty_response", "http_status"])
    successes = attempts.loc[attempts.success].sort_values("attempt_utc") if not attempts.empty else pd.DataFrame()
    intervals = pd.DataFrame()
    if not successes.empty:
        intervals = successes[["attempt_utc", "retrieval_utc", "scheduled_slot_utc"]].copy()
        intervals["seconds_since_previous_success"] = intervals.attempt_utc.diff().dt.total_seconds()
        intervals["gap_over_330_seconds"] = intervals.seconds_since_previous_success.gt(interval_seconds + 30)
    counts = coverage.outcome.value_counts().to_dict()
    summary = {"first_success_utc": successes.retrieval_utc.iloc[0].isoformat() if len(successes) else None,
               "latest_success_utc": successes.retrieval_utc.iloc[-1].isoformat() if len(successes) else None,
               "successful_responses": int(attempts.success.sum()) if len(attempts) else 0,
               "failed_requests": sum(not s and e.get("outcome") != "deferred" for s, e in zip(attempts.success, records)) if len(attempts) else 0,
               "empty_responses": int(attempts["empty"].sum()) if len(attempts) else 0,
               "expected_scheduled_slots": len(slots), "scheduled_outcomes": counts,
               "scheduled_start_utc": pd.Timestamp(start).isoformat(), "coverage_end_utc": pd.Timestamp(end).isoformat(),
               "alignment_tolerance_seconds": 90}
    return attempts, coverage, intervals, summary


def missing_runs(slots, missing, interval_seconds):
    """Gap list: one row per run of consecutive missing slots (start of first slot, end of last slot)."""
    step = pd.to_timedelta(interval_seconds, unit="s")
    run_id = (missing & ~missing.shift(fill_value=False)).cumsum()
    gaps = [{"gap_start_utc": group.min(), "gap_end_utc": group.max() + step, "missing_slots": len(group),
             "missing_hours": len(group) * interval_seconds / 3600}
            for _, group in slots[missing].groupby(run_id[missing])]
    return pd.DataFrame(gaps, columns=["gap_start_utc", "gap_end_utc", "missing_slots", "missing_hours"])


def window_coverage(entries, windows, excluded, interval_seconds=300, now=None):
    """Coverage per collection window and in total (CC-13), from the manifest entries, not from a schedule file.

    windows / excluded: [(start, end, label)] UTC timestamps (prepare.utc_periods). A slot inside an excluded
    period is neither expected nor missing: it is reported as excluded time with its reason. A window that is
    still running ends with its newest successful snapshot, so an old local copy does not look like a gap; a
    window that has not started has no slots. Returns (summary per window + total, gaps, excluded time).

    Slots are matched to attempts from 5 s before to 90 s after the slot (summarize_coverage), while prepare.py
    filters by the snapshot's own time; at a period boundary the two can differ by one snapshot. Overlapping
    excluded periods are counted once in the summary but listed separately in the excluded-time table.
    """
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")
    now = now.tz_localize("UTC") if now.tzinfo is None else now
    step = pd.to_timedelta(interval_seconds, unit="s")
    successes = pd.to_datetime([e.get("attempted_at_utc") or e["retrieved_at_utc"] for e in entries
                                if e.get("outcome") == "success" and e.get("source_url", "").endswith("/states/all")],
                               utc=True, format="ISO8601")
    summaries, gap_tables, excluded_rows = [], [], []
    for start, end, name in windows:
        status = "finished" if now >= end else "running" if now >= start else "not started"
        if status == "running":
            newest = successes[(successes >= start) & (successes < end)]
            end = min(end, newest.max().floor(step) + step) if len(newest) else start
        elif status == "not started":
            end = start
        _, slots, _, _ = summarize_coverage(entries, start, end, interval_seconds) if end > start else (
            None, pd.DataFrame(columns=["scheduled_utc", "outcome"]), None, None)
        times = pd.Series(pd.to_datetime(slots.scheduled_utc, utc=True), index=slots.index)
        is_excluded = times.apply(lambda t: any(s <= t < e for s, e, _ in excluded)).astype(bool)
        success = slots.outcome.eq("successful_response")
        missing = ~is_excluded & ~success
        gaps = missing_runs(times, missing, interval_seconds).assign(window=name)
        gap_tables.append(gaps)
        for ex_start, ex_end, reason in excluded:
            inside = times.ge(ex_start) & times.lt(ex_end)
            if inside.any():
                excluded_rows.append({"window": name, "excluded_start_utc": times[inside].min(),
                                      "excluded_end_utc": times[inside].max() + step, "excluded_slots": int(inside.sum()),
                                      "excluded_hours": inside.sum() * interval_seconds / 3600,
                                      # Counted by time, not by slot: snapshots in a DarkWake rarely align to a slot.
                                      "successful_snapshots_dropped": int(((successes >= max(ex_start, start)) &
                                                                           (successes < min(ex_end, end))).sum()),
                                      "reason": reason})
        valid = int((~is_excluded).sum())
        summaries.append({"window": name, "status": status, "start_utc": start, "end_utc": end,
                          "planned_slots": len(slots), "excluded_slots": int(is_excluded.sum()), "valid_slots": valid,
                          "successful_slots": int((success & ~is_excluded).sum()), "gaps": len(gaps),
                          "missing_slots": int(missing.sum()), "missing_hours": missing.sum() * interval_seconds / 3600,
                          "excluded_hours": is_excluded.sum() * interval_seconds / 3600,
                          "valid_days": valid * interval_seconds / 86400})
    summary = pd.DataFrame(summaries)
    if len(summary):
        total = summary.drop(columns=["window", "status", "start_utc", "end_utc"]).sum()
        summary = pd.concat([summary, pd.DataFrame([{"window": "total", "status": "", "start_utc": summary.start_utc.min(),
                                                     "end_utc": summary.end_utc.max(), **total.to_dict()}])],
                            ignore_index=True)
        counts = ["planned_slots", "excluded_slots", "valid_slots", "successful_slots", "gaps", "missing_slots"]
        summary[counts] = summary[counts].astype(int)
        summary["coverage_pct"] = (100 * summary.successful_slots / summary.valid_slots.where(summary.valid_slots > 0)).round(2)
    gap_columns = ["window", "gap_start_utc", "gap_end_utc", "missing_slots", "missing_hours"]
    gap_tables = [g for g in gap_tables if len(g)]
    gaps = pd.concat(gap_tables, ignore_index=True)[gap_columns] if gap_tables else pd.DataFrame(columns=gap_columns)
    excluded_table = pd.DataFrame(excluded_rows, columns=["window", "excluded_start_utc", "excluded_end_utc",
                                                          "excluded_slots", "excluded_hours",
                                                          "successful_snapshots_dropped", "reason"])
    return summary, gaps, excluded_table
