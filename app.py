"""Interactive Movies & Netflix Explorer dashboard built with Streamlit."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="Movies & Shows Explorer",
    page_icon="🎬",
    layout="wide",
)

sns.set_theme(style="whitegrid")
DATA_PATH = Path(__file__).parent / "data" / "movies.csv"


@st.cache_data
def load_default_data() -> pd.DataFrame:
    """Load the bundled movie and TV show dataset."""
    return pd.read_csv(DATA_PATH)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize expected numeric columns for safe filtering and plotting."""
    cleaned = df.copy()
    for col in ("release_year", "rating", "duration_min", "views_millions"):
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
    return cleaned.dropna(subset=["title", "genre", "release_year", "rating"])


def plot_genre_summary(df: pd.DataFrame):
    """Plot title count and average rating by genre."""
    summary = (
        df.groupby("genre", as_index=False)
        .agg(count=("title", "count"), avg_rating=("rating", "mean"))
        .sort_values("count", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    bars = ax.barh(summary["genre"], summary["count"], color="#E50914", alpha=0.88)
    for bar, avg in zip(bars, summary["avg_rating"]):
        ax.text(
            bar.get_width() + 0.15,
            bar.get_y() + bar.get_height() / 2,
            f"avg {avg:.1f}/10",
            va="center",
            fontsize=9,
        )
    ax.set_xlabel("Number of Titles")
    ax.set_title("Titles & Average Rating by Genre", fontweight="bold")
    ax.set_xlim(0, max(summary["count"].max() * 1.28, 2))
    fig.tight_layout()
    return fig


def plot_rating_vs_year(df: pd.DataFrame):
    """Plot release year against rating colored by content type."""
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    palette = {"Movie": "#1f77b4", "TV Show": "#ff7f0e"}
    sns.scatterplot(
        data=df,
        x="release_year",
        y="rating",
        hue="type" if "type" in df.columns else None,
        size="views_millions" if "views_millions" in df.columns else None,
        sizes=(50, 260),
        alpha=0.8,
        palette=palette,
        ax=ax,
    )
    ax.set_xlabel("Release Year")
    ax.set_ylabel("Rating")
    ax.set_title("Ratings Across Years (bubble size = views)", fontweight="bold")
    ax.legend(loc="lower left", fontsize=8, frameon=True)
    fig.tight_layout()
    return fig


def plot_platform_breakdown(df: pd.DataFrame):
    """Plot title counts by streaming platform and type."""
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    if "platform" in df.columns and "type" in df.columns:
        sns.countplot(data=df, x="platform", hue="type", palette="Set2", ax=ax)
        ax.set_title("Catalog Breakdown by Platform", fontweight="bold")
        ax.set_xlabel("Platform")
        ax.set_ylabel("Count")
    else:
        sns.histplot(df["rating"], bins=10, kde=True, color="#E50914", ax=ax)
        ax.set_title("Rating Distribution", fontweight="bold")
    fig.tight_layout()
    return fig


def plot_country_ratings(df: pd.DataFrame):
    """Plot average rating by country."""
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    if "country" in df.columns:
        by_country = (
            df.groupby("country", as_index=False)["rating"]
            .mean()
            .sort_values("rating", ascending=True)
        )
        ax.barh(by_country["country"], by_country["rating"], color="#2a9d8f")
        ax.set_xlim(0, 10)
        ax.set_xlabel("Average Rating")
        ax.set_title("Average Rating by Country", fontweight="bold")
    fig.tight_layout()
    return fig


def main():
    st.title("🎬 Movies & Shows Explorer")
    st.caption("Built in Python with Pandas, Matplotlib, Seaborn & Streamlit")

    with st.sidebar:
        st.header("Data & Filters")
        uploaded = st.file_uploader("Optional: Upload your own CSV", type=["csv"])
        raw_df = pd.read_csv(uploaded) if uploaded else load_default_data()
        df = clean_dataframe(raw_df)

        search_query = st.text_input("Search title", placeholder="e.g. Inception, 3 Idiots")

        types = sorted(df["type"].dropna().unique()) if "type" in df.columns else []
        selected_types = st.multiselect("Type", types, default=types) if types else []

        genres = sorted(df["genre"].dropna().unique())
        selected_genres = st.multiselect("Genre", genres, default=genres)

        min_yr, max_yr = int(df["release_year"].min()), int(df["release_year"].max())
        year_range = st.slider("Release Year", min_yr, max_yr, (min_yr, max_yr))

        min_rating = st.slider("Minimum Rating", 1.0, 10.0, 7.0, 0.1)

    filtered = df[
        df["genre"].isin(selected_genres)
        & df["release_year"].between(year_range[0], year_range[1])
        & (df["rating"] >= min_rating)
    ]
    if selected_types and "type" in filtered.columns:
        filtered = filtered[filtered["type"].isin(selected_types)]
    if search_query.strip():
        filtered = filtered[
            filtered["title"].str.contains(search_query.strip(), case=False, na=False)
        ]

    if filtered.empty:
        st.warning("No titles match your current filters. Try widening the sidebar sliders.")
        return

    top_row = filtered.sort_values("rating", ascending=False).iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Matching Titles", len(filtered))
    col2.metric("Average Rating", f"{filtered['rating'].mean():.2f} ★")
    col3.metric("Top Rated", top_row["title"], f"{top_row['rating']} ★")
    if "duration_min" in filtered.columns:
        col4.metric("Median Duration", f"{int(filtered['duration_min'].median())} min")

    if st.button("🎲 Pick a Random Title for Me"):
        pick = filtered.sample(1).iloc[0]
        details = f"**{pick['title']}** ({int(pick['release_year'])}) — {pick['genre']} • {pick['rating']}★"
        if "platform" in pick:
            details += f" • Watch on **{pick['platform']}**"
        st.success(details)

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.pyplot(plot_genre_summary(filtered))
    with c2:
        st.pyplot(plot_rating_vs_year(filtered))

    c3, c4 = st.columns(2)
    with c3:
        st.pyplot(plot_platform_breakdown(filtered))
    with c4:
        st.pyplot(plot_country_ratings(filtered))

    st.subheader("Top Matching Titles")
    st.dataframe(
        filtered.sort_values("rating", ascending=False).reset_index(drop=True),
        width="stretch",
    )


if __name__ == "__main__":
    main()
