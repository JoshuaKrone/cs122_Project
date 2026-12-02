# import the Flask class from the flask module
from flask import Flask

# import the render_template function
from flask import render_template

# Allows the program to request information from websites
from flask import request

# Allows the program to create custom responses
from flask import Response

# Allows the program to make requests to ESPN
import requests

# Allows the program to work with CSV files
import csv

# Allows the program to work with files and folders
import os

# Allows the program to get today's date
import datetime

# Allows the program to store images in memory
import io

# Allows Matplotlib to work without opening a window
import matplotlib
matplotlib.use("Agg")

# Allows the program to create graphs
import matplotlib.pyplot as plt


# create a Flask object called app
app = Flask(__name__)


# define a route to the home page
@app.route("/")
@app.route("/home")
def Data_On_The_Field():

    # Get today's date
    today = datetime.date.today().isoformat()

    # Display the home page
    return render_template(
        "Data_On_The_Field.html",
        today=today
    )


# Calculate the total points in a game
def total_points(game):

    return int(game["score1"]) + int(game["score2"])


# Get the label from a statistic
def stat_label(row):

    return row["label"]


# List of statistics used to compare games
COMPARE_STATS = [
    "1st Downs",
    "Passing 1st downs",
    "Rushing 1st downs",
    "Total Plays",
    "Total Yards",
    "Total Drives",
    "Passing",
    "Rushing",
    "Rushing Attempts",
    "Turnovers",
    "Fumbles lost",
    "Interceptions thrown",
]


# Get the statistics for one game
def get_stats(game_id):

    # Create the CSV filename
    filename = "data/stats_" + game_id + ".csv"

    # Use the saved file if it exists
    if os.path.exists(filename):

        with open(filename, "r") as f:
            return list(csv.DictReader(f))

    # Create the ESPN API URL
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event=" + game_id

    # Request the game data
    data = requests.get(url).json()

    # Get the team information
    teams = data["boxscore"]["teams"]

    team1 = teams[0]["team"]["displayName"]
    team2 = teams[1]["team"]["displayName"]

    # Get each team's statistics
    team1_stats = teams[0]["statistics"]
    team2_stats = teams[1]["statistics"]

    # Create a list to hold the statistics
    stats = []

    # Match each statistic with both teams' values
    for i in range(len(team1_stats)):

        row = {
            "label": team1_stats[i]["label"],
            "value1": team1_stats[i]["displayValue"],
            "value2": team2_stats[i]["displayValue"],
            "team1": team1,
            "team2": team2
        }

        stats.append(row)

    # Create the data folder if necessary
    os.makedirs("data", exist_ok=True)

    # Save the statistics
    with open(filename, "w", newline="") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "label",
                "value1",
                "value2",
                "team1",
                "team2"
            ]
        )

        writer.writeheader()
        writer.writerows(stats)

    return stats


# Get player statistics for one game
def get_player_stats(game_id):

    # Create the ESPN API URL
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event=" + game_id

    # Request the game data
    data = requests.get(url).json()

    # Create a list for all players
    players = []

    # Get the player information
    boxscore_players = data["boxscore"]["players"]

    # Go through each team
    for team_data in boxscore_players:

        # Get the team name
        team_name = team_data["team"]["displayName"]

        # Go through each category
        for stat_group in team_data["statistics"]:

            # Get the category name
            category = stat_group["name"]

            # Passing, rushing, receiving, and fumbles
            # are offensive categories
            if category in ["passing", "rushing", "receiving", "fumbles"]:
                unit = "offense"
            else:
                unit = "defense"

            # Get the statistic names
            keys = stat_group.get("keys", [])

            # Go through each player
            for athlete_data in stat_group.get("athletes", []):

                # Get the player information
                athlete = athlete_data["athlete"]

                # Get the player ID
                player_id = str(athlete["id"])

                # Get the player name
                player_name = athlete["displayName"]

                # Get the player number
                player_number = athlete.get("jersey", "")

                # Get the player's headshot
                player_headshot = athlete.get("headshot", "")

                # Get the player's values
                values = athlete_data.get("stats", [])

                # Create a list for the player's statistics
                player_stat_list = []

                # Create a dictionary for numeric statistics
                numeric_stats = {}

                # Match statistic names with values
                for key, value in zip(keys, values):

                    player_stat_list.append(
                        {
                            "label": key,
                            "value": value
                        }
                    )

                    # Save numeric values for graphing
                    try:
                        numeric_stats[key] = float(value)
                    except (ValueError, TypeError):
                        pass

                # Add the player to the list
                players.append(
                    {
                        "player_id": player_id,
                        "name": player_name,
                        "number": player_number,
                        "headshot": player_headshot,
                        "team": team_name,
                        "category": category,
                        "unit": unit,
                        "stats": player_stat_list,
                        "numeric_stats": numeric_stats
                    }
                )

    return players


# Group player statistics by category
def create_player_groups(players, team_name, unit):

    # Create a dictionary for the groups
    grouped_players = {}

    # Go through all player rows
    for player in players:

        # Match the actual team name and category
        if player["team"] == team_name and player["unit"] == unit:

            category = player["category"]

            # Create a new category group if necessary
            if category not in grouped_players:

                grouped_players[category] = {
                    "name": category.title(),
                    "headers": [],
                    "players": []
                }

                # Use the first player's statistic names as the headers
                for stat in player["stats"]:
                    grouped_players[category]["headers"].append(stat["label"])

            # Convert the player's statistics into a dictionary
            stat_values = {}

            for stat in player["stats"]:
                stat_values[stat["label"]] = stat["value"]

            # Add the player to the category group
            grouped_players[category]["players"].append(
                {
                    "player_id": player["player_id"],
                    "name": player["name"],
                    "number": player["number"],
                    "headshot": player["headshot"],
                    "stat_values": stat_values
                }
            )

    # Return the groups as a list
    return list(grouped_players.values())


# Add the values for one statistic from two teams
def game_stat_total(stats, name):

    # Search for the selected statistic
    for row in stats:

        if row["label"] == name:

            if row["value1"].isdigit() and row["value2"].isdigit():

                return int(row["value1"]) + int(row["value2"])

    return None


# Display games for a selected date
@app.route("/games")
def games():

    # Retrieve the date entered by the user
    game_date = request.args.get("game_date")

    # Retrieve the team filter
    team_filter = request.args.get("team")

    # Retrieve the sorting option
    sort = request.args.get("sort")

    # Remove dashes from the date
    api_date = game_date.replace("-", "")

    # Create the CSV filename
    filename = "data/games_" + api_date + ".csv"

    # Read the saved file if it exists
    if os.path.exists(filename):

        with open(filename, "r") as f:
            all_games = list(csv.DictReader(f))

    else:

        # Create the ESPN API URL
        url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=" + api_date

        # Request the games
        data = requests.get(url).json()

        # Create a list for all games
        all_games = []

        # Go through every event
        for event in data["events"]:

            competitors = event["competitions"][0]["competitors"]

            team1 = competitors[0]
            team2 = competitors[1]

            game = {
                "id": event["id"],
                "team1": team1["team"]["displayName"],
                "score1": team1["score"],
                "team2": team2["team"]["displayName"],
                "score2": team2["score"]
            }

            all_games.append(game)

        # Create the data folder
        os.makedirs("data", exist_ok=True)

        # Save the games
        with open(filename, "w", newline="") as f:

            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "id",
                    "team1",
                    "score1",
                    "team2",
                    "score2"
                ]
            )

            writer.writeheader()
            writer.writerows(all_games)

    # Create the list of games to display
    games_list = []

    # Create the team list
    teams = []

    # Go through all games
    for game in all_games:

        teams.append(game["team1"])
        teams.append(game["team2"])

        # Skip games that do not contain the selected team
        if team_filter and team_filter != game["team1"] and team_filter != game["team2"]:
            continue

        games_list.append(game)

    # Remove duplicate teams
    teams = sorted(set(teams))

    # Sort by combined score if requested
    if sort == "points":

        games_list.sort(
            key=total_points,
            reverse=True
        )

    # Display the games page
    return render_template(
        "games.html",
        game_date=game_date,
        games=games_list,
        teams=teams,
        team_filter=team_filter
    )


# Display one game's statistics
@app.route("/games_stats")
def games_stats():

    # Get the selected game ID
    game_id = request.args.get("game_id")

    # Get team statistics
    stats = get_stats(game_id)

    # Get team names
    team1 = stats[0]["team1"]
    team2 = stats[0]["team2"]

    # Sort team statistics alphabetically
    if request.args.get("sort") == "az":

        stats.sort(key=stat_label)

    # Get all player statistics
    all_player_rows = get_player_stats(game_id)

    # Group each team's offense and defense
    team1_offense_groups = create_player_groups(
        all_player_rows,
        team1,
        "offense"
    )

    team1_defense_groups = create_player_groups(
        all_player_rows,
        team1,
        "defense"
    )

    team2_offense_groups = create_player_groups(
        all_player_rows,
        team2,
        "offense"
    )

    team2_defense_groups = create_player_groups(
        all_player_rows,
        team2,
        "defense"
    )

    # Create a list without duplicate players
    all_players = []

    player_ids = set()

    for player in all_player_rows:

        if player["player_id"] not in player_ids:

            all_players.append(player)
            player_ids.add(player["player_id"])

    # Send all information to the template
    return render_template(
        "games_stats.html",
        team1=team1,
        team2=team2,
        stats=stats,
        game_id=game_id,
        team1_offense_groups=team1_offense_groups,
        team1_defense_groups=team1_defense_groups,
        team2_offense_groups=team2_offense_groups,
        team2_defense_groups=team2_defense_groups,
        all_players=all_players
    )


# Download team statistics as a CSV file
@app.route("/download_stats")
def download_stats():

    # Get the selected game ID
    game_id = request.args.get("game_id")

    # Find the saved statistics file
    filename = "data/stats_" + game_id + ".csv"

    # Read the statistics
    with open(filename, "r") as f:
        rows = list(csv.DictReader(f))

    # Get the team names
    team1 = rows[0]["team1"]
    team2 = rows[0]["team2"]

    # Create the CSV content
    output = "Stat," + team1 + "," + team2 + "\n"

    for row in rows:

        output = output + row["label"] + "," + row["value1"] + "," + row["value2"] + "\n"

    # Return the CSV file
    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=game_" + game_id + "_stats.csv"
        }
    )


# Create the team-statistics graph
@app.route("/stats_chart")
def stats_chart():

    # Get the selected game ID
    game_id = request.args.get("game_id")

    # Find the saved statistics file
    filename = "data/stats_" + game_id + ".csv"

    # Read the statistics
    with open(filename, "r") as f:
        rows = list(csv.DictReader(f))

    # Get team names
    team1 = rows[0]["team1"]
    team2 = rows[0]["team2"]

    # Create lists for numeric statistics
    labels = []
    values1 = []
    values2 = []

    for row in rows:

        if row["value1"].isdigit() and row["value2"].isdigit():

            labels.append(row["label"])
            values1.append(int(row["value1"]))
            values2.append(int(row["value2"]))

    # Create graph positions
    positions = list(range(len(labels)))

    top = []
    bottom = []

    for position in positions:

        top.append(position + 0.2)
        bottom.append(position - 0.2)

    # Create the graph
    fig, ax = plt.subplots(figsize=(8, 9))

    ax.barh(
        top,
        values1,
        height=0.4,
        color="#013369",
        label=team1
    )

    ax.barh(
        bottom,
        values2,
        height=0.4,
        color="#d50a0a",
        label=team2
    )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_title(team1 + " vs " + team2)
    ax.legend()

    fig.tight_layout()

    # Store the graph in memory
    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    # Return the graph
    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Display the game-comparison page
@app.route("/compare")
def compare():

    # Get the selected values
    game_date = request.args.get("game_date")
    game1 = request.args.get("game1")
    game2 = request.args.get("game2")

    # Display the comparison page
    return render_template(
        "compare.html",
        game_date=game_date,
        game1=game1,
        game2=game2
    )


# Create data used by game-comparison charts
def get_compare_data(id1, id2):

    # Get statistics for both games
    stats1 = get_stats(id1)
    stats2 = get_stats(id2)

    # Create labels for both games
    label1 = stats1[0]["team1"] + " vs " + stats1[0]["team2"]
    label2 = stats2[0]["team1"] + " vs " + stats2[0]["team2"]

    # Create lists for the graph
    labels = []
    totals1 = []
    totals2 = []

    for name in COMPARE_STATS:

        total1 = game_stat_total(stats1, name)
        total2 = game_stat_total(stats2, name)

        if total1 is not None and total2 is not None:

            labels.append(name)
            totals1.append(total1)
            totals2.append(total2)

    return label1, label2, labels, totals1, totals2


# Create a bar chart comparing two games
@app.route("/compare_chart")
def compare_chart():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    label1, label2, labels, totals1, totals2 = get_compare_data(id1, id2)

    positions = list(range(len(labels)))

    left = []
    right = []

    for position in positions:

        left.append(position - 0.2)
        right.append(position + 0.2)

    fig, ax = plt.subplots(figsize=(11, 6))

    bars1 = ax.bar(
        left,
        totals1,
        width=0.4,
        color="#013369",
        label=label1
    )

    bars2 = ax.bar(
        right,
        totals2,
        width=0.4,
        color="#d50a0a",
        label=label2
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_title("Game Comparison")
    ax.legend()

    ax.bar_label(bars1)
    ax.bar_label(bars2)

    fig.tight_layout()

    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Create a heatmap comparing two games
@app.route("/compare_heatmap")
def compare_heatmap():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    label1, label2, labels, totals1, totals2 = get_compare_data(id1, id2)

    grid = []

    for i in range(len(labels)):

        grid.append(
            [
                totals1[i],
                totals2[i]
            ]
        )

    shaded = []

    for pair in grid:

        biggest = max(pair)

        if biggest == 0:
            shaded.append([0, 0])

        else:
            shaded.append(
                [
                    pair[0] / biggest,
                    pair[1] / biggest
                ]
            )

    fig, ax = plt.subplots(figsize=(6, 8))

    ax.imshow(
        shaded,
        cmap="Blues",
        aspect="auto"
    )

    ax.set_xticks([0, 1])
    ax.set_xticklabels([label1, label2], rotation=20)
    ax.set_yticks(list(range(len(labels))))
    ax.set_yticklabels(labels)

    for i in range(len(labels)):

        ax.text(
            0,
            i,
            grid[i][0],
            ha="center",
            va="center"
        )

        ax.text(
            1,
            i,
            grid[i][1],
            ha="center",
            va="center"
        )

    ax.set_title("Comparison Heatmap")

    fig.tight_layout()

    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Download comparison data as a CSV
@app.route("/download_compare")
def download_compare():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    label1, label2, labels, totals1, totals2 = get_compare_data(id1, id2)

    output = "Stat," + label1 + "," + label2 + "\n"

    for i in range(len(labels)):

        output = output + labels[i] + "," + str(totals1[i]) + "," + str(totals2[i]) + "\n"

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=game_comparison.csv"
        }
    )


# Create a score histogram
@app.route("/score_histogram")
def score_histogram():

    # Get the selected date
    game_date = request.args.get("game_date")

    # Remove dashes from the date
    api_date = game_date.replace("-", "")

    # Find the saved games file
    filename = "data/games_" + api_date + ".csv"

    # Read the saved games
    with open(filename, "r") as f:
        all_games = list(csv.DictReader(f))

    # Create a list of scores
    scores = []

    for game in all_games:

        try:
            scores.append(int(game["score1"]))
            scores.append(int(game["score2"]))
        except (ValueError, TypeError):
            pass

    # Create the histogram
    fig, ax = plt.subplots(figsize=(7, 4))

    ax.hist(
        scores,
        bins=8,
        color="#013369",
        edgecolor="white"
    )

    ax.set_xlabel("Points Scored")
    ax.set_ylabel("Number of Teams")
    ax.set_title("Score Distribution")

    fig.tight_layout()

    # Store the graph in memory
    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Create a line graph comparing two games
@app.route("/compare_line")
def compare_line():

    label1, label2, labels, totals1, totals2 = get_compare_data(
        request.args.get("game1"),
        request.args.get("game2")
    )

    positions = list(range(len(labels)))

    fig, ax = plt.subplots(figsize=(11, 6))

    ax.plot(
        positions,
        totals1,
        marker="o",
        color="#013369",
        label=label1
    )

    ax.plot(
        positions,
        totals2,
        marker="o",
        color="#d50a0a",
        label=label2
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_title("Game Comparison")
    ax.legend()

    fig.tight_layout()

    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Create a pie chart comparing total yards
@app.route("/compare_pie")
def compare_pie():

    label1, label2, labels, totals1, totals2 = get_compare_data(
        request.args.get("game1"),
        request.args.get("game2")
    )

    yards1 = 0
    yards2 = 0

    for i in range(len(labels)):

        if labels[i] == "Total Yards":

            yards1 = totals1[i]
            yards2 = totals2[i]

    fig, ax = plt.subplots(figsize=(6, 6))

    ax.pie(
        [yards1, yards2],
        labels=[label1, label2],
        colors=["#013369", "#d50a0a"],
        autopct="%1.1f%%"
    )

    ax.set_title("Total Yards Share")

    fig.tight_layout()

    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Create a scatter plot comparing two games
@app.route("/compare_scatter")
def compare_scatter():

    label1, label2, labels, totals1, totals2 = get_compare_data(
        request.args.get("game1"),
        request.args.get("game2")
    )

    biggest = 0

    for value in totals1 + totals2:

        if value > biggest:
            biggest = value

    fig, ax = plt.subplots(figsize=(7, 7))

    ax.scatter(
        totals1,
        totals2,
        color="#013369"
    )

    ax.plot(
        [0, biggest],
        [0, biggest],
        color="#d50a0a"
    )

    ax.set_xlabel(label1)
    ax.set_ylabel(label2)
    ax.set_title("Stat-by-Stat Scatter")

    fig.tight_layout()

    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Compare two individual players
@app.route("/compare_players")
def compare_players():

    # Get the selected game and players
    game_id = request.args.get("game_id")
    player1_id = request.args.get("player1")
    player2_id = request.args.get("player2")

    # Get all player statistics
    players = get_player_stats(game_id)

    # Get all rows for each selected player
    player1_rows = []
    player2_rows = []

    for player in players:

        if player["player_id"] == player1_id:
            player1_rows.append(player)

        if player["player_id"] == player2_id:
            player2_rows.append(player)

    # Use the first row for each player's basic information
    player1 = player1_rows[0]
    player2 = player2_rows[0]

    # Combine all numeric statistics for each player
    player1_numeric = {}
    player2_numeric = {}

    for player in player1_rows:
        player1_numeric.update(player["numeric_stats"])

    for player in player2_rows:
        player2_numeric.update(player["numeric_stats"])

    # Find statistics both players have
    labels = []

    for label in player1_numeric:

        if label in player2_numeric:
            labels.append(label)

    # Get graph values
    values1 = []
    values2 = []

    for label in labels:

        values1.append(player1_numeric[label])
        values2.append(player2_numeric[label])

    # Create graph positions
    positions = list(range(len(labels)))

    left_positions = []
    right_positions = []

    for position in positions:

        left_positions.append(position - 0.2)
        right_positions.append(position + 0.2)

    # Create the graph
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(
        left_positions,
        values1,
        width=0.4,
        color="#013369",
        label=player1["name"]
    )

    ax.bar(
        right_positions,
        values2,
        width=0.4,
        color="#d50a0a",
        label=player2["name"]
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_ylabel("Value")
    ax.set_title("Player Comparison")
    ax.legend()

    fig.tight_layout()

    # Store the graph in memory
    buf = io.BytesIO()

    fig.savefig(buf, format="png")

    plt.close(fig)

    buf.seek(0)

    # Return the graph as an image
    return Response(
        buf.getvalue(),
        mimetype="image/png"
    )


# Run the Flask application
if __name__ == "__main__":

    app.run(debug=True)