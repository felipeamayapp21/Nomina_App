function addBloque() {
  const container = document.getElementById('bloques-container');
  const row = document.createElement('div');
  row.className = 'bloque-row';
  row.innerHTML = `
    <input type="time" name="inicio[]" required>
    <input type="time" name="fin[]" required>
    <button type="button" class="btn btn-danger btn-sm" onclick="this.parentElement.remove()">
      <i class="bi bi-trash"></i>
    </button>
  `;
  container.appendChild(row);
}

document.addEventListener('DOMContentLoaded', function () {
  setTimeout(function () {
    document.querySelectorAll('.toast').forEach(function (t) {
      t.style.transition = 'opacity 0.5s';
      t.style.opacity = '0';
      setTimeout(function () { t.remove(); }, 500);
    });
  }, 3000);
});
