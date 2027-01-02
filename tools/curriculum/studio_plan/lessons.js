let performer;
function dialogue(target, turns) {
  for (const d of turns) {
    const row = el(target, 'div', null, 'line');
    el(row, 'b', cast.get(d.speakerId)?.name ?? 'Lời dẫn');
    el(row, 'span', d.textVi);
  }
}
function renderLesson() {
  const n = lessons.get($('topic').value),
    s = n.sessions.find((s) => s.session === $('session').value);
  const scene = $('scene'),
    script = $('script'),
    kit = $('kit');
  for (const area of [scene, script, kit]) area.replaceChildren();
  el(scene, 'small', n.cefrLevel + '  /  ' + s.session + '  ·  ' + s.theme);
  el(scene, 'h2', n.titleVi);
  el(scene, 'p', s.setting);
  const figures = el(scene, 'div', null, 'cast');
  for (const key of s.actorIds.split('; '))
    tile(figures, cast.get(key), () => openPerson(cast.get(key)), true);
  el(scene, 'p', s.roles);
  el(scene, 'p', 'Xưng hô · ' + s.address);
  el(scene, 'h3', 'Mục tiêu của phiên');
  el(scene, 'p', s.goal);
  dialogue(fold(scene, 'Hội thoại mở đầu của bài'), n.prompt);
  lotLink(scene, lotFor.get(n.id), n.id);
  el(scene, 'div', n.id + ' / ' + s.scene, 'meta');
  el(script, 'h2', 'Lời thoại trong phiên');
  let opened = false;
  for (const slide of s.slides) {
    const details = fold(script, slide.id + ' · ' + slide.title);
    if (slide.lines.length) {
      details.open = !opened;
      opened = true;
      dialogue(details, slide.lines);
    } else el(details, 'small', 'Hoạt động không có lượt thoại.');
  }
  if (s.aside.length) {
    el(script, 'h3', 'Thoại phụ tùy chọn');
    dialogue(script, s.aside);
  }
  el(kit, 'small', 'Đạo cụ chính · ' + s.focus);
  el(kit, 'h2', s.prop);
  el(kit, 'p', props.get(s.focus).brief);
  el(kit, 'h3', 'Đạo cụ toàn bài');
  for (const id of n.propAssetIds) propLink(kit, id);
}
function includesActor(s) {
  return !performer || s.actorIds.split('; ').includes(performer.id);
}
function selectLesson(focus) {
  const sessions = lessons.get($('topic').value).sessions.filter(includesActor);
  $('session').replaceChildren(
    ...sessions.map((s) => new Option(s.session + ' · ' + s.theme, s.session)),
  );
  $('session').selectedIndex = Math.max(
    0,
    sessions.findIndex((s) => s.focus === focus),
  );
  renderLesson();
}
function listLessons(actor, key, focus) {
  performer = actor;
  $('clear').hidden = !actor;
  if (actor) $('clear').textContent = actor.name + ' ×';
  $('topic').replaceChildren();
  data.lessons.forEach((n, i) => {
    if (n.sessions.some(includesActor))
      $('topic').add(new Option(i + 1 + ' · ' + n.cefrLevel + ' · ' + n.titleVi, n.id));
  });
  if (key) $('topic').value = key;
  selectLesson(focus);
  jump('lessons');
}
