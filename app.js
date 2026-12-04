/* ===========================================================
   뱁새 스테이션 AI 오피스 — 화면을 그리는 코드
   흐름: data.json 읽기 → 오피스 / 감독실 / 대시보드 그리기 → 5초마다 반복
   =========================================================== */

const TEAM_COLORS = { blue: '#5aa9ff', pink: '#ff8fc8', yellow: '#ffd45e', purple: '#b18cff' };
const STAGE_NAMES = {
  STAGE_1_BIBLE: 'STAGE 1 · 캐릭터 바이블',
  STAGE_2_AUDIO: 'STAGE 2 · 음원 분석',
  STAGE_3_SCENARIO: 'STAGE 3 · 타임코드 시나리오',
  STAGE_4_STORYBOARD: 'STAGE 4 · 스토리보드 콘티',
  STAGE_5_SHOTS: 'STAGE 5 · 1컷 정밀 제작',
  STAGE_6_EDIT: 'STAGE 6 · 최종 편집',
  DONE: '완성!'
};
const CHANNEL_LABEL = { slack: '# slack', notion: '▤ notion', web: '◎ web' };
const STATUS_LABEL = { pending: '대기', approved: '승인됨', revision: '수정 요청', rejected: '반려' };

let DATA = null;
let PROGRESS = null;
let approvalFilter = 'pending';
const imageCache = {};   // images/ 폴더에 파일이 있는지 기억

/* ---------- 오리지널 캐릭터: 새싹 찹쌀떡 (16x14 도트) ----------
   . 투명  o 외곽선  w 떡  s 그늘  g/G 새싹  e 눈  p 볼터치  m 입  c 팀 색 목도리  r 베레모 */
const MOCHI = [
  '......gg.gg.....',
  '.......gGg......',
  '........G.......',
  '.....oooooo.....',
  '...oowwwwwwoo...',
  '..owwwwwwwwwwo..',
  '.owwwwwwwwwwwwo.',
  '.owwewwwwwwewwo.',
  '.owpwwwmmwwwpwo.',
  '.owwwwwwwwwwwso.',
  '.oswwwwwwwwwsso.',
  '..occcccccccco..',
  '...osssssssso...',
  '....oooooooo....'
];
const DIRECTOR = [
  '................',
  '.....rrrrrr.....',
  '....rrrrrrrrr...',
  '.....oooooo.....',
  '...oowwwwwwoo...',
  '..owwwwwwwwwwo..',
  '.owwwwwwwwwwwwo.',
  '.owwewwwwwwewwo.',
  '.owpwwwmmwwwpwo.',
  '.owwwwwwwwwwwso.',
  '.oswwwwwwwwwsso.',
  '..occcccccccco..',
  '...osssssssso...',
  '....oooooooo....'
];
const PLANT = [
  '..g..g..',
  '.gGg.gg.',
  '.gGggGg.',
  '..gGGg..',
  '...GG...',
  '.oooooo.',
  '.otttto.',
  '..oooo..'
];

function pixelSVG(map, colors) {
  const h = map.length, w = map[0].length;
  let rects = '';
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const k = map[y][x];
      if (k !== '.' && colors[k]) rects += `<rect x="${x}" y="${y}" width="1" height="1" fill="${colors[k]}"/>`;
    }
  }
  return `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">${rects}</svg>`;
}
function mochiSVG(teamColor, isDirector) {
  return pixelSVG(isDirector ? DIRECTOR : MOCHI, {
    o: '#2a2440', w: '#fbf7f0', s: '#e3dcef', g: '#7ee08a', G: '#3fa65a',
    e: '#2a2440', p: '#ffb3c7', m: '#c2566e', c: teamColor, r: '#c2566e'
  });
}
function plantSVG() {
  return pixelSVG(PLANT, { g: '#7ee08a', G: '#3fa65a', o: '#2a2440', t: '#c97b4a' });
}

/* images/ 폴더의 그림이 있으면 그걸 쓰고, 없으면 도트 캐릭터를 그려요 */
function checkImage(src) {
  if (src in imageCache) return Promise.resolve(imageCache[src]);
  return new Promise(resolve => {
    const img = new Image();
    img.onload = () => { imageCache[src] = true; resolve(true); };
    img.onerror = () => { imageCache[src] = false; resolve(false); };
    img.src = src;
  });
}
async function preloadImages(data) {
  const list = ['images/station_bg.png', 'images/director.png', 'images/director_room.png',
    'images/sprites/director_room.png', 'images/sprites/back.png'];
  ['blue', 'pink', 'yellow', 'purple'].forEach(c => ['idle', 'happy', 'letter', 'desk'].concat(['room']).forEach(s =>
    list.push(s === 'room' ? `images/sprites/room_${c}.png` : `images/sprites/${c}_${s}.png`)));
  data.employees.forEach(e => list.push(`images/${e.id}.png`));
  data.teams.forEach(t => list.push(`images/room_${t.id}.png`));
  await Promise.all(list.map(checkImage));
}
function charHTML(emp, color) {
  const src = `images/${emp.id}.png`;
  return imageCache[src] ? `<img class="pixel" src="${src}" alt="${emp.name}">` : mochiSVG(color);
}

/* ---------- 작은 도우미 ---------- */
const $ = sel => document.querySelector(sel);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = n => String(n).padStart(2, '0');
const dayKey = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const hm = iso => { const d = new Date(iso); return `${pad(d.getHours())}:${pad(d.getMinutes())}`; };
function startOfWeek(d) {               // 월요일 0시
  const x = new Date(d); x.setHours(0, 0, 0, 0);
  const diff = (x.getDay() + 6) % 7; x.setDate(x.getDate() - diff); return x;
}
function empById(id) { return DATA.employees.find(e => e.id === id) || { id, name: id }; }
function teamOf(emp) { return DATA.teams.find(t => t.id === emp.team) || { color: 'blue' }; }
function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove('show'), 2600);
}

/* 에너지(토큰 사용량) → 퍼센트 */
function energyOf(emp) {
  const budget = DATA.settings?.energy_daily_budget_tokens || 300000;
  const today = dayKey(new Date());
  const u = emp.usage || {};
  const tokens = u.date === today ? (u.tokens_today || 0) : 0;   // 날짜가 바뀌면 0부터
  const pct = Math.min(100, Math.round((tokens / budget) * 100));
  const warn = DATA.settings?.energy_warning_percent ?? 85;
  return { tokens, pct, hot: pct > warn };
}

/* ---------- 진짜 데이터로 숫자 계산 ---------- */
function computeStats() {
  const now = new Date();
  const today = dayKey(now);
  const weekStart = startOfWeek(now);
  const logs = DATA.logs || [];
  const isWork = l => l.type === 'done' || l.type === 'deploy';
  const todayLogs = logs.filter(l => dayKey(new Date(l.time)) === today);
  const weekLogs = logs.filter(l => new Date(l.time) >= weekStart);
  const perMin = DATA.settings?.minutes_saved_per_task ?? 15;

  const byDay = [0, 0, 0, 0, 0, 0, 0];   // 월~일
  weekLogs.filter(isWork).forEach(l => { byDay[(new Date(l.time).getDay() + 6) % 7]++; });

  const weekDone = weekLogs.filter(isWork).length;
  return {
    todayDone: todayLogs.filter(isWork).length,
    pending: (DATA.approvals || []).filter(a => a.status === 'pending').length,
    todayDeploy: todayLogs.filter(l => l.type === 'deploy').length,
    weekDeploy: weekLogs.filter(l => l.type === 'deploy').length,
    weekDone,
    savedMin: weekDone * perMin,
    perMin,
    byDay,
    todayIdx: (now.getDay() + 6) % 7
  };
}

/* ===========================================================
   1) 오피스 그리기
   =========================================================== */
/* ---------- 작업 시간 계산 (logs 의 start → done) ---------- */
const DEFAULT_MIN = { 'bible-bot': 3, 'audio-bot': 4, 'scenario-bot': 5, 'conti-bot': 6,
  'shot-maker-bot': 3, 'editor-bot': 4, 'qc-art-bot': 2, 'qc-sync-bot': 2 };
function workSessions(empId) {
  const logs = (DATA.logs || []).filter(l => l.employee === empId).sort((x, y) => new Date(x.time) - new Date(y.time));
  const out = []; let open = null;
  for (const l of logs) {
    const t = new Date(l.time).getTime();
    if (l.type === 'start') open = t;
    else if ((l.type === 'done' || l.type === 'deploy') && open) {
      const sec = (t - open) / 1000;
      if (sec > 0 && sec < 3 * 3600) out.push({ start: open, end: t, sec });
      open = null;
    }
  }
  return { sessions: out, open };
}
function timingOf(emp) {
  const { sessions, open } = workSessions(emp.id);
  const avgSec = sessions.length ? sessions.reduce((s, x) => s + x.sec, 0) / sessions.length
    : (DATA.settings?.default_task_minutes?.[emp.id] || DEFAULT_MIN[emp.id] || 5) * 60;
  return { sessions, avgSec, estimated: !sessions.length, last: sessions[sessions.length - 1],
    since: emp.status === 'working' && open ? open : null };
}
const fmtSec = s => { s = Math.max(0, Math.round(s)); const m = Math.floor(s / 60); return m >= 60 ? `${Math.floor(m / 60)}시간 ${m % 60}분` : `${m}:${String(s % 60).padStart(2, '0')}`; };
const fmtMin = s => s < 60 ? `${Math.round(s)}초` : `${Math.round(s / 60 * 10) / 10}분`;

/* 1초마다: 작업 중인 직원의 타이머·진행바만 갱신 */
function tickTimers() {
  const now = Date.now();
  document.querySelectorAll('[data-since]').forEach(el => {
    const el_s = (now - Number(el.dataset.since)) / 1000, exp = Number(el.dataset.expect);
    const pct = Math.min(100, (el_s / exp) * 100);
    const t = el.querySelector('.tm-el'); if (t) t.textContent = fmtSec(el_s);
    const bar = el.querySelector('.tm-bar i'); if (bar) bar.style.width = pct + '%';
    el.classList.toggle('late', el_s > exp * 1.2);
  });
}
setInterval(tickTimers, 1000);

/* 에셋 시트에서 잘라낸 스프라이트 */
function spriteFor(emp, team, en, hasPending) {
  const st = emp.status || 'idle';
  if (en.hot) return 'images/sprites/back.png';
  const state = st === 'done' ? 'happy' : st === 'working' ? 'idle' : hasPending ? 'letter' : 'idle';
  const f = `images/sprites/${team.color}_${state}.png`;
  return imageCache[f] ? f : `images/sprites/${team.color}_idle.png`;
}

function renderOffice() {
  const hull = document.querySelector('.station-hull');
  if (imageCache['images/station_bg.png']) {
    hull.classList.add('has-bg'); hull.style.backgroundImage = "url('images/station_bg.png')";
  }
  const pendingBy = new Set((DATA.approvals || []).filter(a => a.status === 'pending').map(a => a.employee));
  $('#rooms').innerHTML = DATA.teams.map(team => {
    const color = TEAM_COLORS[team.color] || '#5aa9ff';
    const roomImg = `images/sprites/room_${team.color}.png`;
    const members = team.members.map(empById);
    const working = members.filter(m => m.status === 'working').length;
    if (!imageCache[roomImg]) {   // 그림이 없으면 예전 도트 방
      return `
      <div class="room ${team.color}">
        <div class="room-title"><span>${esc(team.name)}</span><span class="dots">${working ? '● 작업중' : '○ 대기'}</span></div>
        <div class="porthole"></div>
        <div class="desks">${members.map(m => seatHTML(m, color)).join('')}</div>
        <div class="plant">${plantSVG()}</div>
      </div>`;
    }
    const SPOTS = [{ x: 31, y: 41 }, { x: 67, y: 41 }];   // 방 그림의 윗줄 책상 2개 위치(%)
    return `
      <div class="room art ${team.color}" style="--c:${color}">
        <div class="room-title"><span>${esc(team.name)}</span><span class="dots">${working ? '● 작업중' : '○ 대기'}</span></div>
        <div class="room-stage" style="background-image:url('${roomImg}')">
          ${members.map((m, i) => {
            const en = energyOf(m), st = m.status || 'idle';
            let bubble = esc(m.current_task || '…'), bc = st === 'idle' ? 'idle' : '';
            if (en.hot) { bubble = '휴식 필요 😵'; bc = 'tired'; }
            return `
            <div class="sprite-seat ${st}" style="left:${SPOTS[i].x}%;top:${SPOTS[i].y}%" title="${esc(m.name)}: ${esc(m.current_task || '')}">
              <div class="bubble ${bc}">${bubble}</div>
              <div class="sprite-wrap">
                <img class="sprite" src="${spriteFor(m, team, en, pendingBy.has(m.id))}" alt="${esc(m.name)}">
                ${st === 'done' ? '<div class="check">✓</div>' : ''}
              </div>
            </div>`;
          }).join('')}
        </div>
        <div class="crew">${members.map(m => crewRow(m)).join('')}</div>
      </div>`;
  }).join('');
  tickTimers();

  // 오른쪽: 승인 요청 + 오늘 로그
  const pending = (DATA.approvals || []).filter(a => a.status === 'pending');
  $('#pendingCount').textContent = pending.length;
  $('#miniApprovals').innerHTML = pending.length ? pending.map(a => `
    <li data-id="${esc(a.id)}">
      ${esc(a.title)}
      <div class="who">${esc(empById(a.employee).name)} · ${esc(CHANNEL_LABEL[a.channel] || a.channel || '')}</div>
    </li>`).join('') : '<li class="empty">대기 중인 결재가 없어요 🎉</li>';
  document.querySelectorAll('#miniApprovals li[data-id]').forEach(li =>
    li.addEventListener('click', () => { switchView('director'); setTimeout(() => flashCard(li.dataset.id), 50); }));

  const today = dayKey(new Date());
  const todays = (DATA.logs || []).filter(l => dayKey(new Date(l.time)) === today)
    .sort((a, b) => new Date(b.time) - new Date(a.time));
  $('#todayLogs').innerHTML = todays.length ? todays.map(l => `
    <li><span class="t">${hm(l.time)}</span>${esc(empById(l.employee).name)} — ${esc(l.text)}
    ${l.type === 'deploy' ? '<span class="tag">자동배포</span>' : l.type === 'start' ? '<span class="tag">시작</span>' : l.type === 'decision' ? '<span class="tag">감독</span>' : ''}</li>`).join('')
    : '<li class="empty">아직 오늘 기록이 없어요.</li>';
}

/* 방 아래 직원 줄: 이름 · 상태 · 작업 시간 · 에너지 */
function crewRow(m) {
  const en = energyOf(m), tm = timingOf(m), st = m.status || 'idle';
  const chip = { working: '작업 중', done: '완료 ✓', idle: '대기' }[st] || st;
  const timer = tm.since
    ? `<div class="tm" data-since="${tm.since}" data-expect="${tm.avgSec}">
         ⏱ <b class="tm-el">0:00</b> / 보통 ${fmtMin(tm.avgSec)}${tm.estimated ? '(예상)' : ''}
         <span class="tm-bar"><i></i></span></div>`
    : `<div class="tm idle">⏱ 보통 ${fmtMin(tm.avgSec)}${tm.estimated ? ' (예상)' : ` · 최근 ${fmtMin(tm.last.sec)}`}</div>`;
  return `
    <div class="crew-row ${st}">
      <div class="crew-name">${esc(m.name)} <span class="chip ${st}">${chip}</span></div>
      ${timer}
      <div class="crew-energy ${en.hot ? 'hot' : ''}" title="에너지 ${en.pct}%">⚡<span><i style="width:${en.pct}%"></i></span>${en.pct}%</div>
    </div>`;
}

function seatHTML(emp, color) {
  const en = energyOf(emp);
  const status = emp.status || 'idle';
  let bubble = esc(emp.current_task || '…');
  let bubbleClass = status === 'idle' ? 'idle' : '';
  if (en.hot) { bubble = '휴식 필요 😵'; bubbleClass = 'tired'; }
  return `
    <div class="seat ${status}" style="--c:${color}" title="${esc(emp.current_task || '')}">
      <div class="bubble ${bubbleClass}">${bubble}</div>
      <div class="char-wrap">
        <div class="char">${charHTML(emp, color)}</div>
        ${status === 'done' ? '<div class="check">✓</div>' : ''}
      </div>
      <div class="desk"><div class="monitor"></div><div class="keyboard"></div></div>
      <div class="nameplate">${esc(emp.name)}<small>${esc(emp.id)}</small>
        <div class="mini-energy ${en.hot ? 'hot' : ''}"><i style="width:${en.pct}%"></i></div>
      </div>
    </div>`;
}

/* ===========================================================
   2) 감독실 그리기
   =========================================================== */
let directorSig = '';
function renderDirector() {
  const sig = JSON.stringify([DATA.approvals, approvalFilter, PROGRESS && PROGRESS.shots, PROGRESS && PROGRESS.current_locked_shot]);
  if (sig === directorSig) return;
  directorSig = sig;
  const room = document.querySelector('.director-room');
  const droom = imageCache['images/director_room.png'] ? 'images/director_room.png'
    : imageCache['images/sprites/director_room.png'] ? 'images/sprites/director_room.png' : null;
  if (droom) { room.classList.add('has-img'); room.style.backgroundImage = `url('${droom}')`; }
  $('#directorChar').innerHTML = imageCache['images/director.png']
    ? '<img class="pixel" src="images/director.png" alt="감독">'
    : mochiSVG('#5EE6C0', true);

  // 25컷 진행 현황 (03_progress/progress.json)
  if (PROGRESS && Array.isArray(PROGRESS.shots)) {
    const ok = PROGRESS.shots.filter(s => s.status === 'APPROVED').length;
    $('#directorProgress').innerHTML = `
      <div>🎞️ 컷 진행: <b>${ok}</b> / ${PROGRESS.shots.length} 승인 · 현재 잠금 컷: <b>Shot_${pad(PROGRESS.current_locked_shot)}</b></div>
      <div class="shot-grid">${PROGRESS.shots.map(s =>
        `<i class="${s.status} ${s.id === PROGRESS.current_locked_shot ? 'locked' : ''}" title="Shot_${pad(s.id)} · ${s.status}"></i>`).join('')}</div>`;
  }

  const list = (DATA.approvals || [])
    .filter(a => approvalFilter === 'all' || a.status === 'pending')
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at));

  $('#approvalCards').innerHTML = list.length ? list.map(a => {
    const emp = empById(a.employee);
    const color = TEAM_COLORS[teamOf(emp).color];
    const img = a.image ? `<img class="art" src="${esc(a.image)}" alt="미리보기" onerror="this.remove()">` : '';
    const hasFiles = a.file || a.image || (a.files && a.files.length);
    return `
      <div class="card" id="card-${esc(a.id)}">
        <h4>${esc(a.title)}</h4>
        <div class="meta">
          <span class="tagc" style="border-color:${color};color:${color}">👤 ${esc(emp.name)}</span>
          ${a.stage ? `<span class="tagc">${esc(STAGE_NAMES[a.stage] || a.stage)}</span>` : ''}
          ${a.shot ? `<span class="tagc">🎞️ Shot_${pad(a.shot)}</span>` : ''}
          ${a.channel ? `<span class="tagc ch-${esc(a.channel)}">${esc(CHANNEL_LABEL[a.channel] || a.channel)}</span>` : ''}
          ${a.qc ? `<span class="tagc qc-${esc(a.qc)}">QC ${esc(a.qc)}</span>` : ''}
          <span class="tagc st-${esc(a.status)}">${esc(STATUS_LABEL[a.status] || a.status)}</span>
        </div>
        <div class="preview">${esc(a.preview || '')}${a.file ? `\n📄 ${esc(a.file)}` : ''}${img}</div>
        ${a.director_note ? `<div class="note">💬 감독 메모: ${esc(a.director_note)}</div>` : ''}
        ${hasFiles ? `<button class="btn view" data-view="${esc(a.id)}">🔍 결과물 열어보기</button>` : ''}
        ${a.status !== 'approved' ? `
        <div class="actions">
          <button class="btn ok" data-act="approved" data-id="${esc(a.id)}">승인</button>
          <button class="btn rev" data-act="revision" data-id="${esc(a.id)}">수정 요청</button>
          <button class="btn no" data-act="rejected" data-id="${esc(a.id)}">반려</button>
        </div>` : ''}
      </div>`;
  }).join('') : '<div class="panel empty">표시할 결재가 없어요.</div>';

  document.querySelectorAll('#approvalCards .btn[data-act]').forEach(b =>
    b.addEventListener('click', () => decide(b.dataset.id, b.dataset.act)));
  document.querySelectorAll('#approvalCards .btn[data-view]').forEach(b =>
    b.addEventListener('click', () => openViewer(b.dataset.view)));
}

/* ===========================================================
   결과물 뷰어 — 결재 카드의 파일/폴더를 브라우저 안에서 바로 보여줘요
   .md 문서 · .csv 표 · .json · 이미지 · 영상 · 음원 · 텍스트
   =========================================================== */
const EXT = f => (f.split('.').pop() || '').toLowerCase();
const IMG_EXT = ['png', 'jpg', 'jpeg', 'gif', 'webp'];
const VIDEO_EXT = ['mp4', 'mov', 'webm', 'm4v'];
const AUDIO_EXT = ['wav', 'mp3', 'm4a', 'aac', 'ogg', 'flac'];

async function listFiles(paths) {
  try {
    const res = await fetch('/api/list?paths=' + encodeURIComponent(JSON.stringify(paths)));
    if (res.ok) return await res.json();
  } catch {}
  return paths.filter(p => !p.endsWith('/'));   // 서버가 없으면 파일 경로만 그대로
}

async function openViewer(id) {
  const a = (DATA.approvals || []).find(x => x.id === id);
  if (!a) return;
  const paths = [...(a.files || []), a.file, a.image].filter(Boolean);
  const files = [...new Set(await listFiles(paths))];
  showViewer(a.title, files, a);
}

/* 파일 목록을 큰 창으로 보여줘요. approval 이 있으면 아래에 결재 버튼도 */
function showViewer(title, files, a) {
  const box = $('#viewer');
  box.querySelector('.v-title').textContent = title;
  box.querySelector('.v-tabs').innerHTML = files.length
    ? files.map((f, i) => `<button class="v-tab ${i ? '' : 'active'}" data-f="${esc(f)}">${esc(f.split('/').pop())}</button>`).join('')
    : '';
  box.querySelector('.v-actions').innerHTML = !a ? '' : a.status !== 'approved' ? `
    <button class="btn ok" data-act="approved">승인</button>
    <button class="btn rev" data-act="revision">수정 요청</button>
    <button class="btn no" data-act="rejected">반려</button>` : `<span class="tagc st-${esc(a.status)}">${esc(STATUS_LABEL[a.status] || a.status)}</span>`;
  box.querySelectorAll('.v-actions .btn').forEach(b => b.onclick = async () => { closeViewer(); await decide(a.id, b.dataset.act); });
  box.querySelectorAll('.v-tab').forEach(t => t.onclick = () => {
    box.querySelectorAll('.v-tab').forEach(x => x.classList.toggle('active', x === t));
    showFile(t.dataset.f);
  });
  box.classList.remove('hidden');
  if (files.length) showFile(files[0]);
  else box.querySelector('.v-body').innerHTML = '<p class="empty">아직 결과물 파일이 없어요. 카드의 미리보기 글만 있어요.</p>';
}

async function showFile(path, body = $('#viewer .v-body'), pathEl = $('#viewer .v-path')) {
  const url = path.split('/').map(encodeURIComponent).join('/');
  pathEl.textContent = '📄 ' + path;
  const ext = EXT(path);
  if (IMG_EXT.includes(ext)) { body.innerHTML = `<img class="art" src="${url}" alt="${esc(path)}">`; return; }
  if (VIDEO_EXT.includes(ext)) { body.innerHTML = `<video src="${url}" controls></video>`; return; }
  if (AUDIO_EXT.includes(ext)) { body.innerHTML = `<audio src="${url}" controls></audio>`; return; }
  body.innerHTML = '<p class="empty">불러오는 중…</p>';
  try {
    const res = await fetch(url + '?t=' + Date.now());
    if (!res.ok) throw new Error();
    const text = await res.text();
    if (ext === 'md') body.innerHTML = `<div class="md">${renderMarkdown(text)}</div>`;
    else if (ext === 'csv') body.innerHTML = renderCSV(text);
    else if (ext === 'json') { try { body.innerHTML = `<pre>${esc(JSON.stringify(JSON.parse(text), null, 2))}</pre>`; } catch { body.innerHTML = `<pre>${esc(text)}</pre>`; } }
    else body.innerHTML = `<pre>${esc(text)}</pre>`;
  } catch {
    body.innerHTML = `<p class="empty">파일을 찾지 못했어요: ${esc(path)}<br>아직 만들어지지 않았거나 경로가 바뀌었을 수 있어요.</p>`;
  }
}

function inlineMd(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
    .replace(/\*([^*]+)\*/g, '<i>$1</i>')
    .replace(/!\[([^\]]*)\]\(([^)]+)\)/g, '<img class="art" alt="$1" src="$2">');
}
function renderMarkdown(md) {
  const lines = md.replace(/\r/g, '').split('\n');
  let html = '', i = 0;
  while (i < lines.length) {
    const l = lines[i];
    if (l.startsWith('```')) {                       // 코드 블록
      const buf = []; i++;
      while (i < lines.length && !lines[i].startsWith('```')) buf.push(lines[i++]);
      html += `<pre>${esc(buf.join('\n'))}</pre>`; i++; continue;
    }
    if (/^\s*\|/.test(l)) {                          // 표
      const rows = [];
      while (i < lines.length && /^\s*\|/.test(lines[i])) rows.push(lines[i++]);
      const cells = r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      const body = rows.filter(r => !/^\s*\|[\s:|-]+\|\s*$/.test(r));
      html += '<table>' + body.map((r, k) => '<tr>' + cells(r).map(c => k ? `<td>${inlineMd(c)}</td>` : `<th>${inlineMd(c)}</th>`).join('') + '</tr>').join('') + '</table>';
      continue;
    }
    const h = l.match(/^(#{1,4})\s+(.*)/);
    if (h) { html += `<h${h[1].length}>${inlineMd(h[2])}</h${h[1].length}>`; i++; continue; }
    if (/^\s*([-*]|\d+\.)\s+/.test(l)) {            // 목록
      const buf = [];
      while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) buf.push(lines[i++].replace(/^\s*([-*]|\d+\.)\s+/, ''));
      html += '<ul>' + buf.map(x => `<li>${inlineMd(x.replace(/^\[ \]/, '☐').replace(/^\[x\]/i, '☑'))}</li>`).join('') + '</ul>';
      continue;
    }
    if (l.startsWith('>')) { html += `<blockquote>${inlineMd(l.replace(/^>\s?/, ''))}</blockquote>`; i++; continue; }
    if (/^---+$/.test(l.trim())) { html += '<hr>'; i++; continue; }
    if (l.trim()) html += `<p>${inlineMd(l)}</p>`;
    i++;
  }
  return html;
}
function renderCSV(text) {
  const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') q = false; else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (c !== '\r') cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return '<table>' + rows.map((r, k) => '<tr>' + r.map(c => k ? `<td>${esc(c)}</td>` : `<th>${esc(c)}</th>`).join('') + '</tr>').join('') + '</table>';
}
/* ---------- 📥 받은 원본 자료 (00_inputs 자동 인식) ---------- */
async function renderInputs() {
  let m = null;
  try { const r = await fetch('/api/inputs', { cache: 'no-store' }); if (r.ok) m = await r.json(); } catch {}
  if (!m) { try { const r = await fetch('00_inputs/inputs_manifest.json?t=' + Date.now()); if (r.ok) m = await r.json(); } catch {} }
  const el = $('#inputList');
  if (!m) { el.innerHTML = '<li class="empty">자료 목록을 못 읽었어요. run_office.command 로 열어주세요.</li>'; return; }
  const refs = Object.entries(m.references || {}).flatMap(([k, v]) => v.map(f => ({ ...f, kind: k })));
  const KIND = { character: '캐릭터', style: '화풍', background: '배경', general: '레퍼런스' };
  const row = (icon, label, f) => `<li data-path="${esc(f.path)}"><span class="ico">${icon}</span><span class="nm">${esc(f.name)}</span><span class="tag">${label}</span></li>`;
  const items = [
    m.music ? row('🎵', '원본 음원', m.music) : '<li class="warn">🎵 원본 음원 없음 — 파일 이름에 Music 을 넣어주세요</li>',
    ...(m.lyrics || []).map(f => row('📝', '가사', f)),
    ...(m.plan || []).map(f => row('📋', '기획안', f)),
    ...refs.map(f => row('🎨', KIND[f.kind] || f.kind, f)),
    ...(m.other_audio || []).map(f => row('🎧', '기타 음원', f)),
  ];
  el.innerHTML = items.join('');
  el.querySelectorAll('li[data-path]').forEach(li => li.onclick = () => showViewer('📥 원본 자료', [li.dataset.path], null));
}

/* ---------- 📂 결과물 보관함 ---------- */
const RESULT_GROUPS = [
  { key: '01_bible/', title: '🎨 Stage 1 · 캐릭터 바이블' },
  { key: '02_preprod/', title: '🎵 Stage 2~4 · 음원분석 · 시나리오 · 콘티' },
  { key: '04_shots/', title: '🎞️ Stage 5 · 컷' },
  { key: '05_postprod/', title: '🎬 Stage 6 · 편집' },
  { key: '03_progress/', title: '📌 진행 기록' },
];
const FILE_ICON = f => IMG_EXT.includes(EXT(f)) ? '🖼️' : VIDEO_EXT.includes(EXT(f)) ? '🎥' : AUDIO_EXT.includes(EXT(f)) ? '🎧'
  : EXT(f) === 'csv' ? '📊' : EXT(f) === 'json' ? '🧾' : '📄';
let selectedResult = null, resultSig = '';
function ago(ts) {
  const m = Math.floor((Date.now() / 1000 - ts) / 60);
  return m < 1 ? '방금' : m < 60 ? `${m}분 전` : m < 1440 ? `${Math.floor(m / 60)}시간 전` : `${Math.floor(m / 1440)}일 전`;
}
async function renderResults() {
  let files = [];
  try { const r = await fetch('/api/outputs', { cache: 'no-store' }); if (r.ok) files = await r.json(); } catch {}
  const NEW_SEC = 30 * 60;
  const fresh = files.filter(f => Date.now() / 1000 - f.mtime < NEW_SEC).length;
  $('#newBadge').textContent = fresh || '';
  $('#newBadge').style.display = fresh ? '' : 'none';
  const sig = JSON.stringify(files.map(f => [f.path, f.mtime])) + '|' + selectedResult;
  if (sig === resultSig) return;            // 바뀐 게 없으면 그대로
  const changedSelected = selectedResult && !resultSig.includes(JSON.stringify([selectedResult, files.find(f => f.path === selectedResult)?.mtime]));
  resultSig = sig;
  $('#resultTree').innerHTML = files.length ? RESULT_GROUPS.map(g => {
    const list = files.filter(f => f.path.startsWith(g.key));
    if (!list.length) return '';
    return `<div class="res-group"><div class="res-gtitle">${g.title}</div>${list.map(f => `
      <div class="res-item ${f.path === selectedResult ? 'active' : ''}" data-path="${esc(f.path)}">
        <span>${FILE_ICON(f.path)}</span>
        <span class="nm">${esc(f.path.slice(g.key.length))}</span>
        ${Date.now() / 1000 - f.mtime < NEW_SEC ? '<span class="newtag">NEW</span>' : ''}
        <small>${ago(f.mtime)}</small>
      </div>`).join('')}</div>`;
  }).join('') : '<p class="empty">아직 직원들이 만든 결과물이 없어요.<br>작업이 끝나면 여기에 자동으로 나타나요.</p>';
  document.querySelectorAll('.res-item').forEach(el => el.onclick = () => openResult(el.dataset.path));
  if (changedSelected) openResult(selectedResult);   // 보고 있던 파일이 고쳐지면 새 내용으로
}
function openResult(path) {
  selectedResult = path;
  document.querySelectorAll('.res-item').forEach(el => el.classList.toggle('active', el.dataset.path === path));
  const a = $('#resOpen');
  a.href = path.split('/').map(encodeURIComponent).join('/'); a.classList.remove('hidden');
  showFile(path, $('#resBody'), $('#resPath'));
  resultSig = resultSig.split('|')[0] + '|' + path;
  renderResultDecision(path);
}

/* 지금 보는 파일이 결재 대기 카드에 묶여 있으면, 그 자리에서 승인/수정/반려 */
function approvalForPath(path) {
  const list = (DATA.approvals || []).slice().sort((x, y) => new Date(y.created_at) - new Date(x.created_at));
  return list.find(a => [...(a.files || []), a.file, a.image].filter(Boolean)
    .some(p => p === path || (p.endsWith('/') && path.startsWith(p))));
}
function renderResultDecision(path) {
  const box = $('#resDecision');
  const a = path && approvalForPath(path);
  if (!a) { box.classList.add('hidden'); box.innerHTML = ''; return; }
  box.classList.remove('hidden');
  if (a.status !== 'approved') {
    box.innerHTML = `<span>📮 ${a.status === 'pending' ? '결재 대기' : STATUS_LABEL[a.status]}: <b>${esc(a.title)}</b></span>
      <button class="btn ok" data-act="approved">승인</button>
      <button class="btn rev" data-act="revision">수정 요청</button>
      <button class="btn no" data-act="rejected">반려</button>`;
    box.querySelectorAll('.btn').forEach(b => b.onclick = async () => { await decide(a.id, b.dataset.act); renderResultDecision(path); });
  } else {
    box.innerHTML = `<span>📮 ${esc(a.title)} — <span class="tagc st-${esc(a.status)}">${esc(STATUS_LABEL[a.status] || a.status)}</span>
      ${a.status === 'revision' ? ' · 담당 직원이 수정본을 만들면 새 결재 카드가 올라와요' : ''}</span>`;
  }
}

function closeViewer() { $('#viewer').classList.add('hidden'); $('#viewer .v-body').innerHTML = ''; }

document.body.insertAdjacentHTML('beforeend', `
  <div class="viewer hidden" id="viewer">
    <div class="v-panel">
      <div class="v-head"><span class="v-title"></span><button class="v-close" title="닫기">✕</button></div>
      <div class="v-tabs"></div>
      <div class="v-path"></div>
      <div class="v-body"></div>
      <div class="v-actions"></div>
    </div>
  </div>`);
$('#viewer .v-close').onclick = closeViewer;
$('#viewer').addEventListener('click', e => { if (e.target.id === 'viewer') closeViewer(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeViewer(); });

function flashCard(id) {
  const el = document.getElementById('card-' + id);
  if (!el) return;
  el.scrollIntoView({ behavior: 'smooth', block: 'center' });
  el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1500);
}

/* 승인/수정/반려 → server.py 가 data.json 과 progress.json 에 저장 */
async function decide(id, decision) {
  let note = '';
  if (decision !== 'approved') {
    note = prompt(decision === 'revision' ? '어떤 점을 고치면 될까요?' : '반려 이유를 적어주세요 (선택)') ;
    if (note === null) return;   // 취소
  }
  try {
    const res = await fetch('/api/decision', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, decision, note })
    });
    if (!res.ok) throw new Error(await res.text());
    toast({ approved: '✅ 승인했어요!', revision: '✏️ 수정 요청을 보냈어요', rejected: '⛔ 반려했어요' }[decision]);
    await load();
  } catch (e) {
    toast('저장 실패: run_office.command 로 오피스를 열어야 버튼이 동작해요');
  }
}

/* ===========================================================
   3) 대시보드 그리기
   =========================================================== */
function renderDashboard() {
  const s = computeStats();
  const h = Math.floor(s.savedMin / 60), m = s.savedMin % 60;
  $('#statRow').innerHTML = `
    <div class="stat"><div class="label">✅ 오늘 완료 업무</div><div class="num">${s.todayDone}<small>건</small></div><div class="sub">logs 의 done + deploy</div></div>
    <div class="stat"><div class="label">📮 승인 대기</div><div class="num">${s.pending}<small>건</small></div><div class="sub">감독실 결재함</div></div>
    <div class="stat"><div class="label">🚀 자동 배포</div><div class="num">${s.todayDeploy}<small>건</small></div><div class="sub">이번 주 ${s.weekDeploy}건</div></div>
    <div class="stat"><div class="label">⏱️ 이번 주 아낀 시간</div><div class="num">${h}<small>시간</small> ${m}<small>분</small></div><div class="sub">${s.weekDone}건 × ${s.perMin}분</div></div>`;

  // 에너지 바
  const budget = DATA.settings?.energy_daily_budget_tokens || 300000;
  const src = DATA.usage_summary;
  $('#usageSource').textContent = src
    ? `· 마지막 측정 ${hm(src.updated_at)} · 하루 한도 ${(budget / 1000).toFixed(0)}k 토큰`
    : `· 하루 한도 ${(budget / 1000).toFixed(0)}k 토큰 (예시 데이터)`;
  $('#energyBars').innerHTML = DATA.employees.map(emp => {
    const en = energyOf(emp);
    return `
      <div class="energy-row">
        <div class="who">${esc(emp.name)}<small>${esc(teamOf(emp).name || '')}</small></div>
        <div class="ebar ${en.hot ? 'hot' : ''}"><i style="width:${en.pct}%"></i>
          ${en.hot ? '<span class="tired-bubble">휴식 필요 😵</span>' : ''}</div>
        <div class="pct ${en.hot ? 'hot' : ''}">${en.pct}%<br><small>${(en.tokens / 1000).toFixed(1)}k</small></div>
      </div>`;
  }).join('') + (src && src.total_tokens_today != null
    ? `<p class="hint">🧮 오늘 클로드 코드 전체 사용량: ${(src.total_tokens_today / 1000).toFixed(1)}k 토큰 (${esc(src.source || '')})</p>` : '');

  // 요일별 그래프
  const days = ['월', '화', '수', '목', '금', '토', '일'];
  const max = Math.max(1, ...s.byDay);
  $('#weekChart').innerHTML = s.byDay.map((v, i) => `
    <div class="week-col ${i === s.todayIdx ? 'today' : ''}">
      <div class="v">${v}</div><div class="bar" style="height:${(v / max) * 170}px"></div>
    </div>`).join('');
  const labels = document.querySelector('.week-labels') || Object.assign(document.createElement('div'), { className: 'week-labels' });
  labels.innerHTML = days.map((d, i) => `<span class="${i === s.todayIdx ? 'today' : ''}">${d}</span>`).join('');
  $('#weekChart').after(labels);
  $('#weekHint').textContent = `이번 주 처리 ${s.weekDone}건 · 노란 막대 = 오늘`;
}

/* ===========================================================
   데이터 읽기 + 화면 전환
   =========================================================== */
async function load() {
  try {
    const res = await fetch('data.json?t=' + Date.now(), { cache: 'no-store' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    DATA = await res.json();
  } catch (e) {
    const n = $('#notice');
    n.classList.remove('hidden');
    n.innerHTML = location.protocol === 'file:'
      ? '⚠️ 파일을 더블클릭으로 바로 열면 브라우저 보안 때문에 <code>data.json</code>을 못 읽어요.<br>폴더 안의 <code>run_office.command</code>를 더블클릭해서 열어주세요.'
      : `⚠️ data.json을 읽지 못했어요 (${esc(e.message)}). 쉼표·따옴표가 빠지지 않았는지 확인해 주세요.`;
    return;
  }
  try {
    const p = await fetch('03_progress/progress.json?t=' + Date.now(), { cache: 'no-store' });
    PROGRESS = p.ok ? await p.json() : null;
  } catch { PROGRESS = null; }

  $('#notice').classList.add('hidden');
  await preloadImages(DATA);

  $('#studioName').textContent = DATA.studio?.name || 'AI 오피스';
  $('#studioSub').textContent = `${DATA.studio?.project || ''} · ${DATA.studio?.subtitle || ''}`;
  const stage = PROGRESS?.current_stage || DATA.studio?.current_stage;
  $('#stageChip').textContent = STAGE_NAMES[stage] || stage || '';
  const pending = (DATA.approvals || []).filter(a => a.status === 'pending').length;
  $('#tabBadge').textContent = pending;
  $('#tabBadge').style.display = pending ? '' : 'none';
  $('#updatedAt').textContent = '마지막 업데이트 ' + (DATA.updated_at ? new Date(DATA.updated_at).toLocaleString('ko-KR') : '-');

  renderOffice();
  renderDirector();
  renderDashboard();
  renderInputs();
  renderResults();
  if (selectedResult) renderResultDecision(selectedResult);
}

function switchView(name) {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.view === name));
  document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + name));
  try { localStorage.setItem('office.view', name); } catch {}
}
document.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => switchView(t.dataset.view)));
document.querySelectorAll('.filter').forEach(f => f.addEventListener('click', () => {
  approvalFilter = f.dataset.filter; directorSig = '';
  document.querySelectorAll('.filter').forEach(x => x.classList.toggle('active', x === f));
  renderDirector();
}));

$('#brandIcon').innerHTML = mochiSVG('#5EE6C0');
try { const v = localStorage.getItem('office.view'); if (v) switchView(v); } catch {}
load();
setInterval(load, 5000);


/* ===========================================================
   💬 지령 채팅
   =========================================================== */
let chatSig = '';
async function renderChat() {
  let rows = [];
  try { const r = await fetch('/api/chat', { cache: 'no-store' }); if (r.ok) rows = await r.json(); } catch { return; }
  const unread = rows.filter(r => r.from === 'claude').length;
  const sig = JSON.stringify(rows.map(r => [r.id, r.status]));
  if (sig === chatSig) return;
  chatSig = sig;
  const ST = { new: '⏳ 접수됨', working: '🔧 처리 중', done: '✅ 처리 완료' };
  const box = $('#chatMsgs');
  box.innerHTML = rows.length ? rows.map(r => `
    <div class="msg ${r.from}">
      <div class="who">${r.from === 'director' ? '🎬 감독' : '🤖 Claude'} · ${hm(r.time)}
        ${r.from === 'director' ? `<span class="st">${ST[r.status] || ''}</span>` : ''}</div>
      <div class="txt">${esc(r.text)}</div>
    </div>`).join('') : '<p class="empty">아직 대화가 없어요. 아래에 지령을 적어 보내보세요.</p>';
  box.scrollTop = box.scrollHeight;
  $('#chatFab').textContent = `💬 지령${rows.some(r => r.from === 'director' && r.status !== 'done') ? ' ⏳' : ''}`;
}
$('#chatFab').onclick = () => { $('#chat').classList.toggle('hidden'); chatSig = ''; renderChat(); };
$('#chatClose').onclick = () => $('#chat').classList.add('hidden');
$('#chatForm').onsubmit = async e => {
  e.preventDefault();
  const text = $('#chatInput').value.trim();
  if (!text) return;
  try {
    const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text }) });
    if (!r.ok) throw new Error();
    $('#chatInput').value = ''; chatSig = ''; renderChat();
    toast('📨 지령 접수! 10분 안에 처리돼요');
  } catch { toast('보내기 실패: run_office.command 로 오피스를 다시 켜주세요'); }
};
$('#chatInput').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) $('#chatForm').requestSubmit(); });

/* ===========================================================
   🎥 제작 (Gemini)
   =========================================================== */
let SHOTS = [], shotsLoaded = false;
async function renderMake() {
  if (!shotsLoaded) {
    try { SHOTS = await (await fetch('/api/shots', { cache: 'no-store' })).json(); } catch { SHOTS = []; }
    shotsLoaded = true;
    $('#shotSelect').innerHTML = SHOTS.length ? SHOTS.map(r => `<option value="${esc(r.shot_id)}">Shot_${pad(r.shot_id)} · ${esc(r.start_time)}~${esc(r.end_time)}초 · ${esc((r.action || '').slice(0, 28))}</option>`).join('')
      : '<option>시나리오가 아직 없어요</option>';
    showShotInfo();
  }
  await loadShotPrompt();
}
let lastPromptShot = null;
async function loadShotPrompt(force) {
  const n = $('#shotSelect').value;
  let j;
  try { j = await (await fetch('/api/make/prompt?shot=' + encodeURIComponent(n), { cache: 'no-store' })).json(); } catch { return; }
  $('#makeLock').hidden = !j.locked;
  ['#makePrompt', '#makeAI', '#makeUpload'].forEach(id => $(id).hidden = !!j.locked);
  if (j.locked) return;
  if (force || lastPromptShot !== n || !$('#appPrompt').value) $('#appPrompt').value = j.prompt || '';
  $('#aiSrc').textContent = j.source === 'video-team' ? '· 애니메이터 작성' : '· 콘티 기반 자동';
  lastPromptShot = n;
  $('#promptSrc').textContent = (j.files || []).some(f => f.endsWith('shot.json')) ? '· 컷 설계도 있음' : '· 설계도 아직 없음';
  $('#shotFiles').innerHTML = (j.files || []).filter(f => /\.(mp4|mov|webm|png|jpe?g)$/i.test(f)).map(f =>
    `<li><a href="#" data-f="${esc(f)}">${esc(f.split('/').pop())}</a></li>`).join('') || '<li class="empty">아직 올린 영상이 없어요.</li>';
  $('#shotFiles').querySelectorAll('a[data-f]').forEach(a => a.onclick = e => { e.preventDefault(); showViewer('🎥 ' + a.textContent, [a.dataset.f], approvalForPath(a.dataset.f)); });
}
function showShotInfo() {
  const r = SHOTS.find(x => String(x.shot_id) === $('#shotSelect').value);
  $('#shotInfo').innerHTML = r ? `
    <div><b>⏱ ${esc(r.start_time)} → ${esc(r.end_time)}초 (${esc(r.duration_sec)}초)</b></div>
    ${r.lyric ? `<div>🎵 ${esc(r.lyric)}</div>` : ''}
    <div>🎬 ${esc(r.action)}</div><div>💗 ${esc(r.emotion)}</div>` : '';
}
$('#shotSelect').onchange = () => { showShotInfo(); loadShotPrompt(true); };
$('#copyPrompt').onclick = async () => {
  try { await navigator.clipboard.writeText($('#appPrompt').value); } catch { $('#appPrompt').select(); document.execCommand('copy'); }
  toast('📋 복사했어요! 캐릭터 시트도 함께 첨부하세요');
};
$('#mkRender').onclick = async () => {
  const n = $('#shotSelect').value, note = $('#shotNote').value.trim();
  const text = `Shot ${n} 영상 만들어 (자체 엔진 렌더 → 아트검수 → 결재함)` + (note ? `\n추가 지시: ${note}` : '');
  const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text }) });
  if (!r.ok) return toast('실패: 오피스를 다시 켜주세요');
  $('#shotNote').value = '';
  toast('🎬 애니메이터 출동! 💬 지령창에서 진행 상황을 볼 수 있어요');
  renderChat();
};
$('#mkUpload').onclick = async () => {
  const f = $('#mkFile').files[0];
  if (!f) return toast('먼저 영상 파일을 골라 주세요');
  const kind = f.type.startsWith('image') ? 'image' : 'video';
  toast('⬆️ 올리는 중…');
  const r = await fetch(`/api/import?shot=${encodeURIComponent($('#shotSelect').value)}&kind=${kind}`, { method: 'POST', body: f });
  if (!r.ok) return toast('실패: ' + await r.text());
  const j = await r.json();
  $('#mkFile').value = '';
  toast('✅ ' + j.saved + ' 저장 — 감독실 결재함에 올렸어요');
  loadShotPrompt();
};
renderChat(); renderMake();
setInterval(() => { renderChat(); if (document.querySelector('#view-make.active')) renderMake(); }, 4000);
