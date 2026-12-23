document.addEventListener('DOMContentLoaded', function () {
  var simForm = document.getElementById('simulador-form');
  if (simForm) {
    simForm.addEventListener('submit', function (e) {
      var fechaObj = document.getElementById('fecha-objetivo').value;
      if (!fechaObj) { e.preventDefault(); alert('Selecciona una fecha objetivo'); }
    });
  }
});
