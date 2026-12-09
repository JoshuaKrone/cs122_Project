# Title: Data On The Field
# Authors: 
Joshua Krone,
Pranjal Adhikari

# Project Description 
In this project we are going to collect data of all tracked NFL games. We will then allow the score of all games to be seen based on the date inputted by the user. This will allow the user to go into any game they want that day and see the stats of that game. This includes player stats and team stats. This will create a NFL stat archieve which can be useful for football fans and fantasy football fans.
# Project Outline 
1. Interface plan: For the interface we will have an interactable input area where you can type in a valid date. This will then open the list of games that day. The games will be clickable which will take you further into that game and show the stats
2. Data Collection and Storage Plan: We will utilize the API of ESPN Scoreboard ('/sports/football/nfl/scoreboard?dates=YYYYMMDD') which is public and free and store them in a CSV, we will be getting the statistics of the game including the score, fouls and more.
3. Data Analysis and Visualization Plan: For data analysis all of the game scores will be shown based on the date. When a certain game is clicked it will list the team stats and a list of the player stats. We plan on using graphs to showcase some of the stats so they can be compared to the other team or other players

# No API key required
This project uses ESPN's public, free endpoints, so there is no API key or secret to configure. A set of pre-fetched CSVs is already committed in the `data/` folder, so the app has real game data on a fresh clone even without an internet connection. On any date not already cached, the app fetches it live from ESPN and saves a new CSV to `data/`.

# Setup

Clone the repository first:

```bash
git clone https://github.com/JoshuaKrone/cs122_Project.git
cd cs122_Project
```

Then set up an environment using either conda or a virtual environment.

### Option A — Conda

```bash
conda env create -f environment.yml
conda activate data-on-the-field
```

### Option B — Python virtual environment (venv)

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

# How To Run
1. Start the application:
```
flask --app Data_On_The_Field run
```
2. Open your browser and go to:
```
http://127.0.0.1:5000
```
3. Enter a date and click Search Games to see the NFL games for that day!

### Recommended dates to try (already cached)
- **2026-11-15** — a full 12-game slate with detailed stats cached for several games.
- **2026-11-29** — a 10-game slate with cached stats.
- **2024-09-08** — opening-week Sunday from the 2024 season.
