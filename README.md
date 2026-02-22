# Woordjes — Streamlit Edition

Master the 2000 most common Dutch words with science-backed spaced repetition.

> This is the **Streamlit** branch — a standalone Python application with no separate frontend or backend. See the `main` branch for the FastAPI + React version.

## Feature Highlights

- **2000 Core Words**: Comprehensive dataset of the most common Dutch words including translations, example sentences, and parts of speech.
- **SM-2 Algorithm**: Leverages the SM-2 spaced repetition engine to optimize long-term retention and study efficiency.
- **Versatile Study Modes**: Focus your learning with four distinct modes: New, Review, Mixed, and Difficult.
- **Interactive Flashcards**: Beautiful card-based study interface with instant answer reveal and review grading.
- **Native Pronunciation**: Integrated text-to-speech using the browser's Web Speech API for accurate Dutch pronunciation.
- **Secure Authentication**: Multi-user support with PBKDF2 password hashing for private progress tracking.
- **Data-Driven Dashboard**: Visualize your progress with Plotly charts, learning statistics, mastery levels, and daily streaks.
- **Advanced Filtering**: Browse and filter the full word list by frequency, part of speech, or mastery status with pagination.
- **Dutch-Inspired Theme**: Orange and deep blue color palette with custom Streamlit theming.
- **Docker Ready**: Single-container deployment for seamless setup.

## Tech Stack

- **Python 3.12**: Core language.
- **Streamlit 1.36+**: Full-stack web framework for interactive data apps.
- **DuckDB 1.1+**: In-process analytical database for rapid data retrieval.
- **Plotly 5.18+**: Interactive charts for the dashboard.
- **PBKDF2 (stdlib)**: Zero-dependency password hashing via `hashlib`.

## Quick Start — Local Development

### Prerequisites

- Python 3.10+

### Setup

```bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
streamlit run app.py
```

Visit `http://localhost:8501` to start learning.

## Quick Start — Docker

Deploy with a single command:

```bash
docker compose up --build
```

The application will be accessible at `http://localhost:8501`.

## Project Structure

```text
woordjes/
├── app.py                       # Main entry point (auth, navigation, CSS)
├── core/
│   ├── auth.py                  # PBKDF2 password hashing & verification
│   ├── config.py                # Environment variables & paths
│   ├── database.py              # DuckDB connection & schema initialization
│   ├── seeder.py                # CSV word loader (2000 Dutch words)
│   └── srs.py                   # SM-2 spaced repetition engine
├── pages/
│   ├── dashboard.py             # Learning stats, charts, quick actions
│   ├── study.py                 # Flashcard study with review grading
│   └── words.py                 # Filterable, paginated word browser
├── data/
│   └── dutch_words.csv          # Seed data (2000 words)
├── .streamlit/
│   └── config.toml              # Streamlit theme configuration
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .gitignore
```

## Pages

### Dashboard

- **Stats cards**: Words learned, due today, retention rate, streak.
- **Weekly activity chart**: Plotly bar chart of daily review counts.
- **Quick actions**: One-click buttons to start any study mode.
- **Word status**: Distribution of new, in-progress, and due words.

### Study

- **Mode selection**: Switch between New, Review, Mixed, and Difficult modes.
- **Flashcard display**: Dutch word on front with frequency rank and example, English translation revealed on demand.
- **Review grading**: Four quality buttons (Again, Hard, Good, Easy) that feed the SM-2 algorithm.
- **Session summary**: Accuracy stats and per-card review details at session end.
- **TTS pronunciation**: Browser-based Dutch text-to-speech on every card.

### Word List

- **Search**: Filter by Dutch or English text.
- **Part of speech filter**: Dropdown with all available POS tags.
- **Status filter**: New, Learning, or Learned.
- **Paginated table**: 25 words per page with Previous/Next navigation.
- **Word details**: Select any word to see full info, examples, and SRS progress.

## SM-2 Algorithm

Woordjes utilizes the SuperMemo-2 (SM-2) algorithm to calculate optimal review intervals:

- **Easiness Factor (EF)**: A multiplier that determines how quickly the interval between reviews grows.
- **Interval**: The number of days until the next review.
- **Response Qualities**:
  - **Again (1)**: Reset the interval and EF; card returns to the learning phase.
  - **Hard (2)**: Short interval increase, slight decrease in EF.
  - **Good (4)**: Standard interval progression, EF maintained.
  - **Easy (5)**: Maximum interval progression, EF increased.

*A ±5% fuzz factor is applied to all intervals to prevent clustering.*

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Key for password hashing salt | `dev-secret-key-...` |
| `DUCKDB_MEMORY_LIMIT` | RAM allocation for DuckDB | `2GB` |
| `DUCKDB_THREADS` | Thread count for DuckDB | `4` |

## License

This project is licensed under the MIT License.
