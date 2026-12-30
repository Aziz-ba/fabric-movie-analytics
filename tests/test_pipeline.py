"""Tests for the local medallion pipeline (local/pipeline.py).

Importing the module runs the full Bronze -> Silver -> Gold pipeline against
the real data/movie_metadata.csv, so these tests exercise the actual
computation instead of a mock.
"""
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "local"))

import pipeline  # noqa: E402  (import after sys.path tweak; runs the pipeline)


def test_bronze_loads_raw_csv():
    assert len(pipeline.bronze) > 0
    expected = {"movie_title", "title_year", "imdb_score", "genres", "budget", "gross"}
    assert expected.issubset(pipeline.bronze.columns)


def test_silver_cleans_and_derives_columns():
    silver = pipeline.silver
    assert silver["imdb_score"].isna().sum() == 0
    assert silver["title_year"].isna().sum() == 0
    assert pd.api.types.is_integer_dtype(silver["title_year"])
    assert (silver["decade"] == (silver["title_year"] // 10 * 10)).all()
    assert not silver["movie_title"].str.contains("\xa0").any()


def test_gold_rating_by_genre_respects_min_films_threshold():
    by_genre = pipeline.by_genre
    assert (by_genre["films"] >= 50).all()
    assert list(by_genre["avg_rating"]) == sorted(by_genre["avg_rating"], reverse=True)
    assert (ROOT / "local" / "gold" / "rating_by_genre.csv").exists()


def test_gold_top_roi_has_no_inf_and_respects_min_budget():
    top_roi = pipeline.top_roi
    assert (top_roi["budget"] >= 1_000_000).all()
    assert not top_roi["roi"].isin([float("inf"), float("-inf")]).any()
    assert not top_roi["roi"].isna().any()
    assert list(top_roi["roi"]) == sorted(top_roi["roi"], reverse=True)
    assert (ROOT / "local" / "gold" / "top_roi.csv").exists()
