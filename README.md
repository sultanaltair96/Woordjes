# Woordjes 🇳🇱

Master the 2000 most common Dutch words with science-backed spaced repetition.

## Feature Highlights

- **2000 Core Words**: Comprehensive dataset of the most common Dutch words including translations, example sentences, and parts of speech.
- **SM-2 Algorithm**: Leverages the SM-2 spaced repetition engine to optimize long-term retention and study efficiency.
- **Versatile Study Modes**: Focus your learning with four distinct modes: New, Review, Due, and Difficult.
- **Interactive Flashcards**: Fluid user interface featuring 3D flip animations for an engaging study experience.
- **Native Pronunciation**: Integrated text-to-speech using the browser's Web Speech API for accurate Dutch pronunciation.
- **Secure Authentication**: Multi-user support powered by JWT (JSON Web Tokens) for private progress tracking.
- **Data-Driven Dashboard**: Visualize your progress with learning statistics, mastery levels, and daily streaks.
- **Advanced Filtering**: Browse and filter the full word list by frequency, part of speech, or mastery status.
- **Responsive Design**: Modern, mobile-friendly interface styled with a Dutch-inspired orange and deep blue theme.
- **Docker Ready**: Fully containerized setup for seamless deployment across any environment.

## Tech Stack

### Backend
- **Python 3.12**: Core logic and processing.
- **FastAPI 0.115**: High-performance modern web framework.
- **DuckDB 1.1.3**: In-process analytical database for rapid data retrieval.
- **Pydantic 2.9**: Strict data validation and settings management.
- **python-jose**: JWT authentication and security.
- **passlib + bcrypt**: Secure password hashing and verification.

### Frontend
- **React 19**: Modern UI library for component-based architecture.
- **Vite 7**: Next-generation frontend tooling and fast HMR.
- **React Router 7**: Declarative routing for single-page applications.
- **Recharts 3.7**: Composable charting library for progress visualization.
- **Lucide React**: Beautifully simple, consistent icon set.

### Infrastructure
- **Docker**: Multi-stage builds for optimized production images.

## Quick Start — Local Development

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
Visit `http://localhost:5173` to start learning.

## Quick Start — Docker

Deploy the entire stack with a single command:
```bash
docker compose up --build
```
The application will be accessible at `http://localhost:8000`.

## Project Structure

```text
woordjes/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── auth.py          # JWT authentication utilities
│   │   │   ├── config.py        # App configuration
│   │   │   └── database.py      # DuckDB connection & schema
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic request/response models
│   │   ├── routers/
│   │   │   ├── auth.py          # Login & registration endpoints
│   │   │   └── cards.py         # Flashcard study & review endpoints
│   │   ├── services/
│   │   │   ├── seeder.py        # Database seeder (2000 Dutch words)
│   │   │   └── srs.py           # SM-2 spaced repetition engine
│   │   └── main.py              # FastAPI app entry point
│   ├── data/
│   │   └── dutch_words.csv      # Seed data (2000 words)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # Reusable UI components
│   │   ├── context/             # React context (auth state)
│   │   ├── pages/               # Page components
│   │   └── styles/              # Global styles
│   ├── package.json
│   └── vite.config.js
├── Dockerfile                   # Multi-stage build
├── docker-compose.yml
└── .gitignore
```

## API Reference

### Authentication
- `POST /api/auth/register`: Register a new user.
  - Body: `{username, password}`
  - Returns: `{access_token, token_type, user_id, username}`
- `POST /api/auth/login`: Authenticate and receive a token.
  - Body: `{username, password}`
  - Returns: `{access_token, token_type, user_id, username}`

### Flashcards
- `POST /api/cards/study`: Retrieve cards for a study session.
  - Body: `{mode, limit, pos_filter, freq_min, freq_max}`
  - Modes: `"new"`, `"review"`, `"mixed"`, `"difficult"`
- `POST /api/cards/review`: Submit the result of a card review.
  - Body: `{word_id, quality}`
  - Qualities: `"again"`, `"hard"`, `"good"`, `"easy"`
  - Returns: Updated SRS metadata (EF, interval, next review date).
- `GET /api/cards/stats`: Fetch comprehensive learning statistics.
  - Returns: `{total_words, words_learned, due_today, current_streak, ...}`
- `GET /api/cards/words`: Paginated word browser with filters.
  - Query Params: `pos`, `freq_min`, `freq_max`, `offset`, `limit`

### Health
- `GET /api/health`: Basic connectivity and status check.

## SM-2 Algorithm

Woordjes utilizes the SuperMemo-2 (SM-2) algorithm to calculate optimal review intervals. This ensures that you are challenged at the exact moment your memory begins to fade.

- **Easiness Factor (EF)**: A multiplier that determines how quickly the interval between reviews grows.
- **Interval**: The number of days until the next review.
- **Response Qualities**:
  - **Again (1)**: Reset the interval and EF; card returns to the learning phase.
  - **Hard (2)**: Short interval increase, slight decrease in EF.
  - **Good (4)**: Standard interval progression, EF maintained.
  - **Easy (5)**: Maximum interval progression, EF increased.

*Note: A ±5% fuzz factor is applied to all intervals to prevent large clusters of cards from falling due on the same day.*

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Key for signing JWT tokens | `dev-secret-key-...` |
| `DUCKDB_MEMORY_LIMIT` | RAM allocation for DuckDB | `2GB` |
| `DUCKDB_THREADS` | Thread count for DuckDB | `4` |
| `VITE_API_URL` | Frontend API base endpoint | `/api` |

## License

This project is licensed under the MIT License.
