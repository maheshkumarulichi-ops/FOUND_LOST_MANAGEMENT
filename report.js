(async () => {
  await initNav('report');
  const k = new URLSearchParams(location.search).get('kind');
  if (k) kind.value = k;
  f.onsubmit = async (e) => {
    e.preventDefault(); msg.className = 'msg';
    const fd = new FormData();
    ['kind', 'title', 'category', 'colour', 'brand', 'location', 'description'].forEach((id) => fd.append(id, document.getElementById(id).value));
    if (image.files[0]) fd.append('image', image.files[0]);
    try {
      const r = await API.form('/api/items', fd);
      location.href = `/pages/myreports.html?new=${r.id}`;
    } catch (err) { msg.className = 'msg err'; msg.textContent = err.message; }
  };
})();
