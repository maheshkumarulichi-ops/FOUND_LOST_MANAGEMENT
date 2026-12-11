(async () => {
  await initNav('admin');
  async function load() {
    const items = await API.get('/api/admin/items');
    list.innerHTML = items.map((i) => itemCard(i, `<p class="meta">By ${esc(i.owner)}</p><button class="btn sm ghost" data-del="${i.id}">Remove</button>`)).join('');
  }
  list.onclick = async (e) => {
    const id = e.target.dataset.del;
    if (id && confirm('Remove this report permanently?')) { await API.del('/api/admin/items/' + id); load(); }
  };
  load();
})();
