const $ = (id) => document.getElementById(id);
const indexById = (rows) => new Map(rows.map((p) => [p.id, p]));
const cast = indexById(data.cast),
  props = indexById(data.props),
  lessons = indexById(data.lessons),
  lots = indexById(data.stages);
const lotFor = new Map(data.stages.flatMap((lot) => lot.takes.map((t) => [t.node, lot])));
const norm = (text) =>
  text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replaceAll('đ', 'd').trim();
function el(parent, tag, text, cls) {
  const item = document.createElement(tag);
  if (text != null) item.textContent = text;
  if (cls) item.className = cls;
  parent.append(item);
  return item;
}
function button(parent, label, fn, style) {
  const b = el(parent, 'button', label, style);
  b.onclick = fn;
  return b;
}
function press(b, active) {
  b.setAttribute('aria-pressed', String(active));
}
function fold(parent, title) {
  const details = el(parent, 'details');
  el(details, 'summary', title);
  return details;
}
function segment(keys, change) {
  for (const key of keys)
    $(key).onclick = () => {
      for (const id of keys) press($(id), id === key);
      change(key);
    };
  $(keys[0]).click();
}
function jump(view) {
  for (const key of ['people', 'sets', 'lessons', 'assets']) {
    press($(key), key === view);
    $(key + 'View').hidden = key !== view;
  }
  window.scrollTo(0, 0);
  $(view).focus({ preventScroll: true });
}
function propLink(parent, id) {
  button(parent, props.get(id).name, () => {
    $('search').value = id;
    $('status').value = '';
    inventory();
    jump('assets');
  });
}
function lotLink(parent, lot, node) {
  button(
    parent,
    lot.name,
    () => {
      $('lot').value = lot.id;
      renderLot(node);
      jump('sets');
    },
    'link',
  );
}
