document.querySelectorAll('.filters').forEach(el => {el.hidden = false;});
const topic = document.querySelector('#topic');
if (topic) topic.addEventListener('change', () => {
  let count = 0;
  document.querySelectorAll('.publication').forEach(paper => {
    paper.hidden = topic.value !== 'all' && paper.dataset.topic !== topic.value;
    if (!paper.hidden) count++;
  });
  document.querySelector('#paper-count').textContent = `${count} ${count === 1 ? 'paper' : 'papers'}`;
});
const printButton = document.querySelector('.print-button');
if (printButton) {printButton.hidden = false; printButton.addEventListener('click', () => window.print());}
