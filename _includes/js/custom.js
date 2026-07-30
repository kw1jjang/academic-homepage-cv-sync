function togglePubs() {
  var sel = document.getElementById('pub-selected');
  var full = document.getElementById('pub-full');
  var btn = document.getElementById('pub-toggle-btn');
  if (full.style.display === 'none') {
    full.style.display = 'block';
    sel.style.display = 'none';
    btn.textContent = 'Show selected publications';
  } else {
    full.style.display = 'none';
    sel.style.display = 'block';
    btn.textContent = 'Show all publications';
  }
}
