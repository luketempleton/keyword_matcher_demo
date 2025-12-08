import io
from typing import Dict, List, Tuple

import pandas as pd
import yaml
from rapidfuzz import fuzz


Strictness = str


def load_dataset(file) -> pd.DataFrame:
    """
    Load a CSV or Excel file into a DataFrame.
    """
    filename = file.name if hasattr(file, "name") else ""
    if filename.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)
    return df


def load_themes_from_text_or_file(yaml_text: str | None, yaml_file) -> Dict[str, List[str]]:
    """
    Load themes from either:
    - YAML text (takes priority), or
    - an uploaded YAML file, or
    - raise ValueError if nothing provided.
    """
    if yaml_text and yaml_text.strip():
        return yaml.safe_load(yaml_text)

    if yaml_file is not None:
        return yaml.safe_load(yaml_file)

    raise ValueError("No YAML themes provided.")


def get_threshold(strictness: Strictness) -> int:
    """
    Map strictness label to fuzzy match threshold.
    """
    mapping = {
        "Strict": 90,
        "Medium": 80,
        "Broad": 70,
    }
    return mapping.get(strictness, 80)


def build_text_blob(row: pd.Series) -> str:
    """
    Combine relevant text columns into a single blob for matching.
    Adjust this to match your real column names if needed.
    """
    parts = []
    for col in ("title", "summary", "entity"):
        if col in row and pd.notnull(row[col]):
            parts.append(str(row[col]))
    return " ".join(parts).lower()


def match_row_to_themes(
    text: str,
    themes: Dict[str, List[str]],
    threshold: int,
) -> List[Tuple[str, int]]:
    """
    Given a text blob and themes, return a list of (theme, best_score) above threshold.
    """
    matches: List[Tuple[str, int]] = []
    for theme, keywords in themes.items():
        best_score = 0
        for kw in keywords:
            score = fuzz.partial_ratio(text, kw.lower())
            if score > best_score:
                best_score = score
        if best_score >= threshold:
            matches.append((theme, best_score))
    return matches


def run_matching(
    df: pd.DataFrame,
    themes: Dict[str, List[str]],
    strictness: Strictness,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, bytes, str]:
    """
    Run the core matching engine:
    - df: input DataFrame
    - themes: mapping of theme -> list of phrases
    - strictness: 'Strict' | 'Medium' | 'Broad'

    Returns:
    - matched_df: rows with at least one theme match
    - summary_by_theme: count of rows per theme
    - top_entities: count of rows per entity
    - excel_bytes: Excel workbook as bytes
    - text_summary: human-readable summary string
    """
    threshold = get_threshold(strictness)

    # Ensure consistent columns
    if "entity" not in df.columns:
        df["entity"] = ""

    text_blobs = df.apply(build_text_blob, axis=1)
    all_matches: List[List[str]] = []
    all_scores: List[List[int]] = []

    for text in text_blobs:
        row_matches = match_row_to_themes(text, themes, threshold)
        all_matches.append([m[0] for m in row_matches])
        all_scores.append([m[1] for m in row_matches])

    df["matched_themes"] = all_matches
    df["match_scores"] = all_scores

    # Filter to rows with at least one match
    mask = df["matched_themes"].apply(lambda x: len(x) > 0)
    matched_df = df[mask].copy()

    # Explode for easier summarisation
    exploded = matched_df.explode("matched_themes")
    summary_by_theme = (
        exploded.groupby("matched_themes")["id"].count().reset_index().rename(columns={"id": "count"})
        if "id" in exploded.columns
        else exploded.groupby("matched_themes").size().reset_index(name="count")
    )

    top_entities = (
        matched_df.groupby("entity").size().reset_index(name="count").sort_values("count", ascending=False)
    )

    # Build text summary
    total_rows = len(df)
    total_matched = len(matched_df)
    lines = [
        f"Total rows: {total_rows}",
        f"Matched rows: {total_matched}",
        "",
        "Matches by theme:",
    ]
    for _, row in summary_by_theme.iterrows():
        lines.append(f"- {row['matched_themes']}: {row['count']}")
    text_summary = "\n".join(lines)

    # Build Excel workbook in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        matched_df.to_excel(writer, sheet_name="Matched Opportunities", index=False)
        summary_by_theme.to_excel(writer, sheet_name="Summary by Theme", index=False)
        top_entities.to_excel(writer, sheet_name="Top Entities", index=False)
    excel_bytes = output.getvalue()

    return matched_df, summary_by_theme, top_entities, excel_bytes, text_summary

