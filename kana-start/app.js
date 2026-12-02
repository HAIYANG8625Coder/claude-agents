/* Kana Start — a small, no-build single-page app. Progress lives in localStorage. */
(() => {
  'use strict';
  const D = window.KANA_DATA;
  const app = document.getElementById('app');
  const sheetEl = document.getElementById('sheet');
  const toastEl = document.getElementById('toast');

  // ---------- helpers ----------
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const pct = (n, d) => (d ? Math.round((n / d) * 100) : 0);

  // ---------- storage ----------
  const KEY = 'kanastart:';
  const load = (k, d) => { try { const v = localStorage.getItem(KEY + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const save = (k, v) => { try { localStorage.setItem(KEY + k, JSON.stringify(v)); } catch (e) { /* private mode */ } };

  let progress = load('progress', {});           // item id -> box 0..5 (Leitner)
  const settings = Object.assign({ romaji: true, script: 'hira', dir: 'read' }, load('settings', {}));
  let streak = load('streak', { last: null, count: 0 });
  const MASTER = 3;                               // box >= 3 counts as "learned"

  const box = (id) => progress[id] || 0;
  const saveSettings = () => save('settings', settings);
  const dayStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const today = () => dayStr(new Date());
  const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dayStr(d); };

  function grade(id, ok) {
    progress[id] = ok ? Math.min(5, box(id) + 1) : 0;
    save('progress', progress);
    const t = today();
    if (streak.last !== t) {
      streak = { last: t, count: streak.last === yesterday() ? streak.count + 1 : 1 };
      save('streak', streak);
    }
  }
  const currentStreak = () => (streak.last === today() || streak.last === yesterday() ? streak.count : 0);

  // ---------- speech (browser text-to-speech, ja-JP) ----------
  let jaVoice = null;
  function loadVoices() {
    if (!('speechSynthesis' in window)) return;
    const vs = speechSynthesis.getVoices();
    jaVoice = vs.find((v) => v.lang === 'ja-JP' && /Kyoko|Otoya|Google/i.test(v.name)) || vs.find((v) => v.lang === 'ja-JP') || vs.find((v) => /^ja/i.test(v.lang)) || null;
  }
  if ('speechSynthesis' in window) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
  let warnedVoice = false;
  function speak(text, rate = 0.85) {
    if (!('speechSynthesis' in window)) { toast('Audio is not supported in this browser'); return; }
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'ja-JP';
    if (jaVoice) u.voice = jaVoice;
    else if (!warnedVoice) { warnedVoice = true; toast('No Japanese voice found — add one in your system settings'); }
    u.rate = rate;
    speechSynthesis.speak(u);
  }

  let toastTimer;
  function toast(msg) {
    toastEl.textContent = msg; toastEl.hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { toastEl.hidden = true; }, 2600);
  }

  // ---------- learning items ----------
  const SCRIPT_NAME = { hira: 'Hiragana', kata: 'Katakana' };
  function kanaRows(script, group) {
    return D.kana[group].map((row, r) => row.map((c) => {
      if (!c) return null;
      const [h, romaji] = c;
      const jp = script === 'hira' ? h : D.toKata(h);
      return { id: 'k:' + jp, jp, ans: romaji, romaji, say: jp, kind: 'kana', script, group, row: r, base: h,
        pair: script === 'hira' ? D.toKata(h) : h, hint: script === 'hira' ? D.hints[h] : null };
    }));
  }
  const allKana = (script, group) => kanaRows(script, group).flat().filter(Boolean);
  const WORDS = D.words.map((w) => ({ id: 'w:' + w.kana, jp: w.kanji || w.kana, kana: w.kana, romaji: w.romaji, ans: w.en, en: w.en, cat: w.cat, say: w.kana, kind: 'word' }));
  const learned = (items) => items.filter((i) => box(i.id) >= MASTER).length;

  const SETS = [
    { key: 'hira', label: 'Hiragana', jp: 'ひらがな', sub: 'The 46 basic sounds', items: () => allKana('hira', 'basic') },
    { key: 'kata', label: 'Katakana', jp: 'カタカナ', sub: 'Same sounds, used for foreign words', items: () => allKana('kata', 'basic') },
    { key: 'hira-x', label: 'Hiragana+', jp: 'が・きゃ', sub: 'Voiced sounds and combos', items: () => [...allKana('hira', 'dakuten'), ...allKana('hira', 'yoon')] },
    { key: 'kata-x', label: 'Katakana+', jp: 'ガ・キャ', sub: 'Voiced sounds and combos', items: () => [...allKana('kata', 'dakuten'), ...allKana('kata', 'yoon')] },
    { key: 'words', label: 'First words', jp: 'ことば', sub: `${WORDS.length} everyday words`, items: () => WORDS },
  ];
  const setByKey = (k) => SETS.find((s) => s.key === k);

  // What should a beginner do next? Hiragana row by row, then katakana, then the rest.
  function nextStep() {
    for (const script of ['hira', 'kata']) {
      const rows = kanaRows(script, 'basic');
      for (let r = 0; r < rows.length; r++) {
        const items = rows[r].filter(Boolean);
        if (learned(items) < items.length) return { type: 'row', script, group: 'basic', row: r, items };
      }
    }
    for (const key of ['hira-x', 'kata-x', 'words']) {
      const items = setByKey(key).items();
      if (learned(items) < items.length * 0.8) return { type: 'set', key, items };
    }
    return { type: 'done' };
  }

  // ---------- quiz ----------
  let quiz = null;
  function startQuiz(pool, title, opts = {}) {
    quiz = { pool, others: opts.others || pool, title, dir: opts.dir || settings.dir, total: opts.total || 10,
      n: 0, score: 0, missed: {}, q: null, done: false, intro: opts.intro ? pool.filter((i) => opts.intro.includes(i)) : null, back: opts.back || '#quiz' };
    nextQuestion();
    go('quiz');
  }
  function weightedPick(pool, avoid) {
    const c = pool.length > 1 ? pool.filter((i) => i !== avoid) : pool;
    const ws = c.map((i) => (6 - box(i.id)) ** 2);
    let t = ws.reduce((a, b) => a + b, 0) * Math.random();
    for (let i = 0; i < c.length; i++) { t -= ws[i]; if (t <= 0) return c[i]; }
    return c[c.length - 1];
  }
  function nextQuestion() {
    const item = weightedPick(quiz.pool, quiz.q && quiz.q.item);
    const seen = new Set([item.ans, item.jp]);
    const distract = [];
    // Wrong options come from what's being practiced first, so they look alike and test real recognition.
    for (const o of [...shuffle(quiz.pool), ...shuffle(quiz.others)]) {
      if (distract.length === 3) break;
      if (seen.has(o.ans) || seen.has(o.jp)) continue; // じ/ぢ both read "ji": never show both
      seen.add(o.ans); seen.add(o.jp); distract.push(o);
    }
    quiz.q = { item, options: shuffle([item, ...distract]), picked: null };
  }
  function answer(i) {
    const q = quiz && quiz.q;
    if (!q || q.picked != null || quiz.done || quiz.intro) return;
    q.picked = i;
    const ok = q.options[i] === q.item;
    grade(q.item.id, ok);
    quiz.n++;
    if (ok) quiz.score++; else quiz.missed[q.item.id] = q.item;
    speak(q.item.say);
    render();
    if (ok) { clearTimeout(quiz.timer); quiz.timer = setTimeout(() => { if (route() === 'quiz') advance(); }, 900); }
  }
  function advance() {
    if (!quiz || !quiz.q || quiz.q.picked == null) return;
    clearTimeout(quiz.timer);
    if (quiz.n >= quiz.total) quiz.done = true; else nextQuestion();
    render();
  }
  function practiceRow(script, group, r) {
    const rows = kanaRows(script, group);
    const items = rows[r].filter(Boolean);
    const review = shuffle(rows.slice(0, r).flat().filter(Boolean)).slice(0, 4);
    const all = rows.flat().filter(Boolean);
    startQuiz([...items, ...review], `${SCRIPT_NAME[script]}: ${items.map((i) => i.jp).join(' ')}`,
      { others: all, intro: items, dir: 'read', back: '#kana' });
  }

  // ---------- flashcards ----------
  let cards = null;
  function startCards(items, title) {
    cards = { queue: shuffle(items), i: 0, flipped: false, title, got: 0, again: 0 };
    go('cards');
  }
  function cardGrade(ok) {
    const it = cards.queue[cards.i];
    grade(it.id, ok);
    if (ok) cards.got++; else { cards.again++; cards.queue.splice(Math.min(cards.queue.length, cards.i + 4), 0, it); }
    cards.i++; cards.flipped = false;
    render();
  }

  // ---------- views ----------
  let wordCat = 'All';
  let phraseRomaji = null;

  const bar = (n, d, cls = '') => `<div class="bar ${cls}"><span style="width:${pct(n, d)}%"></span></div>`;

  const VIEWS = {
    home() {
      const step = nextStep();
      const sets = SETS.map((s) => { const it = s.items(); return { s, n: learned(it), d: it.length }; });
      const total = sets.reduce((a, x) => a + x.n, 0);
      let next;
      if (step.type === 'row') {
        const isNew = learned(step.items) === 0 && step.items.every((i) => !progress[i.id]);
        next = `<p class="eyebrow">${isNew ? 'Next new sounds' : 'Keep going'} · ${SCRIPT_NAME[step.script]}</p>
          <div class="next-kana jp">${step.items.map((i) => `<span>${esc(i.jp)}</span>`).join('')}</div>
          <p class="muted">${step.items.map((i) => esc(i.romaji)).join(' · ')} — study the shapes, then a 10-question check.</p>
          <button class="btn btn-primary" data-action="row" data-script="${step.script}" data-group="basic" data-row="${step.row}">${isNew ? 'Learn these' : 'Practice these'} →</button>`;
      } else if (step.type === 'set') {
        const s = setByKey(step.key);
        next = `<p class="eyebrow">Next up</p><h2 class="next-title"><span class="jp">${esc(s.jp)}</span> ${esc(s.label)}</h2>
          <p class="muted">${esc(s.sub)}. ${learned(step.items)} of ${step.items.length} learned.</p>
          <button class="btn btn-primary" data-action="set" data-set="${s.key}">Start practice →</button>`;
      } else {
        next = `<p class="eyebrow">All paths done</p><h2 class="next-title">すごい！ (sugoi — amazing!)</h2>
          <p class="muted">Keep your memory fresh with a mixed review.</p>
          <button class="btn btn-primary" data-action="set" data-set="hira">Review hiragana →</button>`;
      }
      return `
      <section class="hero">
        <div>
          <p class="eyebrow">Japanese for complete beginners</p>
          <h1>Read Japanese in <em>small steps</em>.</h1>
          <p class="lead">Five sounds at a time, with pictures to remember them, real audio, and quick checks that bring back what you forget.</p>
        </div>
        <div class="stats">
          <div class="stat"><b>${currentStreak()}</b><span>day streak</span></div>
          <div class="stat"><b>${total}</b><span>items learned</span></div>
        </div>
      </section>
      <section class="card next">${next}</section>
      <h2 class="section-title">Your path</h2>
      <ol class="path">
        ${sets.map(({ s, n, d }, i) => `
          <li class="path-step ${n >= d ? 'is-done' : ''}">
            <span class="path-num">${n >= d ? '✓' : i + 1}</span>
            <button class="path-body" data-action="set" data-set="${s.key}">
              <span class="path-head"><span class="jp path-jp">${esc(s.jp)}</span><span><b>${esc(s.label)}</b><small>${esc(s.sub)}</small></span><span class="path-count">${n}/${d}</span></span>
              ${bar(n, d)}
            </button>
          </li>`).join('')}
        <li class="path-step"><span class="path-num">${sets.length + 1}</span>
          <a class="path-body" href="#phrases"><span class="path-head"><span class="jp path-jp">はなす</span><span><b>Survival phrases</b><small>${D.phrases.length} phrases to say out loud</small></span><span class="path-count">→</span></span></a></li>
      </ol>
      <section class="tips">
        <div class="tip"><b>10 minutes a day</b><span>Short daily sessions beat one long weekend cram.</span></div>
        <div class="tip"><b>Say it out loud</b><span>Tap any character or phrase to hear it, then repeat.</span></div>
        <div class="tip"><b>Turn romaji off early</b><span>Use the ローマ字 switch at the top once kana feel familiar.</span></div>
      </section>
      <p class="reset"><button class="link" data-action="reset">Reset my progress</button></p>`;
    },

    kana() {
      const sc = settings.script;
      const section = (group, title, desc, cols) => {
        const rows = kanaRows(sc, group);
        return `<section class="kana-section">
          <div class="kana-head"><h2>${title}</h2><p class="muted">${desc}</p></div>
          <div class="kana-grid cols-${cols}">
            ${rows.map((row, r) => `
              <button class="row-btn" data-action="row" data-script="${sc}" data-group="${group}" data-row="${r}" aria-label="Practice this row" title="Practice this row">▶</button>
              ${row.map((c) => c ? `<button class="cell m${Math.min(box(c.id), 5)}" data-action="kana" data-script="${sc}" data-group="${group}" data-row="${r}" data-jp="${esc(c.jp)}">
                  <span class="jp ch">${esc(c.jp)}</span>${settings.romaji ? `<span class="ro">${esc(c.romaji)}</span>` : ''}</button>` : '<span class="cell empty"></span>').join('')}`).join('')}
          </div></section>`;
      };
      const basic = allKana(sc, 'basic');
      return `
      <div class="page-head">
        <div><h1>${SCRIPT_NAME[sc]} <span class="jp muted">${sc === 'hira' ? 'ひらがな' : 'カタカナ'}</span></h1>
        <p class="muted">${learned(basic)} of ${basic.length} basic sounds learned. Tap a character to hear it, ▶ to practice a row.</p></div>
        <div class="seg" role="tablist">
          <button class="${sc === 'hira' ? 'on' : ''}" data-action="script" data-v="hira">あ Hiragana</button>
          <button class="${sc === 'kata' ? 'on' : ''}" data-action="script" data-v="kata">ア Katakana</button>
        </div>
      </div>
      <div class="legend"><span><i class="m0"></i>new</span><span><i class="m1"></i>seen</span><span><i class="m3"></i>learned</span></div>
      ${section('basic', 'Basic sounds', sc === 'hira' ? 'Start here. Hiragana writes native Japanese words and grammar.' : 'The same 46 sounds in sharper shapes, used for foreign words like コーヒー (coffee).', 5)}
      ${section('dakuten', 'Voiced sounds', 'Two small dashes (゛) make a sound voiced: か ka → が ga. A small circle (゜) makes h → p.', 5)}
      ${section('yoon', 'Combinations', 'A small ゃ ゅ ょ blends with the sound before it: き + ゃ → きゃ kya.', 3)}`;
    },

    quiz() {
      if (!quiz) {
        return `
        <div class="page-head"><div><h1>Quiz</h1><p class="muted">Ten quick questions. Items you miss come back more often.</p></div>
          <div class="seg">
            <button class="${settings.dir === 'read' ? 'on' : ''}" data-action="dir" data-v="read">あ → a</button>
            <button class="${settings.dir === 'write' ? 'on' : ''}" data-action="dir" data-v="write">a → あ</button>
          </div></div>
        <div class="set-grid">
          ${SETS.map((s) => { const it = s.items(); const n = learned(it); return `
            <button class="card set-card" data-action="set" data-set="${s.key}">
              <span class="jp set-jp">${esc(s.jp)}</span><b>${esc(s.label)}</b><small class="muted">${esc(s.sub)}</small>
              ${bar(n, it.length)}<small class="muted">${n}/${it.length} learned</small></button>`; }).join('')}
        </div>`;
      }
      if (quiz.intro) {
        return `
        <div class="quiz-top"><a class="link" href="${quiz.back}" data-action="quit">← Back</a><span class="muted">Study first</span></div>
        <h1 class="center">Meet the new sounds</h1>
        <p class="muted center">Tap each card to hear it. Read the hint, say it out loud.</p>
        <div class="intro-grid">
          ${quiz.intro.map((it) => `<button class="card intro-card" data-action="say" data-say="${esc(it.say)}">
            <span class="jp big">${esc(it.jp)}</span><b class="ro-big">${esc(it.romaji)}</b>
            ${it.hint ? `<small>${esc(it.hint)}</small>` : `<small>Hiragana: <span class="jp">${esc(it.pair)}</span></small>`}</button>`).join('')}
        </div>
        <div class="center"><button class="btn btn-primary" data-action="intro-done">I'm ready — quiz me →</button></div>`;
      }
      if (quiz.done) {
        const missed = Object.values(quiz.missed);
        return `
        <div class="card result">
          <p class="eyebrow">${esc(quiz.title)}</p>
          <div class="score"><b>${quiz.score}</b>/${quiz.total}</div>
          <p class="lead">${quiz.score === quiz.total ? 'Perfect! 完璧 (kanpeki)' : quiz.score >= quiz.total * 0.7 ? 'Nice work — almost there.' : 'Good start. Repetition is how it sticks.'}</p>
          ${missed.length ? `<p class="muted">Review these:</p><div class="missed">${missed.map((m) => `<button class="chip-big" data-action="say" data-say="${esc(m.say)}"><span class="jp">${esc(m.jp)}</span> ${esc(m.ans)}</button>`).join('')}</div>` : ''}
          <div class="row-actions">
            <button class="btn btn-primary" data-action="again">Go again</button>
            <a class="btn" href="${quiz.back}" data-action="quit">Done</a>
          </div>
        </div>`;
      }
      const q = quiz.q; const read = quiz.dir === 'read'; const it = q.item;
      const prompt = read ? it.jp : it.ans;
      const sub = read && it.kind === 'word' && it.jp !== it.kana ? it.kana : '';
      const label = (o) => (read ? esc(o.ans) : `<span class="jp">${esc(o.jp)}</span>${o.kind === 'word' && o.jp !== o.kana ? `<small class="jp">${esc(o.kana)}</small>` : ''}`);
      const isRight = q.picked != null && q.options[q.picked] === it;
      return `
      <div class="quiz-top"><a class="link" href="${quiz.back}" data-action="quit">✕ Quit</a><span class="muted">${esc(quiz.title)}</span><span class="muted">${quiz.n}/${quiz.total}</span></div>
      ${bar(quiz.n, quiz.total, 'thin')}
      <div class="prompt ${read ? 'jp' : ''} ${prompt.length > 4 ? 'long' : ''}">${esc(prompt)}${sub ? `<small class="jp">${esc(sub)}</small>` : ''}</div>
      ${read ? `<div class="center"><button class="btn btn-ghost" data-action="say" data-say="${esc(it.say)}">🔊 Hear it</button></div>` : '<p class="center muted">Pick the Japanese</p>'}
      <div class="options">
        ${q.options.map((o, i) => {
          let cls = '';
          if (q.picked != null) { if (o === it) cls = 'right'; else if (i === q.picked) cls = 'wrong'; else cls = 'dim'; }
          return `<button class="opt ${cls}" data-action="answer" data-i="${i}"><kbd>${i + 1}</kbd>${label(o)}</button>`;
        }).join('')}
      </div>
      ${q.picked != null && !isRight ? `<div class="feedback"><span><span class="jp">${esc(it.jp)}</span> = <b>${esc(it.ans)}</b>${it.hint ? ` · ${esc(it.hint)}` : ''}</span><button class="btn btn-primary" data-action="next">Next →</button></div>` : ''}`;
    },

    words() {
      const cats = ['All', ...new Set(WORDS.map((w) => w.cat))];
      const list = WORDS.filter((w) => wordCat === 'All' || w.cat === wordCat);
      return `
      <div class="page-head"><div><h1>First words <span class="jp muted">ことば</span></h1>
        <p class="muted">${learned(WORDS)} of ${WORDS.length} learned. Read the kana, then check the meaning.</p></div>
        <div class="row-actions"><button class="btn btn-primary" data-action="cards">Flashcards</button><button class="btn" data-action="word-quiz">Quiz</button></div></div>
      <div class="chips">${cats.map((c) => `<button class="chip ${c === wordCat ? 'on' : ''}" data-action="cat" data-v="${esc(c)}">${esc(c)}</button>`).join('')}</div>
      <div class="word-list">
        ${list.map((w) => `<button class="word m${Math.min(box(w.id), 5)}" data-action="say" data-say="${esc(w.say)}">
          <span class="w-jp jp">${esc(w.jp)}</span>
          <span class="w-meta">${w.jp !== w.kana ? `<span class="jp">${esc(w.kana)}</span>` : ''}${settings.romaji ? `<span class="ro">${esc(w.romaji)}</span>` : ''}</span>
          <span class="w-en">${esc(w.en)}</span><span class="spk" aria-hidden="true">🔊</span></button>`).join('')}
      </div>`;
    },

    cards() {
      if (!cards) { location.hash = '#words'; return ''; }
      if (cards.i >= cards.queue.length) {
        return `<div class="card result"><p class="eyebrow">${esc(cards.title)}</p><div class="score"><b>${cards.got}</b> learned</div>
          <p class="lead">${cards.again ? `${cards.again} card${cards.again > 1 ? 's' : ''} needed another look — that's how memory works.` : 'Clean run!'}</p>
          <div class="row-actions"><button class="btn btn-primary" data-action="cards">Another round</button><a class="btn" href="#words">Done</a></div></div>`;
      }
      const w = cards.queue[cards.i];
      return `
      <div class="quiz-top"><a class="link" href="#words">✕ Close</a><span class="muted">${esc(cards.title)}</span><span class="muted">${cards.i + 1}/${cards.queue.length}</span></div>
      ${bar(cards.i, cards.queue.length, 'thin')}
      <button class="flash ${cards.flipped ? 'flipped' : ''}" data-action="flip">
        <span class="jp flash-jp">${esc(w.jp)}</span>
        ${cards.flipped ? `<span class="flash-back">${w.jp !== w.kana ? `<span class="jp">${esc(w.kana)}</span>` : ''}<span class="ro">${esc(w.romaji)}</span><b>${esc(w.en)}</b></span>` : '<span class="muted">Tap to reveal · Space</span>'}
      </button>
      <div class="center"><button class="btn btn-ghost" data-action="say" data-say="${esc(w.say)}">🔊 Hear it</button></div>
      ${cards.flipped ? `<div class="grade"><button class="btn btn-again" data-action="card-again"><kbd>1</kbd> Again</button><button class="btn btn-good" data-action="card-good"><kbd>2</kbd> Got it</button></div>` : ''}`;
    },

    phrases() {
      const cats = [...new Set(D.phrases.map((p) => p.cat))];
      return `
      <div class="page-head"><div><h1>Survival phrases <span class="jp muted">はなす</span></h1>
        <p class="muted">Tap to hear, then say it back. 🐢 plays it slowly.</p></div></div>
      ${cats.map((c) => `<section class="phrase-group"><h2 class="section-title">${esc(c)}</h2>
        <div class="phrase-list">${D.phrases.filter((p) => p.cat === c).map((p) => `
          <div class="phrase">
            <button class="phrase-main" data-action="say" data-say="${esc(p.say || p.jp)}">
              <span class="jp p-jp">${esc(p.jp)}</span>${settings.romaji ? `<span class="ro">${esc(p.romaji)}</span>` : ''}
              <span class="p-en">${esc(p.en)}</span>${p.note ? `<small class="muted">${esc(p.note)}</small>` : ''}
            </button>
            <button class="slow" data-action="slow" data-say="${esc(p.say || p.jp)}" aria-label="Play slowly">🐢</button>
          </div>`).join('')}</div></section>`).join('')}`;
    },
  };

  // ---------- kana detail sheet ----------
  function openKana(script, group, row, jp) {
    const c = kanaRows(script, group)[row].find((x) => x && x.jp === jp);
    if (!c) return;
    speak(c.say);
    sheetEl.innerHTML = `<div class="sheet-backdrop" data-action="close"></div>
      <div class="sheet-panel" role="dialog" aria-label="${esc(c.jp)}">
        <button class="sheet-x" data-action="close" aria-label="Close">✕</button>
        <div class="sheet-kana jp">${esc(c.jp)}</div>
        <div class="sheet-ro">${esc(c.romaji)}</div>
        ${c.hint ? `<p class="sheet-hint">💡 ${esc(c.hint)}</p>` : ''}
        <p class="muted">${script === 'hira' ? 'Katakana' : 'Hiragana'}: <span class="jp pair">${esc(c.pair)}</span> · ${['new', 'seen', 'seen', 'learned', 'learned', 'mastered'][Math.min(box(c.id), 5)]}</p>
        <div class="row-actions center">
          <button class="btn" data-action="say" data-say="${esc(c.say)}">🔊 Hear again</button>
          <button class="btn btn-primary" data-action="row" data-script="${script}" data-group="${group}" data-row="${row}">Practice this row</button>
        </div>
      </div>`;
    sheetEl.hidden = false;
    requestAnimationFrame(() => sheetEl.classList.add('open'));
  }
  function closeSheet() { sheetEl.classList.remove('open'); sheetEl.hidden = true; sheetEl.innerHTML = ''; }

  // ---------- routing & chrome ----------
  const TABS = [
    { r: 'home', ic: '始', label: 'Home' },
    { r: 'kana', ic: 'あ', label: 'Kana' },
    { r: 'quiz', ic: '問', label: 'Quiz' },
    { r: 'words', ic: '語', label: 'Words' },
    { r: 'phrases', ic: '話', label: 'Phrases' },
  ];
  const route = () => location.hash.replace(/^#\/?/, '').split('/')[0] || 'home';
  function go(r) { if (route() === r) { render(); window.scrollTo(0, 0); } else location.hash = '#' + r; }

  function renderChrome() {
    const r = route(); const tab = r === 'cards' ? 'words' : r;
    const links = (cls) => TABS.map((t) => `<a href="#${t.r}" class="${t.r === tab ? 'active' : ''}"${t.r === tab ? ' aria-current="page"' : ''}>${cls ? `<span class="ic jp">${t.ic}</span>` : ''}<span>${t.label}</span></a>`).join('');
    document.getElementById('nav').innerHTML = links(false);
    document.getElementById('tabbar').innerHTML = links(true);
    const rt = document.getElementById('romaji');
    rt.setAttribute('aria-pressed', String(settings.romaji));
    rt.querySelector('.state').textContent = settings.romaji ? 'on' : 'off';
    document.body.dataset.route = r;
  }
  function render() {
    renderChrome();
    const view = VIEWS[route()] || VIEWS.home;
    app.innerHTML = view();
  }

  // ---------- events ----------
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-action]');
    if (!el) return;
    const a = el.dataset.action;
    const d = el.dataset;
    switch (a) {
      case 'say': speak(d.say); break;
      case 'slow': speak(d.say, 0.55); break;
      case 'kana': openKana(d.script, d.group, +d.row, d.jp); break;
      case 'close': closeSheet(); break;
      case 'row': closeSheet(); practiceRow(d.script, d.group, +d.row); break;
      case 'set': { const s = setByKey(d.set); startQuiz(s.items(), s.label); break; }
      case 'intro-done': quiz.intro = null; render(); window.scrollTo(0, 0); break;
      case 'answer': answer(+d.i); break;
      case 'next': advance(); break;
      case 'again': startQuiz(quiz.pool, quiz.title, { others: quiz.others, dir: quiz.dir, back: quiz.back }); break;
      case 'quit': // let the link navigate; if it points at this page, just re-render
        quiz = null;
        if (el.getAttribute('href') === location.hash) { e.preventDefault(); render(); }
        break;
      case 'dir': settings.dir = d.v; saveSettings(); render(); break;
      case 'script': settings.script = d.v; saveSettings(); render(); break;
      case 'romaji': settings.romaji = !settings.romaji; saveSettings(); render(); break;
      case 'cat': wordCat = d.v; render(); break;
      case 'cards': { const list = WORDS.filter((w) => wordCat === 'All' || w.cat === wordCat); startCards(list, wordCat === 'All' ? 'All words' : wordCat); break; }
      case 'word-quiz': { const list = WORDS.filter((w) => wordCat === 'All' || w.cat === wordCat); startQuiz(list, wordCat === 'All' ? 'First words' : wordCat, { others: WORDS, back: '#words' }); break; }
      case 'flip': cards.flipped = !cards.flipped; if (cards.flipped) speak(cards.queue[cards.i].say); render(); break;
      case 'card-again': cardGrade(false); break;
      case 'card-good': cardGrade(true); break;
      case 'reset': // two taps instead of confirm(), which some embedded viewers block
        if (el.dataset.armed !== '1') { el.dataset.armed = '1'; el.textContent = 'Tap again to erase all progress'; el.classList.add('danger'); break; }
        progress = {}; streak = { last: null, count: 0 }; save('progress', progress); save('streak', streak); render(); toast('Progress reset');
        break;
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'Escape' && !sheetEl.hidden) { closeSheet(); return; }
    const r = route();
    if (r === 'quiz' && quiz && !quiz.done && !quiz.intro) {
      if (/^[1-4]$/.test(e.key)) { e.preventDefault(); answer(+e.key - 1); }
      else if ((e.key === 'Enter' || e.key === ' ') && quiz.q.picked != null) { e.preventDefault(); advance(); }
    } else if (r === 'cards' && cards && cards.i < cards.queue.length) {
      if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); cards.flipped = !cards.flipped; if (cards.flipped) speak(cards.queue[cards.i].say); render(); }
      else if (cards.flipped && e.key === '1') cardGrade(false);
      else if (cards.flipped && e.key === '2') cardGrade(true);
    }
  });

  window.addEventListener('hashchange', () => { closeSheet(); render(); window.scrollTo(0, 0); });
  render();
})();
