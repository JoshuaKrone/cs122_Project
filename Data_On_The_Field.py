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

    api_date = game_date.replace("-", "")
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=" + api_date
    data = requests.get(url).json()

    games_list = []
    for event in data["events"]:
        competitors = event["competitions"][0]["competitors"]
        team1 = competitors[0]
        team2 = competitors[1]
        game = {
            "team1": team1["team"]["displayName"],
            "score1": team1["score"],
            "team2": team2["team"]["displayName"],
            "score2": team2["score"]
        }
        games_list.append(game)

    #Send selected date to the games template
    return render_template("games.html", game_date = game_date, games = games_list)

@app.route("/games_stats")
def games_stats():
    pass