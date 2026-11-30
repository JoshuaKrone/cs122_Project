# import the Flask class from the flask module
from flask import Flask

# import the render_template function
from flask import render_template

#Allows to request information from websites
from flask import request

import requests

# create a Flask object called app
app = Flask(__name__)

# define a route to the home page
# create a template_display function
@app.route("/")
@app.route("/home")
def Data_On_The_Field():
    # render the cs122.html script
    return render_template("Data_On_The_Field.html")

@app.route("/games")
def games():

    #Retrieve date put in by User
    game_date = request.args.get("game_date")
    team_filter = request.args.get("team")

    api_date = game_date.replace("-", "")
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=" + api_date
    data = requests.get(url).json()

    games_list = []
    teams = []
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
        teams.append(game["team1"])
        teams.append(game["team2"])
        if team_filter and team_filter != game["team1"] and team_filter != game["team2"]:
            continue
        games_list.append(game)

    teams = sorted(set(teams))

    #Send selected date to the games template
    return render_template("games.html", game_date = game_date, games = games_list, teams = teams, team_filter = team_filter)

@app.route("/games_stats")
def games_stats():

    game_id = request.args.get("game_id")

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
            "value2": team2_stats[i]["displayValue"]
        }
        stats.append(row)

    return render_template("games_stats.html", team1 = team1, team2 = team2, stats = stats)