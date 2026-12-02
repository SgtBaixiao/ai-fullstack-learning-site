/* 仅切换教学展示，不联网、不写入学习记录。 */
const grayscale = document.querySelector('#gray');
const empty = document.querySelector('#empty');
grayscale.addEventListener('change', () => {
  document.body.classList.toggle('gray', grayscale.checked);
});
empty.addEventListener('change', () => {
  document.querySelectorAll('.reading-list').forEach(element => {
    element.hidden = empty.checked;
  });
  document.querySelectorAll('.empty-state').forEach(element => {
    element.hidden = !empty.checked;
  });
});
