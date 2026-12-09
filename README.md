# 🎬 Movies & Shows Explorer

An interactive data analytics and visualization dashboard built with **Python**, **Pandas**, **Matplotlib**, **Seaborn**, and **Streamlit**.

## Key Features
- **Interactive Filtering:** Filter titles by content type (`Movie` / `TV Show`), genre, release year range, minimum rating, and title search.
- **Live KPI Cards:** Dynamically displays matching title count, average rating, highest-rated title, and median duration.
- **Random Watch Recommender:** Click **🎲 Pick a Random Title for Me** to get a recommendation from your filtered slice.
- **4 Exploratory Charts:**
  1. Titles & Average Rating by Genre
  2. Ratings Across Years (colored by type, sized by views)
  3. Catalog Breakdown by Streaming Platform
  4. Average Rating by Country
- **Bring Your Own Data:** Upload any custom movie CSV (such as a Kaggle Netflix dataset) directly in the sidebar.

## Tech Stack
- **Python 3.11**
- **Pandas** — data cleaning, type coercion, filtering, and `groupby` aggregations
- **Matplotlib & Seaborn** — custom bar charts, count plots, and scatter plots
- **Streamlit** — interactive web UI, sidebar controls, and caching

## Project Structure
```text
movies-explorer/
├── app.py              # Main Streamlit dashboard application
├── data/
│   └── movies.csv      # Curated 40-title dataset across streaming platforms
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## Run Locally
```bash
git clone https://github.com/gladvikar/Movies-Shows-Explorer.git
cd Movies-Shows-Explorer
pip install -r requirements.txt
streamlit run app.py
```
