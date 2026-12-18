const all = selector => Array.from(document.querySelectorAll(selector));
const search = document.querySelector('input[type=search]');
if (search) {
  const filters = all('.filters button');
  const rows = all('.library .row');
  function refresh() {
    const active = filters.find(button => button.ariaPressed === 'true').textContent;
    const words = search.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const row of rows) {
      row.hidden = (active !== 'All' && active !== row.dataset.group && active !== row.dataset.tag) ||
        words.some(word => !row.dataset.search.includes(word));
      if (!row.hidden) count++;
    }
    document.querySelector('#count').textContent = String(count).padStart(2,'0');
    document.querySelector('#empty').hidden = count > 0;
  }
  for (const button of filters) button.onclick = () => {
    for (const other of filters) other.ariaPressed = String(other === button);
    refresh();
  };
  const requestedTag = new URLSearchParams(location.search).get('tag');
  if (requestedTag && rows.some(row => row.dataset.tag === requestedTag)) {
    const matching = filters.find(button => button.textContent === requestedTag);
    if (matching) matching.click();
  }
  search.oninput = refresh;
  window.addEventListener('pageshow', refresh);
}
const selectors = all('select');
if (selectors.length) {
  const params = new URLSearchParams(location.search);
  const choices = Array.from(selectors[0].options, o => o.value);
  function compare(changed) {
    if (selectors[0].value === selectors[1].value) {
      const other = selectors.find(s => s !== changed);
      other.value = choices.find(v => v !== changed.value);
    }
    selectors.forEach((s,i) => {
      params.set('build'+i,s.value);
      s.nextElementSibling.replaceChildren(document.getElementById(s.value).content.cloneNode(true));
    });
    const skills = all('.chips span');
    for (const skill of skills) {
      skill.classList.toggle('shared', skills.some(x => x !== skill && x.textContent === skill.textContent));
    }
    history.replaceState(null,'','?'+params);
  }
  selectors.forEach((s,i) => {
    const initial = params.get('build'+i);
    s.value = choices.includes(initial) ? initial : choices.find(v => v.startsWith(i ? 'moxsy' : 'korihor'));
    s.onchange = () => compare(s);
  });
  compare(selectors[0]);
}
