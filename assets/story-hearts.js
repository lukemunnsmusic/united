(() => {
  const script = document.currentScript;
  const api = '/api/story-hearts?story=' + encodeURIComponent(script.dataset.story);
  const group = document.createElement('div');
  group.className = 'story-hearts';
  group.innerHTML = `
    <button type="button" aria-label="Give this story a heart. Every tap counts." title="Every tap adds a heart">
      <svg aria-hidden="true" viewBox="0 0 24 24" width="26" height="26">
        <path d="M12 20.8 3.8 13C-2.1 7.1 6.4-.7 12 5.7 17.6-.7 26.1 7.1 20.2 13Z"/>
      </svg>
      <span aria-hidden="true"></span>
    </button>
    <span role="status"></span>`;
  script.before(group);
  const button = group.querySelector('button');
  const icon = button.querySelector('svg');
  const feedback = button.querySelector('span');
  const status = group.lastElementChild;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let taps = 0, timer, streak = 0, fade, highest = 0;

  function render(data) {
    if (Number.isSafeInteger(data.hearts) && data.hearts >= 100) {
      highest = Math.max(highest, data.hearts);
    }
    status.textContent = highest ? highest.toLocaleString('en-AU') + ' hearts' : '';
  }

  // Batch rapid taps without delaying the animation. Retrying the same ID is safe.
  async function send(batch, attempt = 0) {
    try {
      const response = await fetch(api, {
        method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(batch)
      });
      if (!response.ok) throw new Error('Save failed');
      render(await response.json());
    } catch {
      if (attempt < 3) {
        setTimeout(() => send(batch, attempt + 1), 1000 * 2 ** attempt);
      } else {
        status.textContent = 'Couldn’t save. Please try again.';
      }
    }
  }
  function flush() {
    clearTimeout(timer);
    timer = null;
    if (!taps) return;
    const batch = { id: crypto.randomUUID(), taps };
    taps = 0;
    send(batch);
  }
  button.addEventListener('click', () => {
    button.classList.add('given');
    feedback.textContent = '+' + (++streak);
    clearTimeout(fade);
    fade = setTimeout(() => { feedback.textContent = ''; streak = 0; }, 950);
    if (!reduce.matches && icon.animate) {
      icon.getAnimations().forEach(animation => animation.cancel());
      icon.animate([{transform:'scale(.86)'},{transform:'scale(1.24)'},{transform:'scale(1)'}],
                   {duration:270, easing:'ease-out'});
    }
    taps++;
    if (taps >= 30) flush();
    else if (!timer) timer = setTimeout(flush, 500);
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
  window.addEventListener('pagehide', flush);
  fetch(api).then(r => r.ok ? r.json() : {}).then(render).catch(() => {});
})();
