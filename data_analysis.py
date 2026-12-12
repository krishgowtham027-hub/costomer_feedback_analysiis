import pandas as pd


def load_data(file_path):
    """Load customer feedback from a CSV file."""
    df = pd.read_csv(file_path)
    return df


def clean_data(df):
    """Clean missing values and duplicate records."""
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df = df.drop_duplicates()

    if "feedback" in df.columns:
        df["feedback"] = df["feedback"].fillna("").astype(str)

    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(
            df["rating"], errors="coerce"
        )

    return df


def analyze_ratings(df):
    """Calculate customer rating statistics."""
    return df["rating"].describe()


def classify_sentiment(rating):
    """Classify feedback using customer ratings."""
    if pd.isna(rating):
        return "Unknown"
    elif rating >= 4:
        return "Positive"
    elif rating == 3:
        return "Neutral"
    else:
        return "Negative"


def add_sentiment(df):
    """Add sentiment labels to the dataset."""
    df = df.copy()
    df["sentiment"] = df["rating"].apply(
        classify_sentiment
    )
    return df


def product_analysis(df):
    """Analyze feedback product-wise."""
    if "product" not in df.columns:
        return None

    return df.groupby("product")["rating"].mean()
# ==========================================
# FINAL DATASET GENERATION
# ==========================================

from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"

ORIGINAL_FILE = DATA_FOLDER / "Womens Clothing E-Commerce Reviews.csv"
NEW_FILE = DATA_FOLDER / "new_reviews.csv"
FINAL_FILE = DATA_FOLDER / "final_dataset.csv"


def prepare_columns(df):
    df = df.copy()

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    # Handle original and new dataset column names
    aliases = {
        "clothing_id": "clothing_id",
        "review_text": "review_text",
        "feedback": "review_text",
        "recommended_ind": "recommended_ind",
        "positive_feedback_count": "positive_feedback_count",
        "customer_name": "customer_name",
        "submitted_at": "submitted_at",
        "division_name": "division_name",
        "department_name": "department_name",
        "class_name": "class_name"
    }

    df = df.rename(columns=aliases)

    required_columns = [
        "clothing_id",
        "age",
        "title",
        "review_text",
        "rating",
        "recommended_ind",
        "positive_feedback_count",
        "division_name",
        "department_name",
        "class_name",
        "customer_name",
        "submitted_at"
    ]

    for column in required_columns:
        if column not in df.columns:
            df[column] = pd.NA

    return df[required_columns]


def generate_final_dataset():

    # Check source files
    if not ORIGINAL_FILE.exists():
        raise FileNotFoundError(
            f"Original dataset not found: {ORIGINAL_FILE.name}"
        )

    if not NEW_FILE.exists():
        raise FileNotFoundError(
            f"New reviews file not found: {NEW_FILE.name}"
        )

    # Load both datasets
    original_df = pd.read_csv(ORIGINAL_FILE)
    new_df = pd.read_csv(NEW_FILE)

    # Standardize columns
    original_df = prepare_columns(original_df)
    new_df = prepare_columns(new_df)

    # Combine datasets
    final_df = pd.concat(
        [original_df, new_df],
        ignore_index=True
    )

    # Clean data
    final_df = final_df.drop_duplicates()

    final_df["rating"] = pd.to_numeric(
        final_df["rating"], errors="coerce"
    )

    final_df["age"] = pd.to_numeric(
        final_df["age"], errors="coerce"
    )

    final_df["recommended_ind"] = pd.to_numeric(
        final_df["recommended_ind"], errors="coerce"
    )

    final_df["positive_feedback_count"] = pd.to_numeric(
        final_df["positive_feedback_count"],
        errors="coerce"
    )

    final_df["review_text"] = (
        final_df["review_text"].fillna("").astype(str)
    )

    final_df["title"] = (
        final_df["title"].fillna("").astype(str)
    )

    # Add sentiment analysis
    final_df["sentiment"] = final_df["rating"].apply(
        classify_sentiment
    )

    # Save final dataset
    final_df.to_csv(
        FINAL_FILE,
        index=False
    )

    print("\nFINAL DATASET CREATED SUCCESSFULLY!")
    print("File:", FINAL_FILE)
    print("Total records:", len(final_df))
    print("Total columns:", len(final_df.columns))
    print("\nSentiment Summary:")
    print(final_df["sentiment"].value_counts())
    print("\nDataset Preview:")
    print(final_df.head())


if __name__ == "__main__":
    generate_final_dataset()