// Helpers for channels.weixin.qq.com/platform/interaction/comment (视频号助手 → 互动管理 → 评论).
// Run the whole file once with javascript_tool after every page load; a reload clears it.
// The comment list lives in the shadow root of <wujie-app>, so `find` and `read_page` cannot see it.
// Only crSend() writes anything, and it sends one reply per call.
window.crRoot = () => document.querySelector('wujie-app').shadowRoot;
window.crWait = ms => new Promise(s => setTimeout(s, ms));
window.crText = (e, sel) => (e.querySelector(sel)?.textContent || '').trim();

// Load every comment of the selected video and open the folded replies.
window.crLoad = async () => {
  let last = -1, same = 0;
  for (let k = 0; k < 60 && same < 2; k++) {
    const a = [...crRoot().querySelectorAll('.comment-item')];
    same = a.length === last ? same + 1 : 0;
    last = a.length;
    a.length && a.pop().scrollIntoView({ block: 'end' });
    await crWait(900);
  }
  for (let k = 0; k < 8; k++) {
    const b = [...crRoot().querySelectorAll('*')].filter(e => {
      const t = (e.textContent || '').trim();
      return e.children.length <= 1 && t.startsWith('展开') && t.length < 15 && e.getBoundingClientRect().height > 0;
    });
    const leaf = b.filter(e => !b.some(x => x !== e && e.contains(x)));
    if (!leaf.length) break;
    leaf.forEach(e => e.click());
    await crWait(1500);
  }
  return crRoot().querySelectorAll('.comment-main-content').length;
};

// All comments and replies on the page, in page order.
// Emoji are images, so their names are added as [强]. `thread` is the outermost comment: replies nest inside it.
window.crBody = c => {
  const e = c.querySelector('.comment-content');
  return e ? (e.textContent.trim() + [...e.querySelectorAll('img')].map(i => i.alt).join('')) : '';
};
window.crTop = e => { let t = e; while (e) { if (e.classList.contains('comment-item')) t = e; e = e.parentElement; } return t; };
window.crAll = () => [...crRoot().querySelectorAll('.comment-main-content')].map(c => ({
  name: crText(c, '.comment-user-name'), time: crText(c, '.comment-time'),
  text: crBody(c), el: c, thread: crTop(c),
}));
// True when you already replied in this thread at or after the comment's own minute.
window.crAnswered = (c, me) => crAll().some(r => r.name === me && r.thread === c.thread && r.time >= c.time);

// Comments by other people newer than `since` ('YYYY/MM/DD HH:MM'), as "name | time | text".
// Results are cut at about 1,000 characters, so page through with `from`.
window.crNew = (since, me, from = 0) => {
  const a = crAll().filter(c => c.name !== me && c.time > since);
  return a.length + ' new: ' + a.slice(from).map(c => `${c.name} | ${c.time} | ${crAnswered(c, me) ? '[answered] ' : ''}${c.text}`).join('\n');
};

// Your own replies from `day` on: the read-back after a reload.
window.crMine = (day, me) => {
  const a = crAll().filter(c => c.name === me && c.time >= day);
  return a.length + ': ' + a.map(c => c.text).join(' / ');
};

// Open the reply box under exactly one comment (exact name + part of its text) and focus it.
// Pass `me` so a comment that already has your reply is refused.
window.crOpen = async (name, part, me) => {
  const hit = () => crAll().filter(c => c.name === name && c.text.includes(part));
  let h = hit();
  for (let k = 0; k < 25 && !h.length; k++) {
    const a = [...crRoot().querySelectorAll('.comment-item')].pop();
    a && a.scrollIntoView({ block: 'end' });
    await crWait(700);
    h = hit();
  }
  if (h.length !== 1) throw new Error('matches ' + h.length + ' (use the exact name, emoji included, and more of the text)');
  if (crAnswered(h[0], me)) throw new Error('already answered: look at the thread first');
  h[0].el.scrollIntoView({ block: 'center' });
  await crWait(400);
  h[0].el.querySelector('.weui-icon-outlined-comment').click();
  await crWait(700);
  const box = crBox();
  if (!box.placeholder.includes(name)) throw new Error('wrong person: ' + box.placeholder);
  box.focus();
  return box.placeholder + ' | ' + h[0].text.slice(0, 60);
};
window.crBox = () => {
  const t = [...crRoot().querySelectorAll('textarea')].filter(e => e.getBoundingClientRect().height > 0);
  if (t.length !== 1) throw new Error('reply boxes open: ' + t.length);
  return t[0];
};

// Send the open reply once. Stops before the click if the person or the text is not exactly as approved.
window.crSend = async (name, exact) => {
  const box = crBox();
  if (!box.placeholder.includes(name)) throw new Error('wrong person: ' + box.placeholder);
  if (box.value !== exact) throw new Error('text differs: ' + box.value);
  const count = () => crAll().filter(c => c.text.endsWith(exact)).length;
  const before = count();
  let p = box, b = null;
  while (p && !b) {
    p = p.parentElement;
    b = p && [...p.querySelectorAll('button,a,div,span')].find(e => !e.children.length && e.textContent.trim() === '评论');
  }
  if (!b) throw new Error('no 评论 button');
  b.click();
  for (let k = 0; k < 20 && count() === before; k++) await crWait(500);
  const after = count();
  return after === before + 1 ? `sent to ${name}, seen in the list`
    : `NOT CONFIRMED (${before} before, ${after} after): take a screenshot, reload and look; do not send again`;
};
'comment helpers ready';
