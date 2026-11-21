from database import init_db, get_leaderboard

init_db()

leaderboard = get_leaderboard()

print("Leaderboard:")

for rank, player in enumerate(leaderboard, start=1):
    print(
        f"Rank {rank}: {player[0]} | "
        f"Best Score: {player[1]} | "
        f"Total Wins: {player[2]}"
    )