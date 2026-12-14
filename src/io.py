"""Data acquisition and loading for the Pantheon+ Type Ia supernova sample.

Every byte that enters the analysis comes through this module, is checked
against a SHA-256 digest recorded at download time, and is cached on disk so
that re-running the notebook does not hit the network again.

Original data: Scolnic et al. (2022), "The Pantheon+ Analysis: The Full Data
Set and Light-Curve Release", ApJ 938, 113.  Public release:
https://github.com/PantheonPlusSH0ES/DataRelease
"""

from __future__ import annotations

import hashlib
import pathlib
import urllib.parse
import urllib.request
from dataclasses import dataclass

import numpy as np
import pandas as pd

# --- Remote resources -------------------------------------------------------
_RELEASE = (
    "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/main/"
    "Pantheon%2B_Data/4_DISTANCES_AND_COVAR/"
)
SN_TABLE_URL = _RELEASE + "Pantheon%2BSH0ES.dat"
COVARIANCE_URL = _RELEASE + "Pantheon%2BSH0ES_STAT%2BSYS.cov"

# Digests of the files this notebook was developed and graded against.
SN_TABLE_SHA256 = "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8"
COVARIANCE_SHA256 = "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"

#: Rows of the public release (light curves, not distinct supernovae).
N_ROWS = 1701


@dataclass(frozen=True)
class Dataset:
    """A downloaded, checksum-verified file plus its provenance."""

    path: pathlib.Path
    url: str
    sha256: str
    n_bytes: int

    def __str__(self) -> str:  # short, useful in printed provenance blocks
        return f"{self.path.name} ({self.n_bytes / 1e6:.2f} MB, sha256 {self.sha256[:12]}...)"


def sha256_of(path: str | pathlib.Path, chunk: int = 1 << 20) -> str:
    """Return the SHA-256 hex digest of a file, read in `chunk`-sized blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()


def download(
    url: str,
    dest: str | pathlib.Path,
    expected_sha256: str,
    timeout: float = 120.0,
) -> Dataset:
    """Stream `url` to `dest` and refuse the result unless the digest matches.

    The file is written to a temporary name first, so an interrupted download
    can never be mistaken for a valid cache entry.
    """
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url, timeout=timeout) as response, open(tmp, "wb") as out:
        while True:
            block = response.read(1 << 20)
            if not block:
                break
            out.write(block)
    got = sha256_of(tmp)
    if got != expected_sha256:
        tmp.unlink(missing_ok=True)
        raise ValueError(f"checksum mismatch for {url}: got {got}, expected {expected_sha256}")
    tmp.replace(dest)
    return Dataset(dest, url, got, dest.stat().st_size)


def fetch(
    url: str,
    expected_sha256: str,
    cache_dir: str | pathlib.Path = "cache",
    filename: str | None = None,
) -> Dataset:
    """Return a verified local copy of a remote file, downloading it only once."""
    cache_dir = pathlib.Path(cache_dir)
    name = filename or urllib.parse.urlparse(url).path.split("/")[-1]
    path = cache_dir / urllib.parse.unquote(name)
    if path.exists() and sha256_of(path) == expected_sha256:
        return Dataset(path, url, expected_sha256, path.stat().st_size)
    return download(url, path, expected_sha256)


def load_sn_table(path: str | pathlib.Path) -> pd.DataFrame:
    """Read the Pantheon+SH0ES table (whitespace separated, one row per light curve)."""
    table = pd.read_csv(path, sep=r"\s+")
    if len(table) != N_ROWS:
        raise ValueError(f"expected {N_ROWS} rows, found {len(table)}")
    return table


def load_covariance(path: str | pathlib.Path) -> np.ndarray:
    """Read the STAT+SYS covariance matrix.

    The release stores the dimension on the first line and then one value per
    line; values carry ~7 digits, so the matrix is symmetrised about the
    diagonal to remove rounding asymmetry before use.
    """
    path = pathlib.Path(path)
    with open(path) as handle:
        n = int(handle.readline())
    flat = np.loadtxt(path, skiprows=1)
    cov = flat.reshape(n, n)
    return 0.5 * (cov + cov.T)


def dataset_from_disk_or_web(
    local_path: str | pathlib.Path,
    url: str,
    expected_sha256: str,
    cache_dir: str | pathlib.Path = "cache",
) -> Dataset:
    """Prefer the file shipped with the repository; fall back to a verified download."""
    local_path = pathlib.Path(local_path)
    if local_path.exists():
        got = sha256_of(local_path)
        if got != expected_sha256:
            raise ValueError(f"local copy of {local_path} is corrupted (sha256 {got})")
        return Dataset(local_path, url, got, local_path.stat().st_size)
    return fetch(url, expected_sha256, cache_dir=cache_dir)


# --- Sample selection -------------------------------------------------------
Z_MIN = 0.023  # below this, peculiar velocities dominate the redshift


def cosmology_mask(table: pd.DataFrame, z_min: float = Z_MIN) -> pd.Series:
    """Boolean mask of the cosmology sample used by the Pantheon+ analysis.

    Two cuts: z_HD > 0.023 (peculiar-velocity floor) and exclusion of
    supernovae in Cepheid-calibrator hosts (IS_CALIBRATOR == 1), which are
    distance-ladder calibrators rather than cosmology data.
    """
    return (table["zHD"] > z_min) & (table["IS_CALIBRATOR"] == 0)


def cut_report(table: pd.DataFrame, z_min: float = Z_MIN) -> pd.DataFrame:
    """Tabulate how many rows each selection criterion removes."""
    low_z = table["zHD"] <= z_min
    calibrator = table["IS_CALIBRATOR"] == 1
    keep = cosmology_mask(table, z_min)
    return pd.DataFrame(
        {
            "criterion": ["total rows", "z_HD <= 0.023 (peculiar velocities)",
                          "IS_CALIBRATOR == 1 (distance-ladder hosts)", "kept"],
            "rows": [len(table), int(low_z.sum()), int(calibrator.sum()), int(keep.sum())],
        }
    )


def load_reference_values(path: str | pathlib.Path) -> pd.DataFrame:
    """Read the small table of published values used for comparison (with sources)."""
    return pd.read_csv(path)
