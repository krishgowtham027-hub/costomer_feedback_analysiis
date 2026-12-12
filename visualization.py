import matplotlib.pyplot as plt
import os

# Create output folder
os.makedirs("outputs", exist_ok=True)


def plot_rating_distribution(df):
    """Display customer rating distribution."""

    rating_counts = df["rating"].value_counts().sort_index()

    plt.figure(figsize=(8, 5))
    rating_counts.plot(kind="bar")

    plt.title("Customer Rating Distribution")
    plt.xlabel("Rating")
    plt.ylabel("Number of Customers")

    plt.tight_layout()
    plt.savefig("outputs/rating_distribution.png")
    plt.close()


def plot_sentiment_distribution(df):
    """Display positive, neutral and negative feedback."""

    sentiment_counts = df["sentiment"].value_counts()

    plt.figure(figsize=(7, 5))
    sentiment_counts.plot(
        kind="pie",
        autopct="%1.1f%%"
    )

    plt.title("Customer Sentiment Analysis")
    plt.ylabel("")

    plt.tight_layout()
    plt.savefig("outputs/sentiment_analysis.png")
    plt.close()


def plot_top_words(word_frequency, limit=10):
    """Display the most frequently used words."""

    top_words = word_frequency.most_common(limit)

    if not top_words:
        return

    words = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]

    plt.figure(figsize=(10, 5))
    plt.bar(words, counts)

    plt.title("Top 10 Frequently Used Words")
    plt.xlabel("Words")
    plt.ylabel("Frequency")
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig("outputs/top_words.png")
    plt.close()