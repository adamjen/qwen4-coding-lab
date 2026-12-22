// Resolve before first paint, including in browsers that block local storage.
(() => {
  const key = 'qwen4-coding-lab:theme';
  const root = document.documentElement;
  const device = matchMedia('(prefers-color-scheme: dark)');
  const valid = value => ['dark','light','auto'].includes(value) ? value : 'auto';
  let choice = 'auto';
  try { choice = valid(localStorage.getItem(key)); } catch {}
  function apply() {
    root.dataset.choice = choice;
    root.dataset.theme = choice === 'auto' ? (device.matches ? 'dark' : 'light') : choice;
    const control = document.getElementById('theme');
    if (control) {
      control.value = choice;
      control.parentElement.title = 'Appearance · ' + control.selectedOptions[0].textContent;
    }
  }
  apply();
  device.addEventListener('change',apply);
  addEventListener('storage', e => {
    if(e.key===key || e.key===null){ choice=valid(e.newValue); apply(); }
  });
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.getElementById('theme').addEventListener('change', e => {
      choice=valid(e.target.value);
      try { localStorage.setItem(key,choice); } catch {}
      apply();
    });
  });
})();
