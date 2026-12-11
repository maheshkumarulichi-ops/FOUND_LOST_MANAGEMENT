// Shared navigation + session guard for every page after login.
async function initNav(active) {
  const me = await API.get('/api/me');
  const links = [['dashboard', 'Dashboard'], ['report', 'Report item'], ['search', 'Browse & search'], ['myreports', 'My reports']];
  if (me.role === 'admin') links.push(['admin', 'Admin']);
  document.getElementById('nav').innerHTML =
    `<span class="brand">Smart Campus Lost &amp; Found</span>` +
    links.map(([p, t]) => `<a href="/pages/${p}.html" class="${p === active ? 'active' : ''}">${t}</a>`).join('') +
    `<a href="#" id="logout">Log out (${esc(me.name)})</a>`;
  document.getElementById('logout').onclick = async (e) => { e.preventDefault(); await API.post('/api/logout'); location.href = '/index.html'; };
  return me;
}
