# import the Flask class from the flask module
from flask import Flask

# import the render_template function
from flask import render_template

#Allows to request information from websites
from flask import request

from flask import Response

import requests

import csv

import os

import datetime

import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# create a Flask object called app
app = Flask(__name__)

# define a route to the home page
# create a template_display function
@app.route("/")
@app.route("/home")
def Data_On_The_Field():
    # render the cs122.html script
    today = datetime.date.today().isoformat()
    return render_template("Data_On_The_Field.html", today = today)

def total_points(game):
    return int(game["score1"]) + int(game["score2"])

def stat_label(row):
    return row["label"]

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

def get_stats(game_id):
    filename = "data/stats_" + game_id + ".csv"

    if os.path.exists(filename):
        with open(filename, "r") as f:
            return list(csv.DictReader(f))

    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event=" + game_id
    data = requests.get(url).json()

    teams = data["boxscore"]["teams"]
    team1 = teams[0]["team"]["displayName"]
    team2 = teams[1]["team"]["displayName"]

    team1_stats = teams[0]["statistics"]
    team2_stats = teams[1]["statistics"]

    stats = []
    for i in range(len(team1_stats)):
        row = {
            "label": team1_stats[i]["label"],
            "value1": team1_stats[i]["displayValue"],
            "value2": team2_stats[i]["displayValue"],
            "team1": team1,
            "team2": team2
        }
        stats.append(row)

    os.makedirs("data", exist_ok=True)
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["label", "value1", "value2", "team1", "team2"])
        writer.writeheader()
        writer.writerows(stats)

    return stats

def game_stat_total(stats, name):
    for row in stats:
        if row["label"] == name:
            if row["value1"].isdigit() and row["value2"].isdigit():
                return int(row["value1"]) + int(row["value2"])
    return None

def get_compare_data(id1, id2):
    stats1 = get_stats(id1)
    stats2 = get_stats(id2)

    label1 = stats1[0]["team1"] + " vs " + stats1[0]["team2"]
    label2 = stats2[0]["team1"] + " vs " + stats2[0]["team2"]

    labels = []
    totals1 = []
    totals2 = []
    for name in COMPARE_STATS:
        t1 = game_stat_total(stats1, name)
        t2 = game_stat_total(stats2, name)
        if t1 is not None and t2 is not None:
            labels.append(name)
            totals1.append(t1)
            totals2.append(t2)

    return label1, label2, labels, totals1, totals2

@app.route("/games")
def games():

    #Retrieve date put in by User
    game_date = request.args.get("game_date")
    team_filter = request.args.get("team")
    sort = request.args.get("sort")

    api_date = game_date.replace("-", "")
    filename = "data/games_" + api_date + ".csv"

    if os.path.exists(filename):
        with open(filename, "r") as f:
            all_games = list(csv.DictReader(f))
    else:
        url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=" + api_date
        data = requests.get(url).json()

        all_games = []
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

        os.makedirs("data", exist_ok=True)
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "team1", "score1", "team2", "score2"])
            writer.writeheader()
            writer.writerows(all_games)

    games_list = []
    teams = []
    for game in all_games:
        teams.append(game["team1"])
        teams.append(game["team2"])
        if team_filter and team_filter != game["team1"] and team_filter != game["team2"]:
            continue
        games_list.append(game)

    teams = sorted(set(teams))

    if sort == "points":
        games_list.sort(key=total_points, reverse=True)

    #Send selected date to the games template
    return render_template("games.html", game_date = game_date, games = games_list, teams = teams, team_filter = team_filter)

@app.route("/games_stats")
def games_stats():

    game_id = request.args.get("game_id")
    stats = get_stats(game_id)
    team1 = stats[0]["team1"]
    team2 = stats[0]["team2"]

    if request.args.get("sort") == "az":
        stats.sort(key=stat_label)

    view = request.args.get("view")

    return render_template("games_stats.html", team1 = team1, team2 = team2, stats = stats, game_id = game_id, view = view)

@app.route("/download_stats")
def download_stats():

    game_id = request.args.get("game_id")
    filename = "data/stats_" + game_id + ".csv"

    with open(filename, "r") as f:
        rows = list(csv.DictReader(f))

    team1 = rows[0]["team1"]
    team2 = rows[0]["team2"]

    output = "Stat," + team1 + "," + team2 + "\n"
    for row in rows:
        output = output + row["label"] + "," + row["value1"] + "," + row["value2"] + "\n"

    return Response(output, mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=game_" + game_id + "_stats.csv"})

@app.route("/stats_chart")
def stats_chart():

    game_id = request.args.get("game_id")
    filename = "data/stats_" + game_id + ".csv"

    with open(filename, "r") as f:
        rows = list(csv.DictReader(f))

    team1 = rows[0]["team1"]
    team2 = rows[0]["team2"]

    labels = []
    values1 = []
    values2 = []
    for row in rows:
        if row["value1"].isdigit() and row["value2"].isdigit():
            labels.append(row["label"])
            values1.append(int(row["value1"]))
            values2.append(int(row["value2"]))

    positions = list(range(len(labels)))
    top = []
    bottom = []
    for p in positions:
        top.append(p + 0.2)
        bottom.append(p - 0.2)

    fig, ax = plt.subplots(figsize=(8, 9))
    ax.barh(top, values1, height=0.4, color="#013369", label=team1)
    ax.barh(bottom, values2, height=0.4, color="#d50a0a", label=team2)
    ax.set_yticks(positions)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_title(team1 + " vs " + team2)
    ax.legend()
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/compare")
def compare():
    game_date = request.args.get("game_date")
    game1 = request.args.get("game1")
    game2 = request.args.get("game2")
    return render_template("compare.html", game_date = game_date, game1 = game1, game2 = game2)

@app.route("/compare_chart")
def compare_chart():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    stats1 = get_stats(id1)
    stats2 = get_stats(id2)

    label1 = stats1[0]["team1"] + " vs " + stats1[0]["team2"]
    label2 = stats2[0]["team1"] + " vs " + stats2[0]["team2"]

    labels = []
    totals1 = []
    totals2 = []
    for name in COMPARE_STATS:
        t1 = game_stat_total(stats1, name)
        t2 = game_stat_total(stats2, name)
        if t1 is not None and t2 is not None:
            labels.append(name)
            totals1.append(t1)
            totals2.append(t2)

    positions = list(range(len(labels)))
    left = []
    right = []
    for p in positions:
        left.append(p - 0.2)
        right.append(p + 0.2)

    fig, ax = plt.subplots(figsize=(11, 6))
    bars1 = ax.bar(left, totals1, width=0.4, color="#013369", label=label1)
    bars2 = ax.bar(right, totals2, width=0.4, color="#d50a0a", label=label2)
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_title("Game Comparison (both teams combined)")
    ax.legend()
    ax.bar_label(bars1)
    ax.bar_label(bars2)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/compare_heatmap")
def compare_heatmap():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    stats1 = get_stats(id1)
    stats2 = get_stats(id2)

    label1 = stats1[0]["team1"] + " vs " + stats1[0]["team2"]
    label2 = stats2[0]["team1"] + " vs " + stats2[0]["team2"]

    labels = []
    grid = []
    for name in COMPARE_STATS:
        t1 = game_stat_total(stats1, name)
        t2 = game_stat_total(stats2, name)
        if t1 is not None and t2 is not None:
            labels.append(name)
            grid.append([t1, t2])

    shaded = []
    for pair in grid:
        big = max(pair)
        if big == 0:
            shaded.append([0, 0])
        else:
            shaded.append([pair[0] / big, pair[1] / big])

    fig, ax = plt.subplots(figsize=(6, 8))
    ax.imshow(shaded, cmap="Blues", aspect="auto")
    ax.set_xticks([0, 1])
    ax.set_xticklabels([label1, label2], rotation=20)
    ax.set_yticks(list(range(len(labels))))
    ax.set_yticklabels(labels)
    for i in range(len(labels)):
        ax.text(0, i, grid[i][0], ha="center", va="center")
        ax.text(1, i, grid[i][1], ha="center", va="center")
    ax.set_title("Comparison Heatmap")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/download_compare")
def download_compare():

    id1 = request.args.get("game1")
    id2 = request.args.get("game2")

    stats1 = get_stats(id1)
    stats2 = get_stats(id2)

    label1 = stats1[0]["team1"] + " vs " + stats1[0]["team2"]
    label2 = stats2[0]["team1"] + " vs " + stats2[0]["team2"]

    output = "Stat," + label1 + "," + label2 + "\n"
    for name in COMPARE_STATS:
        t1 = game_stat_total(stats1, name)
        t2 = game_stat_total(stats2, name)
        if t1 is not None and t2 is not None:
            output = output + name + "," + str(t1) + "," + str(t2) + "\n"

    return Response(output, mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=game_comparison.csv"})

@app.route("/score_histogram")
def score_histogram():

    game_date = request.args.get("game_date")
    api_date = game_date.replace("-", "")
    filename = "data/games_" + api_date + ".csv"

    with open(filename, "r") as f:
        all_games = list(csv.DictReader(f))

    scores = []
    for game in all_games:
        scores.append(int(game["score1"]))
        scores.append(int(game["score2"]))

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(scores, bins=8, color="#013369", edgecolor="white")
    ax.set_xlabel("Points Scored")
    ax.set_ylabel("Number of Teams")
    ax.set_title("Score Distribution")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/compare_line")
def compare_line():

    label1, label2, labels, totals1, totals2 = get_compare_data(request.args.get("game1"), request.args.get("game2"))

    positions = list(range(len(labels)))

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(positions, totals1, marker="o", color="#013369", label=label1)
    ax.plot(positions, totals2, marker="o", color="#d50a0a", label=label2)
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_title("Game Comparison (line)")
    ax.legend()
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/compare_pie")
def compare_pie():

    label1, label2, labels, totals1, totals2 = get_compare_data(request.args.get("game1"), request.args.get("game2"))

    yards1 = 0
    yards2 = 0
    for i in range(len(labels)):
        if labels[i] == "Total Yards":
            yards1 = totals1[i]
            yards2 = totals2[i]

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie([yards1, yards2], labels=[label1, label2], colors=["#013369", "#d50a0a"], autopct="%1.1f%%")
    ax.set_title("Total Yards Share")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")

@app.route("/compare_scatter")
def compare_scatter():

    label1, label2, labels, totals1, totals2 = get_compare_data(request.args.get("game1"), request.args.get("game2"))

    biggest = 0
    for v in totals1 + totals2:
        if v > biggest:
            biggest = v

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.scatter(totals1, totals2, color="#013369")
    ax.plot([0, biggest], [0, biggest], color="#d50a0a")
    ax.set_xlabel(label1)
    ax.set_ylabel(label2)
    ax.set_title("Stat-by-Stat Scatter")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)

    return Response(buf.getvalue(), mimetype="image/png")