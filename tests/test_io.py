"""Tests for data handling: checksums, table parsing, sample selection."""

import hashlib
import pathlib

import numpy as np
import pandas as pd
import pytest

from src import io

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_sha256_of_matches_hashlib(tmp_path):
    path = tmp_path / "blob.bin"
    path.write_bytes(b"pantheon" * 1000)
    assert io.sha256_of(path) == hashlib.sha256(b"pantheon" * 1000).hexdigest()


def test_repository_data_file_has_the_recorded_digest():
    """The table shipped with the repo must be the unmodified release file."""
    ds = io.dataset_from_disk_or_web(
        ROOT / "data" / "Pantheon+SH0ES.dat", io.SN_TABLE_URL, io.SN_TABLE_SHA256
    )
    assert ds.sha256 == io.SN_TABLE_SHA256
    assert ds.n_bytes > 500_000


def test_loaded_table_has_expected_shape_and_columns():
    table = io.load_sn_table(ROOT / "data" / "Pantheon+SH0ES.dat")
    assert len(table) == io.N_ROWS == 1701
    for column in ("zHD", "m_b_corr", "m_b_corr_err_DIAG", "IS_CALIBRATOR"):
        assert column in table.columns
    assert table["zHD"].between(0.0, 3.0).all()


def test_cosmology_mask_implements_both_cuts():
    fake = pd.DataFrame(
        {
            "zHD": [0.001, 0.5, 1.0, 2.0],
            "IS_CALIBRATOR": [0, 1, 0, 0],
        }
    )
    assert io.cosmology_mask(fake).tolist() == [False, False, True, True]


def test_cut_report_counts_add_up():
    table = io.load_sn_table(ROOT / "data" / "Pantheon+SH0ES.dat")
    report = io.cut_report(table)
    total, low_z, calib, kept = report["rows"].tolist()
    assert total == len(table)
    assert kept == len(table) - int(
        ((table["zHD"] <= io.Z_MIN) | (table["IS_CALIBRATOR"] == 1)).sum()
    )
    assert 1200 < kept < 1500


def test_reference_values_are_cited():
    refs = io.load_reference_values(ROOT / "data" / "reference_values.csv")
    assert {"label", "value", "sigma", "source"} <= set(refs.columns)
    assert refs["source"].str.len().min() > 10
    assert np.all(refs["sigma"] > 0)


def test_covariance_loader_symmetrises(tmp_path):
    """A tiny asymmetric file must come back symmetric with the right shape."""
    n = 3
    values = np.array([[1.0, 0.2, 0.0], [0.2000001, 1.0, 0.1], [0.0, 0.1, 1.0]])
    path = tmp_path / "toy.cov"
    lines = [str(n)] + [f"{v:.7f}" for v in values.ravel()]
    path.write_text("\n".join(lines) + "\n")
    cov = io.load_covariance(path)
    assert cov.shape == (n, n)
    np.testing.assert_allclose(cov, cov.T)
