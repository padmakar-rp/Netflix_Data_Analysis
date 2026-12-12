"""Preprocessing package for cleaning, validating, and enriching Netflix catalog data."""

from Backend.preprocessing.clean_data import (
    clean_netflix_data,
    clean_text_columns,
    correct_data_types,
    export_cleaned_dataset,
    inspect_dataset_info,
    load_dataset,
    load_raw_data,
    validate_cleaned_dataset,
)
from Backend.preprocessing.feature_engineering import (
    convert_date_columns,
    engineer_features,
    extract_year_and_month,
    process_cast_and_directors,
    separate_movie_duration_and_seasons,
    split_multiple_countries,
    split_multiple_genres,
)
from Backend.preprocessing.handle_missing_values import (
    fix_shifted_rating_duration,
    handle_missing_values,
)
from Backend.preprocessing.remove_duplicates import remove_duplicates

__all__ = [
    "load_dataset",
    "load_raw_data",
    "inspect_dataset_info",
    "clean_text_columns",
    "correct_data_types",
    "handle_missing_values",
    "fix_shifted_rating_duration",
    "remove_duplicates",
    "convert_date_columns",
    "extract_year_and_month",
    "separate_movie_duration_and_seasons",
    "split_multiple_countries",
    "split_multiple_genres",
    "process_cast_and_directors",
    "engineer_features",
    "validate_cleaned_dataset",
    "export_cleaned_dataset",
    "clean_netflix_data",
]
