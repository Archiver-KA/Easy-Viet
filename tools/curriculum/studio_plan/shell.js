const icons = {
  people:
    'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2 M13 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M16 3a4 4 0 0 1 0 8 M22 21v-2a4 4 0 0 0-3-4',
  sets: 'M3 9h18v10q0 2-2 2H5q-2 0-2-2Z M3 9 2 5l18-4 1 4Z M7 4l3 3 M13 3l3 3',
  lessons: 'M12 6Q7 2 2 4v16q5-2 10 1 5-3 10-1V4q-5-2-10 2v15',
  assets: 'M12 2 2 7v10l10 5 10-5V7Z M2 7l10 5 10-5 M12 12v10 M7 5l10 5',
  moon: 'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z',
  sun: 'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
  find: 'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0 M16 16l6 6',
  zoom: 'M14 3h7v7M21 3l-7 7M3 14v7h7M3 21l7-7',
  close: 'M5 5l14 14M19 5 5 19',
  arrow: 'M3 12h18m-8-8 8 8-8 8',
};
function icon(key) {
  const ns = 'http://www.w3.org/2000/svg',
    svg = document.createElementNS(ns, 'svg'),
    path = document.createElementNS(ns, 'path');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  for (const [k, v] of Object.entries({
    d: icons[key],
    stroke: 'currentColor',
    fill: 'none',
    'stroke-width': '1.8',
    'stroke-linecap': 'round',
    'stroke-linejoin': 'round',
  }))
    path.setAttribute(k, v);
  svg.append(path);
  return svg;
}
function theme(dark) {
  document.body.dataset.theme = dark ? 'dark' : 'light';
  $('theme').replaceChildren(icon(dark ? 'sun' : 'moon'));
  $('theme').setAttribute('aria-label', dark ? 'Chế độ sáng' : 'Chế độ tối');
}
for (const b of document.querySelectorAll('nav button')) {
  b.prepend(icon(b.id));
  b.onclick = () => jump(b.id);
}
for (const l of document.querySelectorAll('.find')) l.prepend(icon('find'));
for (const id of ['zoom', 'close']) $(id).append(icon(id));
$('showLessons').append(icon('arrow'));
theme(matchMedia('(prefers-color-scheme: dark)').matches);
$('theme').onclick = () => theme(document.body.dataset.theme !== 'dark');
$('search').oninput = $('status').onchange = inventory;
$('clear').setAttribute('aria-label', 'Bỏ lọc nhân vật');
$('clear').onclick = () => listLessons(null, $('topic').value);
$('topic').onchange = () => selectLesson();
$('session').onchange = renderLesson;
initCast();
initSets();
inventory();
listLessons(null);
jump('people');
$('people').blur();
