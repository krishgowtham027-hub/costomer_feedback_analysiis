import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

# -----------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Customer Feedback Analysis",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Customer Feedback Analysis")
st.markdown("### Women's Clothing E-Commerce Customer Reviews Dashboard")

# -----------------------------------
# 2. FILE LOCATIONS
# -----------------------------------

DATA_FOLDER = Path(__file__).parent / "data"
DATA_FOLDER.mkdir(exist_ok=True)

SUBMISSIONS_FILE = DATA_FOLDER / "new_reviews.csv"

possible_files = [
    DATA_FOLDER / "Womens Clothing E-Commerce Reviews.csv",
    DATA_FOLDER / "reviews.csv",
    Path(__file__).parent / "Womens Clothing E-Commerce Reviews.csv"
]

# -----------------------------------
# 3. LOAD ORIGINAL DATASET
# -----------------------------------

df = None
loaded_file = None

for file in possible_files:
    if file.exists() and file.stat().st_size > 0:
        try:
            temp_df = pd.read_csv(file)
            if not temp_df.empty:
                df = temp_df
                loaded_file = file.name
                break
        except Exception:
            continue

if df is None:
    st.error("Dataset not found or the CSV file is empty.")
    st.info(
        "Place Womens Clothing E-Commerce Reviews.csv "
        "inside the data folder."
    )
    st.stop()

df.columns = df.columns.str.strip()

required_columns = [
    "Clothing ID",
    "Age",
    "Review Text",
    "Rating",
    "Recommended IND",
    "Positive Feedback Count",
    "Division Name",
    "Department Name",
    "Class Name"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

st.success(f"Original dataset loaded: {loaded_file}")

# -----------------------------------
# 4. DATA CLEANING
# -----------------------------------

df["Review Text"] = df["Review Text"].fillna("").astype(str)

for col in [
    "Rating",
    "Age",
    "Clothing ID",
    "Recommended IND",
    "Positive Feedback Count"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["Rating"] = df["Rating"].fillna(0)

for col in ["Class Name", "Department Name", "Division Name"]:
    df[col] = df[col].fillna("Unknown").astype(str)

# Identify original dataset reviews
if "Customer Name" not in df.columns:
    df["Customer Name"] = "Historical Dataset"

if "Submitted At" not in df.columns:
    df["Submitted At"] = ""

# -----------------------------------
# 5. SENTIMENT FUNCTION
# -----------------------------------

def get_sentiment(rating):
    if rating >= 4:
        return "Positive"
    elif rating == 3:
        return "Neutral"
    else:
        return "Negative"


# -----------------------------------
# 6. CUSTOMER REVIEW SUBMISSION
# -----------------------------------

st.divider()
st.header("✍️ Submit a Customer Review")

st.write("Customers can submit a new review using this form.")

category_options = sorted(df["Class Name"].dropna().unique().tolist())

with st.form("customer_review_form", clear_on_submit=True):

    customer_name = st.text_input("Customer Name")

    clothing_id = st.number_input(
        "Product / Clothing ID",
        min_value=0,
        step=1
    )

    category = st.selectbox(
        "Product Category",
        category_options
    )

    rating = st.selectbox(
        "Rating",
        [1, 2, 3, 4, 5]
    )

    review_text = st.text_area("Write Your Review")

    submitted = st.form_submit_button("Submit Review")

    if submitted:

        if not customer_name.strip():
            st.error("Please enter your name.")

        elif not review_text.strip():
            st.error("Please enter your review.")

        else:
            new_review = {
                "Clothing ID": int(clothing_id),
                "Age": None,
                "Title": "",
                "Review Text": review_text.strip(),
                "Rating": int(rating),
                "Recommended IND": None,
                "Positive Feedback Count": 0,
                "Division Name": "Unknown",
                "Department Name": "Unknown",
                "Class Name": category,
                "Customer Name": customer_name.strip(),
                "Submitted At": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            new_df = pd.DataFrame([new_review])

            if SUBMISSIONS_FILE.exists():
                try:
                    old_reviews = pd.read_csv(SUBMISSIONS_FILE)
                    new_df = pd.concat(
                        [old_reviews, new_df],
                        ignore_index=True
                    )
                except Exception:
                    st.error("Could not read the saved customer reviews.")
                    st.stop()

            new_df.to_csv(SUBMISSIONS_FILE, index=False)

            st.success("Your review was submitted successfully!")
            st.info(
                f"Sentiment: {get_sentiment(rating)}"
            )

            st.rerun()

# -----------------------------------
# 7. LOAD SAVED CUSTOMER REVIEWS
# -----------------------------------

if SUBMISSIONS_FILE.exists():
    try:
        new_reviews = pd.read_csv(SUBMISSIONS_FILE)

        for col in df.columns:
            if col not in new_reviews.columns:
                new_reviews[col] = None

        for col in new_reviews.columns:
            if col not in df.columns:
                df[col] = None

        new_reviews = new_reviews[df.columns]

        df = pd.concat(
            [df, new_reviews],
            ignore_index=True
        )

    except Exception:
        st.warning("Saved customer reviews could not be loaded.")

df["Review Text"] = df["Review Text"].fillna("").astype(str)
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce").fillna(0)

df["Sentiment"] = df["Rating"].apply(get_sentiment)

# -----------------------------------
# 8. SIDEBAR FILTERS
# -----------------------------------

st.sidebar.header("Dashboard Filters")

categories = sorted(df["Class Name"].dropna().unique().tolist())

selected_categories = st.sidebar.multiselect(
    "Select Product Category",
    categories,
    default=categories
)

selected_ratings = st.sidebar.multiselect(
    "Select Rating",
    sorted(df["Rating"].dropna().unique().tolist()),
    default=sorted(df["Rating"].dropna().unique().tolist())
)

filtered_df = df[
    (df["Class Name"].isin(selected_categories)) &
    (df["Rating"].isin(selected_ratings))
].copy()

# -----------------------------------
# 9. KEY PERFORMANCE INDICATORS
# -----------------------------------

st.divider()
st.header("📊 Dashboard Overview")

total_reviews = len(filtered_df)

average_rating = (
    filtered_df["Rating"].mean()
    if total_reviews > 0 else 0
)

positive_reviews = len(
    filtered_df[filtered_df["Sentiment"] == "Positive"]
)

negative_reviews = len(
    filtered_df[filtered_df["Sentiment"] == "Negative"]
)

neutral_reviews = len(
    filtered_df[filtered_df["Sentiment"] == "Neutral"]
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Reviews", f"{total_reviews:,}")
col2.metric("Average Rating", f"{average_rating:.2f} / 5")
col3.metric("Positive Reviews", f"{positive_reviews:,}")
col4.metric("Negative Reviews", f"{negative_reviews:,}")

# -----------------------------------
# 10. SENTIMENT ANALYSIS
# -----------------------------------

st.divider()
st.header("😊 Customer Sentiment Analysis")

if total_reviews > 0:

    sentiment_counts = (
        filtered_df["Sentiment"]
        .value_counts()
        .reindex(["Positive", "Neutral", "Negative"], fill_value=0)
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Sentiment Distribution")
        st.bar_chart(sentiment_counts)

    with chart_col2:
        st.subheader("Sentiment Percentage")
        st.bar_chart(sentiment_counts / total_reviews * 100)

# -----------------------------------
# 11. RATING ANALYSIS
# -----------------------------------

st.divider()
st.header("⭐ Rating Analysis")

if total_reviews > 0:
    rating_counts = filtered_df["Rating"].value_counts().sort_index()
    st.bar_chart(rating_counts)

# -----------------------------------
# 12. PRODUCT CATEGORY ANALYSIS
# -----------------------------------

st.divider()
st.header("👗 Product Category Analysis")

st.bar_chart(filtered_df["Class Name"].value_counts())

# -----------------------------------
# 13. DEPARTMENT ANALYSIS
# -----------------------------------

st.divider()
st.header("🏬 Department Analysis")

st.bar_chart(filtered_df["Department Name"].value_counts())

# -----------------------------------
# 14. CUSTOMER RECOMMENDATION ANALYSIS
# -----------------------------------

st.divider()
st.header("👍 Customer Recommendations")

recommendation_counts = (
    filtered_df["Recommended IND"]
    .map({1: "Recommended", 0: "Not Recommended"})
    .fillna("Unknown")
    .value_counts()
)

st.bar_chart(recommendation_counts)

# -----------------------------------
# 15. CUSTOMER AGE ANALYSIS
# -----------------------------------

st.divider()
st.header("👥 Customer Age Analysis")

age_data = filtered_df["Age"].dropna()

if not age_data.empty:
    st.bar_chart(age_data.value_counts().sort_index())
else:
    st.info("No age data available.")

# -----------------------------------
# 16. POSITIVE FEEDBACK ANALYSIS
# -----------------------------------

st.divider()
st.header("💬 Positive Feedback Analysis")

feedback_data = (
    filtered_df.groupby("Class Name")["Positive Feedback Count"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(feedback_data)

# -----------------------------------
# 17. CUSTOMER REVIEW SEARCH
# -----------------------------------

st.divider()
st.header("🔍 Search Customer Reviews")

search_text = st.text_input("Enter a keyword to search reviews")

if search_text:
    search_results = filtered_df[
        filtered_df["Review Text"].str.contains(
            search_text,
            case=False,
            na=False,
            regex=False
        )
    ]

    st.write(f"Found {len(search_results)} reviews.")

    st.dataframe(
        search_results[
            [
                "Customer Name",
                "Clothing ID",
                "Rating",
                "Sentiment",
                "Review Text"
            ]
        ],
        use_container_width=True
    )
else:
    st.info("Enter a keyword to search customer reviews.")

# -----------------------------------
# 18. CUSTOMER REVIEW DETAILS
# -----------------------------------

st.divider()
st.header("📝 Customer Review Details")

display_columns = [
    "Customer Name",
    "Clothing ID",
    "Age",
    "Rating",
    "Sentiment",
    "Review Text",
    "Recommended IND",
    "Class Name",
    "Submitted At"
]

st.dataframe(
    filtered_df[display_columns].head(200),
    use_container_width=True
)

# -----------------------------------
# 19. DOWNLOAD ANALYSIS DATA
# -----------------------------------

st.divider()
st.header("📥 Download Results")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Analyzed Reviews",
    data=csv_data,
    file_name="customer_feedback_analysis.csv",
    mime="text/csv"
)

# -----------------------------------
# 20. FOOTER
# -----------------------------------

st.divider()

st.markdown(
    """
    **Customer Feedback Analysis Project**

    Developed using Python, Pandas and Streamlit.

    Dataset: Women's Clothing E-Commerce Reviews.
    """
)