const API = {
  async req(url, opts = {}) {
    const res = await fetch(url, { credentials: 'same-origin', ...opts });
    const data = await res.json().catch(() => ({}));
    if (res.status === 401 && !location.pathname.endsWith('/') && !location.pathname.endsWith('index.html')) {
      location.href = '/index.html';
    }
    if (!res.ok) throw new Error(data.error || 'Something went wrong.');
    return data;
  },
  get: (u) => API.req(u),
  post: (u, body) => API.req(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) }),
  form: (u, fd) => API.req(u, { method: 'POST', body: fd }),
  del: (u) => API.req(u, { method: 'DELETE' }),
};
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function itemCard(i, actions = '') {
  const img = i.image ? `<img src="/uploads/${esc(i.image)}" alt="${esc(i.title)}">` : '<div class="noimg">No photo</div>';
  return `<article class="glass card">${img}
    <span class="tag ${i.kind}">${i.kind}</span> <span class="tag ${i.status}">${i.status}</span>
    <h2 style="margin-top:8px">${esc(i.title)}</h2>
    <p class="meta">${esc(i.category)} · ${esc(i.colour || 'colour n/a')} · ${esc(i.brand || 'brand n/a')}</p>
    <p class="meta">Location: ${esc(i.location || 'not given')}</p>${actions}</article>`;
}
