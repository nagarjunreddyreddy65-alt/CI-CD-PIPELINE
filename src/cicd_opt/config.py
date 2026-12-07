"""Configuration loading and portable path resolution."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = REPO_ROOT / "configs" / "default.yaml"


@dataclass
class Config:
    raw: dict[str, Any]

    def _path(self, key: str) -> Path:
        p = Path(self.raw["paths"][key])
        return p if p.is_absolute() else (REPO_ROOT / p).resolve()

    @property
    def raw_csv(self) -> Path:
        env_csv = os.environ.get("TRAVISTORRENT_RAW_CSV")
        if env_csv:
            return Path(env_csv).expanduser().resolve()
        configured = self._path("raw_csv")
        if configured.exists():
            return configured
        gz_sibling = configured.with_name(configured.name + ".gz")
        if gz_sibling.exists():
            return gz_sibling
        for candidate in (
            REPO_ROOT / "data" / "raw" / "final-2017-01-25.csv",
            REPO_ROOT / "data" / "raw" / "final-2017-01-25.csv.gz",
            Path.home() / "data" / "raw" / "final-2017-01-25.csv",
            Path.home() / "data" / "raw" / "final-2017-01-25.csv.gz",
        ):
            if candidate.exists():
                return candidate.resolve()
        return configured

    @property
    def data_dir(self) -> Path:
        env_dir = os.environ.get("TRAVISTORRENT_DATA_DIR")
        if env_dir:
            return Path(env_dir).expanduser().resolve()
        return self._path("data_dir")

    @property
    def models_dir(self) -> Path:
        return self._path("models_dir")

    @property
    def reports_dir(self) -> Path:
        return self._path("reports_dir")

    @property
    def seed(self) -> int:
        return int(self.raw.get("seed", 42))

    def get(self, *keys: str, default: Any = None) -> Any:
        node: Any = self.raw
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        return node

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.models_dir, self.reports_dir, self.reports_dir / "figures"):
            d.mkdir(parents=True, exist_ok=True)


def load_config(path: str | Path | None = None, raw_csv: str | None = None) -> Config:
    with open(path or DEFAULT_CONFIG, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    if raw_csv:
        raw["paths"]["raw_csv"] = raw_csv
    cfg = Config(raw)
    cfg.ensure_dirs()
    return cfg
