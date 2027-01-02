let time = 'day';
function preview() {
  const sample = lots.get($('lot').value).sample;
  $('room').replaceChildren();
  for (const src of data.rooms[sample][time]) {
    const img = el($('room'), 'img');
    img.alt = '';
    img.src = src;
  }
  $('reference').textContent =
    'Bố cục tham khảo · ' +
    data.samples[sample].title +
    ' · ' +
    sample +
    '-' +
    time +
    '.blend. Cần thay phông, diễn viên và đạo cụ theo bài.';
}
function renderLot(node) {
  const lot = lots.get($('lot').value);
  $('roomName').textContent = lot.name;
  preview();
  $('kitParts').replaceChildren();
  for (const id of lot.kit) {
    const part = data.parts[id];
    const details = fold($('kitParts'), part.name + ' · ' + part.stages.length + ' phim trường');
    el(details, 'small', part.collection + ' · ' + part.mount);
    const size = part.bounds[1].map((v, i) => Math.round((v - part.bounds[0][i]) * 1000));
    el(details, 'p', size.join(' × ') + ' mm');
    for (const key of part.stages) if (key !== lot.id) lotLink(details, lots.get(key));
  }
  $('schedule').textContent =
    Object.keys(lot.scenes).length + ' bối cảnh · ' + lot.takes.length + ' bài';
  $('takes').replaceChildren();
  for (const [i, t] of lot.takes.entries()) {
    const n = lessons.get(t.node);
    const block = fold($('takes'), i + 1 + ' · ' + n.titleVi);
    block.open = node ? t.node === node : i === 0;
    el(block, 'small', t.scene);
    el(block, 'p', lot.scenes[t.scene]);
    for (const [key, label] of [
      ['keep', 'Giữ'],
      ['remove', 'Cất'],
      ['add', 'Thêm'],
    ]) {
      if (!t[key].length) continue;
      const line = el(block, 'div');
      el(line, 'b', label + ' ');
      for (const id of t[key]) propLink(line, id);
    }
    button(block, 'Xem bài học', () => listLessons(null, t.node), 'link');
  }
}
function initSets() {
  for (const s of data.stages) $('lot').add(new Option(s.name, s.id));
  $('lot').onchange = () => renderLot();
  segment(['day', 'night'], (key) => {
    time = key;
    preview();
  });
  renderLot();
}
