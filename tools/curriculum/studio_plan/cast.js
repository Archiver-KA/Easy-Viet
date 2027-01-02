// Framing for the 456 × 760 signature renders, shared with the lesson picker.
const tones = [
  'purple',
  'orange',
  'yellow',
  'green',
  'blue',
  'green',
  'blue',
  'orange',
  'yellow',
  'purple',
  'blue',
];
function tile(parent, p, fn, showHeight = false) {
  const b = button(parent, null, fn, 'tile');
  b.value = p.id;
  const portrait = el(b, 'span', null, 'portrait');
  b.style.setProperty('--tone', 'var(--ev-' + tones[data.cast.indexOf(p) % tones.length] + ')');
  const scale = p.age <= 3 ? 135 : p.age <= 9 ? 150 : 179;
  portrait.style.setProperty('--scale', scale + '%');
  portrait.style.setProperty('--top', -scale * 0.131 + 6 + '%');
  const img = el(portrait, 'img');
  img.alt = '';
  img.src = data.photos[p.id].standing;
  const caption = el(b, 'span', null, 'caption');
  el(caption, 'b', p.name);
  el(caption, 'small', p.age + ' tuổi' + (showHeight ? ' · ' + p.heightCm + ' cm' : ''));
  return b;
}
let selected = data.cast[0],
  pose = 'standing';
function showPerson(p) {
  selected = p;
  for (const b of $('grid').querySelectorAll('button')) {
    press(b, b.value === p.id);
    if (b.value === p.id)
      $('stage').style.setProperty('--tone', b.style.getPropertyValue('--tone'));
  }
  $('name').textContent = p.name;
  $('metrics').textContent = p.age + ' tuổi · ' + p.heightCm + ' cm';
  $('stats').replaceChildren();
  for (const [label, num] of [
    ['phiên', p.sessions],
    ['lượt thoại', p.turns],
  ]) {
    const stat = el($('stats'), 'span');
    el(stat, 'b', num);
    stat.append(' ' + label);
  }
  $('figure').src = data.photos[p.id][pose];
  $('figure').alt = p.name + ' · ' + $(pose).textContent;
}
function filterCast() {
  const results = data.cast.filter(
    (p) =>
      (!$('age').value || String(p.age) === $('age').value) &&
      norm(p.name + ' ' + p.id).includes(norm($('person').value)),
  );
  $('total').textContent = results.length + ' nhân vật';
  $('grid').replaceChildren();
  $('profile').hidden = !results.length;
  if (!results.length) {
    el($('grid'), 'p', 'Không tìm thấy nhân vật. Thử tên hoặc độ tuổi khác.');
    return;
  }
  for (const p of results)
    tile($('grid'), p, () => {
      showPerson(p);
      if (matchMedia('(max-width:680px)').matches) $('profile').scrollIntoView();
    });
  showPerson(results.includes(selected) ? selected : results[0]);
}
function openPerson(p) {
  $('age').value = '';
  $('person').value = '';
  selected = p;
  filterCast();
  jump('people');
}
function initCast() {
  for (const age of [...new Set(data.cast.map((p) => p.age))].sort((a, b) => a - b))
    $('age').add(new Option(age + ' tuổi', age));
  $('age').onchange = $('person').oninput = filterCast;
  filterCast();
  segment(['standing', 'seated'], (key) => {
    pose = key;
    showPerson(selected);
  });
  const dialog = document.querySelector('dialog');
  $('zoom').onclick = () => {
    const img = dialog.querySelector('img');
    img.src = $('figure').src;
    img.alt = $('figure').alt;
    dialog.style.setProperty('--tone', $('stage').style.getPropertyValue('--tone'));
    const fit = data.fits[selected.id];
    $('fit').textContent =
      selected.name +
      ' · ' +
      selected.heightCm +
      ' cm' +
      (pose === 'seated'
        ? ' · Đệm nâng ' +
          Math.round(fit.booster * 1000) +
          ' mm · Kê chân ' +
          Math.round(fit.footrest * 1000) +
          ' mm'
        : '');
    dialog.showModal();
  };
  $('close').onclick = () => dialog.close();
  $('showLessons').onclick = () => listLessons(selected);
}
