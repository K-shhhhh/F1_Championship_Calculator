import requests
import pandas as pd
import traceback
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# constants
RACE_POINTS = { 1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1 }
SPRINT_POINTS = { 1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2, 8: 1 }

# helpers
def get_points_str(pos, is_sprint=False):
    pts = SPRINT_POINTS.get(pos, 0) if is_sprint else RACE_POINTS.get(pos, 0)
    if pos == 0 or pos > (8 if is_sprint else 10): return f"DNF ({pts})"
    prefix = "Sprint P" if is_sprint else "P"
    return f"{prefix}{pos} ({pts})"

def get_total_max_points(events):
    points = 0
    for event in events:
        points += RACE_POINTS.get(1, 0)
        if event['has_sprint']:
            points += SPRINT_POINTS.get(1, 0)
    return points

def find_best_losing_pos(available_pos, avg_buffer, is_sprint=False):
    points_dict = SPRINT_POINTS if is_sprint else RACE_POINTS
    for pos in available_pos:
        pts = points_dict.get(pos, 0)
        if pts <= avg_buffer:
            available_pos.remove(pos)
            return pos, available_pos
    pos = available_pos.pop(-1)
    return pos, available_pos

# logic for drivers and tie breakers
def analyze_drivers(contenders, events, fav_driver_name):
    # sort all contenders by points (DESC)
    contenders.sort(key=lambda d: d['points'], reverse=True)
    
    fav_driver = next((d for d in contenders if d['name'] == fav_driver_name), None)
    if not fav_driver: return None, ["Driver eliminated."], []

    # leaderboard
    leaderboard = []
    for i, d in enumerate(contenders):
        leaderboard.append({
            "rank": i + 1, "name": d['name'], "points": d['points'], "is_user": (d['name'] == fav_driver_name)
        })

    # filter challengers
    user_rank = next(item['rank'] for item in leaderboard if item['is_user'])
    raw_challengers = [d for d in contenders if d['name'] != fav_driver_name]
    
    if user_rank == 1:
        # If leading, defend against top 5 closest
        challengers = raw_challengers[:5]
    else:
        challengers = [d for d in raw_challengers if d['points'] >= fav_driver['points']]

    # simulation
    table_columns = [e['name'] + (" (GP+Sprint)" if e['has_sprint'] else "") for e in events]
    
    # max score for selected driver
    fav_driver_max_score = fav_driver['points'] + get_total_max_points(events)
    
    # track the allowance for every challenger
    challenger_allowances = {}
    for d in challengers:
        # Allowance = (User's Max Score) - (Rival's Current Score) - 1 point (to ensure we beat them)
        challenger_allowances[d['name']] = (fav_driver_max_score - d['points']) - 1

    event_results_map = {driver['name']: [] for driver in [fav_driver] + challengers}
    challenger_worst_gp_pos = {driver['name']: 0 for driver in challengers}
    
    perfect_run_data = []

    for event in events:
        available_gp_pos = list(range(2, 21))
        available_sprint_pos = list(range(2, 21))
        
        # for fav driver to win
        win_str = f"{get_points_str(1)} + {get_points_str(1, True)}" if event['has_sprint'] else get_points_str(1)
        event_results_map[fav_driver_name].append(win_str)
        
        # for rivals to win
        for driver in challengers:
            d_name = driver['name']
            
            # grandprix logic
            assigned_gp_pos = 0 # default to DNF 
            
            # best available position that fits the allowance
            for p in available_gp_pos:
                p_pts = RACE_POINTS.get(p, 0)
                if p_pts <= challenger_allowances[d_name]:
                    assigned_gp_pos = p
                    break
            
            # subtract points from allowance
            pts_scored = RACE_POINTS.get(assigned_gp_pos, 0)
            challenger_allowances[d_name] -= pts_scored
            
            # Update available spots
            if assigned_gp_pos in available_gp_pos:
                available_gp_pos.remove(assigned_gp_pos)
            
            # Track worst pos for analysis
            if assigned_gp_pos > challenger_worst_gp_pos[d_name] or (assigned_gp_pos == 0 and challenger_worst_gp_pos[d_name] != 0): 
                if assigned_gp_pos == 0: challenger_worst_gp_pos[d_name] = 99 # Mark DNF as worst
                elif assigned_gp_pos > challenger_worst_gp_pos[d_name]: challenger_worst_gp_pos[d_name] = assigned_gp_pos
            
            gp_str = get_points_str(assigned_gp_pos)

            # sprint logic
            sprint_str = ""
            if event['has_sprint']:
                assigned_sp_pos = 0
                for p in available_sprint_pos:
                    p_pts = SPRINT_POINTS.get(p, 0)
                    if p_pts <= challenger_allowances[d_name]:
                        assigned_sp_pos = p
                        break
                
                sp_pts_scored = SPRINT_POINTS.get(assigned_sp_pos, 0)
                challenger_allowances[d_name] -= sp_pts_scored
                
                if assigned_sp_pos in available_sprint_pos:
                    available_sprint_pos.remove(assigned_sp_pos)
                
                sprint_str = f" + {get_points_str(assigned_sp_pos, True)}"

            event_results_map[d_name].append(f"{gp_str}{sprint_str}")

    # dataframe
    active_drivers = [fav_driver] + challengers
    for driver in active_drivers:
        row = {'Driver': driver['name']}
        score = driver['points']
        for i, res in enumerate(event_results_map[driver['name']]):
            row[table_columns[i]] = res
            for part in res.split('+'):
                if 'DNF' in part: continue
                p_idx = part.find('P')
                if p_idx != -1:
                    p_num = int(part[p_idx+1:].split()[0])
                    score += SPRINT_POINTS.get(p_num, 0) if 'Sprint' in part else RACE_POINTS.get(p_num, 0)
        row['Projected Score'] = score
        perfect_run_data.append(row)

    df = pd.DataFrame(perfect_run_data).set_index('Driver')
    
    # analysis text
    analysis = [f"To win, {fav_driver_name} must win all remaining races."]
    
    for driver in challengers:
        worst = challenger_worst_gp_pos[driver['name']]
        if worst == 99 or worst == 0:
             analysis.append(f"- {driver['name']} must have at least one DNF (or score 0 points).")
        else:
            analysis.append(f"- {driver['name']} must finish P{worst} or worse in at least one race.")

    return df.sort_values(by='Projected Score', ascending=False).to_html(), analysis, leaderboard

# logic for constructors
def analyze_constructors(user_team, events, constructor_points):
    sorted_teams = sorted(constructor_points.items(), key=lambda x: x[1], reverse=True)
    leaderboard = []
    for i, (name, pts) in enumerate(sorted_teams):
        if i < 10:
            leaderboard.append({"rank": i + 1, "name": name, "points": pts, "is_user": (name == user_team)})

    top_teams_dict = dict(sorted_teams[:5])
    if user_team not in top_teams_dict:
        top_teams_dict[user_team] = constructor_points.get(user_team, 0)
        
    team_results = {t: pts for t, pts in top_teams_dict.items()}
    
    for event in events:
        for team in team_results:
            if team == user_team:
                team_results[team] += 43
                if event['has_sprint']: team_results[team] += 15
            else:
                team_results[team] += 27
                if event['has_sprint']: team_results[team] += 11

    rows = []
    for team, end_score in team_results.items():
        start_score = top_teams_dict[team]
        rows.append({
            "Team": team,
            "Current Points": start_score,
            "Projected (Perfect 1-2)": end_score
        })
        
    df = pd.DataFrame(rows).sort_values(by="Projected (Perfect 1-2)", ascending=False)
    leader = df.iloc[0]['Team']
    analysis = []
    if leader == user_team:
        analysis.append(f"YES! If {user_team} finishes 1-2 every race, they win!")
    else:
        analysis.append(f"Even with a perfect record, {user_team} finishes behind {leader}.")
        
    return df.to_html(index=False), analysis, leaderboard

# routes

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/options")
def get_options():
    year = request.args.get("year")
    type_ = request.args.get("type") 
    if not year or not type_: return jsonify([])
    try:
        if type_ == 'driver':
            url = f"https://api.jolpi.ca/ergast/f1/{year}/drivers.json"
            data = requests.get(url).json()
            items = [d['givenName'] + " " + d['familyName'] for d in data['MRData']['DriverTable']['Drivers']]
        else:
            url = f"https://api.jolpi.ca/ergast/f1/{year}/constructors.json"
            data = requests.get(url).json()
            items = [c['name'] for c in data['MRData']['ConstructorTable']['Constructors']]
        return jsonify(items)
    except:
        return jsonify([])

@app.route("/calculate", methods=["POST"])
def calculate():
    year = request.form.get("year")
    round_num = request.form.get("round_num")
    calc_type = request.form.get("calc_type") 
    selection_name = request.form.get("selection_name")

    try:
        user_round = int(round_num)
        schedule = requests.get(f"https://api.jolpi.ca/ergast/f1/{year}.json").json()
        races = schedule['MRData']['RaceTable']['Races']
        remaining_events = []
        sprint_count = 0
        for r in races:
            if int(r['round']) > user_round:
                has_sprint = 'Sprint' in r
                if has_sprint: sprint_count += 1
                remaining_events.append({'name': r['raceName'], 'has_sprint': has_sprint})
                
        races_left = len(remaining_events)
        max_points = get_total_max_points(remaining_events)

        if calc_type == 'driver':
            standings = requests.get(f"https://api.jolpi.ca/ergast/f1/{year}/{round_num}/driverStandings.json").json()
            driver_list = standings['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
            leader_points = float(driver_list[0]['points'])
            contenders = []
            for d in driver_list:
                pts = float(d['points'])
                name = d['Driver']['givenName'] + " " + d['Driver']['familyName']
                if pts + max_points >= leader_points:
                    contenders.append({'name': name, 'points': pts})
            
            table, analysis, leaderboard = analyze_drivers(contenders, remaining_events, selection_name)
            
            return render_template("results.html",
                                   mode='driver', year=year, round_num=round_num, subject=selection_name,
                                   table=table, analysis=analysis, leaderboard=leaderboard,
                                   races_left=races_left, sprint_count=sprint_count, max_points=max_points)

        elif calc_type == 'constructor':
            standings = requests.get(f"https://api.jolpi.ca/ergast/f1/{year}/{round_num}/constructorStandings.json").json()
            c_list = standings['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
            constructor_points = {c['Constructor']['name']: float(c['points']) for c in c_list}
            
            table, analysis, leaderboard = analyze_constructors(selection_name, remaining_events, constructor_points)
            
            max_const_points = 0
            for e in remaining_events:
                max_const_points += 43
                if e['has_sprint']: max_const_points += 15
            
            return render_template("results.html",
                                   mode='constructor', year=year, round_num=round_num, subject=selection_name,
                                   table=table, analysis=analysis, leaderboard=leaderboard,
                                   races_left=races_left, sprint_count=sprint_count, max_points=max_const_points)

    except Exception:
        traceback.print_exc()
        return render_template("results.html", error="Error calculating. Check inputs.")

if __name__ == "__main__":
    app.run(debug=True)