document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });

/* Live clock on the DesClock page */
(function () {
  const time = document.querySelector('[data-clock="time"]');
  const date = document.querySelector('[data-clock="date"]');
  const hour = document.querySelector('[data-clock="hour"]');
  const minute = document.querySelector('[data-clock="minute"]');
  const second = document.querySelector('[data-clock="second"]');
  if (!time && !hour) return;

  function render() {
    const now = new Date();
    const h = now.getHours(), m = now.getMinutes(), s = now.getSeconds();
    if (time) time.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    if (date) date.textContent = now.toLocaleDateString([], { weekday: 'long', day: 'numeric', month: 'long' });
    if (hour) hour.style.transform = `rotate(${(h % 12) * 30 + m * 0.5}deg)`;
    if (minute) minute.style.transform = `rotate(${m * 6 + s * 0.1}deg)`;
    if (second) second.style.transform = `rotate(${s * 6}deg)`;
  }

  render();
  setInterval(() => { if (!document.hidden) render(); }, 1000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) render(); });
})();
