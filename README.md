# Learn It 🇮🇹

[![Tests](https://github.com/yasserbacha180-collab/learn-it/actions/workflows/tests.yml/badge.svg)](https://github.com/yasserbacha180-collab/learn-it/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**A desktop app for learning Italian vocabulary with flashcards and spaced repetition.**
Built with Python, CustomTkinter, SQLite and Matplotlib.

Learn It teaches 139 beginner words (CEFR **A1** and **A2**) using a simplified
SM-2 algorithm: words you find hard come back soon, words you know come back
after longer and longer gaps. It also has quizzes, a vocabulary manager,
streaks and analytics.

## Screenshots

![Dashboard](docs/screenshots/dashboard.png)

| Flashcards | Statistics |
|---|---|
| ![Flashcard](docs/screenshots/flashcard.png) | ![Statistics](docs/screenshots/statistics.png) |
| **Vocabulary** | **Dark mode** |
| ![Vocabulary](docs/screenshots/vocabulary.png) | ![Dark mode](docs/screenshots/dashboard-dark.png) |

*Screenshots use demo study data.*

## Features

| Area | What you get |
|------|--------------|
| **Dashboard** | Total / learned / due words, daily streak, today's goal progress, weekly activity chart, word of the day, one-click *Start Learning* |
| **Learn** | Flashcards with Italian word → reveal translations (EN + FR), example sentence, pronunciation. Four buttons: *Again / Hard / Good / Easy*, each showing the next interval. Keyboard: `Space` flip, `1-4` answer |
| **Vocabulary** | Add, edit, delete, live search, filter by category and level, input validation, duplicate protection |
| **Quiz** | Multiple choice, Italian→English, English→Italian or mixed; score, results summary, review of mistakes |
| **Statistics** | Accuracy, study time, streaks, four Matplotlib charts, review history table |
| **Settings** | Light / Dark / System theme, daily goal, new words per day, reset progress |

## Tech stack

- **Python 3.10+**
- **CustomTkinter**: modern themed GUI
- **SQLite** (`sqlite3`, standard library): local storage
- **Matplotlib**: charts embedded in the GUI
- **unittest**: 25 tests covering all logic

## Installation & running

```bash
git clone https://github.com/yasserbacha180-collab/learn-it.git
cd learn-it
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

On Linux you may also need Tk: `sudo apt install python3-tk`.
The database (`data/learn_it.db`) is created and filled with the starter deck on first launch.

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Project structure

```
LearnIt/
├── main.py                      # entry point
├── database/
│   ├── schema.sql               # table definitions
│   └── database.py              # connection, transactions, seeding, error wrapping
├── core/                        # business logic: no GUI imports
│   ├── spaced_repetition.py     # the scheduling algorithm (pure functions)
│   ├── study_session.py         # which cards to show + recording answers
│   ├── vocabulary_manager.py    # CRUD, search, validation
│   ├── quiz_engine.py           # question generation + scoring
│   ├── statistics.py            # streaks and analytics queries
│   └── settings_store.py        # preferences + reset
├── ui/                          # CustomTkinter interface
│   ├── app.py                   # window, sidebar, page switching
│   ├── theme.py / components.py / charts.py
│   └── dashboard.py, flashcards.py, vocabulary.py, quiz.py, analytics.py, settings.py
├── data/italian_vocabulary.json # 139 starter words
└── tests/test_core.py
```

**Design rule:** `core/` never imports the GUI, so every rule of the app is
testable without opening a window.

## Database architecture

```mermaid
erDiagram
    vocabulary ||--o| card_progress : "learning state"
    vocabulary ||--o{ review_history : "answers"
    study_sessions ||--o{ review_history : "contains"
    vocabulary {
        int id PK
        text italian UK
        text english
        text french
        text category
        text example_it
        text example_en
        text pronunciation
        text level
    }
    card_progress {
        int vocabulary_id PK,FK
        int repetitions
        int interval_days
        real ease_factor
        text due_date
        int times_reviewed
        int times_correct
        int times_incorrect
    }
    review_history {
        int id PK
        int vocabulary_id FK
        int session_id FK
        text reviewed_at
        int rating
        int was_correct
        int interval_before
        int interval_after
    }
    study_sessions {
        int id PK
        text mode
        text started_at
        int duration_seconds
        int items_studied
        int items_correct
    }
    user_statistics {
        int id PK
        int current_streak
        int longest_streak
        text last_study_date
    }
```

- Content (`vocabulary`) is separate from learning state (`card_progress`), so a
  word with no progress row is simply *new*.
- `ON DELETE CASCADE` removes a word's progress and history when it is deleted.
- `review_history` is the audit trail; accuracy, charts and the "new words today"
  cap are all computed from it.
- A `settings` key/value table stores preferences. `user_statistics` is a one-row
  table that holds the streak.

## The spaced-repetition algorithm

Each card stores `repetitions` (successes in a row), `interval_days` and an
`ease_factor` (starts at 2.5, minimum 1.3). After every answer, the pure
function `schedule()` in `core/spaced_repetition.py` computes the next state:

| Answer | Next interval | Ease factor |
|--------|---------------|-------------|
| **Again** | 0 days (relearn in this session), repetitions reset | −0.20 |
| **Hard** | previous × 1.2 (minimum 1 day) | −0.15 |
| **Good** | 1 day → 3 days → previous × ease | unchanged |
| **Easy** | 3 days → 6 days → previous × ease × 1.3 | +0.15 |

Example, always answering *Good* on a fresh card: 1 d → 3 d → 8 d → 20 d → 50 d …

**Queue priority:** cards that are due come first (most overdue, then lowest
ease), then new words up to your daily limit. A card answered *Again* returns
three cards later in the same session. Intervals are capped at 365 days.

**Differences from the original SM-2:** SM-2 uses a 0-5 quality score; Learn It
uses four buttons and fixed ease adjustments, which is easier to understand and
explain. Study time counts *active* time only (a pause longer than 90 seconds
on one card is capped).

## Future improvements

- Text-to-speech pronunciation (e.g. `pyttsx3`)
- Import / export decks (CSV, Anki)
- Typed-answer quiz mode with accent-tolerant matching
- More levels (B1+), verb conjugation tables
- Packaged installers with PyInstaller
- Cloud sync

## Author

**Yasser Bacha** · [GitHub](https://github.com/yasserbacha180-collab)

## License

MIT, see [LICENSE](LICENSE).
