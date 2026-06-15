// ─── modal helpers ───────────────────────────────────────────────────────────
let activeCleanup = null;

function openGame(id) {
  document.getElementById('modal-overlay').classList.add('active');
  const gc = document.getElementById('game-container');
  gc.innerHTML = '';
  if (activeCleanup) { activeCleanup(); activeCleanup = null; }
  const titles = {
    snake:'🐍 Snake', ttt:'⭕ Tic-Tac-Toe', memory:'🃏 Memory Match',
    whack:'🔨 Whack-a-Mole', '2048':'🔢 2048', breakout:'🧱 Breakout',
    typing:'⌨️ Typing Rush', rps:'✊ Rock Paper Scissors',
    guess:'🎯 Number Guess', reaction:'⚡ Reaction Time',
    flappy:'🐦 Flappy Bird', minesweeper:'💣 Minesweeper'
  };
  document.getElementById('modal-title').textContent = titles[id] || id;
  games[id](gc);
}

function closeGame() {
  document.getElementById('modal-overlay').classList.remove('active');
  if (activeCleanup) { activeCleanup(); activeCleanup = null; }
  document.getElementById('game-container').innerHTML = '';
}

document.getElementById('modal-overlay').addEventListener('click', e => {
  if (e.target === document.getElementById('modal-overlay')) closeGame();
});

// ─── shared styles injected once ─────────────────────────────────────────────
const css = `
  .g-btn{padding:10px 22px;border:none;border-radius:8px;cursor:pointer;
    font-size:.95rem;font-weight:600;background:#a78bfa;color:#fff;transition:.15s;}
  .g-btn:hover{background:#7c3aed;}
  .g-score{text-align:center;font-size:1.1rem;color:#a78bfa;margin-bottom:12px;}
  .g-info{text-align:center;color:#888;font-size:.85rem;margin-top:10px;}
`;
const style = document.createElement('style'); style.textContent = css;
document.head.appendChild(style);

// ─── GAMES ───────────────────────────────────────────────────────────────────
const games = {};

// ── 1. SNAKE ─────────────────────────────────────────────────────────────────
games.snake = (gc) => {
  gc.innerHTML = `
    <div class="g-score" id="sn-score">Score: 0</div>
    <canvas id="sn-canvas" width="320" height="320" style="display:block;margin:0 auto;border:2px solid #3a3a7a;border-radius:8px;background:#0a0a18;"></canvas>
    <div class="g-info">Arrow keys or WASD to move</div>
    <div style="text-align:center;margin-top:14px;"><button class="g-btn" id="sn-start">Start</button></div>`;
  const canvas = document.getElementById('sn-canvas');
  const ctx = canvas.getContext('2d');
  const SIZE = 16, COLS = 20, ROWS = 20;
  let snake, dir, nextDir, food, score, loop, running;

  function init() {
    snake = [{x:10,y:10},{x:9,y:10},{x:8,y:10}];
    dir = {x:1,y:0}; nextDir = {x:1,y:0};
    score = 0; placeFood(); draw();
    document.getElementById('sn-score').textContent = 'Score: 0';
  }

  function placeFood() {
    do { food = {x:Math.floor(Math.random()*COLS), y:Math.floor(Math.random()*ROWS)}; }
    while (snake.some(s=>s.x===food.x&&s.y===food.y));
  }

  function draw() {
    ctx.fillStyle = '#0a0a18'; ctx.fillRect(0,0,320,320);
    ctx.fillStyle = '#f472b6';
    ctx.fillRect(food.x*SIZE+1, food.y*SIZE+1, SIZE-2, SIZE-2);
    snake.forEach((s,i) => {
      ctx.fillStyle = i===0 ? '#a78bfa' : '#7c3aed';
      ctx.fillRect(s.x*SIZE+1, s.y*SIZE+1, SIZE-2, SIZE-2);
    });
  }

  function tick() {
    dir = nextDir;
    const head = {x:snake[0].x+dir.x, y:snake[0].y+dir.y};
    if (head.x<0||head.x>=COLS||head.y<0||head.y>=ROWS||snake.some(s=>s.x===head.x&&s.y===head.y)) {
      clearInterval(loop); running=false;
      ctx.fillStyle='rgba(0,0,0,.6)'; ctx.fillRect(0,0,320,320);
      ctx.fillStyle='#a78bfa'; ctx.font='bold 22px sans-serif'; ctx.textAlign='center';
      ctx.fillText('Game Over!', 160, 150);
      ctx.fillStyle='#888'; ctx.font='14px sans-serif';
      ctx.fillText('Score: '+score, 160, 178);
      document.getElementById('sn-start').textContent='Restart';
      return;
    }
    snake.unshift(head);
    if (head.x===food.x&&head.y===food.y) { score++; document.getElementById('sn-score').textContent='Score: '+score; placeFood(); }
    else snake.pop();
    draw();
  }

  const onKey = e => {
    const map = {ArrowUp:{x:0,y:-1},ArrowDown:{x:0,y:1},ArrowLeft:{x:-1,y:0},ArrowRight:{x:1,y:0},
                  w:{x:0,y:-1},s:{x:0,y:1},a:{x:-1,y:0},d:{x:1,y:0}};
    const d = map[e.key]; if (!d) return;
    if (d.x===-dir.x&&d.y===-dir.y) return;
    nextDir = d; e.preventDefault();
  };
  document.addEventListener('keydown', onKey);
  activeCleanup = () => { clearInterval(loop); document.removeEventListener('keydown', onKey); };

  document.getElementById('sn-start').onclick = () => {
    clearInterval(loop); init(); running=true;
    loop = setInterval(tick, 130);
    document.getElementById('sn-start').textContent='Restart';
  };
  init();
};

// ── 2. TIC-TAC-TOE ───────────────────────────────────────────────────────────
games.ttt = (gc) => {
  gc.innerHTML = `
    <div class="g-score" id="ttt-msg">Your turn (X)</div>
    <div id="ttt-board" style="display:grid;grid-template-columns:repeat(3,90px);gap:8px;justify-content:center;margin:16px auto;"></div>
    <div style="text-align:center;"><button class="g-btn" id="ttt-reset">New Game</button></div>`;
  let board, you='X', ai='O', active;

  const wins=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
  function checkWin(b,p){return wins.some(w=>w.every(i=>b[i]===p));}
  function minimax(b,isMax){
    if(checkWin(b,you))return -10; if(checkWin(b,ai))return 10;
    const empty=b.map((v,i)=>v===''?i:-1).filter(i=>i>=0);
    if(!empty.length)return 0;
    const scores=empty.map(i=>{b[i]=isMax?ai:you;const s=minimax(b,!isMax);b[i]='';return s;});
    return isMax?Math.max(...scores):Math.min(...scores);
  }
  function bestMove(b){
    const empty=b.map((v,i)=>v===''?i:-1).filter(i=>i>=0);
    let best=-Infinity,move=empty[0];
    empty.forEach(i=>{b[i]=ai;const s=minimax(b,false);b[i]='';if(s>best){best=s;move=i;}});
    return move;
  }

  function render() {
    const el=document.getElementById('ttt-board'); el.innerHTML='';
    board.forEach((v,i)=>{
      const c=document.createElement('div');
      c.style.cssText='width:90px;height:90px;background:#1a1a3e;border:2px solid #3a3a7a;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:2.2rem;cursor:pointer;transition:.1s;';
      c.textContent=v; c.style.color=v==='X'?'#a78bfa':'#f472b6';
      if(!v&&active)c.onmouseenter=()=>c.style.background='#2a2a5e';
      c.onmouseleave=()=>c.style.background='#1a1a3e';
      if(!v&&active)c.onclick=()=>humanMove(i);
      el.appendChild(c);
    });
  }

  function humanMove(i){
    if(!active||board[i])return;
    board[i]=you; render();
    if(checkWin(board,you)){setMsg('You win! 🎉');active=false;render();return;}
    if(board.every(v=>v)){setMsg("It's a draw!");active=false;return;}
    active=false; setMsg('AI thinking…');
    setTimeout(()=>{
      board[bestMove(board)]=ai; active=true;
      if(checkWin(board,ai)){setMsg('AI wins 🤖');active=false;}
      else if(board.every(v=>v))setMsg("It's a draw!");
      else setMsg('Your turn (X)');
      render();
    }, 300);
  }

  function setMsg(t){document.getElementById('ttt-msg').textContent=t;}
  function newGame(){board=Array(9).fill('');active=true;setMsg('Your turn (X)');render();}
  document.getElementById('ttt-reset').onclick=newGame;
  newGame();
};

// ── 3. MEMORY MATCH ──────────────────────────────────────────────────────────
games.memory = (gc) => {
  const emojis=['🍕','🚀','🎸','🐉','🌈','🏆','🎃','🦄'];
  let cards,flipped,matched,moves,lock;
  gc.innerHTML=`<div class="g-score" id="mem-info">Moves: 0 | Matched: 0/8</div>
    <div id="mem-grid" style="display:grid;grid-template-columns:repeat(4,70px);gap:8px;justify-content:center;margin:10px auto;"></div>
    <div style="text-align:center;margin-top:12px;"><button class="g-btn" id="mem-reset">New Game</button></div>`;

  function init(){
    const deck=[...emojis,...emojis].sort(()=>Math.random()-.5);
    cards=deck.map((e,i)=>({id:i,emoji:e,flipped:false,matched:false}));
    flipped=[];matched=0;moves=0;lock=false;render();
  }

  function render(){
    const g=document.getElementById('mem-grid');g.innerHTML='';
    document.getElementById('mem-info').textContent=`Moves: ${moves} | Matched: ${matched}/8`;
    cards.forEach(c=>{
      const d=document.createElement('div');
      d.style.cssText='width:70px;height:70px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:1.8rem;cursor:pointer;transition:all .2s;user-select:none;';
      if(c.matched){d.style.background='#1a3a1a';d.style.border='2px solid #4ade80';d.textContent=c.emoji;}
      else if(c.flipped){d.style.background='#2a2a5e';d.style.border='2px solid #a78bfa';d.textContent=c.emoji;}
      else{d.style.background='#1a1a3e';d.style.border='2px solid #3a3a7a';d.textContent='❓';
        d.onclick=()=>flip(c);}
      g.appendChild(d);
    });
  }

  function flip(c){
    if(lock||c.flipped||c.matched)return;
    c.flipped=true;flipped.push(c);render();
    if(flipped.length===2){
      moves++;lock=true;
      setTimeout(()=>{
        if(flipped[0].emoji===flipped[1].emoji){
          flipped.forEach(x=>x.matched=true);matched++;
          if(matched===8)setTimeout(()=>alert(`Completed in ${moves} moves!`),100);
        } else flipped.forEach(x=>x.flipped=false);
        flipped=[];lock=false;render();
      },800);
    }
  }

  document.getElementById('mem-reset').onclick=init;
  init();
};

// ── 4. WHACK-A-MOLE ──────────────────────────────────────────────────────────
games.whack = (gc) => {
  gc.innerHTML=`<div class="g-score" id="wm-score">Score: 0 | Time: 30s</div>
    <div id="wm-grid" style="display:grid;grid-template-columns:repeat(3,100px);gap:12px;justify-content:center;margin:16px auto;"></div>
    <div style="text-align:center;"><button class="g-btn" id="wm-start">Start</button></div>`;
  let score=0,timer=30,moleTimer,countdown,active=false,moleIdx=-1;

  const holes=Array.from({length:9},(_,i)=>i);
  function renderGrid(){
    const g=document.getElementById('wm-grid');g.innerHTML='';
    holes.forEach(i=>{
      const d=document.createElement('div');
      d.style.cssText='width:100px;height:100px;background:#1a1a3e;border:2px solid #3a3a7a;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:2.5rem;cursor:default;transition:.1s;';
      if(i===moleIdx){d.textContent='🐭';d.style.cursor='pointer';d.style.background='#2a2a4e';
        d.onclick=()=>{if(!active)return;score++;moleIdx=-1;renderGrid();updateInfo();};}
      else d.textContent='🕳️';
      g.appendChild(d);
    });
  }
  function updateInfo(){document.getElementById('wm-score').textContent=`Score: ${score} | Time: ${timer}s`;}
  function showMole(){if(!active)return;moleIdx=Math.floor(Math.random()*9);renderGrid();clearTimeout(moleTimer);moleTimer=setTimeout(()=>{moleIdx=-1;renderGrid();showMole();},900);}

  document.getElementById('wm-start').onclick=()=>{
    clearTimeout(moleTimer);clearInterval(countdown);
    score=0;timer=30;active=true;updateInfo();
    showMole();
    countdown=setInterval(()=>{timer--;updateInfo();if(timer<=0){active=false;clearTimeout(moleTimer);clearInterval(countdown);moleIdx=-1;renderGrid();document.getElementById('wm-score').textContent=`Final Score: ${score}!`;}},1000);
  };
  activeCleanup=()=>{clearTimeout(moleTimer);clearInterval(countdown);};
  renderGrid();
};

// ── 5. 2048 ──────────────────────────────────────────────────────────────────
games['2048'] = (gc) => {
  gc.innerHTML=`<div class="g-score" id="g2-score">Score: 0</div>
    <div id="g2-board" style="display:grid;grid-template-columns:repeat(4,72px);gap:6px;justify-content:center;margin:10px auto;"></div>
    <div class="g-info">Arrow keys / WASD to slide</div>
    <div style="text-align:center;margin-top:12px;"><button class="g-btn" id="g2-reset">New Game</button></div>`;
  let board,score;
  const colors={'':['#1a1a3e','#555'],' 2':['#2a2a6e','#c4c4ff'],'4':['#3a2a7e','#d4c4ff'],
    '8':['#4a2a6e','#f0c4ff'],'16':['#5a2a5e','#f9a8d4'],'32':['#6a2040','#fca5a5'],
    '64':['#7a1a30','#ff8080'],'128':['#3a5a1a','#bbf7d0'],'256':['#2a5a2a','#86efac'],
    '512':['#1a4a3a','#6ee7b7'],'1024':['#1a3a5a','#7dd3fc'],'2048':['#4a3a1a','#fde68a']};

  function newGame(){board=[[0,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]];score=0;addTile();addTile();render();}
  function addTile(){
    const empty=[];
    board.forEach((r,i)=>r.forEach((v,j)=>{if(!v)empty.push([i,j]);}));
    if(!empty.length)return;
    const [r,c]=empty[Math.floor(Math.random()*empty.length)];
    board[r][c]=Math.random()<.9?2:4;
  }
  function render(){
    const g=document.getElementById('g2-board');g.innerHTML='';
    document.getElementById('g2-score').textContent='Score: '+score;
    board.forEach(row=>row.forEach(v=>{
      const d=document.createElement('div');
      const key=v?String(v):'';
      const [bg,fg]=colors[key]||['#1a1a1a','#fff'];
      d.style.cssText=`width:72px;height:72px;background:${bg};border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:${v>99?v>999?1.1:1.4:1.8}rem;font-weight:700;color:${fg};`;
      d.textContent=v||'';g.appendChild(d);
    }));
  }
  function slide(row){
    let r=row.filter(v=>v);
    for(let i=0;i<r.length-1;i++){if(r[i]===r[i+1]){score+=r[i]*2;r[i]*=2;r.splice(i+1,1);}}
    while(r.length<4)r.push(0); return r;
  }
  function move(dir){
    let moved=false;
    const orig=JSON.stringify(board);
    if(dir==='left')board=board.map(r=>slide(r));
    else if(dir==='right')board=board.map(r=>slide([...r].reverse()).reverse());
    else if(dir==='up'){
      for(let c=0;c<4;c++){const col=board.map(r=>r[c]);const s=slide(col);board.forEach((r,i)=>r[c]=s[i]);}
    } else {
      for(let c=0;c<4;c++){const col=board.map(r=>r[c]).reverse();const s=slide(col).reverse();board.forEach((r,i)=>r[c]=s[i]);}
    }
    if(JSON.stringify(board)!==orig){addTile();render();}
  }
  const onKey=e=>{
    const m={ArrowLeft:'left',ArrowRight:'right',ArrowUp:'up',ArrowDown:'down',
              a:'left',d:'right',w:'up',s:'down'};
    if(m[e.key]){move(m[e.key]);e.preventDefault();}
  };
  document.addEventListener('keydown',onKey);
  activeCleanup=()=>document.removeEventListener('keydown',onKey);
  document.getElementById('g2-reset').onclick=newGame;
  newGame();
};

// ── 6. BREAKOUT ──────────────────────────────────────────────────────────────
games.breakout = (gc) => {
  gc.innerHTML=`<div class="g-score" id="bo-score">Score: 0 | Lives: 3</div>
    <canvas id="bo-canvas" width="400" height="320" style="display:block;margin:0 auto;border:2px solid #3a3a7a;border-radius:8px;background:#0a0a18;"></canvas>
    <div class="g-info">Mouse or arrow keys to move</div>
    <div style="text-align:center;margin-top:12px;"><button class="g-btn" id="bo-start">Start</button></div>`;
  const canvas=document.getElementById('bo-canvas');
  const ctx=canvas.getContext('2d');
  const W=400,H=320,PR=60,PH=10,BRAD=7,BROWS=4,BCOLS=8,BW=42,BH=14,BPADX=4,BPADY=4,BTOPOFF=30;
  let paddle,ball,bricks,score,lives,raf,running=false;

  const brickColors=['#f472b6','#a78bfa','#60a5fa','#34d399'];

  function init(){
    paddle={x:W/2-PR/2,y:H-24,w:PR,h:PH};
    ball={x:W/2,y:H-40,dx:3,dy:-3,r:BRAD};
    bricks=[];
    for(let r=0;r<BROWS;r++)for(let c=0;c<BCOLS;c++)
      bricks.push({x:c*(BW+BPADX)+20,y:r*(BH+BPADY)+BTOPOFF,alive:true,color:brickColors[r]});
    score=0;lives=3;updateInfo();
  }

  function updateInfo(){document.getElementById('bo-score').textContent=`Score: ${score} | Lives: ${lives}`;}

  function draw(){
    ctx.fillStyle='#0a0a18';ctx.fillRect(0,0,W,H);
    bricks.forEach(b=>{if(!b.alive)return;ctx.fillStyle=b.color;ctx.fillRect(b.x,b.y,BW,BH);});
    ctx.fillStyle='#a78bfa';ctx.fillRect(paddle.x,paddle.y,paddle.w,paddle.h);
    ctx.beginPath();ctx.arc(ball.x,ball.y,ball.r,0,Math.PI*2);ctx.fillStyle='#f9fafb';ctx.fill();
  }

  function tick(){
    ball.x+=ball.dx;ball.y+=ball.dy;
    if(ball.x-ball.r<0||ball.x+ball.r>W)ball.dx*=-1;
    if(ball.y-ball.r<0)ball.dy*=-1;
    if(ball.y+ball.r>H){lives--;updateInfo();if(lives<=0){cancelAnimationFrame(raf);running=false;
      ctx.fillStyle='rgba(0,0,0,.6)';ctx.fillRect(0,0,W,H);
      ctx.fillStyle='#a78bfa';ctx.font='bold 22px sans-serif';ctx.textAlign='center';
      ctx.fillText('Game Over',W/2,H/2);document.getElementById('bo-start').textContent='Restart';return;}
      ball={x:W/2,y:H-60,dx:3,dy:-3,r:BRAD};}
    if(ball.y+ball.r>paddle.y&&ball.x>paddle.x&&ball.x<paddle.x+paddle.w)ball.dy*=-1;
    bricks.forEach(b=>{
      if(!b.alive)return;
      if(ball.x>b.x&&ball.x<b.x+BW&&ball.y-ball.r<b.y+BH&&ball.y+ball.r>b.y){
        b.alive=false;ball.dy*=-1;score+=10;updateInfo();
        if(bricks.every(b=>!b.alive)){cancelAnimationFrame(raf);running=false;
          ctx.fillStyle='rgba(0,0,0,.6)';ctx.fillRect(0,0,W,H);
          ctx.fillStyle='#4ade80';ctx.font='bold 22px sans-serif';ctx.textAlign='center';
          ctx.fillText('You Win! 🎉',W/2,H/2);}
      }
    });
    draw();
    if(running)raf=requestAnimationFrame(tick);
  }

  canvas.onmousemove=e=>{const r=canvas.getBoundingClientRect();paddle.x=Math.max(0,Math.min(W-paddle.w,e.clientX-r.left-paddle.w/2));};
  const onKey=e=>{if(e.key==='ArrowLeft')paddle.x=Math.max(0,paddle.x-18);if(e.key==='ArrowRight')paddle.x=Math.min(W-paddle.w,paddle.x+18);};
  document.addEventListener('keydown',onKey);
  activeCleanup=()=>{cancelAnimationFrame(raf);document.removeEventListener('keydown',onKey);};

  document.getElementById('bo-start').onclick=()=>{cancelAnimationFrame(raf);init();running=true;raf=requestAnimationFrame(tick);document.getElementById('bo-start').textContent='Restart';};
  init();draw();
};

// ── 7. TYPING RUSH ───────────────────────────────────────────────────────────
games.typing = (gc) => {
  const wordList=['apple','rocket','planet','music','dance','river','cloud','tiger','storm','puzzle',
    'bread','flame','green','stone','brush','grace','light','dream','ocean','bloom'];
  let words,current,score,timer,interval,active=false;
  gc.innerHTML=`<div class="g-score" id="ty-info">Press Start to begin!</div>
    <div id="ty-word" style="text-align:center;font-size:2rem;color:#a78bfa;letter-spacing:4px;margin:18px 0;min-height:48px;"></div>
    <input id="ty-input" type="text" placeholder="Type here…" autocomplete="off" style="display:block;width:80%;margin:0 auto;padding:10px 14px;border-radius:8px;border:2px solid #3a3a7a;background:#1a1a2e;color:#e0e0ff;font-size:1rem;outline:none;text-align:center;" disabled />
    <div style="text-align:center;margin-top:16px;"><button class="g-btn" id="ty-start">Start</button></div>`;

  function start(){
    words=[...wordList].sort(()=>Math.random()-.5);current=0;score=0;timer=30;active=true;
    document.getElementById('ty-input').value='';
    document.getElementById('ty-input').disabled=false;
    document.getElementById('ty-input').focus();
    showWord();
    clearInterval(interval);
    interval=setInterval(()=>{timer--;document.getElementById('ty-info').textContent=`Score: ${score} | Time: ${timer}s`;
      if(timer<=0){active=false;clearInterval(interval);document.getElementById('ty-word').textContent='';
        document.getElementById('ty-input').disabled=true;
        document.getElementById('ty-info').textContent=`Time's up! Final score: ${score} words`;}},1000);
  }

  function showWord(){
    if(current>=words.length)words=[...wordList].sort(()=>Math.random()-.5),current=0;
    document.getElementById('ty-word').textContent=words[current];
    document.getElementById('ty-info').textContent=`Score: ${score} | Time: ${timer}s`;
  }

  document.getElementById('ty-input').addEventListener('input',e=>{
    if(!active)return;
    if(e.target.value.trim()===words[current]){score++;current++;e.target.value='';showWord();}
  });

  document.getElementById('ty-start').onclick=()=>{clearInterval(interval);start();document.getElementById('ty-start').textContent='Restart';};
  activeCleanup=()=>clearInterval(interval);
};

// ── 8. ROCK PAPER SCISSORS ───────────────────────────────────────────────────
games.rps = (gc) => {
  const choices=['✊','✋','✌️'];
  const names=['Rock','Paper','Scissors'];
  let you=0,ai=0,round=0,max=5;
  gc.innerHTML=`<div class="g-score" id="rps-score">You 0 – 0 AI | Best of 5</div>
    <div id="rps-result" style="text-align:center;font-size:1rem;color:#888;min-height:24px;margin-bottom:10px;"></div>
    <div id="rps-hands" style="display:flex;justify-content:center;gap:20px;font-size:3rem;margin:10px 0;min-height:64px;"></div>
    <div style="display:flex;justify-content:center;gap:14px;margin-top:10px;">
      ${choices.map((c,i)=>`<button class="g-btn" onclick="window._rps(${i})" style="font-size:1.6rem;padding:10px 16px;">${c}</button>`).join('')}
    </div>
    <div style="text-align:center;margin-top:14px;"><button class="g-btn" id="rps-reset" style="background:#444;">New Game</button></div>`;
  let done=false;
  window._rps=idx=>{
    if(done)return;
    const aIdx=Math.floor(Math.random()*3);
    const res=(idx===aIdx)?0:(idx-aIdx+3)%3===1?1:-1;
    const msg=['Draw!','You win this round!','AI wins this round!'];
    document.getElementById('rps-hands').textContent=`${choices[idx]} vs ${choices[aIdx]}`;
    document.getElementById('rps-result').textContent=`${names[idx]} vs ${names[aIdx]} — ${msg[res===0?0:res===1?1:2]}`;
    if(res===1)you++; else if(res===-1)ai++;
    round++;
    document.getElementById('rps-score').textContent=`You ${you} – ${ai} AI | Round ${round}/${max}`;
    if(you>max/2||ai>max/2||round>=max){
      done=true;
      document.getElementById('rps-result').textContent+= you>ai?' 🎉 You win the match!':(ai>you?' 🤖 AI wins the match!':' 🤝 Match draw!');
    }
  };
  document.getElementById('rps-reset').onclick=()=>{you=0;ai=0;round=0;done=false;
    document.getElementById('rps-score').textContent='You 0 – 0 AI | Best of 5';
    document.getElementById('rps-result').textContent='';
    document.getElementById('rps-hands').textContent='';};
};

// ── 9. NUMBER GUESS ──────────────────────────────────────────────────────────
games.guess = (gc) => {
  let target,tries,maxTries=7,done;
  gc.innerHTML=`<div class="g-score" id="gu-info">Guess a number between 1 and 100</div>
    <div id="gu-log" style="max-height:160px;overflow-y:auto;margin:12px 0;font-size:.9rem;color:#888;text-align:center;"></div>
    <div style="display:flex;gap:10px;justify-content:center;margin-top:8px;">
      <input id="gu-input" type="number" min="1" max="100" placeholder="1–100"
        style="width:110px;padding:10px;border-radius:8px;border:2px solid #3a3a7a;background:#1a1a2e;color:#e0e0ff;font-size:1rem;text-align:center;" />
      <button class="g-btn" id="gu-guess">Guess</button>
    </div>
    <div style="text-align:center;margin-top:14px;"><button class="g-btn" id="gu-reset" style="background:#444;">New Game</button></div>`;

  function newGame(){target=Math.floor(Math.random()*100)+1;tries=maxTries;done=false;
    document.getElementById('gu-info').textContent=`${tries} tries left`;
    document.getElementById('gu-log').innerHTML='';
    document.getElementById('gu-input').value='';}

  function guess(){
    if(done)return;
    const v=parseInt(document.getElementById('gu-input').value);
    if(!v||v<1||v>100){alert('Enter 1–100');return;}
    tries--;
    const log=document.getElementById('gu-log');
    if(v===target){done=true;log.innerHTML+=`<div style="color:#4ade80">🎉 ${v} — Correct! You got it!</div>`;}
    else if(!tries){done=true;log.innerHTML+=`<div style="color:#f87171">💀 Game over! It was ${target}</div>`;}
    else{const hint=v<target?'Too low ⬆️':'Too high ⬇️';
      log.innerHTML+=`<div>${v} — ${hint} (${tries} left)</div>`;}
    log.scrollTop=log.scrollHeight;
    document.getElementById('gu-info').textContent=done?'':(`${tries} tries left`);
    document.getElementById('gu-input').value='';
  }

  document.getElementById('gu-guess').onclick=guess;
  document.getElementById('gu-input').onkeydown=e=>{if(e.key==='Enter')guess();};
  document.getElementById('gu-reset').onclick=newGame;
  newGame();
};

// ── 10. REACTION TIME ────────────────────────────────────────────────────────
games.reaction = (gc) => {
  let state='idle',t0,timeout,results=[];
  gc.innerHTML=`
    <div id="rt-box" style="width:100%;height:220px;border-radius:14px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px;cursor:pointer;font-size:1.2rem;transition:background .2s;background:#1a1a3e;border:2px solid #3a3a7a;" onclick="window._rt()">
      <span id="rt-msg" style="font-size:1.4rem;color:#a78bfa;">Click to Start</span>
      <span id="rt-sub" style="color:#666;font-size:.9rem;">5 rounds</span>
    </div>
    <div id="rt-results" style="text-align:center;margin-top:12px;color:#888;font-size:.9rem;"></div>
    <div style="text-align:center;margin-top:10px;"><button class="g-btn" id="rt-reset">Reset</button></div>`;

  window._rt=()=>{
    if(state==='idle'){state='waiting';
      document.getElementById('rt-box').style.background='#1a1a3e';
      document.getElementById('rt-msg').textContent='Wait for green…';
      document.getElementById('rt-sub').textContent='';
      const delay=1500+Math.random()*3000;
      timeout=setTimeout(()=>{state='ready';t0=performance.now();
        document.getElementById('rt-box').style.background='#14532d';
        document.getElementById('rt-msg').textContent='Click NOW!';},delay);
    } else if(state==='waiting'){
      clearTimeout(timeout);state='idle';
      document.getElementById('rt-box').style.background='#3a1a1a';
      document.getElementById('rt-msg').textContent='Too early! Click to try again';
      document.getElementById('rt-box').style.borderColor='#f87171';
    } else if(state==='ready'){
      const ms=Math.round(performance.now()-t0);results.push(ms);
      document.getElementById('rt-box').style.background='#1a1a3e';
      document.getElementById('rt-box').style.borderColor='#3a3a7a';
      if(results.length<5){state='idle';
        document.getElementById('rt-msg').textContent=`${ms}ms — Click for next round`;
        document.getElementById('rt-sub').textContent=`Round ${results.length}/5`;
      } else {
        state='done';const avg=Math.round(results.reduce((a,b)=>a+b)/results.length);
        document.getElementById('rt-msg').textContent=`Average: ${avg}ms`;
        document.getElementById('rt-sub').textContent='Click Reset to play again';
        document.getElementById('rt-results').innerHTML=results.map((r,i)=>`Round ${i+1}: <b style="color:#a78bfa">${r}ms</b>`).join(' | ');
      }
    }
  };

  document.getElementById('rt-reset').onclick=()=>{
    clearTimeout(timeout);state='idle';results=[];
    document.getElementById('rt-box').style.background='#1a1a3e';
    document.getElementById('rt-box').style.borderColor='#3a3a7a';
    document.getElementById('rt-msg').textContent='Click to Start';
    document.getElementById('rt-sub').textContent='5 rounds';
    document.getElementById('rt-results').innerHTML='';
  };
  activeCleanup=()=>clearTimeout(timeout);
};

// ── 11. FLAPPY BIRD ──────────────────────────────────────────────────────────
games.flappy = (gc) => {
  gc.innerHTML=`
    <div class="g-score" id="fl-score">Score: 0</div>
    <canvas id="fl-canvas" width="360" height="480" style="display:block;margin:0 auto;border:2px solid #3a3a7a;border-radius:8px;background:#1a2a4a;cursor:pointer;"></canvas>
    <div class="g-info">Click or Space to flap</div>`;
  const canvas=document.getElementById('fl-canvas');
  const ctx=canvas.getContext('2d');
  const W=360,H=480,GAP=130,PIPE_W=48,SPEED=2.4,GRAV=0.35,FLAP=-7;
  let bird,pipes,score,raf,state='idle';

  function init(){
    bird={x:80,y:H/2,vy:0,r:14};
    pipes=[];score=0;
    document.getElementById('fl-score').textContent='Score: 0';
    state='running';
    addPipe();
  }

  function addPipe(){
    const top=60+Math.random()*(H-GAP-120);
    pipes.push({x:W,top,bottom:top+GAP,scored:false});
  }

  function flap(){
    if(state==='idle'){init();return;}
    if(state==='dead'){init();return;}
    bird.vy=FLAP;
  }

  canvas.onclick=flap;
  const onKey=e=>{if(e.code==='Space'){flap();e.preventDefault();}};
  document.addEventListener('keydown',onKey);
  activeCleanup=()=>{cancelAnimationFrame(raf);document.removeEventListener('keydown',onKey);};

  function draw(){
    // sky
    ctx.fillStyle='#1a2a4a';ctx.fillRect(0,0,W,H);
    // pipes
    pipes.forEach(p=>{
      ctx.fillStyle='#22c55e';
      ctx.fillRect(p.x,0,PIPE_W,p.top);
      ctx.fillRect(p.x,p.bottom,PIPE_W,H-p.bottom);
      ctx.fillStyle='#16a34a';
      ctx.fillRect(p.x-4,p.top-18,PIPE_W+8,18);
      ctx.fillRect(p.x-4,p.bottom,PIPE_W+8,18);
    });
    // bird
    ctx.save();ctx.translate(bird.x,bird.y);
    ctx.rotate(Math.min(Math.max(bird.vy*0.05,-0.4),0.6));
    ctx.fillStyle='#facc15';ctx.beginPath();ctx.arc(0,0,bird.r,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#f97316';ctx.fillRect(bird.r-4,-4,10,8);
    ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(5,-5,4,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#1a1a1a';ctx.beginPath();ctx.arc(6,-5,2,0,Math.PI*2);ctx.fill();
    ctx.restore();
    // ground
    ctx.fillStyle='#92400e';ctx.fillRect(0,H-20,W,20);
    ctx.fillStyle='#78350f';ctx.fillRect(0,H-20,W,4);

    if(state==='idle'){
      ctx.fillStyle='rgba(0,0,0,.45)';ctx.fillRect(0,0,W,H);
      ctx.fillStyle='#facc15';ctx.font='bold 26px sans-serif';ctx.textAlign='center';
      ctx.fillText('Click to Start',W/2,H/2);
    }
    if(state==='dead'){
      ctx.fillStyle='rgba(0,0,0,.55)';ctx.fillRect(0,0,W,H);
      ctx.fillStyle='#f87171';ctx.font='bold 26px sans-serif';ctx.textAlign='center';
      ctx.fillText('Game Over',W/2,H/2-16);
      ctx.fillStyle='#a78bfa';ctx.font='18px sans-serif';
      ctx.fillText('Score: '+score,W/2,H/2+18);
      ctx.fillStyle='#888';ctx.font='14px sans-serif';
      ctx.fillText('Click to restart',W/2,H/2+46);
    }
  }

  function tick(){
    if(state==='running'){
      bird.vy+=GRAV;bird.y+=bird.vy;
      pipes.forEach(p=>{p.x-=SPEED;});
      if(!pipes.length||pipes[pipes.length-1].x<W-200)addPipe();
      pipes=pipes.filter(p=>p.x>-PIPE_W);
      pipes.forEach(p=>{
        if(!p.scored&&p.x+PIPE_W<bird.x){p.scored=true;score++;document.getElementById('fl-score').textContent='Score: '+score;}
        if(bird.x+bird.r>p.x&&bird.x-bird.r<p.x+PIPE_W&&(bird.y-bird.r<p.top||bird.y+bird.r>p.bottom))state='dead';
      });
      if(bird.y+bird.r>H-20||bird.y-bird.r<0)state='dead';
    }
    draw();
    raf=requestAnimationFrame(tick);
  }

  draw();
  raf=requestAnimationFrame(tick);
};

// ── 12. MINESWEEPER ──────────────────────────────────────────────────────────
games.minesweeper = (gc) => {
  const ROWS=10,COLS=10,MINES=15;
  let board,revealed,flagged,gameOver,firstClick,mineCount;

  gc.innerHTML=`
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding:0 4px;">
      <span class="g-score" style="margin:0;" id="ms-mines">💣 ${MINES}</span>
      <button class="g-btn" id="ms-reset" style="padding:6px 14px;">New Game</button>
      <span class="g-score" style="margin:0;" id="ms-status">🙂</span>
    </div>
    <div id="ms-grid" style="display:grid;grid-template-columns:repeat(${COLS},32px);gap:2px;justify-content:center;"></div>
    <div class="g-info">Left click = reveal &nbsp;|&nbsp; Right click = flag</div>`;

  function newGame(){
    board=Array.from({length:ROWS},()=>Array(COLS).fill(0));
    revealed=Array.from({length:ROWS},()=>Array(COLS).fill(false));
    flagged=Array.from({length:ROWS},()=>Array(COLS).fill(false));
    gameOver=false;firstClick=true;mineCount=MINES;
    document.getElementById('ms-mines').textContent='💣 '+MINES;
    document.getElementById('ms-status').textContent='🙂';
    render();
  }

  function placeMines(sr,sc){
    let placed=0;
    while(placed<MINES){
      const r=Math.floor(Math.random()*ROWS),c=Math.floor(Math.random()*COLS);
      if(board[r][c]===-1||(Math.abs(r-sr)<=1&&Math.abs(c-sc)<=1))continue;
      board[r][c]=-1;placed++;
    }
    for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++){
      if(board[r][c]===-1)continue;
      let n=0;
      for(let dr=-1;dr<=1;dr++)for(let dc=-1;dc<=1;dc++){
        const nr=r+dr,nc=c+dc;
        if(nr>=0&&nr<ROWS&&nc>=0&&nc<COLS&&board[nr][nc]===-1)n++;
      }
      board[r][c]=n;
    }
  }

  function reveal(r,c){
    if(r<0||r>=ROWS||c<0||c>=COLS||revealed[r][c]||flagged[r][c])return;
    revealed[r][c]=true;
    if(board[r][c]===0)for(let dr=-1;dr<=1;dr++)for(let dc=-1;dc<=1;dc++)reveal(r+dr,c+dc);
  }

  function checkWin(){
    for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++)
      if(board[r][c]!==-1&&!revealed[r][c])return false;
    return true;
  }

  const numColors=['','#60a5fa','#4ade80','#f87171','#818cf8','#f97316','#22d3ee','#e879f9','#94a3b8'];

  function render(){
    const g=document.getElementById('ms-grid');g.innerHTML='';
    for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++){
      const cell=document.createElement('div');
      const R=r,C=c;
      cell.style.cssText='width:32px;height:32px;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:.85rem;font-weight:700;cursor:pointer;user-select:none;transition:.1s;';
      if(revealed[R][C]){
        cell.style.background='#0f0f1a';cell.style.border='1px solid #2a2a3a';
        if(board[R][C]===-1){cell.textContent='💣';cell.style.background='#3a0a0a';}
        else if(board[R][C]>0){cell.textContent=board[R][C];cell.style.color=numColors[board[R][C]];}
      } else if(flagged[R][C]){
        cell.style.background='#2a1a3e';cell.style.border='1px solid #7c3aed';cell.textContent='🚩';
      } else {
        cell.style.background='#1a1a3e';cell.style.border='1px solid #3a3a7a';
        if(!gameOver){
          cell.onmouseenter=()=>cell.style.background='#2a2a5e';
          cell.onmouseleave=()=>cell.style.background='#1a1a3e';
          cell.onclick=()=>{
            if(gameOver)return;
            if(firstClick){firstClick=false;placeMines(R,C);}
            if(board[R][C]===-1){
              revealed[R][C]=true;gameOver=true;
              for(let i=0;i<ROWS;i++)for(let j=0;j<COLS;j++)if(board[i][j]===-1)revealed[i][j]=true;
              document.getElementById('ms-status').textContent='💀';render();return;
            }
            reveal(R,C);
            if(checkWin()){gameOver=true;document.getElementById('ms-status').textContent='🎉';}
            render();
          };
          cell.oncontextmenu=e=>{
            e.preventDefault();if(gameOver)return;
            if(!flagged[R][C]&&!revealed[R][C]){flagged[R][C]=true;mineCount--;}
            else if(flagged[R][C]){flagged[R][C]=false;mineCount++;}
            document.getElementById('ms-mines').textContent='💣 '+mineCount;
            render();
          };
        }
      }
      g.appendChild(cell);
    }
  }

  document.getElementById('ms-reset').onclick=newGame;
  newGame();
};
