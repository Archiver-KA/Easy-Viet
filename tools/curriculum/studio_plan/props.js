function inventory() {
  const target = $('results');
  target.replaceChildren();
  const filter = norm($('search').value),
    status = $('status').value;
  for (const p of data.props) {
    if (props.has(filter) ? p.id !== filter : !norm(p.name + ' ' + p.id).includes(filter)) continue;
    if (status && Boolean(p.reference) !== (status === 'sample')) continue;
    const card = el(target, 'article');
    el(card, 'small', p.nodes + ' bài · ' + p.focusSessions + ' phiên trọng tâm');
    el(card, 'h2', p.name);
    el(card, 'small', p.id + ' · ' + p.anchor);
    el(card, 'p', p.brief);
    el(card, 'p', p.reference ? 'Mẫu đối chiếu · ' + p.reference : 'Cần tra kho trước khi dựng');
    if (p.roomBoundsMm) el(card, 'small', 'Khung bao mẫu · ' + p.roomBoundsMm + ' mm');
    if (p.motionStudy) el(card, 'p', 'Mẫu động tác · ' + p.motionStudy);
    const stages = data.propStages[p.id];
    const uses = fold(card, stages.length + ' phim trường');
    for (const id of stages) lotLink(uses, lots.get(id));
    const links = fold(card, 'Xem bài sử dụng');
    for (const k of p.nodeIds.split('; '))
      button(links, lessons.get(k).titleVi, () => listLessons(null, k, p.id));
  }
  $('count').textContent = target.children.length + ' đạo cụ';
  if (!target.children.length)
    el(target, 'p', 'Không tìm thấy đạo cụ. Thử tên khác hoặc đổi nguồn.');
}
