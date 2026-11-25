# Design Decisions

## 1. Framework Rationale

### LangChain

LangChain was selected to implement the AI agent because it supports tool integration and provides a structured way for the agent to perform specific tasks.

The agent uses two tools:

- `generate_word`: Generates an AI word based on the current ChainSession and difficulty level.
- `check_creativity`: Evaluates whether a player's word is creative.

Core game rules and scoring are handled by Python rather than the LLM to ensure consistent and deterministic results.

### Google Gemini

Google Gemini is used for AI word generation and creativity evaluation because of its natural language understanding capabilities.

Few-shot prompting is used to guide the LLM's creativity evaluation by providing examples of creative and non-creative words, aiming to improve classification consistency.

#### Word Generation and Retry Strategy

AI-generated words are validated programmatically. If validation fails, the rejection reason is provided to the LLM to guide the next generation attempt.

- **Easy and Medium Modes:** Limited to five generation attempts to control API costs.
- **Hard Mode:** Continues retrying until a valid word is generated, including compliance with the no-S constraint, as required by the assessment.

This approach balances game rule compliance and API cost efficiency. However, unlimited retries in Hard Mode may increase response time and API costs.

### FastAPI

FastAPI is used as required by the assessment to provide REST API endpoints for game management, player statistics, and the leaderboard. It also provides automatic request validation and interactive API documentation.

It provides REST API endpoints for managing game sessions, player turns, player statistics, and the leaderboard.

### React

React was selected to build an interactive chat-based interface. Its state management allows the interface to display game progress, scores, cascade streaks, and AI responses dynamically.

### SQLite

SQLite was selected because it is lightweight, persistent, and does not require a separate database server.

Database transactions are used to ensure that completed game records and player statistics are updated together.

## 2. ChainSession Design

### 2.1 Schema and Initialization

The ChainSession schema follows the technical requirements specified in Section 3.1 of the assessment.

Each new game is initialized with a unique game ID, zero completed rounds, zero total score, an empty list of used words, an empty last letter, a zero cascade streak, and an active game status.

### 2.2 State Management

ChainSession serves as the central source of game state. Game sessions are stored in memory on the backend and retrieved using their unique game IDs.

The backend is responsible for updating the session to ensure consistent game state management.

### 2.3 Agent Integration

The current ChainSession is serialized into JSON and passed to the agent for AI word generation. This provides the agent with the difficulty level, previously used words, and required starting letter.

AI-generated words are validated programmatically before the session is updated.

### 2.4 State Updates

- **Player Turn:** Updates the current round, total score, used words, last letter, cascade streak, and game status when applicable.
- **AI Turn:** Updates only the used words and last letter.

AI turns do not affect the player's score, round counter, or cascade streak.

### 2.5 Error Handling

A deep copy of the ChainSession is created before processing each round. If an exception occurs, the session is restored to its previous state to prevent partial game-state updates.

### 2.6 Data Persistence

Game sessions are maintained in memory during gameplay. When a game is completed or forfeited, the game result and player statistics are saved to SQLite.

Active game sessions are not persisted and will be lost if the backend server is restarted.

## 3. Cascade Factor and Scoring

The scoring logic is implemented programmatically to ensure that the scoring rules are applied consistently.

The score is calculated in the following order:

1. Award 10 base points for a valid word.
2. Award an additional 5 points if the word is classified as creative.
3. Multiply the current score by 2 if the player achieves at least three consecutive creative words.
4. Award 1 additional point for each letter beyond five letters.

The cascade multiplier is applied before the word-length bonus.

### Cascade Streak

- A creative word increases the cascade streak by one.
- A non-creative word resets the cascade streak to zero.
- The cascade multiplier remains active for consecutive creative words when the streak is three or higher.
- AI words do not affect the player's cascade streak.

### Scoring Examples

| Word | Creative | Cascade Streak | Calculation | Score |
|---|---|---:|---|---:|
| apple | No | 0 | 10 | 10 |
| ephemeral | Yes | 1 | 10 + 5 + 4 | 19 |
| labyrinth | Yes | 2 | 10 + 5 + 4 | 19 |
| hippopotamus | Yes | 3 | (10 + 5) × 2 + 7 | 37 |
| syzygy | Yes | 4 | (10 + 5) × 2 + 1 | 31 |
| rabbit | No | 0 | 10 + 1 | 11 |

These examples illustrate the scoring logic independently of word chain validation.

The cascade streak is displayed in the frontend to provide real-time feedback to the player.

## 4. Win/Loss Definition

A game consists of a maximum of 10 successful player rounds. AI turns do not increase the round counter.

### Win

A player wins by successfully completing all 10 rounds.

- game_status: completed
- current_round: 10
- Database outcome: win

### Loss

A player loses when an invalid word is submitted, including a repeated word, an unrecognized English word, or a word that does not begin with the required letter.

- game_status: completed
- current_round: less than 10
- Database outcome: loss

Invalid words do not increase the round counter or award points.

### Forfeit

A player forfeits the game by voluntarily quitting before completing all 10 rounds.

- game_status: forfeit
- Database outcome: loss

The player's accumulated score and completed rounds are preserved.

### Design Rationale

The completed status represents a game that has ended naturally, regardless of whether the player wins or loses. The forfeit status is reserved for games that are voluntarily terminated by the player.

A win is determined by checking whether the game status is completed and the player has successfully completed all 10 rounds.

This approach separates the game lifecycle status from the final game outcome and ensures consistent calculation of player statistics.