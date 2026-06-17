from flask import Flask, render_template, session, redirect, url_for, request, jsonify
import random, traceback, logging

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = 'studyquest_2026_xk9'

# ── Questions ─────────────────────────────────────────────────────────────────
QUESTIONS = {
    'Math': {
        'Grade 3': {
            'Addition & Subtraction': [
                {'q':'What is 47 + 36?','a':'83','choices':['73','83','80','93'],'xp':10},
                {'q':'What is 85 - 29?','a':'56','choices':['54','56','66','46'],'xp':10},
                {'q':'What is 124 + 78?','a':'202','choices':['192','202','212','200'],'xp':12},
                {'q':'What is 200 - 63?','a':'137','choices':['127','143','137','147'],'xp':12},
                {'q':'Sam has 45 apples and gives away 18. How many remain?','a':'27','choices':['27','23','37','33'],'xp':15},
            ],
            'Multiplication': [
                {'q':'What is 7 × 8?','a':'56','choices':['48','54','56','63'],'xp':10},
                {'q':'What is 9 × 6?','a':'54','choices':['45','54','63','48'],'xp':10},
                {'q':'What is 12 × 4?','a':'48','choices':['44','46','48','52'],'xp':12},
                {'q':'What is 11 × 11?','a':'121','choices':['111','121','131','122'],'xp':15},
                {'q':'A box has 8 rows of 7 chocolates. How many total?','a':'56','choices':['54','56','48','64'],'xp':15},
            ],
            'Fractions': [
                {'q':'What fraction is 1 slice out of 4?','a':'1/4','choices':['1/2','1/3','1/4','1/5'],'xp':12},
                {'q':'Which is greater: 1/2 or 1/3?','a':'1/2','choices':['1/2','1/3','Equal','Cannot tell'],'xp':12},
                {'q':'What is 1/2 + 1/4?','a':'3/4','choices':['2/6','1/2','3/4','2/8'],'xp':15},
                {'q':'What is 3/4 - 1/4?','a':'1/2','choices':['1/4','1/2','2/4','3/8'],'xp':12},
                {'q':'Which fraction is equivalent to 2/4?','a':'1/2','choices':['1/4','1/3','1/2','3/4'],'xp':12},
            ],
        },
        'Grade 6': {
            'Algebra Basics': [
                {'q':'Solve for x: x + 12 = 25','a':'13','choices':['11','12','13','15'],'xp':15},
                {'q':'Solve for x: 3x = 27','a':'9','choices':['6','8','9','10'],'xp':15},
                {'q':'What is 2x + 5 when x = 4?','a':'13','choices':['11','12','13','18'],'xp':18},
                {'q':'Solve: x - 7 = 15','a':'22','choices':['8','22','21','18'],'xp':15},
                {'q':'If 5x - 3 = 22, what is x?','a':'5','choices':['4','5','6','7'],'xp':20},
            ],
            'Geometry': [
                {'q':'Area of a rectangle: length 8, width 5?','a':'40','choices':['26','35','40','45'],'xp':15},
                {'q':'Perimeter of a square with side 6?','a':'24','choices':['12','18','24','36'],'xp':15},
                {'q':'Area of a triangle: base 10, height 6?','a':'30','choices':['30','60','16','20'],'xp':18},
                {'q':'How many degrees in a right angle?','a':'90','choices':['45','60','90','180'],'xp':10},
                {'q':'Circumference with radius 7 (π≈22/7)?','a':'44','choices':['44','154','22','49'],'xp':20},
            ],
        },
        'Grade 9': {
            'Quadratics': [
                {'q':'Roots of x² - 5x + 6 = 0?','a':'2 and 3','choices':['1 and 6','2 and 3','-2 and -3','3 and 4'],'xp':25},
                {'q':'Discriminant of x² + 4x + 4?','a':'0','choices':['-16','0','16','32'],'xp':25},
                {'q':'Factor: x² + 7x + 12','a':'(x+3)(x+4)','choices':['(x+2)(x+6)','(x+3)(x+4)','(x+1)(x+12)','(x+6)(x+2)'],'xp':25},
                {'q':'Solve: x² = 49','a':'x = ±7','choices':['x = 7','x = ±7','x = 24.5','x = -7'],'xp':20},
                {'q':'Vertex form of y = x² + 6x + 9?','a':'y = (x+3)²','choices':['y = (x-3)²','y = (x+3)²','y = (x+6)²','y = (x+9)²'],'xp':25},
            ],
        },
    },
    'Science': {
        'Grade 3': {
            'Living Things': [
                {'q':'Which of these is a mammal?','a':'Dolphin','choices':['Shark','Dolphin','Salmon','Frog'],'xp':10},
                {'q':'What do plants use sunlight to produce?','a':'Food (glucose)','choices':['Water','Oxygen only','Food (glucose)','Minerals'],'xp':12},
                {'q':'Which plant part absorbs water?','a':'Roots','choices':['Leaves','Stem','Roots','Flowers'],'xp':10},
                {'q':'What is it called when plants make food from sunlight?','a':'Photosynthesis','choices':['Respiration','Photosynthesis','Digestion','Osmosis'],'xp':12},
                {'q':'A caterpillar becoming a butterfly is called?','a':'Metamorphosis','choices':['Evolution','Migration','Metamorphosis','Adaptation'],'xp':15},
            ],
            'Earth Science': [
                {'q':'Largest planet in our solar system?','a':'Jupiter','choices':['Saturn','Jupiter','Neptune','Uranus'],'xp':10},
                {'q':'What causes day and night?','a':'Earth rotating on its axis','choices':['Moon orbiting Earth','Earth rotating on its axis','Sun moving around Earth','Clouds'],'xp':12},
                {'q':'Outermost layer of Earth?','a':'Crust','choices':['Mantle','Core','Crust','Magma'],'xp':10},
                {'q':'How long does Earth take to orbit the Sun?','a':'365 days','choices':['24 hours','30 days','365 days','12 months exactly'],'xp':10},
                {'q':'What causes ocean tides?','a':'The Moon\'s gravity','choices':['The Sun\'s heat','The Moon\'s gravity','Earth\'s rotation','Wind'],'xp':15},
            ],
        },
        'Grade 6': {
            'Cell Biology': [
                {'q':'Control center of a cell?','a':'Nucleus','choices':['Mitochondria','Nucleus','Cell membrane','Cytoplasm'],'xp':15},
                {'q':'Which organelle produces energy?','a':'Mitochondria','choices':['Nucleus','Ribosome','Mitochondria','Vacuole'],'xp':15},
                {'q':'Basic unit of life?','a':'Cell','choices':['Atom','Molecule','Cell','Tissue'],'xp':10},
                {'q':'Plant cells have ___ but animal cells do not.','a':'Cell wall','choices':['Nucleus','Cell membrane','Cell wall','Mitochondria'],'xp':15},
                {'q':'Where is DNA stored?','a':'Nucleus','choices':['Ribosome','Nucleus','Golgi body','Lysosome'],'xp':18},
            ],
        },
        'Grade 9': {
            'Physics': [
                {'q':'Newton\'s First Law states that objects...','a':'Stay at rest or motion unless acted on','choices':['F=ma','Stay at rest or motion unless acted on','Every action has a reaction','Energy is conserved'],'xp':20},
                {'q':'Unit of force?','a':'Newton','choices':['Joule','Watt','Newton','Pascal'],'xp':15},
                {'q':'Speed of light?','a':'3 × 10⁸ m/s','choices':['3 × 10⁶ m/s','3 × 10⁸ m/s','3 × 10¹⁰ m/s','3 × 10⁴ m/s'],'xp':20},
                {'q':'Which law is F = ma?','a':'Newton\'s Second Law','choices':['Newton\'s First Law','Newton\'s Second Law','Newton\'s Third Law','Law of Gravity'],'xp':20},
                {'q':'What is the unit of electrical resistance?','a':'Ohm','choices':['Volt','Ampere','Ohm','Watt'],'xp':18},
            ],
        },
    },
    'English': {
        'Grade 3': {
            'Grammar': [
                {'q':'Which sentence is correct?','a':'She and I went to the store.','choices':['Me and her went.','She and I went to the store.','Her and me went.','I and she went.'],'xp':10},
                {'q':'What is a noun?','a':'A person, place, or thing','choices':['An action word','A describing word','A person, place, or thing','A connecting word'],'xp':10},
                {'q':'Which word is a verb?','a':'Jump','choices':['Happy','Jump','Blue','Quickly'],'xp':10},
                {'q':'Which is a complete sentence?','a':'The bird sang a song.','choices':['Running fast.','The bird sang a song.','Big blue sky.','Happy every day.'],'xp':12},
                {'q':'Which word is an adjective?','a':'Bright','choices':['Run','Bright','Slowly','They'],'xp':10},
            ],
            'Vocabulary': [
                {'q':'What does "ancient" mean?','a':'Very old','choices':['Very new','Very old','Very large','Very small'],'xp':10},
                {'q':'Antonym of "happy"?','a':'Sad','choices':['Joyful','Cheerful','Sad','Excited'],'xp':10},
                {'q':'Synonym of "big"?','a':'Large','choices':['Small','Tiny','Large','Little'],'xp':10},
                {'q':'What does "furious" mean?','a':'Very angry','choices':['Very happy','Very sad','Very angry','Very scared'],'xp':12},
                {'q':'Antonym of "ancient"?','a':'Modern','choices':['Old','Antique','Modern','Historic'],'xp':10},
            ],
        },
        'Grade 6': {
            'Literature': [
                {'q':'The main character of a story is called the?','a':'Protagonist','choices':['Antagonist','Narrator','Protagonist','Setting'],'xp':15},
                {'q':'"The wind whispered" is an example of?','a':'Personification','choices':['Simile','Metaphor','Personification','Alliteration'],'xp':18},
                {'q':'"As brave as a lion" is a?','a':'Simile','choices':['Metaphor','Simile','Personification','Hyperbole'],'xp':15},
                {'q':'The time and place of a story is the?','a':'Setting','choices':['Plot','Theme','Setting','Conflict'],'xp':12},
                {'q':'A struggle between two opposing forces is called?','a':'Conflict','choices':['Theme','Plot','Conflict','Climax'],'xp':15},
            ],
        },
    },
    'History': {
        'Grade 5': {
            'US History': [
                {'q':'First President of the United States?','a':'George Washington','choices':['Thomas Jefferson','George Washington','John Adams','Benjamin Franklin'],'xp':10},
                {'q':'Year of Declaration of Independence?','a':'1776','choices':['1765','1776','1783','1789'],'xp':10},
                {'q':'Which document ended slavery in the US?','a':'Emancipation Proclamation','choices':['Declaration of Independence','Bill of Rights','Emancipation Proclamation','Constitution'],'xp':15},
                {'q':'Which war was fought between Northern and Southern US states?','a':'Civil War','choices':['Revolutionary War','Civil War','War of 1812','WWI'],'xp':12},
                {'q':'Who invented the telephone?','a':'Alexander Graham Bell','choices':['Thomas Edison','Alexander Graham Bell','Nikola Tesla','Ben Franklin'],'xp':12},
            ],
        },
        'Grade 8': {
            'World History': [
                {'q':'Which empire was largest in history by land?','a':'Mongol Empire','choices':['Roman Empire','British Empire','Mongol Empire','Ottoman Empire'],'xp':20},
                {'q':'World War II ended in what year?','a':'1945','choices':['1943','1944','1945','1946'],'xp':15},
                {'q':'First person to walk on the moon?','a':'Neil Armstrong','choices':['Buzz Aldrin','Neil Armstrong','Yuri Gagarin','John Glenn'],'xp':12},
                {'q':'Ancient wonder located in Alexandria?','a':'The Lighthouse','choices':['The Colosseum','The Lighthouse','Hanging Gardens','Great Wall'],'xp':20},
                {'q':'Which country was NOT an Axis power in WWII?','a':'France','choices':['Germany','Japan','France','Italy'],'xp':18},
            ],
        },
    },
}

ACHIEVEMENTS = [
    {'id':'first_answer','name':'First Step','desc':'Answer your first question','icon':'⭐','xp':50,'coins':10},
    {'id':'streak_3','name':'On Fire','desc':'3-day learning streak','icon':'🔥','xp':100,'coins':25},
    {'id':'streak_7','name':'Week Warrior','desc':'7-day learning streak','icon':'🗓️','xp':250,'coins':75},
    {'id':'level_5','name':'Rising Star','desc':'Reach Level 5','icon':'🌟','xp':200,'coins':50},
    {'id':'level_10','name':'Scholar','desc':'Reach Level 10','icon':'🎓','xp':500,'coins':150},
    {'id':'perfect_quiz','name':'Perfect Score','desc':'Get every answer right in a session','icon':'💯','xp':150,'coins':50},
    {'id':'boss_defeated','name':'Boss Slayer','desc':'Defeat your first boss','icon':'⚔️','xp':300,'coins':100},
    {'id':'coins_100','name':'Coin Collector','desc':'Earn 100 coins total','icon':'💰','xp':75,'coins':0},
    {'id':'questions_50','name':'Curious Mind','desc':'Answer 50 questions','icon':'🧠','xp':200,'coins':50},
    {'id':'questions_100','name':'Knowledge Seeker','desc':'Answer 100 questions','icon':'📚','xp':400,'coins':100},
    {'id':'all_subjects','name':'Renaissance Scholar','desc':'Answer questions in all 4 subjects','icon':'🌍','xp':300,'coins':75},
    {'id':'speedster','name':'Speed Demon','desc':'Answer 5 questions without hesitating','icon':'⚡','xp':100,'coins':30},
]

SHOP_ITEMS = {
    'avatars': [
        {'id':'wizard','name':'Wizard Hat','icon':'🧙','cost':100,'rarity':'Common'},
        {'id':'knight','name':'Knight Helm','icon':'🛡️','cost':150,'rarity':'Common'},
        {'id':'astronaut','name':'Space Helmet','icon':'🚀','cost':250,'rarity':'Rare'},
        {'id':'ninja','name':'Ninja Mask','icon':'🥷','cost':200,'rarity':'Rare'},
        {'id':'crown','name':'Golden Crown','icon':'👑','cost':500,'rarity':'Epic'},
        {'id':'dragon_wings','name':'Dragon Wings','icon':'🐉','cost':1000,'rarity':'Legendary'},
    ],
    'pets': [
        {'id':'slime','name':'Slime Buddy','icon':'🟢','cost':50,'rarity':'Common'},
        {'id':'cat','name':'Study Cat','icon':'🐱','cost':75,'rarity':'Common'},
        {'id':'owl','name':'Wise Owl','icon':'🦉','cost':120,'rarity':'Uncommon'},
        {'id':'dragon_egg','name':'Dragon Egg','icon':'🥚','cost':300,'rarity':'Rare'},
        {'id':'phoenix','name':'Phoenix','icon':'🦅','cost':600,'rarity':'Epic'},
        {'id':'unicorn','name':'Cosmic Unicorn','icon':'🦄','cost':1200,'rarity':'Legendary'},
    ],
    'boosts': [
        {'id':'2x_xp','name':'2× XP Boost','icon':'⚡','cost':50,'rarity':'Common'},
        {'id':'coin_magnet','name':'Coin Magnet','icon':'🧲','cost':75,'rarity':'Common'},
        {'id':'hint_token','name':'Hint Token','icon':'💡','cost':30,'rarity':'Common'},
        {'id':'shield','name':'Mistake Shield','icon':'🛡️','cost':60,'rarity':'Uncommon'},
    ],
}

WORLDS = [
    {'id':'starter','name':'Starter Village','icon':'🌿','min_level':1,'color':'#22c55e','dark':'#052e16'},
    {'id':'crystal','name':'Crystal Caverns','icon':'💎','min_level':5,'color':'#60a5fa','dark':'#0c1a3a'},
    {'id':'volcano','name':'Volcano Kingdom','icon':'🌋','min_level':10,'color':'#f87171','dark':'#3a0a0a'},
    {'id':'sky','name':'Sky Fortress','icon':'☁️','min_level':15,'color':'#fbbf24','dark':'#3a2a00'},
    {'id':'space','name':'Space Station','icon':'🚀','min_level':20,'color':'#a78bfa','dark':'#1a0a3a'},
]

BOSSES = [
    {'id':'math_troll','name':'Math Troll','icon':'👹','sport':'Math','subject':'Math','hp':5,'reward_xp':150,'reward_coins':75,'desc':'A fearsome troll who blocks the path with number puzzles!'},
    {'id':'science_dragon','name':'Science Dragon','icon':'🐲','sport':'Science','subject':'Science','hp':5,'reward_xp':150,'reward_coins':75,'desc':'An ancient dragon whose scales are made of periodic table elements!'},
    {'id':'word_witch','name':'Word Witch','icon':'🧙‍♀️','sport':'English','subject':'English','hp':5,'reward_xp':150,'reward_coins':75,'desc':'A cunning witch who traps adventurers with tricky grammar spells!'},
    {'id':'time_phantom','name':'Time Phantom','icon':'👻','sport':'History','subject':'History','hp':5,'reward_xp':150,'reward_coins':75,'desc':'A ghost who roams through the pages of history causing chaos!'},
]

DAILY_CHALLENGES = [
    {'title':'Math Marathon','desc':'Answer 5 Math questions correctly','subject':'Math','count':5,'reward_xp':100,'reward_coins':50,'icon':'➕'},
    {'title':'Science Explorer','desc':'Answer 5 Science questions correctly','subject':'Science','count':5,'reward_xp':100,'reward_coins':50,'icon':'🔬'},
    {'title':'Word Master','desc':'Answer 5 English questions correctly','subject':'English','count':5,'reward_xp':100,'reward_coins':50,'icon':'📖'},
    {'title':'History Buff','desc':'Answer 5 History questions correctly','subject':'History','count':5,'reward_xp':100,'reward_coins':50,'icon':'🏛️'},
]

SUBJECT_ICONS = {'Math':'➕','Science':'🔬','English':'📖','History':'🏛️'}
SUBJECT_COLORS = {'Math':'#60a5fa','Science':'#4ade80','English':'#f472b6','History':'#fbbf24'}

def xp_for_level(level):
    return int(100 * (level ** 1.5))

def get_level(xp):
    level = 1
    while xp >= xp_for_level(level + 1):
        level += 1
        if level > 50: break
    return level

def get_level_progress(xp):
    level = get_level(xp)
    cur = 0 if level <= 1 else xp_for_level(level)
    nxt = xp_for_level(level + 1)
    pct = int(((xp - cur) / max(1, nxt - cur)) * 100)
    return level, min(100, max(0, pct)), max(0, nxt - xp)

users_db = {}

def default_user(username, role='student'):
    return {
        'username': username, 'role': role,
        'xp': 0, 'coins': 50, 'streak': 0, 'last_login': None,
        'badges': [], 'inventory': {'avatars':[], 'pets':[], 'boosts':[]},
        'active_pet': None, 'active_avatar': None,
        'questions_answered': 0, 'correct_answers': 0,
        'bosses_defeated': [], 'achievements': [],
        'subjects_tried': [], 'class_id': None,
    }

def get_user():
    u = session.get('user')
    return users_db.get(u) if u else None

def save_user(user):
    users_db[user['username']] = user

def award_xp(user, amount):
    old_level = get_level(user['xp'])
    user['xp'] += amount
    new_level = get_level(user['xp'])
    if new_level > old_level:
        user['coins'] += 100
        return True, new_level
    return False, new_level

@app.context_processor
def inject_base():
    try:
        user = get_user()
        if user:
            lv, prog, _ = get_level_progress(user['xp'])
            return {'level': lv, 'progress': prog}
    except Exception:
        logging.exception('inject_base failed')
    return {'level': 1, 'progress': 0}

@app.errorhandler(Exception)
def handle_exception(e):
    tb = traceback.format_exc()
    logging.error('Unhandled exception: %s', tb)
    return (
        '<html><body style="background:#0f0;font-family:monospace;padding:24px">'
        f'<h2 style="color:red">500 — {type(e).__name__}: {e}</h2>'
        f'<pre style="white-space:pre-wrap;color:#333">{tb}</pre>'
        '</body></html>'
    ), 500

def check_achievements(user):
    new_ach = []
    earned = set(user.get('achievements', []))
    level = get_level(user['xp'])
    checks = [
        ('first_answer', user.get('questions_answered',0) >= 1),
        ('streak_3', user.get('streak',0) >= 3),
        ('streak_7', user.get('streak',0) >= 7),
        ('level_5', level >= 5),
        ('level_10', level >= 10),
        ('coins_100', user.get('coins',0) >= 100),
        ('questions_50', user.get('questions_answered',0) >= 50),
        ('questions_100', user.get('questions_answered',0) >= 100),
        ('boss_defeated', len(user.get('bosses_defeated',[])) >= 1),
        ('all_subjects', len(set(user.get('subjects_tried',[]))) >= 4),
    ]
    for aid, cond in checks:
        if cond and aid not in earned:
            a = next((x for x in ACHIEVEMENTS if x['id'] == aid), None)
            if a:
                user['achievements'].append(aid)
                user['xp'] += a['xp']
                user['coins'] += a.get('coins', 0)
                new_ach.append(a)
    return new_ach

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    user = get_user()
    if user:
        return redirect(url_for('teacher_dash' if user['role'] == 'teacher' else 'dashboard'))
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    user = get_user()
    if not user: return redirect(url_for('login'))
    level, progress, xp_needed = get_level_progress(user['xp'])
    daily = random.choice(DAILY_CHALLENGES)
    unlocked = [w for w in WORLDS if w['min_level'] <= level]
    return render_template('dashboard.html',
        user=user, level=level, progress=progress, xp_needed=xp_needed,
        worlds=WORLDS, unlocked=unlocked, daily=daily, bosses=BOSSES,
        subjects=list(QUESTIONS.keys()), icons=SUBJECT_ICONS, colors=SUBJECT_COLORS,
        achievements=ACHIEVEMENTS, total_achievements=len(ACHIEVEMENTS)
    )

@app.route('/play')
def play():
    user = get_user()
    if not user: return redirect(url_for('login'))
    subject = request.args.get('subject', 'Math')
    grade = request.args.get('grade', 'Grade 3')
    topic = request.args.get('topic')
    grade_data = QUESTIONS.get(subject, {}).get(grade, {})
    topics = list(grade_data.keys())
    if not topic and topics: topic = topics[0]
    questions = grade_data.get(topic, [])
    if questions: questions = random.sample(questions, min(5, len(questions)))
    level, progress, xp_needed = get_level_progress(user['xp'])
    active_pet = None
    if user.get('active_pet'):
        for p in SHOP_ITEMS['pets']:
            if p['id'] == user['active_pet']:
                active_pet = p; break
    return render_template('play.html',
        user=user, subject=subject, grade=grade, topic=topic,
        topics=topics, questions=questions, level=level, progress=progress,
        grades=list(QUESTIONS.get(subject,{}).keys()),
        subjects=list(QUESTIONS.keys()), icons=SUBJECT_ICONS,
        colors=SUBJECT_COLORS, active_pet=active_pet
    )

@app.route('/boss/<boss_id>')
def boss(boss_id):
    user = get_user()
    if not user: return redirect(url_for('login'))
    b = next((x for x in BOSSES if x['id'] == boss_id), None)
    if not b: return redirect(url_for('dashboard'))
    all_q = []
    for grade_data in QUESTIONS.get(b['subject'], {}).values():
        for qs in grade_data.values():
            all_q.extend(qs)
    battle_qs = random.sample(all_q, min(5, len(all_q)))
    level, progress, _ = get_level_progress(user['xp'])
    return render_template('boss.html',
        user=user, boss=b, questions=battle_qs, level=level, progress=progress,
        already_defeated=boss_id in user.get('bosses_defeated', [])
    )

@app.route('/shop')
def shop():
    user = get_user()
    if not user: return redirect(url_for('login'))
    level, progress, _ = get_level_progress(user['xp'])
    return render_template('shop.html', user=user, shop=SHOP_ITEMS, level=level, progress=progress)

@app.route('/leaderboard')
def leaderboard():
    user = get_user()
    if not user: return redirect(url_for('login'))
    board = []
    for u in users_db.values():
        if u['role'] == 'student':
            lv, _, _ = get_level_progress(u['xp'])
            board.append({'username':u['username'],'xp':u['xp'],'level':lv,'streak':u['streak'],'correct':u['correct_answers'],'pet':u.get('active_pet'),'avatar':u.get('active_avatar')})
    board.sort(key=lambda x: x['xp'], reverse=True)
    my_rank = next((i+1 for i,x in enumerate(board) if x['username']==user['username']), None)
    level, progress, _ = get_level_progress(user['xp'])
    return render_template('leaderboard.html', user=user, board=board[:20], my_rank=my_rank, level=level, progress=progress)

@app.route('/profile')
def profile():
    user = get_user()
    if not user: return redirect(url_for('login'))
    level, progress, xp_needed = get_level_progress(user['xp'])
    earned = [a for a in ACHIEVEMENTS if a['id'] in user.get('achievements',[])]
    active_pet = next((p for p in SHOP_ITEMS['pets'] if p['id']==user.get('active_pet')), None)
    active_avatar = next((a for a in SHOP_ITEMS['avatars'] if a['id']==user.get('active_avatar')), None)
    return render_template('profile.html',
        user=user, level=level, progress=progress, xp_needed=xp_needed,
        earned=earned, all_ach=ACHIEVEMENTS, shop=SHOP_ITEMS,
        active_pet=active_pet, active_avatar=active_avatar,
        icons=SUBJECT_ICONS, colors=SUBJECT_COLORS
    )

@app.route('/teacher')
def teacher_dash():
    user = get_user()
    if not user or user['role'] != 'teacher': return redirect(url_for('index'))
    students = []
    for u in users_db.values():
        if u['role'] == 'student':
            lv, _, _ = get_level_progress(u['xp'])
            students.append({'username':u['username'],'level':lv,'xp':u['xp'],'streak':u['streak'],'questions':u['questions_answered'],'correct':u['correct_answers'],'achievements':len(u.get('achievements',[]))})
    students.sort(key=lambda x: x['xp'], reverse=True)
    return render_template('teacher.html', user=user, students=students)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        if u in users_db and users_db[u].get('password') == p:
            session['user'] = u
            return redirect(url_for('teacher_dash' if users_db[u]['role']=='teacher' else 'dashboard'))
        return render_template('auth.html', mode='login', error='Invalid username or password')
    return render_template('auth.html', mode='login', error=None)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username','').strip()
        p = request.form.get('password','')
        role = request.form.get('role','student')
        if not u or not p:
            return render_template('auth.html', mode='register', error='All fields are required')
        if u in users_db:
            return render_template('auth.html', mode='register', error='Username already taken')
        user = default_user(u, role)
        user['password'] = p
        users_db[u] = user
        session['user'] = u
        return redirect(url_for('teacher_dash' if role=='teacher' else 'dashboard'))
    return render_template('auth.html', mode='register', error=None)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

# ── API ───────────────────────────────────────────────────────────────────────

@app.route('/api/answer', methods=['POST'])
def api_answer():
    user = get_user()
    if not user: return jsonify({'error':'not logged in'}), 401
    data = request.json
    correct = data.get('correct', False)
    xp_gain = data.get('xp', 10)
    subject = data.get('subject', '')
    all_correct = data.get('all_correct', False)

    user['questions_answered'] = user.get('questions_answered',0) + 1
    if subject and subject not in user.get('subjects_tried',[]):
        user.setdefault('subjects_tried',[]).append(subject)

    coins_earned = 0
    leveled_up = False
    new_level = get_level(user['xp'])

    if correct:
        user['correct_answers'] = user.get('correct_answers',0) + 1
        leveled_up, new_level = award_xp(user, xp_gain)
        coins_earned = random.randint(5,15)
        user['coins'] = user.get('coins',0) + coins_earned

    if all_correct:
        if 'perfect_quiz' not in user.get('achievements',[]):
            user.setdefault('achievements',[]).append('perfect_quiz')
            a = next((x for x in ACHIEVEMENTS if x['id']=='perfect_quiz'), None)
            if a:
                user['xp'] += a['xp']
                user['coins'] += a.get('coins',0)

    new_ach = check_achievements(user)
    save_user(user)
    level, progress, _ = get_level_progress(user['xp'])
    return jsonify({
        'correct':correct, 'xp_gained':xp_gain if correct else 0,
        'coins_earned':coins_earned, 'total_xp':user['xp'],
        'total_coins':user['coins'], 'level':level, 'progress':progress,
        'leveled_up':leveled_up, 'new_achievements':[a['name'] for a in new_ach]
    })

@app.route('/api/boss-answer', methods=['POST'])
def api_boss_answer():
    user = get_user()
    if not user: return jsonify({'error':'not logged in'}), 401
    data = request.json
    correct = data.get('correct', False)
    boss_id = data.get('boss_id')
    final = data.get('final', False)
    all_correct = data.get('all_correct', False)
    b = next((x for x in BOSSES if x['id']==boss_id), None)
    if not b: return jsonify({'error':'boss not found'}), 404

    if correct:
        user['correct_answers'] = user.get('correct_answers',0) + 1
        award_xp(user, 20)
        user['coins'] = user.get('coins',0) + 10

    result = {'correct':correct,'boss_defeated':False}

    if final and all_correct and boss_id not in user.get('bosses_defeated',[]):
        user.setdefault('bosses_defeated',[]).append(boss_id)
        award_xp(user, b['reward_xp'])
        user['coins'] = user.get('coins',0) + b['reward_coins']
        result.update({'boss_defeated':True,'reward_xp':b['reward_xp'],'reward_coins':b['reward_coins']})

    check_achievements(user)
    save_user(user)
    level, progress, _ = get_level_progress(user['xp'])
    result.update({'level':level,'progress':progress,'total_xp':user['xp'],'total_coins':user['coins']})
    return jsonify(result)

@app.route('/api/buy', methods=['POST'])
def api_buy():
    user = get_user()
    if not user: return jsonify({'error':'not logged in'}), 401
    data = request.json
    cat = data.get('category')
    item_id = data.get('item_id')
    item = next((i for i in SHOP_ITEMS.get(cat,[]) if i['id']==item_id), None)
    if not item: return jsonify({'error':'item not found'}), 404
    if user['coins'] < item['cost']: return jsonify({'error':'not enough coins'}), 400
    inv = user.setdefault('inventory',{}).setdefault(cat,[])
    if item_id in inv: return jsonify({'error':'already owned'}), 400
    user['coins'] -= item['cost']
    inv.append(item_id)
    save_user(user)
    return jsonify({'success':True,'coins':user['coins']})

@app.route('/api/equip', methods=['POST'])
def api_equip():
    user = get_user()
    if not user: return jsonify({'error':'not logged in'}), 401
    data = request.json
    t = data.get('type')
    iid = data.get('item_id')
    if t == 'pet': user['active_pet'] = iid
    elif t == 'avatar': user['active_avatar'] = iid
    save_user(user)
    return jsonify({'success':True})

if __name__ == '__main__':
    app.run(debug=True)
