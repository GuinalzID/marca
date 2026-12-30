const message = document.querySelector('#copy-status');
const fallback = document.querySelector('#copy-manual');
let timer;

document.addEventListener('click', async event => {
  const button = event.target.closest('button[data-url]');
  if (!button) return;
  const url = button.dataset.url;
  clearTimeout(timer);
  message.textContent = '';
  try {
    await navigator.clipboard.writeText(url);
    message.textContent = 'URL copiada · ' + button.textContent.trim();
    timer = setTimeout(() => { message.textContent = ''; }, 2500);
  } catch {
    const input = fallback.querySelector('input');
    input.value = url;
    fallback.showModal();
    input.focus();
    input.select();
  }
});

for (const group of document.querySelectorAll('.sizes')) {
  const select = group.querySelector('select');
  const panels = group.querySelectorAll('.formats');
  function update() {
    panels.forEach((panel, index) => { panel.hidden = index !== select.selectedIndex; });
  }
  select.addEventListener('change', update);
  update();
  select.hidden = false;
}
