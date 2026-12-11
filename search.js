(async () => {
  await initNav('search');
  async function load() {
    const p = new URLSearchParams({ q: q.value, kind: kind.value, category: cat.value });
    const items = await API.get('/api/items?' + p);
    list.innerHTML = items.map((i) => itemCard(i, `<button class="btn sm" data-claim="${i.id}">This is mine / I can verify</button>`)).join('')
      || '<p class="sub">No items match. Try fewer words or report it yourself.</p>';
  }
  let t; q.oninput = () => { clearTimeout(t); t = setTimeout(load, 250); };
  kind.onchange = cat.onchange = load;
  list.onclick = async (e) => {
    const id = e.target.dataset.claim; if (!id) return;
    const m = prompt('Describe something only the owner would know (marks, contents, lock-screen, etc.)');
    if (!m) return;
    try { await API.post(`/api/items/${id}/claim`, { message: m }); msg.className = 'msg ok'; msg.textContent = 'Claim sent. The reporter will review it.'; }
    catch (err) { msg.className = 'msg err'; msg.textContent = err.message; }
  };
  load();
})();
