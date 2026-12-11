(async () => {
  await initNav('myreports');
  async function load() {
    const items = await API.get('/api/my/items');
    document.getElementById('items').innerHTML = items.map((i) => itemCard(i,
      `<button class="btn sm ghost" data-match="${i.id}">Possible matches</button>
       ${i.status !== 'returned' ? `<button class="btn sm" data-ret="${i.id}">Mark returned</button>` : ''}
       <div id="m${i.id}"></div>`)).join('') || '<p class="sub">No reports yet.</p>';
    const c = await API.get('/api/my/claims');
    received.innerHTML = c.received.map((x) => `<div class="glass" style="margin-bottom:10px"><b>${esc(x.title)}</b> <span class="tag ${x.status}">${x.status}</span>
      <p class="meta">${esc(x.claimant)} says: ${esc(x.message)}</p>
      ${x.status === 'pending' ? `<button class="btn sm" data-d="approved" data-c="${x.id}">Approve</button> <button class="btn sm ghost" data-d="rejected" data-c="${x.id}">Reject</button>` : ''}</div>`).join('') || '<p class="sub">No claims yet.</p>';
    made.innerHTML = c.made.map((x) => `<div class="glass" style="margin-bottom:10px"><b>${esc(x.title)}</b> <span class="tag ${x.status}">${x.status}</span></div>`).join('') || '<p class="sub">You have not claimed anything.</p>';
  }
  document.body.onclick = async (e) => {
    const d = e.target.dataset;
    if (d.match) {
      const r = await API.get(`/api/items/${d.match}/matches`);
      document.getElementById('m' + d.match).innerHTML = r.map((x) => `<div class="match"><b>${esc(x.item.title)}</b>
        <div class="bar"><i style="width:${x.score}%"></i></div>
        <span class="meta">Possible match ${x.score}% · matched on ${x.matched_on.join(', ')}</span></div>`).join('')
        + `<p class="note">${r.length ? 'Suggestions only. Ownership must be verified.' : 'No possible matches yet.'}</p>`;
    }
    if (d.ret) { await API.post(`/api/items/${d.ret}/returned`); load(); }
    if (d.d) { await API.post(`/api/claims/${d.c}/decide`, { decision: d.d }); load(); }
  };
  load();
})();
