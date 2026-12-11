import pandas as pd
import os

def test_movie_metadata_validity():
    """Verify that the required input CSV exists and contains expected columns."""
    file_path = "data/movie_metadata.csv"
    assert os.path.exists(file_path), f"Required input file {file_path} not found."
    df = pd.read_csv(file_path)
    expected_columns = ["title", "duration", "budget", "imdb_score"]
    for col in expected_columns:
        assert any(col.lower() in c.lower() for c in df.columns), f"Column {col} missing from metadata CSV"