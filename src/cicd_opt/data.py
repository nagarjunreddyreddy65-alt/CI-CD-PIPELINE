"""Stage 1: collapse the job-level TravisTorrent CSV to one row per build.

TravisTorrent rows are *jobs*. A build fans out into several jobs that share the
build's status and duration (verified: 0 conflicting builds in final-2017-01-25),
so we keep the first job row of every ``tr_build_id``.

Only columns needed downstream are read, in chunks, so the 3.3 GB file fits in memory.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import platform
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

EXPECTED_FINAL_2017_01_25_SHA256 = (
    "53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed"
)

# Columns read from the raw CSV. Everything here is either an identifier, a label
# (tr_status / tr_duration) or a candidate *pre-build* feature. All tr_log_* columns
# are parsed from the build's own log and are deliberately never read.
BUILD_COLS = [
    "tr_build_id", "tr_build_number", "tr_prev_build", "gh_project_name", "gh_lang",
    "git_branch", "git_trigger_commit", "gh_is_pr", "gh_by_core_team_member",
    "gh_build_started_at", "git_prev_commit_resolution_status",
    # change size
    "git_diff_src_churn", "git_diff_test_churn", "gh_diff_files_added", "gh_diff_files_deleted",
    "gh_diff_files_modified", "gh_diff_tests_added", "gh_diff_tests_deleted", "gh_diff_src_files",
    "gh_diff_doc_files", "gh_diff_other_files", "gh_num_commits_in_push",
    "git_num_all_built_commits", "gh_num_commits_on_files_touched", "gh_description_complexity",
    # project context
    "gh_team_size", "gh_sloc", "gh_test_lines_per_kloc", "gh_test_cases_per_kloc",
    "gh_asserts_cases_per_kloc", "gh_repo_age", "gh_repo_num_commits",
    # labels (post-build; never used as inputs)
    "tr_status", "tr_duration",
]


def sha256_file(path: Path, chunk: int = 8 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def sha256_uncompressed(path: Path, chunk: int = 8 << 20) -> tuple[str, int]:
    """Return (sha256_hex, uncompressed_byte_count) for either .csv or .csv.gz."""
    h = hashlib.sha256()
    total = 0
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rb") as f:
        while block := f.read(chunk):
            total += len(block)
            h.update(block)
    return h.hexdigest(), total


def prepare(raw_csv: Path, data_dir: Path, reports_dir: Path, chunksize: int = 500_000,
            hash_file: bool = True) -> pd.DataFrame:
    if not raw_csv.exists():
        raise FileNotFoundError(
            f"Raw TravisTorrent CSV not found: {raw_csv}. "
            "Set TRAVISTORRENT_RAW_CSV to the path of final-2017-01-25.csv or final-2017-01-25.csv.gz."
        )
    parts, n_rows = [], 0
    for ch in pd.read_csv(
        raw_csv,
        usecols=BUILD_COLS,
        chunksize=chunksize,
        low_memory=False,
        compression="infer",
    ):
        n_rows += len(ch)
        parts.append(ch.drop_duplicates("tr_build_id"))
        print(f"  ...read {n_rows:,} job rows", flush=True)

    b = pd.concat(parts, ignore_index=True).drop_duplicates("tr_build_id").reset_index(drop=True)
    if b["tr_build_id"].duplicated().any():
        raise RuntimeError("Duplicate tr_build_id detected after job-to-build collapse.")

    b["started_at"] = pd.to_datetime(b["gh_build_started_at"], utc=True, errors="coerce")
    n_bad_time = int(b["started_at"].isna().sum())
    b = b.dropna(subset=["started_at"]).reset_index(drop=True)

    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    out = data_dir / "builds.pkl"
    b.to_pickle(out)

    dur = pd.to_numeric(b["tr_duration"], errors="coerce")
    is_gz = raw_csv.suffix.lower() == ".gz"
    uncomp_sha, uncomp_bytes = sha256_uncompressed(raw_csv) if hash_file else (None, None)
    canonical_name = raw_csv.name[:-3] if is_gz and raw_csv.name.endswith(".gz") else raw_csv.name

    manifest = {
        "source_file": canonical_name,
        "loaded_from_archive": raw_csv.name,
        "source_bytes": int(uncomp_bytes) if uncomp_bytes is not None else raw_csv.stat().st_size,
        "source_sha256": uncomp_sha,
        "compressed_bytes": raw_csv.stat().st_size if is_gz else None,
        "compressed_sha256": sha256_file(raw_csv) if (hash_file and is_gz) else None,
        "official_doi": "10.6084/m9.figshare.19314170",
        "sha256_matches_official_release": (
            uncomp_sha == EXPECTED_FINAL_2017_01_25_SHA256 if uncomp_sha else None
        ),
        "job_rows": int(n_rows),
        "builds": len(b),
        "builds_dropped_unparseable_start_time": n_bad_time,
        "projects": int(b["gh_project_name"].nunique()),
        "languages": {str(k): int(v) for k, v in b["gh_lang"].value_counts().items()},
        "status_counts": {str(k): int(v) for k, v in b["tr_status"].value_counts(dropna=False).items()},
        "start_min": str(b["started_at"].min()),
        "start_max": str(b["started_at"].max()),
        "duration_nonpositive_or_missing": int(((dur <= 0) | dur.isna()).sum()),
        "duplicate_trigger_commits_within_project": int(
            b.duplicated(["gh_project_name", "git_trigger_commit"]).sum()),
        "prepared_at": datetime.now(UTC).isoformat(),
        "versions": {"python": platform.python_version(), "pandas": pd.__version__,
                     "numpy": np.__version__, "scikit-learn": sklearn.__version__},
    }
    for d in (data_dir, reports_dir):
        with open(d / "dataset_manifest.json", "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))
    return b
