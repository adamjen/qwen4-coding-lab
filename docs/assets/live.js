// Load the published results, then check for new ones every minute while the page is visible.
function live(show, fail) {
  let last, timer, busy = false;
  async function check() {
    if (busy) return;
    busy = true;
    clearTimeout(timer);
    try {
      const response = await fetch('totals.json', {cache: 'no-cache'});
      if (!response.ok) throw new Error();
      const text = await response.text();
      if (text !== last) { show(JSON.parse(text)); last = text; }
      const time = new Date().toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'});
      document.querySelectorAll('.checked').forEach(el => el.textContent = 'Updates automatically · Checked ' + time);
    } catch { if (last === undefined) fail(); }
    busy = false;
    if (!document.hidden) timer = setTimeout(check, 60000);
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
  check();
}
