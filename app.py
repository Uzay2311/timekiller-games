from flask import Flask, render_template, session, redirect, url_for, request, jsonify
import random

app = Flask(__name__)
app.secret_key = 'sportpulse_2026_secret'

# ── Data ──────────────────────────────────────────────────────────────────────

LIVE_GAMES = [
    {'id':1,'sport':'NFL','home':'Kansas City Chiefs','home_abbr':'KC','away':'Buffalo Bills','away_abbr':'BUF','home_score':24,'away_score':17,'period':'Q3','clock':'4:22','win_prob':72,'stadium':'Arrowhead Stadium','hot':True},
    {'id':2,'sport':'NBA','home':'Boston Celtics','home_abbr':'BOS','away':'Golden State Warriors','away_abbr':'GSW','home_score':87,'away_score':91,'period':'Q4','clock':'2:15','win_prob':31,'stadium':'TD Garden','hot':False},
    {'id':3,'sport':'MLB','home':'New York Yankees','home_abbr':'NYY','away':'Los Angeles Dodgers','away_abbr':'LAD','home_score':3,'away_score':5,'period':'7th','clock':'Bot','win_prob':28,'stadium':'Yankee Stadium','hot':False},
    {'id':4,'sport':'Soccer','home':'Manchester City','home_abbr':'MCI','away':'Real Madrid','away_abbr':'RMA','home_score':2,'away_score':2,'period':"78'",'clock':'','win_prob':35,'stadium':'Etihad Stadium','hot':True},
    {'id':5,'sport':'NHL','home':'Colorado Avalanche','home_abbr':'COL','away':'Tampa Bay Lightning','away_abbr':'TBL','home_score':2,'away_score':1,'period':'3rd','clock':'11:30','win_prob':61,'stadium':'Ball Arena','hot':False},
]

UPCOMING_GAMES = [
    {'sport':'NFL','home':'Dallas Cowboys','home_abbr':'DAL','away':'Philadelphia Eagles','away_abbr':'PHI','time':'Today 4:25 PM ET'},
    {'sport':'NBA','home':'Los Angeles Lakers','home_abbr':'LAL','away':'Miami Heat','away_abbr':'MIA','time':'Today 7:30 PM ET'},
    {'sport':'Soccer','home':'Arsenal','home_abbr':'ARS','away':'Barcelona','away_abbr':'BAR','time':'Tomorrow 3:00 PM ET'},
    {'sport':'MLB','home':'Houston Astros','home_abbr':'HOU','away':'Atlanta Braves','away_abbr':'ATL','time':'Tomorrow 7:05 PM ET'},
    {'sport':'NHL','home':'Edmonton Oilers','home_abbr':'EDM','away':'Vegas Golden Knights','away_abbr':'VGK','time':'Tomorrow 9:00 PM ET'},
    {'sport':'NBA','home':'Denver Nuggets','home_abbr':'DEN','away':'Oklahoma City Thunder','away_abbr':'OKC','time':'Thu 8:00 PM ET'},
]

NEWS = [
    {'id':1,'title':'Mahomes throws 4 TDs in stunning fourth-quarter comeback','summary':'Patrick Mahomes orchestrated a 21-point rally in the final 8 minutes to defeat Buffalo 31-28 in what experts are calling the game of the decade.','sport':'NFL','time':'2h ago','breaking':True,'trending':True,'img_color':'#1e3a5f'},
    {'id':2,'title':'LeBron James becomes first player to reach 45,000 career points','summary':'The King rewrote history once again, surpassing yet another milestone that experts said would never be reached.','sport':'NBA','time':'4h ago','breaking':False,'trending':True,'img_color':'#1e2a3f'},
    {'id':3,'title':'Champions League Final confirmed: Real Madrid vs Bayern Munich','summary':'The stage is set for an epic final showdown as both European giants book their spots in the biggest game in club football.','sport':'Soccer','time':'6h ago','breaking':False,'trending':False,'img_color':'#1a2e1a'},
    {'id':4,'title':'Shohei Ohtani homers in 8 straight games, shatters MLB record','summary':'The two-way superstar continues his historic 2026 season with an unprecedented hitting streak that has the sports world in disbelief.','sport':'MLB','time':'8h ago','breaking':False,'trending':True,'img_color':'#3f1a1a'},
    {'id':5,'title':'McDavid wins 4th Hart Trophy in most dominant MVP season ever','summary':'Connor McDavid cements his legacy as the greatest player of his generation with another historic individual performance.','sport':'NHL','time':'1d ago','breaking':False,'trending':False,'img_color':'#1a1a3f'},
    {'id':6,'title':'NBA Draft 2026: Full first-round predictions and sleeper picks','summary':'Our analysts break down every pick in the upcoming draft class and identify the five prospects most likely to surprise on Day 1.','sport':'NBA','time':'1d ago','breaking':False,'trending':False,'img_color':'#2a1a3f'},
]

STANDINGS = {
    'NFL': [
        {'rank':1,'team':'Kansas City Chiefs','abbr':'KC','w':13,'l':4,'pct':'.765','streak':'W5','pts_for':428,'pts_against':312},
        {'rank':2,'team':'Buffalo Bills','abbr':'BUF','w':12,'l':5,'pct':'.706','streak':'L1','pts_for':401,'pts_against':298},
        {'rank':3,'team':'Baltimore Ravens','abbr':'BAL','w':12,'l':5,'pct':'.706','streak':'W3','pts_for':396,'pts_against':287},
        {'rank':4,'team':'Dallas Cowboys','abbr':'DAL','w':11,'l':6,'pct':'.647','streak':'W2','pts_for':372,'pts_against':310},
        {'rank':5,'team':'Philadelphia Eagles','abbr':'PHI','w':10,'l':7,'pct':'.588','streak':'W1','pts_for':358,'pts_against':321},
        {'rank':6,'team':'San Francisco 49ers','abbr':'SF','w':10,'l':7,'pct':'.588','streak':'L2','pts_for':344,'pts_against':318},
    ],
    'NBA': [
        {'rank':1,'team':'Boston Celtics','abbr':'BOS','w':54,'l':15,'pct':'.783','streak':'W8','pts_for':118.4,'pts_against':104.2},
        {'rank':2,'team':'Oklahoma City Thunder','abbr':'OKC','w':52,'l':17,'pct':'.754','streak':'W4','pts_for':116.8,'pts_against':105.1},
        {'rank':3,'team':'Denver Nuggets','abbr':'DEN','w':48,'l':21,'pct':'.696','streak':'W2','pts_for':114.2,'pts_against':108.3},
        {'rank':4,'team':'Golden State Warriors','abbr':'GSW','w':45,'l':24,'pct':'.652','streak':'L1','pts_for':112.7,'pts_against':109.4},
        {'rank':5,'team':'Milwaukee Bucks','abbr':'MIL','w':43,'l':26,'pct':'.623','streak':'W1','pts_for':111.9,'pts_against':110.2},
        {'rank':6,'team':'Los Angeles Lakers','abbr':'LAL','w':40,'l':29,'pct':'.580','streak':'W3','pts_for':110.4,'pts_against':111.8},
    ],
    'EPL': [
        {'rank':1,'team':'Manchester City','abbr':'MCI','w':22,'l':3,'pct':'69','streak':'W4','pts_for':72,'pts_against':28},
        {'rank':2,'team':'Arsenal','abbr':'ARS','w':21,'l':4,'pct':'66','streak':'W7','pts_for':68,'pts_against':22},
        {'rank':3,'team':'Liverpool','abbr':'LIV','w':19,'l':6,'pct':'60','streak':'W2','pts_for':61,'pts_against':31},
        {'rank':4,'team':'Chelsea','abbr':'CHE','w':16,'l':8,'pct':'51','streak':'L1','pts_for':54,'pts_against':39},
        {'rank':5,'team':'Manchester United','abbr':'MUN','w':14,'l':10,'pct':'46','streak':'W1','pts_for':48,'pts_against':44},
    ],
}

PLAYERS = [
    {'id':1,'name':'Patrick Mahomes','team':'Kansas City Chiefs','pos':'QB','sport':'NFL','num':15,'stats':{'Pass Yds':'4,847','TDs':38,'INTs':10,'Rating':105.3},'trending':True,'odds':'+180','streak':'3 straight 300+ yd games'},
    {'id':2,'name':'LeBron James','team':'Los Angeles Lakers','pos':'SF','sport':'NBA','num':23,'stats':{'PPG':25.8,'RPG':7.4,'APG':8.2,'FG%':'.512'},'trending':True,'odds':'+2200','streak':'5 straight 25+ pt games'},
    {'id':3,'name':'Shohei Ohtani','team':'Los Angeles Dodgers','pos':'DH/SP','sport':'MLB','num':17,'stats':{'AVG':'.315','HRs':44,'RBIs':115,'ERA':'2.34'},'trending':True,'odds':'-300','streak':'8 straight games with HR'},
    {'id':4,'name':'Connor McDavid','team':'Edmonton Oilers','pos':'C','sport':'NHL','num':97,'stats':{'Goals':52,'Assists':89,'Points':141,'+/-':'+38'},'trending':False,'odds':'-500','streak':'Hart Trophy winner'},
    {'id':5,'name':'Erling Haaland','team':'Manchester City','pos':'ST','sport':'Soccer','num':9,'stats':{'Goals':36,'Assists':8,'Shots':142,'xG':'31.4'},'trending':True,'odds':'-200','streak':'Scored in 7 straight EPL'},
    {'id':6,'name':'Ja Morant','team':'Memphis Grizzlies','pos':'PG','sport':'NBA','num':12,'stats':{'PPG':27.1,'RPG':5.6,'APG':8.9,'FG%':'.478'},'trending':True,'odds':'+900','streak':'Back-to-back 40pt games'},
]

PREDICTIONS = [
    {'game':'Cowboys vs Eagles','sport':'NFL','winner':'Dallas Cowboys','confidence':68,'score':'27-21','factor':'Cowboys 6-2 all-time at home vs PHI','time':'Today 4:25 PM'},
    {'game':'Lakers vs Heat','sport':'NBA','winner':'Los Angeles Lakers','confidence':72,'score':'112-104','factor':'LeBron averaging 31 PPG in last 5 games','time':'Today 7:30 PM'},
    {'game':'Arsenal vs Barcelona','sport':'Soccer','winner':'Arsenal','confidence':55,'score':'2-1','factor':'Arsenal unbeaten at home in 23 matches','time':'Tomorrow 3:00 PM'},
    {'game':'Astros vs Braves','sport':'MLB','winner':'Atlanta Braves','confidence':61,'score':'5-3','factor':'Braves bullpen ERA 2.1 over last 10 games','time':'Tomorrow 7:05 PM'},
]

FANTASY = [
    {'player':'Patrick Mahomes','sport':'NFL','action':'MUST START','reason':'Facing league-worst secondary. Projected 30+ pts.','color':'#10b981'},
    {'player':'Shohei Ohtani','sport':'MLB','action':'MUST START','reason':'On 8-game HR streak. Pitching matchup is elite.','color':'#10b981'},
    {'player':'LeBron James','sport':'NBA','action':'START','reason':'Heat allow most pts to SF. Floor of 25 pts likely.','color':'#3b82f6'},
    {'player':'Erling Haaland','sport':'Soccer','action':'START','reason':'Facing a side he has 4 goals against in 3 games.','color':'#3b82f6'},
    {'player':'Josh Allen','sport':'NFL','action':'SIT','reason':'35mph wind forecast. Pass volume will be limited.','color':'#ef4444'},
]

INJURIES = [
    {'player':'Lamar Jackson','team':'Baltimore Ravens','sport':'NFL','status':'Questionable','injury':'Knee','game':'vs Browns'},
    {'player':'Stephen Curry','team':'Golden State Warriors','sport':'NBA','status':'Day-to-Day','injury':'Ankle','game':'vs Celtics'},
    {'player':'Aaron Judge','team':'New York Yankees','sport':'MLB','status':'IL-10','injury':'Hamstring','game':'Multiple'},
    {'player':'Kylian Mbappé','team':'Real Madrid','sport':'Soccer','status':'Probable','injury':'Thigh','game':'vs Man City'},
    {'player':'Nathan MacKinnon','team':'Colorado Avalanche','sport':'NHL','status':'Game-Time','injury':'Upper Body','game':'vs Lightning'},
]

RECORDS = [
    {'sport':'Athletics','record':'100m World Record','holder':'Usain Bolt','value':'9.58s','year':2009,'flag':'🇯🇲'},
    {'sport':'NFL','record':'Most Career TDs Passing','holder':'Tom Brady','value':'649','year':2022,'flag':'🏈'},
    {'sport':'NBA','record':'Most Career Points','holder':'LeBron James','value':'45,008','year':2026,'flag':'🏀'},
    {'sport':'Tennis','record':'Grand Slams (Men)','holder':'Novak Djokovic','value':'24','year':2023,'flag':'🎾'},
    {'sport':'Soccer','record':'Most International Goals','holder':'Cristiano Ronaldo','value':'133','year':2024,'flag':'⚽'},
    {'sport':'MLB','record':'Most Career Home Runs','holder':'Barry Bonds','value':'762','year':2007,'flag':'⚾'},
    {'sport':'NHL','record':'Most Career Points','holder':'Wayne Gretzky','value':'2,857','year':1999,'flag':'🏒'},
    {'sport':'Swimming','record':'100m Freestyle','holder':'César Cielo','value':'46.91s','year':2009,'flag':'🏊'},
]

FACTS = [
    "Michael Jordan was cut from his high school varsity basketball team as a sophomore.",
    "Wayne Gretzky scored more assists than any other player scored total points in NHL history.",
    "The average NFL career lasts only 3.3 years.",
    "Roger Federer lost his first 3 French Open finals before finally winning in 2009.",
    "Usain Bolt's top speed during his 9.58s world record was 27.8 mph (44.72 km/h).",
    "Babe Ruth wore a cabbage leaf under his cap to stay cool, changing it every two innings.",
    "Michael Phelps has won more Olympic gold medals (23) than most countries have ever won.",
    "The longest tennis match in history lasted 11 hours, 5 minutes at Wimbledon 2010.",
    "Muhammad Ali's punches were estimated at 1,000 pounds of force.",
    "Pelé scored 1,281 goals in 1,363 appearances across his career.",
]

MERCH = [
    {'team':'Kansas City Chiefs','item':'Official Jersey','price':'$149.99','sport':'NFL','color':'#e31837'},
    {'team':'Boston Celtics','item':'City Edition Hat','price':'$34.99','sport':'NBA','color':'#007a33'},
    {'team':'Manchester City','item':'Home Kit 2026','price':'$89.99','sport':'Soccer','color':'#6cabdd'},
    {'team':'New York Yankees','item':'Classic Cap','price':'$39.99','sport':'MLB','color':'#003087'},
    {'team':'Colorado Avalanche','item':'Home Jersey','price':'$129.99','sport':'NHL','color':'#6f263d'},
]

users_db = {}

@app.route('/')
def index():
    return render_template('index.html',
        live=LIVE_GAMES, upcoming=UPCOMING_GAMES, news=NEWS[:4],
        players=PLAYERS, predictions=PREDICTIONS[:3], fantasy=FANTASY[:3],
        injuries=INJURIES, fact=random.choice(FACTS), facts=FACTS,
        standings_nfl=STANDINGS['NFL'][:5], standings_nba=STANDINGS['NBA'][:5],
        merch=MERCH[:3], user=session.get('user')
    )

@app.route('/scores')
def scores():
    return render_template('scores.html', live=LIVE_GAMES, upcoming=UPCOMING_GAMES, user=session.get('user'))

@app.route('/standings')
def standings():
    return render_template('standings.html', standings=STANDINGS, user=session.get('user'))

@app.route('/news')
def news():
    sport = request.args.get('sport', 'all')
    filtered = [n for n in NEWS if sport == 'all' or n['sport'] == sport]
    return render_template('news.html', news=filtered, sport=sport, user=session.get('user'))

@app.route('/predictions')
def predictions():
    return render_template('predictions.html', predictions=PREDICTIONS, fantasy=FANTASY, user=session.get('user'))

@app.route('/history')
def history():
    return render_template('history.html', records=RECORDS, facts=FACTS, user=session.get('user'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        if u in users_db and users_db[u] == p:
            session['user'] = u
            return redirect(url_for('index'))
        return render_template('auth.html', mode='login', error='Invalid username or password.', user=None)
    return render_template('auth.html', mode='login', error=None, user=None)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        if not u or not p:
            return render_template('auth.html', mode='register', error='All fields required.', user=None)
        if u in users_db:
            return render_template('auth.html', mode='register', error='Username taken.', user=None)
        users_db[u] = p
        session['user'] = u
        return redirect(url_for('index'))
    return render_template('auth.html', mode='register', error=None, user=None)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/api/scores')
def api_scores():
    live = []
    for g in LIVE_GAMES:
        game = dict(g)
        if g['sport'] == 'NBA' and random.random() < 0.4:
            game['home_score'] = g['home_score'] + random.randint(0,2)
            game['away_score'] = g['away_score'] + random.randint(0,2)
        elif g['sport'] == 'NFL' and random.random() < 0.08:
            game['home_score'] = g['home_score'] + random.choice([0,3,6,7])
        live.append(game)
    return jsonify(live)

@app.route('/api/search')
def api_search():
    q = request.args.get('q','').lower().strip()
    if not q or len(q) < 2:
        return jsonify([])
    results = []
    for p in PLAYERS:
        if q in p['name'].lower() or q in p['team'].lower():
            results.append({'type':'player','name':p['name'],'sub':p['team'],'sport':p['sport']})
    seen = set()
    for g in LIVE_GAMES + UPCOMING_GAMES:
        for t in [g['home'], g['away']]:
            if q in t.lower() and t not in seen:
                results.append({'type':'team','name':t,'sub':g['sport'],'sport':g['sport']})
                seen.add(t)
    return jsonify(results[:8])

if __name__ == '__main__':
    app.run(debug=True)
