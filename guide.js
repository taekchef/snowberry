const copy = document.getElementById('copy');
copy.addEventListener('click', async () => {
  const code = copy.previousElementSibling;
  const status = document.getElementById('copied');
  try {
    await navigator.clipboard.writeText(code.textContent);
    status.textContent = '已复制';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(code);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = '已选中，按 Ctrl + C 复制';
  }
});
