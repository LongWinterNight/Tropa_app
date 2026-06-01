/* «Тропа» — интерактивный варфрейм. Vanilla JS, без сборки и зависимостей.
   Работает из file:// и из http.server. Без анимаций, серый wireframe. */
'use strict';

// ---------- Демо-данные ----------
const TRIP = {
  title: 'Вулканы Камчатки',
  dates: '12–22 августа 2026',
  meeting: 'Петропавловск-Камчатский',
  guide: 'Евгений Смолин',
  participantsCount: 9,
};

const GEAR = {
  boots:    { title: 'Треккинговые ботинки', desc: 'Высокие, с жёсткой подошвой и поддержкой голеностопа.', req: 'Разношенные заранее (мин. 2–3 выхода), мембрана, защита от влаги.' },
  backpack: { title: 'Рюкзак 60–80 л', desc: 'Основной экспедиционный рюкзак с грузовым поясом.', req: 'Объём 60–80 л, анатомическая спинка, дождевой чехол.' },
  sleeping: { title: 'Спальник', desc: 'Спальный мешок под ночные температуры около 0°C.', req: 'Комфорт −5…0°C, компрессионный мешок.' },
  jacket:   { title: 'Мембранная куртка', desc: 'Защита от ветра и дождя на открытых склонах.', req: 'Водо-/ветрозащита, проклеенные швы, капюшон.' },
  firstaid: { title: 'Личная аптечка', desc: 'Базовый набор + личные препараты.', req: 'Пластыри от мозолей, обезболивающее, индивидуальные лекарства.' },
};

const CHECKLIST = [
  { cat: 'Обувь',      items: [
    { id: 'boots', title: 'Треккинговые ботинки', req: true,  gear: 'boots' },
    { id: 'sandals', title: 'Сменная обувь / сандалии', req: false },
  ]},
  { cat: 'Снаряжение', items: [
    { id: 'backpack', title: 'Рюкзак 60–80 л', req: true,  gear: 'backpack' },
    { id: 'sleeping', title: 'Спальник (комфорт 0°C)', req: true, gear: 'sleeping' },
    { id: 'mat', title: 'Коврик', req: false },
    { id: 'poles', title: 'Треккинговые палки', req: false },
  ]},
  { cat: 'Одежда',     items: [
    { id: 'jacket', title: 'Мембранная куртка', req: true, gear: 'jacket' },
    { id: 'thermal', title: 'Термобельё', req: false },
  ]},
  { cat: 'Аптечка',    items: [
    { id: 'firstaid', title: 'Личная аптечка', req: true, gear: 'firstaid' },
  ]},
  { cat: 'Документы',  items: [
    { id: 'passport', title: 'Паспорт', req: true },
    { id: 'insurance', title: 'Страховка', req: false },
  ]},
];

const ROUTE = [
  { day: 'Д1', title: 'Заброска к подножию', dist: '6 км', asc: '+300 м', time: '3 ч' },
  { day: 'Д2', title: 'Авачинский перевал', dist: '12 км', asc: '+900 м', time: '7 ч' },
  { day: 'Д3', title: 'Восхождение', dist: '9 км', asc: '+1200 м', time: '8 ч' },
  { day: 'Д4', title: 'Долина гейзеров (трансфер)', dist: '—', asc: '—', time: 'день' },
];

const MEMBERS = [
  { name: 'Анна', city: 'Москва', pct: 80 },
  { name: 'Игорь', city: 'Казань', pct: 60 },
  { name: 'Лена', city: 'Новосибирск', pct: 100 },
  { name: 'Пётр', city: 'СПб', pct: 30 },
  { name: 'Маша', city: 'Сочи', pct: 50 },
];

const STATUSES = ['none', 'need', 'in_progress', 'have'];
const STATUS_GLYPH = { none: '', need: '·', in_progress: '◐', have: '✓' };
const STATUS_CLASS = { none: '', need: 's-need', in_progress: 's-progress', have: 's-have' };
const STATUS_NEXT = { none: 'need', need: 'in_progress', in_progress: 'have', have: 'none' };

// ---------- Состояние ----------
const initState = () => ({
  role: 'participant',
  screen: 'P1',
  tab: 'overview',
  joined: false,
  itemStatus: {},      // id -> status (для текущего участника)
  ticketCity: '',
  ticketAlert: false,
});
let S = initState();

// ---------- Экраны ----------
const SCREENS = {
  participant: [
    ['P1', 'Вход / Join'],
    ['P2', 'Обзор похода'],
    ['P3', 'Чек-лист'],
    ['P5', 'Маршрут'],
    ['P6', 'Билеты'],
  ],
  guide: [
    ['G1', 'Создание похода'],
    ['G2', 'Сводка готовности'],
    ['G3', 'Чек-лист (вид гида)'],
  ],
};

// ---------- Утилиты ----------
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;' }[c]));

function myProgress() {
  const all = CHECKLIST.flatMap(c => c.items);
  const have = all.filter(i => S.itemStatus[i.id] === 'have').length;
  return { have, total: all.length, pct: Math.round(have / all.length * 100) };
}

// ---------- Рендер каркаса ----------
function renderNav() {
  $('screenNav').innerHTML = SCREENS[S.role].map(([id, name]) =>
    `<button class="nav-item ${S.screen===id?'is-active':''}" data-screen="${id}">
       <span class="tag">${id}</span>${name}</button>`).join('');
}

function renderTabbar() {
  const tabScreens = ['P2','P3','P5','P6'];
  const show = S.role === 'participant' && S.joined && tabScreens.includes(S.screen);
  const bar = $('tabbar');
  bar.hidden = !show;
  if (!show) return;
  const tabs = [
    ['overview','Обзор','▢','P2'],
    ['checklist','Чек-лист','☑','P3'],
    ['route','Маршрут','◵','P5'],
    ['tickets','Билеты','✈','P6'],
  ];
  bar.innerHTML = tabs.map(([key,label,ic,scr]) =>
    `<button class="tab ${S.screen===scr?'is-active':''}" data-tabscreen="${scr}">
       <span class="ic">${ic}</span>${label}</button>`).join('');
}

function setTopbar(title, sub, back) {
  $('topbar').innerHTML =
    (back ? `<button class="back" data-back="${back}">‹</button>` : '') +
    `<div><div>${esc(title)}</div>${sub?`<div class="sub">${esc(sub)}</div>`:''}</div>`;
}

function setMainButton(label, action) {
  const b = $('mainButton');
  if (!label) { b.hidden = true; return; }
  b.hidden = false; b.textContent = label; b.dataset.action = action;
}

// ---------- Рендер экранов ----------
function render() {
  renderNav();
  const scr = $('screen');
  const r = SCREEN_RENDER[S.screen];
  scr.innerHTML = r ? r() : '<div class="note">Экран в разработке</div>';
  renderTabbar();
  scr.scrollTop = 0;
}

const SCREEN_RENDER = {
  // ---- Участник ----
  P1() {
    setTopbar('Приглашение в поход', '', null);
    setMainButton('Присоединиться', 'join');
    return `
      <div class="ph cover">обложка похода</div>
      <div class="h2">${TRIP.title}</div>
      <div class="meta">${TRIP.dates} · сбор: ${TRIP.meeting}</div>
      <div class="card">
        <div class="row"><div class="avatar">Г</div>
          <div><b>${TRIP.guide}</b><div class="small muted">гид · приглашает вас в поход</div></div></div>
      </div>
      <div class="note">Вы войдёте как <b>вы из Telegram</b> — имя и фото подставятся автоматически.
      Регистрация и пароли не нужны.</div>
      <div class="section-title">что внутри</div>
      <div class="card">🎒 Чек-лист снаряжения с рекомендациями<br>🗺️ Маршрут и точки интереса<br>✈️ Подбор билетов из вашего города</div>
    `;
  },
  P2() {
    setTopbar(TRIP.title, TRIP.dates, null);
    setMainButton('Перейти к чек-листу', 'goChecklist');
    const p = myProgress();
    return `
      <div class="ph cover">карта / обложка</div>
      <div class="section-title">мой прогресс сборов</div>
      <div class="progress"><i style="width:${p.pct}%"></i></div>
      <div class="progress-label">${p.have} из ${p.total} собрано (${p.pct}%)</div>
      <div class="section-title">о походе</div>
      <div class="card">📍 Сбор: <b>${TRIP.meeting}</b><br>📅 ${TRIP.dates}<br>👥 Участников: ${TRIP.participantsCount}<br>🧭 Гид: ${TRIP.guide}</div>
      <div class="section-title">готовность группы</div>
      <div class="card">
        ${MEMBERS.slice(0,3).map(m=>`<div class="row" style="margin:6px 0"><div class="avatar">${esc(m.name[0])}</div>
          <div class="who" style="flex:1">${esc(m.name)}</div>
          <div class="mini-progress"><div class="progress"><i style="width:${m.pct}%"></i></div></div></div>`).join('')}
        <div class="small muted" style="margin-top:6px">…и ещё ${TRIP.participantsCount-3} участников</div>
      </div>`;
  },
  P3() {
    setTopbar('Чек-лист снаряжения', `${myProgress().have}/${myProgress().total} собрано`, null);
    setMainButton(null);
    return `
      <div class="statuskey">
        <span><i class="dot s-need"></i> нужно</span>
        <span><i class="dot s-progress"></i> в процессе</span>
        <span><i class="dot s-have"></i> есть</span>
      </div>
      <div class="note small">Тапните по кружку слева — статус переключается. «!» — обязательное снаряжение.</div>
      ${CHECKLIST.map(c=>`
        <div class="section-title">${esc(c.cat)}</div>
        <div class="card" style="padding:4px 12px">
          ${c.items.map(it=>{
            const st = S.itemStatus[it.id] || 'none';
            return `<div class="item">
              <button class="status ${STATUS_CLASS[st]}" data-toggle="${it.id}">${STATUS_GLYPH[st]}</button>
              <span class="title">${esc(it.title)}</span>
              ${it.req?'<span class="req">!</span>':''}
              ${it.gear?`<button class="chev" data-gear="${it.gear}">›</button>`:''}
            </div>`;
          }).join('')}
        </div>`).join('')}
      <div class="pay-hint">💡 Премиум (Telegram Stars): расширенные гайды по снаряжению и оффлайн-доступ — точка входа в монетизацию B.</div>
    `;
  },
  P5() {
    setTopbar('Маршрут', `${ROUTE.length} этапа · ${TRIP.dates}`, null);
    setMainButton(null);
    return `
      <div class="ph cover">карта маршрута (плейсхолдер)</div>
      <div class="note small">Точки интереса с заметками (вода, стоянки, опасности) — на UI-стадии. Сейчас — структура.</div>
      ${ROUTE.map(s=>`<div class="stage-row">
        <div class="day">${esc(s.day)}</div>
        <div><b>${esc(s.title)}</b><div class="stats">${s.dist} · ${s.asc} · ${s.time}</div></div>
      </div>`).join('')}
      <div class="pay-hint">💡 Разовый гайд маршрута / оффлайн-карта за Stars — монетизация C.</div>
    `;
  },
  P6() {
    setTopbar('Билеты', `${TRIP.meeting}`, null);
    setMainButton(S.ticketAlert ? 'Перейти к покупке' : 'Включить отслеживание', 'ticketAction');
    return `
      <div class="note">Дешёвые билеты разбирают за час. Настройте отслеживание — пришлём пуш в Telegram, когда они появятся.</div>
      <div class="field"><label>Ваш город вылета</label>
        <input id="cityInput" placeholder="напр. Москва" value="${esc(S.ticketCity)}"></div>
      <div class="field"><label>Куда</label>
        <input value="${esc(TRIP.meeting)}" disabled></div>
      ${S.ticketAlert ? `
        <div class="card"><b>🔔 Отслеживание включено</b>
          <div class="small muted" style="margin:6px 0">${esc(S.ticketCity||'ваш город')} → ${esc(TRIP.meeting)}</div>
          <div class="row" style="justify-content:space-between">
            <span>Найдено: <b>от 18 900 ₽</b></span>
            <span class="req">цена ↓</span>
          </div>
        </div>
        <div class="pay-hint">💡 Ссылка на покупку — партнёрская (комиссия), монетизация D. Реальной оплаты в варфрейме нет.</div>
      ` : `<div class="ph" style="height:80px">состояние «алерт не настроен»</div>`}
    `;
  },

  // ---- Гид ----
  G1() {
    setTopbar('Новый поход', 'шаг 1 из 3', null);
    setMainButton('Создать и получить ссылку', 'createTrip');
    return `
      <div class="stepper">
        <div class="st is-active">1 · Инфо</div>
        <div class="st">2 · Чек-лист</div>
        <div class="st">3 · Ссылка</div>
      </div>
      <div class="field"><label>Название похода</label><input value="${esc(TRIP.title)}"></div>
      <div class="field"><label>Даты</label><input value="${esc(TRIP.dates)}"></div>
      <div class="field"><label>Точка сбора</label><input value="${esc(TRIP.meeting)}"></div>
      <div class="field"><label>Шаблон чек-листа</label>
        <select><option>Горный поход / восхождение (готовый)</option><option>Пустой</option></select></div>
      <div class="note small">Готовый шаблон экономит время — можно отредактировать после создания.</div>
      <div class="pay-hint">💡 Бесплатно до выезда; Pro-доступ к сводке группы — оплата гида (монетизация A).</div>
    `;
  },
  G2() {
    setTopbar('Готовность группы', `${TRIP.participantsCount} участников`, null);
    setMainButton('Напомнить отстающим', 'nudgeAll');
    const avg = Math.round(MEMBERS.reduce((a,m)=>a+m.pct,0)/MEMBERS.length);
    const lagging = MEMBERS.filter(m=>m.pct<50).length;
    return `
      <div class="section-title">средняя готовность группы</div>
      <div class="progress"><i style="width:${avg}%"></i></div>
      <div class="progress-label">${avg}% · ${lagging} участник(а) отстают (&lt;50%)</div>
      <div class="section-title">участники</div>
      <div class="card" style="padding:4px 12px">
        ${MEMBERS.map(m=>`<div class="member">
          <div class="avatar">${esc(m.name[0])}</div>
          <div class="who">${esc(m.name)}<br><small>${esc(m.city)}</small></div>
          <div class="mini-progress"><div class="progress"><i style="width:${m.pct}%"></i></div>
            <div class="progress-label">${m.pct}%</div></div>
          <button class="btn-ghost" data-nudge="${esc(m.name)}">Напомнить</button>
        </div>`).join('')}
      </div>
      <div class="note small">«Напомнить» отправляет участнику сообщение от бота в Telegram.</div>
    `;
  },
  G3() {
    setTopbar('Чек-лист похода', 'вид гида · редактирование', null);
    setMainButton('Добавить пункт', 'addItem');
    return `
      <div class="note small">Гид управляет составом чек-листа: пункты, категории, обязательность, рекомендации.</div>
      ${CHECKLIST.map(c=>`
        <div class="section-title">${esc(c.cat)}</div>
        <div class="card" style="padding:4px 12px">
          ${c.items.map(it=>`<div class="item">
            <span class="title">${esc(it.title)} ${it.req?'<span class="req">!</span>':''}</span>
            ${it.gear?'<span class="small muted">есть рекомендация</span>':'<span class="small muted">+ рекомендация</span>'}
            <button class="chev">⋯</button>
          </div>`).join('')}
        </div>`).join('')}
    `;
  },
};

// ---------- Боттом-шит (карточка снаряжения) ----------
function openSheet(gearId) {
  const g = GEAR[gearId]; if (!g) return;
  $('sheet').innerHTML = `
    <div class="grip"></div>
    <div class="h2">${esc(g.title)}</div>
    <p class="muted">${esc(g.desc)}</p>
    <div class="ph" style="height:90px;margin:10px 0">фото снаряжения</div>
    <div class="section-title">на что смотреть</div>
    <div class="card">${esc(g.req)}</div>
    <button class="main-button" style="width:100%;border-radius:10px" data-buy="${gearId}">Где купить (партнёр)</button>
    <div class="pay-hint">💡 Партнёрская ссылка на снаряжение — монетизация E.</div>
    <button class="btn-ghost" style="width:100%;margin-top:10px" data-closesheet="1">Закрыть</button>`;
  $('sheetBackdrop').hidden = false;
}
function closeSheet(){ $('sheetBackdrop').hidden = true; }

// ---------- Навигация / действия ----------
function go(screen){ S.screen = screen; render(); }

function setRole(role){
  S.role = role;
  S.screen = role === 'participant' ? 'P1' : 'G1';
  document.querySelectorAll('.role-btn').forEach(b=>b.classList.toggle('is-active', b.dataset.role===role));
  render();
}

const ACTIONS = {
  join(){ S.joined = true; go('P2'); },
  goChecklist(){ go('P3'); },
  ticketAction(){
    const inp = $('cityInput'); if (inp) S.ticketCity = inp.value;
    if (!S.ticketAlert){ S.ticketAlert = true; render(); }
    else { alert('Демо: переход к партнёрской покупке билета (вне варфрейма).'); }
  },
  createTrip(){ alert('Демо: поход создан. Ссылка t.me/tropa_bot/app?startapp=trip123 скопирована — гид кидает её в TG-чат группы.'); go('G2'); },
  nudgeAll(){ alert('Демо: всем отстающим отправлено напоминание от бота.'); },
  addItem(){ alert('Демо: добавление пункта чек-листа (редактор — на UI-стадии).'); },
};

// ---------- Обработчики ----------
document.addEventListener('click', (e) => {
  const t = e.target.closest('[data-role],[data-screen],[data-tabscreen],[data-back],[data-toggle],[data-gear],[data-action],[data-nudge],[data-closesheet],[data-buy]');
  if (!t) return;
  const d = t.dataset;
  if (d.role) return setRole(d.role);
  if (d.screen) return go(d.screen);
  if (d.tabscreen) return go(d.tabscreen);
  if (d.back) return go(d.back);
  if (d.toggle){ const cur = S.itemStatus[d.toggle]||'none'; S.itemStatus[d.toggle]=STATUS_NEXT[cur]; return render(); }
  if (d.gear) return openSheet(d.gear);
  if (d.closesheet) return closeSheet();
  if (d.buy){ alert('Демо: переход к партнёрскому магазину снаряжения.'); return; }
  if (d.nudge){ alert('Демо: «'+d.nudge+'» получит напоминание от бота.'); return; }
  if (d.action && ACTIONS[d.action]) return ACTIONS[d.action]();
});

$('mainButton').addEventListener('click', () => {
  const a = $('mainButton').dataset.action;
  if (a && ACTIONS[a]) ACTIONS[a]();
});
$('sheetBackdrop').addEventListener('click', (e)=>{ if (e.target.id==='sheetBackdrop') closeSheet(); });
$('resetBtn').addEventListener('click', ()=>{ const role=S.role; S=initState(); S.role=role; S.screen=role==='participant'?'P1':'G1'; render(); });

// сохраняем введённый город при потере фокуса
document.addEventListener('input', (e)=>{ if (e.target.id==='cityInput') S.ticketCity = e.target.value; });

// ---------- Старт ----------
render();
