// npm run dev

// Import the useState Hook from React
import { useState } from "react";
import "./App.css";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000";

// Define the main React component
function App() {
  // =============== 1. const -> Store variable using set [Array Destructuring] ===========
  // A) UI & Global Status
    // - Track whether an API request is in progress
  const [loading, setLoading] = useState(false);
    // - Store error messages
  const [error, setError] = useState("");
    // - Control which screen is displayed
  const [view, setView] = useState("home");
  // - Control the quit confirmation modal
  const [showQuitModal, setShowQuitModal] = useState(false);

  // B) User Settings & Inputs
    // - Store username
  const [username, setUsername] = useState("");
    // - Store the selected difficulty
  const [difficulty, setDifficulty] = useState("easy");
      // Store the player's word input
  const [word, setWord] = useState("");

  // C) Core Game & Backend Data
    // - Store the current game data returned by the backend
  const [game, setGame] = useState(null);
    // - Store the AI and player chat messages
  const [messages, setMessages] = useState([]);
    // - Store player statistics returned by the backend
  const [playerStats, setPlayerStats] = useState(null);
    // - Store leaderboard records returned by the backend
  const [leaderboard, setLeaderboard] = useState([]);

  // =============================== 2.FUNCTION =============================================
  // Connect API error function
  function handleApiError(err) {
    console.log("API Error:", err);
    if (err instanceof TypeError) {
      setError("Unable to connect to the server. Please try again later.");
    } else {
      setError(err.message);
    }
  }
  // NOTES: async(javascript) = define function, async use FETCH call API
  // A) FETCH Start Game 
  async function handleStartGame() {
    // - Show loading state and clear previous errors
    setLoading(true);
    setError("");

    try {
      // - Send a POST request to the FastAPI backend
      const response = await fetch(`${API_BASE_URL}/game/start`, {
        method: "POST",
        // - Tell the backend that we are sending JSON
        headers: { "Content-Type": "application/json" },
        // - Convert JavaScript data into a JSON string
        body: JSON.stringify({
          username: username.trim(),
          difficulty,
        }),
      });

      // - Check whether the HTTP request was successful
      if (!response.ok) {
        throw new Error("Failed to start game");
      }

      // - Convert the JSON response into a JavaScript object
      const data = await response.json();

      // - Save the game information in React State
      setGame(data);

      // - Display the AI's opening word in the chat
      setMessages([
        { role: "ai", word: data.opening_word },
      ]);
    } catch (err) {
      // - Display the error message if something fails
      handleApiError(err);
    } finally {
      // - Stop loading interface whether the request succeeds or fails
      setLoading(false);
    }
  }

  // B) FETCH Submit Word
  async function handleSubmitWord() {
    // - Stop if input is empty, game is missing, or request is loading
    if (!word.trim() || !game || loading) return;

    // - Remove spaces and convert the word to lowercase
    const submittedWord = word.trim().toLowerCase();

    // - Show loading state and clear previous errors
    setLoading(true);
    setError("");

    try {
      // - Send the player's word to FastAPI
      const response = await fetch(
        `${API_BASE_URL}/game/${game.session.game_id}/turn`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ word: submittedWord }),
        }
      );
      // - Convert the API response into JavaScript data
      const data = await response.json();
      console.log("Turn Response:", data);
      console.log("Player Score:", data.player_score);
      console.log("Cascade Streak:", data.session?.cascade_streak);

      // - Handle unsuccessful HTTP responses
      if (!response.ok) {
        throw new Error(data.detail || "Failed to submit word");
      }

      // - Update the latest game session.
      setGame((previous) => ({
        ...previous,
        session: data.session,
      }));

      // - Display the message if the player's word is invalid
      if (!data.success) {
        setError(data.message);
      }

      // - Create an array containing the player's submitted word
      const newMessages = [
        {
          role: "player",
          word: submittedWord,
          score: data.player_score,
          cascadeStreak: data.session.cascade_streak
        }
      ];

      // - Add AI's word if the backend returned one
      if (data.ai_word) {
        newMessages.push({
          role: "ai",
          word: data.ai_word,
        });
      }
      // - Append new messages to the existing chat history
      setMessages((previous) => [...previous, ...newMessages]);

      // - Clear the word input
      setWord("");
    } catch (err) {
      // - Display an error if the request fails
      handleApiError(err);
    } finally {
      // - Stop loading after the request finishes
      setLoading(false);
    }
  }
  
  // C) FETCH Quit Game
  async function handleQuitGame() {
    if (!game || loading) return;

    setLoading(true);
    setError("");

    try {
      // Send a request to forfeit the game
      const response = await fetch(
        `${API_BASE_URL}/game/${game.session.game_id}/quit`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to quit game");
      }

      // Update the game session
      setGame((previous) => ({
        ...previous,
        session: {
          ...previous.session,
          game_status: data.game_status,
          total_score: data.final_score,
          current_round: data.rounds_completed,
        },
      }));

      // Close the modal after successfully quitting
      setShowQuitModal(false);

    } catch (err) {
      handleApiError(err);
      // Keep the modal open if the request fails
    } finally {
      setLoading(false);
    }
  }

  
  // D) Play Again (No call API)
  function handlePlayAgain() {
    // - Remove the previous game session from React State
    setGame(null);
    // - Clear the player's input
    setWord("");
    // - Clear all chat messages
    setMessages([]);
    // - Clear previous error messages
    setError("");
  }
  
  // E) Fetch statistics(current username)
  async function handleViewStats() {
    // - Stop if username is empty or another request is loading
    if (!username.trim() || loading) return;

    setLoading(true);
    setError("");

    try {
      // - Encode the username before inserting it into the URL
      const response = await fetch(
        `${API_BASE_URL}/stats/${encodeURIComponent(username.trim())}`
      );
      // - Convert the response body into JavaScript data
      const data = await response.json();

      // - Handle unsuccessful HTTP responses
      if (!response.ok) {
        throw new Error(data.detail || "Failed to load statistics");
      }
      // - Store the statistics returned by FastAPI
      setPlayerStats(data);

      // - Display the Statistics screen
      setView("stats");

    } catch (err) {
      handleApiError(err);
    } finally {
      setLoading(false);
    }
  }

  // F) Fetch leaderboard without requiring username
  async function handleViewLeaderboard() {
    if (loading) return;

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/leaderboard`
      );
      // - Parse the JSON response
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to load leaderboard");
      }
      // - Store the list of ranked players
      setLeaderboard(data.leaderboard);
      // - Switch to the leaderboard screen
      setView("leaderboard");

    } catch (err) {
      handleApiError(err);
    } finally {
      setLoading(false);
    }
  }

  //==============================3. React UI (JSX)============================================
  return (
    <div className="app-container">
      {/* UI elements go here */}
      <div className="game-card">
        <h1>Word Chain Game</h1>

        {/* Conditional Rendering */}
        {view === "stats" ? (
            // ===================== A) Player Statistics(JSX) ==============================
          <div className="player-stats">
            <h2>Player Statistics</h2>

            <p>Username: <strong>{playerStats.username}</strong></p>

            <div className="stats-grid">
              <div>
                <strong>Total Games</strong>
                <span>{playerStats.total_games}</span>
              </div>

              <div>
                <strong>Best Score</strong>
                <span>{playerStats.best_score}</span>
              </div>

              <div>
                <strong>Average Score</strong>
                <span>{playerStats.average_score.toFixed(1)}</span>
              </div>

              <div>
                <strong>Total Wins</strong>
                <span>{playerStats.total_wins}</span>
              </div>
            </div>

            <h3>Wins by Difficulty</h3>

            {/* Display difficulty statistics horizontally */}
            <div className="difficulty-stats">
              <div className="difficulty-stat">
                <span>Easy</span>
                <strong>{playerStats.wins_by_difficulty.easy}</strong>
              </div>

              <div className="difficulty-stat">
                <span>Medium</span>
                <strong>{playerStats.wins_by_difficulty.medium}</strong>
              </div>

              <div className="difficulty-stat">
                <span>Hard</span>
                <strong>{playerStats.wins_by_difficulty.hard}</strong>
              </div>
            </div>

            <p>
              Current Win Streak: <strong>{playerStats.current_streak}</strong>
            </p>

            <button onClick={() => setView("home")}>
              Back to Game Result
            </button>
          </div>
        ) : view === "leaderboard" ? (
          // =============================== B) Leaderboard JSX ================================
          <div className="leaderboard">
            <h2>🏆 Top 10 Leaderboard</h2>

            {leaderboard.length === 0 ? (
              <p>No leaderboard records yet.</p>
            ) : (
              <div className="leaderboard-table-wrapper">
                <table className="leaderboard-table">
                  <thead>
                    <tr>
                      <th>Rank</th>
                      <th>Player</th>
                      <th>Best Score</th>
                      <th>Difficulty</th>
                    </tr>
                  </thead>

                  <tbody>
                    {leaderboard.map((player) => (
                      <tr key={player.rank}>
                        <td>
                          {player.rank === 1
                            ? "🥇"
                            : player.rank === 2
                            ? "🥈"
                            : player.rank === 3
                            ? "🥉"
                            : `#${player.rank}`}
                        </td>

                        <td>{player.username}</td>
                        <td>{player.best_score}</td>
                        <td>
                          {player.difficulty.charAt(0).toUpperCase() + //make first letter capital 
                            player.difficulty.slice(1)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <button
              className="secondary-button"
              onClick={() => setView("home")}
            >
              Back to Home
            </button>
          </div>
        ) : view === "rules" ? (
          // ====================== C) How to Play (JSX) ====================================
          <div className="rules">
            <h2>How to Play</h2>

            {/* Game Rules */}
            <div className="rules-box">
              <h3>Game Rules</h3>
              <p>
                - Enter a word starting with the last letter
                of the previous word.
              </p>
              <p className="word-example">
                APPLE → ELEPHANT → TIGER
              </p>
              <p>
                - Complete 10 rounds to win. Invalid or
                repeated words end the game.
              </p>
            </div>

            {/* Scoring Rules */}
            <h3>Scoring Rules (Round score calculated in this exact order)</h3>

            <div className="score-list">
              <div><span>(A) Valid Word</span><strong>+10</strong></div>
              <div><span>(B) Creative Word [Uncommon Word as judged by AI]</span><strong>+5</strong></div>
              <div><span>(C) 3+ Consecutive Creative Words</span><strong>×2</strong></div>
              <div><span>(D) Each Letter Beyond 5</span><strong>+1</strong></div>
            </div>

            {/* Scoring Example */}
            <div className="rules-box">
              <h3>Example: REMARKABLE</h3>
              <p>10 letters, 3rd consecutive creative word</p>
              <p className="score-formula">
                (10 + 5) × 2 + 5 = <strong>35 pts</strong>
              </p>
            </div>

            <button
              className="secondary-button"
              onClick={() => setView("home")}
            >
              Back to Home
            </button>
          </div>
        ) : !game ? (
          <>
            {/*============================= Start Screen ================================*/}
            <p>Challenge yourself in an AI-powered word chain game!</p>
           
            {/* Username input */}
            <div className="form-group">
              <label>Username : </label>
              <input
                type="text"
                placeholder="Enter your username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </div>
            
            {/*Difficulty selection*/}
            <div className="form-group">
              <label>Difficulty : </label>

              {/* Display three difficulty buttons in one row */}
              <div className="difficulty-options">
                {["easy", "medium", "hard"].map((level) => (
                  <button
                    key={level}
                    type="button"
                    className={`difficulty-button ${
                      difficulty === level ? "selected" : ""
                    }`}
                    onClick={() => setDifficulty(level)}
                  >
                    {level.charAt(0).toUpperCase() + level.slice(1)}
                  </button>
                ))}
              </div>
            </div>

            {/*Start Game Button*/}
            <button onClick={handleStartGame} disabled={!username.trim() || loading}>
              {loading ? "Starting..." : "Start Game"}
            </button>

            {/* Secondary navigation links */}
            <div className="home-navigation">
               <button
                type="button"
                className="home-nav-button"
                onClick={() => setView("rules")}
              >
                ❓ How to Play
              </button>

              <span className="nav-divider">|</span>
                 <button
                type="button"
                className="home-nav-button"
                onClick={handleViewLeaderboard}
                disabled={loading}
              >
                🏆 View Leaderboard
              </button>
            </div>
          </>
        ) : (
          // ======================== D) Game Screen(JSX) ===================================
          <>
            <p>
              Player: <strong>{game.session.username}</strong>
            </p>
            <p>
              Difficulty: <strong>{game.session.difficulty}</strong>
            </p>

            <div className="game-stats">
              <div>
                <strong>Round Completed</strong>
                <span>{game.session.current_round} / 10</span>
              </div>

              <div>
                <strong>Score</strong>
                <span>{game.session.total_score}</span>
              </div>

              <div>
                <strong>Cascade Streak</strong>
                <span>{game.session.cascade_streak}</span>
              </div>
            </div>

            {/* Display chat messages */}
            <div className="chat-container">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`chat-message ${message.role}`}
                >
                  <div>
                    <strong>
                      {message.role === "ai" ? "AI" : "You"}:
                    </strong>{" "}
                    {message.word}
                  </div>

                  {/* Show round score and cascade bonus for player only */}
                  {message.role === "player" && message.score !== undefined && (
                    <div className="message-score">
                      +{message.score} pts

                      {message.cascadeStreak > 0 && (
                        <span className="creative-bonus">
                          {" "}· ✨ Creative Word
                        </span>
                      )}

                      {message.cascadeStreak >= 3 && (
                        <span className="cascade-bonus">
                          {" "}· 🔥 Cascade ×2
                        </span>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {game.session.game_status === "active" ? (
              <>
                {/* Active Game UI */}
                <p>
                  Next word must start with:{" "}
                  <strong>
                    {game.session.last_letter.toUpperCase()}
                  </strong>
                </p>
                
                {/* =============== Submit Word buttons ===============*/}
                <div className="form-group">
                  <input
                    type="text"
                    placeholder="Enter your word"
                    value={word}
                    onChange={(e) => setWord(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") handleSubmitWord();
                    }}
                    disabled={loading}
                  />
                </div>

                <button
                  onClick={handleSubmitWord}
                  disabled={!word.trim() || loading}
                >
                  {loading ? "AI is thinking..." : "Submit Word"}
                </button>

                {/* =============== Quit Game Button ===============*/}
                <button
                  className="quit-button"
                  onClick={() => setShowQuitModal(true)}
                  disabled={loading}
                >
                  Quit Game
                </button>
              </>
            ) : (
              <div className="game-over">
                {/* ============ Game Over UI ==================*/}
                <h2>
                  {game.session.game_status === "forfeit"
                    ? "Game Forfeited"
                    : game.session.current_round === 10
                    ? "You Win! 🎉"
                    : "Game Over!"}
                </h2>

                {error && <p className="error-message">{error}</p>}

                <p>Final Score: {game.session.total_score}</p>
                <p>Rounds Completed: {game.session.current_round} / 10</p>

                <button onClick={handlePlayAgain}>
                  Play Again
                </button>

                <button
                  className="secondary-button"
                  onClick={handleViewStats}
                  disabled={loading}
                >
                  View My Statistics
                </button>
              </div>

            )}
          </>
        )}

        {/* Quit Confirmation Modal */}
        {showQuitModal && (
          <div className="modal-overlay">
            <div
              className="quit-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="quit-modal-title"
            >
              <div className="modal-icon">!</div>

              <h2 id="quit-modal-title">Quit Game?</h2>

              <p>
                Are you sure you want to quit?
                Your progress will be saved as a loss.
              </p>

              <div className="modal-actions">
                <button
                  type="button"
                  className="modal-cancel"
                  onClick={() => setShowQuitModal(false)}
                  disabled={loading}
                >
                  Cancel
                </button>

                <button
                  type="button"
                  className="modal-confirm"
                  onClick={handleQuitGame}
                  disabled={loading}
                >
                  {loading ? "Quitting..." : "Yes, Quit"}
                </button>
              </div>
            </div>
          </div>
        )}

        {error && (!game || game.session.game_status === "active") && (
          <p className="error-message">{error}</p>
        )}

      </div>
    </div>
  );
}

// Export App so other files can import it
export default App;
