# Testing

## 1. Testing Overview

Testing was conducted to verify the functionality, accuracy, and reliability of the Word Chain Game.

Backend testing focuses on game logic, word validation, scoring, AI word generation, agent integration, database operations, and error handling.

Frontend testing focuses on gameplay, user interface behaviour, player statistics, leaderboard, and error handling.

API testing focuses on endpoint functionality, HTTP responses, and ChainSession consistency using FastAPI Swagger UI.

Backend test scripts are located in the `backend/tests/` directory.

## 2. Backend Testing

### 2.1 Word Recognition Testing (game_logic.py)

**Test Script:** `backend/tests/test_dictionary.py`

**Objective:** Verify whether the `wordfreq` library can distinguish recognized English words from invalid words using the `zipf_frequency()` function. After that need apply for `validate_word()` in `game_logic.py`

Valid English word is considered recognized when its Zipf frequency is greater than zero.

**Test Output:**

![Word Recognition Test Results](screenshots/backend_test/2.1_word_frequency_testing.png)

**Result:** 8/8 test cases passed based on the observed output. All six English words were recognized, while both invalid words were rejected.

**Limitation:** Word recognition is based on word frequency data rather than a comprehensive English dictionary.

### 2.2 Scoring and Cascade Testing (game_logic.py)

**Test Script:** 
`backend/tests/game_score.py`

**Objective:** Verify whether the `calculate_score()` function correctly calculates the player's score and updates the cascade streak according to the scoring rules.

**Test Output:**

![Scoring and Cascade Test Results](screenshots/backend_test/2.2_game_score.png)

**Result:** All calculated scores and cascade streak values matched the expected results.

### 2.3 AI Creativity Evaluation Testing (ai_service.py)

**Test Script:** `backend/tests/ai_detect_creativity.py`

**Objective:** Verify whether the `evaluate_creativity()` function can distinguish between common and creative words using the LLM guided by few-shot prompting and return a Boolean value.

**Test Output:**

![AI Creativity Evaluation Test Results](screenshots/backend_test/2.3_ai_detect_creativity.png)

**Result:** The function successfully returned Boolean values for all 10 test words. Common words such as "apple" and "banana" were classified as non-creative, while words such as "serendipity", "quixotic", and "ephemeral" were classified as creative.

**Limitation:** Creativity evaluation is subjective and relies on the LLM's judgment. Therefore, classification results may vary across different API calls.

### 2.4 AI Word Generation Testing (ai_service.py)

**Test Script:** `backend/tests/ai_word_generation.py`

#### 2.4.1 AI Word Generation

**Objective:** Verify whether the `generate_ai_word()` function generates valid words according to the selected difficulty level and game rules, and regenerates words when validation fails.

**Test Output:**

![AI Word Generation Test Results](screenshots/backend_test/2.4.1_ai_word_generation.png)

**Result:** All nine test cases passed across the three difficulty levels. When the LLM generated words that did not meet the required word length, such as "elephant" in Easy Mode and "effervescence" in Hard Mode, the function successfully rejected them and regenerated valid words.

**Design Note:** Easy and Medium modes are limited to a maximum of 5 generation attempts to reduce unnecessary Gemini API calls and associated costs. Hard Mode continues retrying until a valid word is generated, as required by the assessment.

#### 2.4.2 Hard Mode Retry Mechanism

**Objective:** Verify whether Hard Mode continues retrying beyond 5 attempts until a word satisfies all validation rules, including the no-S constraint.

**Testing Method:** Mock LLM responses were used to simulate 5 consecutive invalid words ending with "s", followed by a valid word.

**Test Output:**

![Hard Mode Retry Test Results](screenshots/backend_test/2.4.2_hard_mode_retry.png)

**Result:** The function successfully rejected all five invalid words ending with "s" and continued retrying until it accepted "ephemeral" on the sixth attempt.

### 2.5 Agent Integration Testing (agent.py)

#### 2.5.1 Agent Tool Integration

**Test Script:** `backend/tests/agent_tools.py`

**Objective:** Verify whether the LangChain agent correctly invokes the `generate_word` and `check_creativity` tools and returns valid tool outputs.

**Test Output:**

![Agent Tool Integration Test Results](screenshots/backend_test/2.5.1_agent_tools.png)

**Result:**

- **generate_word:** The agent successfully called the tool using the provided ChainSession and generated a valid word, "cloud", that satisfied the game rules.
- **check_creativity:** The agent successfully called the tool to evaluate "quixotic" and returned a valid Boolean result.

#### 2.5.2 Player Turn Processing

**Test Script:** `backend/tests/agent_player_turn.py`

**Objective:** Verify whether the `handle_player_turn()` function correctly processes a player's word, calculates the score, and updates the ChainSession.

**Test Output:**

![Player Turn Processing Test Results](screenshots/backend_test/2.5.2_agent_player_turn.png)

**Result:** The word "quixotic" was successfully validated and classified as creative, resulting in a score of 18 points. The ChainSession was correctly updated with the new round count, total score, used words, last letter, and cascade streak.

#### 2.5.3 AI Turn Processing

**Test Script:** `backend/tests/agent_ai_turn.py`

**Objective:** Verify whether the `handle_ai_turn()` function generates a valid AI word through the agent and correctly updates the ChainSession without affecting the player's score, round count, or cascade streak.

**Test Output:**

![AI Turn Processing Test Results](screenshots/backend_test/2.5.3_agent_ai_turn.png)

**Result:** The function successfully rejected two invalid words, "cat" and "cup", that did not meet the Easy Mode word length requirement before generating a valid word, "cold".

The ChainSession correctly updated the used words and last letter, while the player's score, round count, cascade streak, and game status remained unchanged.

### 2.6 Single Round Integration Testing (game_service.py)

**Test Script:** `backend/tests/game_single_round.py`

**Objective:** Verify whether the `play_round()` function successfully integrates player turn processing, creativity evaluation, score calculation, AI word generation, and ChainSession updates within a single round.

**Test Output:**

![Single Round Integration Test Results](screenshots/backend_test/2.6_game_single_round.png)

**Result:** The player's word "quixotic" was successfully validated and awarded 18 points. The AI rejected two invalid words before generating a valid word, "card".

The ChainSession was correctly updated with the player's score, round count, used words, last letter, and cascade streak. The game status remained active.

### 2.7 Database and Statistics Testing (database.py)

**Test Script:** `backend/tests/database_statistics.py`

**Testing Method:** An isolated temporary SQLite database was used to perform database testing without affecting the actual game database.

#### 2.7.1 Database Initialization and Game Records

**Objective:** Verify whether the database is initialized correctly and game records are stored with the correct values, outcomes, and timestamps.

**Test Output:**

![Database and Game Records Test Results](screenshots/backend_test/2.7.1_game_records.png)

**Result:** The database and both required tables were successfully initialized. Three game scenarios were tested:

- Easy Mode: Completed 10 rounds — Win.
- Medium Mode: Ended after 5 rounds — Loss.
- Hard Mode: Forfeited after 3 rounds — Loss.

All game records were correctly stored with their corresponding scores, completed rounds, outcomes, and timestamps.


#### 2.7.2 Player Statistics 

**Objective:** Verify whether player statistics are correctly calculated and updated across multiple game sessions.

**Test Output:**

![Player Statistics Test Results](screenshots/backend_test/2.7.2_player_statistics.png)

**Result:** All player statistics matched the expected values after three game sessions.

- Total Games: 3
- Best Score: 150
- Average Score: 91.67
- Total Wins: 1
- Wins by Difficulty: Easy (1), Medium (0), Hard (0)
- Current Win Streak: 0

The win streak increased after a win and correctly reset after a loss.


#### 2.7.3 Game Finalization and Data Integrity

**Objective:** Verify whether the `finish_game()` function correctly saves game records, updates player statistics, and prevents invalid database operations.

**Test Output:**

![Game Finalization Test Results](screenshots/backend_test/2.7.3_finish_game.png)

**Result:**

- Both the `games` and `player_stats` tables were successfully updated.
- Game records and player statistics were successfully retrieved.
- Duplicate game records were rejected without incorrectly updating player statistics.
- Active games were prevented from being saved to the database.

### 2.8 Session Rollback Testing (Edge Cases)

**Test Script:** `backend/tests/session_rollback.py`

**Objective:** Verify whether the `play_round()` function restores the ChainSession to its original state when AI word generation fails after a successful player turn.

**Testing Method:** Mocking was used to simulate a successful creative player turn followed by an AI word generation failure.

**Test Output:**

![Session Rollback Test Results](screenshots/backend_test/2.8_session_rollback.png)

**Result:** The simulated AI generation failure was successfully handled, and all nine ChainSession fields were restored to their original values. No game finalization or database saving operation was triggered.

This ensures that the player can retry the round without losing their previous game progress or receiving duplicate scores.


## 3. Frontend Testing

Manual testing was conducted to verify frontend functionality, gameplay behaviour, user interface updates, and error handling. screenshotss were captured as evidence of the test results.

### 3.1 Game Initialization

**Objective:** Verify whether the player can enter a username, select a difficulty level, and successfully start a new game with the correct initial game state.

**Test Output:**

**Game Setup:**

![Game Setup](screenshots/frontend_test/3.1.1_game_setup.png)

**Game Started:**

![Game Started](screenshots/frontend_test/3.1.2_game_started.png)

**Result:** The player successfully started a new game in Easy Mode. The username and selected difficulty were correctly displayed, and the AI generated the opening word "apple".

The round count, score, and cascade streak were correctly initialized to zero. The required starting letter "E" was also correctly displayed.

### 3.2 Gameplay Testing

Gameplay testing was conducted across all three difficulty levels to verify word chaining, score calculation, round progression, AI responses, and game completion.

**screenshots Note:** The chat history container was temporarily expanded for documentation purposes to capture the entire game session in a single screenshots and reduce the number of screenshotss required. In the actual application, the chat history is displayed within a scrollable container.

#### 3.2.1 Easy Mode

**Objective:** Verify whether the player can successfully complete all 10 rounds in Easy Mode while ensuring correct word chaining, score calculation, and game progression.

**Test Output:**

![Easy Mode Gameplay](screenshots/frontend_test/3.2.1_easy_mode.png)

**Result:** The player successfully completed all 10 rounds with a final score of 106 points. All AI-generated words satisfied the Easy Mode word length requirement of 4–6 letters.

The round count, score, and chat history were correctly updated throughout the game. The winning message and final game results were successfully displayed upon completion.

#### 3.2.2 Medium Mode

**Objective:** Verify whether the player can successfully complete all 10 rounds in Medium Mode while ensuring correct word chaining, difficulty rules, and score calculation.

**Test Output:**

![Medium Mode Gameplay](screenshots/frontend_test/3.2.2_medium_mode.png)

**Result:** The player successfully completed all 10 rounds with a final score of 109 points. All AI-generated words satisfied the Medium Mode word length requirement of 6–8 letters.

The word "yare" was classified as creative and awarded 15 points, with the Creative Word indicator correctly displayed.


#### 3.2.3 Hard Mode

**Objective:** Verify whether the player can successfully complete all 10 rounds in Hard Mode while ensuring correct word chaining, score calculation, and compliance with the Hard Mode word length and no-S constraints.

**Test Output:**

![Hard Mode Gameplay](screenshots/frontend_test/3.2.3_hard_mode.png)

**Result:** The player successfully completed all 10 rounds with a final score of 116 points. All AI-generated words satisfied the Hard Mode word length requirement of 8–12 letters, and none ended with the letter "s".

The word "ebullient" was classified as creative and awarded 19 points, including the creativity and word length bonuses.

### 3.3 Game Scenarios

This section verifies whether different game outcomes are correctly handled and displayed, including winning, losing, and forfeiting a game.

#### 3.3.1 Win Scenario

**Test Output:**

![Win Scenario](screenshots/frontend_test/3.3.1_win.png)

**Result:** The winning message "You Win!" was correctly displayed after the player successfully completed all 10 rounds. The final score and completed rounds were accurately displayed.

#### 3.3.2 Loss Scenario

**A. Invalid English Word**

**Test Output:**

![Invalid English Word](screenshots/frontend_test/3.3.2_lose_invalidWord.png)

**Result:** The player entered an unrecognized English word, "eqqwe". The game ended immediately, and the appropriate error message was displayed. No points were awarded, and the completed rounds remained unchanged.


**B. Incorrect Starting Letter**

**Test Output:**

![Incorrect Starting Letter](screenshots/frontend_test/3.3.2_lose_wrongFirstLetter.png)

**Result:** The player entered "addictive", which did not start with the required letter "e". The game ended immediately, and the appropriate error message was displayed. No points were awarded, and the completed rounds remained unchanged.

**C. Repeated Word**

**Test Output:**

![Repeated Word](screenshots/frontend_test/3.3.2_lose_repeat.PNG)

**Result:** The player entered "eagle", which had already been used by the AI. The game ended immediately, and the error message "Word has already been used." was correctly displayed.

The previous score of 30 points and 3 completed rounds remained unchanged.


**D. Invalid Characters**

**Test Output:**

![Invalid Characters](screenshots/frontend_test/3.3.2_lose_numbers.png)

**Result:** The player entered "eagle123", which contained numeric characters. The game ended immediately, and the error message "Word must contain only English letters." was correctly displayed.

No points were awarded, and the completed rounds remained unchanged.

#### 3.3.3 Forfeit Scenario

**Test Output:**

When the player attempted to quit the game, a confirmation dialog was displayed to prevent accidental forfeiture and inform the player that the game would be recorded as a loss.

**Quit Confirmation Dialog:**

![Quit Confirmation Dialog](screenshots/frontend_test/3.3.3_forfeitNotify.png)

**Game Forfeited:**

![Game Forfeited](screenshots/frontend_test/3.3.3_forfeit.png)

**Result:** After confirming, the "Game Forfeited" message, final score, and completed rounds were correctly displayed.

### 3.4 Creativity Bonus and Cascade Multiplier Testing

**Objective:** Verify whether the creativity bonus, cascade multiplier, and cascade streak are correctly displayed and updated during gameplay.

**A. Creativity Bonus**

![Creativity Bonus](screenshots/frontend_test/3.4_creativeWord.png)

**Result:** The word "ephemeral" was classified as creative and awarded 19 points (10 base points + 5 creativity bonus + 4 word length bonus). The Creative Word indicator was displayed, and the cascade streak increased to 1.


**B. Cascade Multiplier Activation**

![Cascade Multiplier Activation](screenshots/frontend_test/3.4_cascade_x3.PNG)

**Result:** When the cascade streak reached 3, the ×2 multiplier was activated. The word "nascent" was awarded 32 points ((10 + 5) × 2 + 2 word length bonus).

Both the Creative Word and Cascade ×2 indicators were correctly displayed.

**C. Cascade Reset**

![Cascade Reset](screenshots/frontend_test/3.4_reset.png)

**Result:** After the player entered the non-creative word "eat", the cascade streak was reset to 0, and the multiplier was no longer applied. The player received 10 points, increasing the total score from 125 to 135.


### 3.5 Player Statistics

**Objective:** Verify whether the player's statistics are successfully retrieved and correctly displayed on the frontend.

**Test Output:**

![Player Statistics](screenshots/frontend_test/3.5_player_statistics.PNG)

**Result:** The player statistics were successfully displayed, including total games, best score, average score, total wins, wins by difficulty, and current win streak. The current win streak represents consecutive wins (e.g., 0 means no active winning streak, while 2 means two consecutive wins)..


### 3.6 Leaderboard

**Objective:** Verify whether the leaderboard displays players ranked by their best scores, along with the corresponding difficulty levels.

**Test Output:**

![Leaderboard](screenshots/frontend_test/3.6_leaderboard.PNG)

**Result:** The leaderboard successfully displayed top 10 players ranked in descending order of their best scores. The corresponding difficulty levels were displayed, and the top three players were highlighted with gold, silver, and bronze medal icons.

### 3.7 Error Handling and Input Protection

**Objective:** Verify whether the frontend prevents empty input submissions and handles backend connection failures appropriately.

**A. Empty Username**

![Empty Username](screenshots/frontend_test/3.7.1_empty_username.png)

**Result:** The Start Game button remained disabled when the username field was empty, preventing the player from starting a game without a username.


**B. Empty Word**

![Empty Word](screenshots/frontend_test/3.7.2_empty_word.png)

**Result:** The Submit Word button remained disabled when the word input field was empty, preventing empty word submissions.


**C. Backend Disconnection**

![Backend Disconnection](screenshots/frontend_test/3.7.3_backend_disconnection.png)

**Result:** When the backend server was unavailable, an appropriate connection error message was displayed. The score, completed rounds, cascade streak, and chat history remained unchanged on the frontend.


## 4. API Testing

API testing was conducted using FastAPI Swagger UI to verify endpoint functionality, HTTP responses, and ChainSession consistency.

### 4.1 Start Game

**Endpoint:** `POST /game/start`

**Request Body:**

![Start Game Request](screenshots/api_test/4.1_requestBody.png)

**Response:**

![Start Game Response](screenshots/api_test/4.1_httpCode_responseBody.png)

**Result:** The API returned HTTP 200 OK, successfully generated the opening word "apple", and returned a complete ChainSession with the correct initial values.

### 4.2 Play Turn

**Endpoint:** `POST /game/{game_id}/turn`

**Request Body:**

![Play Turn Request](screenshots/api_test/4.2_requestBody.png)

**Response:**

![Play Turn Response](screenshots/api_test/4.2_http_responseBody.png)

**Result:** The API returned HTTP 200 OK, successfully processed the player's word "eagle", awarded 10 points, and generated the AI word "earth". The updated ChainSession was returned with the correct score, completed rounds, used words, and last letter.

### 4.3 Get Game State

**Endpoint:** `GET /game/{game_id}/state`

**Request Parameter:**

![Get Game State Request](screenshots/api_test/4.3_requestBody.PNG)

**Response:**

![Get Game State Response](screenshots/api_test/4.3_http_responseBody.PNG)

**Result:** The API returned HTTP 200 OK and successfully retrieved the current ChainSession. All session values remained consistent with the updated ChainSession returned in Section 4.2.

### 4.4 Quit Game

**Endpoint:** `POST /game/{game_id}/quit`

**Request Parameter:**

![Quit Game Request](screenshots/api_test/4.4_requestBody.PNG)

**Response:**

![Quit Game Response](screenshots/api_test/4.4_http_responseBody.PNG)

**Result:** The API returned HTTP 200 OK and successfully changed the game status to "forfeit", while retaining the final score of 10 points and 1 completed round.


### 4.5 Player Statistics

**Endpoint:** `GET /stats/{username}`

**Request Parameter:**

![Player Statistics Request](screenshots/api_test/4.5_requestBody.PNG)

**Response:**

![Player Statistics Response](screenshots/api_test/4.5_http_responseBody.PNG)

**Result:** The API returned HTTP 200 OK and successfully retrieved the player's statistics. The statistics correctly reflected the forfeited game, with 1 total game, a best and average score of 10, and 0 wins.


### 4.6 Leaderboard

**Endpoint:** `GET /leaderboard`

**Request:** No parameters or request body required.

![Leaderboard Request](screenshots/api_test/4.6_no_requestBody.PNG)

**Response:**

![Leaderboard Response](screenshots/api_test/4.6_http_responseBody.PNG)

**Result:** The API returned HTTP 200 OK and successfully retrieved the leaderboard, including player rankings, usernames, best scores, and corresponding difficulty levels. The newly recorded score of 10 points for "api_test_user" appeared at rank 4.
