(async () => {
  const me = await initNav('dashboard');
  document.getElementById('hi').textContent = `Hello, ${me.name}`;
  const s = await API.get('/api/stats');
  sLost.textContent = s.lost; sFound.textContent = s.found; sRet.textContent = s.returned;
  const items = await API.get('/api/items');
  list.innerHTML = items.slice(0, 6).map((i) => itemCard(i)).join('') || '<p class="sub">No reports yet. Report the first item.</p>';
})();
