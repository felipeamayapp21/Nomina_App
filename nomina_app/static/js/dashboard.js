let charts = {};
let vistaActual = 'mensual';

const NOMBRES_MES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
  'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

function nombreMes(ym) {
  const p = String(ym || '').split('-');
  if (p.length !== 2) return ym;
  return (NOMBRES_MES[parseInt(p[1], 10) - 1] || p[1]) + ' ' + p[0];
}

function leerMesesData() {
  const el = document.getElementById('meses-data');
  if (!el) return {};
  try { return JSON.parse(el.textContent) || {}; } catch (e) { return {}; }
}

function mostrarSinDatos(mes) {
  const caja = document.getElementById('sin-datos');
  const emp = document.getElementById('emp-select');
  const nombre = emp.options[emp.selectedIndex] ? emp.options[emp.selectedIndex].text : '';
  document.getElementById('sin-datos-msg').textContent =
    'No hay jornadas registradas para ' + nombreMes(mes) + ' de ' + nombre + '.';
  const meses = (leerMesesData()[emp.value] || []);
  const cont = document.getElementById('meses-lista');
  cont.innerHTML = '';
  if (meses.length) {
    const p = document.createElement('span');
    p.className = 'text-muted';
    p.textContent = 'Meses con jornadas: ';
    cont.appendChild(p);
    meses.forEach(function (m) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn btn-sm';
      b.style.marginLeft = '0.35rem';
      b.textContent = nombreMes(m);
      b.onclick = function () {
        document.getElementById('mes-input').value = m;
        cargarDashboard();
      };
      cont.appendChild(b);
    });
  }
  caja.style.display = '';
}

function ocultarSinDatos() {
  const caja = document.getElementById('sin-datos');
  if (caja) caja.style.display = 'none';
}

function destruirCharts() {
  Object.values(charts).forEach(function (c) { if (c) c.destroy(); });
  charts = {};
}

function cambiarVista(vista) {
  vistaActual = vista;
  document.getElementById('btn-vista-mensual').classList.toggle('active', vista === 'mensual');
  document.getElementById('btn-vista-quincenal').classList.toggle('active', vista === 'quincenal');
  document.getElementById('kpi-container').style.display = vista === 'mensual' ? '' : 'none';
  document.querySelector('.charts-grid').style.display = vista === 'mensual' ? '' : 'none';
  document.getElementById('quincenas-container').style.display = vista === 'quincenal' ? '' : 'none';
  if (vista === 'quincenal') {
    cargarQuincenas();
  }
}

function cargarDashboard() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;

  if (!emp) { document.getElementById('kpi-horas').textContent = '--'; return; }

  const url = '/dashboard/api/' + emp + '/' + mes;

  fetch(url)
    .then(function (r) { return r.json(); })
    .then(function (data) {
      const d = data[emp];
      if (!d) return;

      if (!d.dias_laborados) {
        mostrarSinDatos(mes);
      } else {
        ocultarSinDatos();
      }

      document.getElementById('kpi-horas').textContent = d.total_horas;
      document.getElementById('kpi-dias').textContent = d.dias_laborados;
      document.getElementById('kpi-nocturnas').textContent = d.horas_nocturnas;
      document.getElementById('kpi-extra').textContent = d.horas_extra;
      var kpiExtraD = document.getElementById('kpi-extra-d');
      var kpiExtraN = document.getElementById('kpi-extra-n');
      if (kpiExtraD) kpiExtraD.textContent = d.horas_extra_diurnas != null ? d.horas_extra_diurnas : 0;
      if (kpiExtraN) kpiExtraN.textContent = d.horas_extra_nocturnas != null ? d.horas_extra_nocturnas : 0;
      document.getElementById('kpi-dominicales').textContent = d.dias_dominicales;
      document.getElementById('kpi-festivos').textContent = d.dias_festivos;
      document.getElementById('kpi-ordinarias').textContent = d.horas_ordinarias;
      document.getElementById('kpi-horas-dom').textContent = d.horas_dominicales || 0;
      document.getElementById('kpi-salario-base').textContent = '$' + Number(d.salario_base || 0).toLocaleString('es-CO');
      var kpiSalPagado = document.getElementById('kpi-salario-pagado');
      var kpiRecNoct = document.getElementById('kpi-recargos-noct');
      var kpiRecDom = document.getElementById('kpi-recargos-dom');
      var kpiPagExtras = document.getElementById('kpi-pago-extras');
      if (kpiSalPagado) kpiSalPagado.textContent = fmt(d.salario_fijo || 0);
      if (kpiRecNoct) kpiRecNoct.textContent = fmt(d.pago_recargos_nocturnos || 0);
      if (kpiRecDom) kpiRecDom.textContent = fmt(d.pago_recargos_dominicales || 0);
      if (kpiPagExtras) kpiPagExtras.textContent = fmt(d.pago_horas_extras || 0);
      document.getElementById('kpi-auxilio').textContent = '$' + Number(d.auxilio_transporte || 0).toLocaleString('es-CO');
      document.getElementById('kpi-deducciones').textContent = '$' + Number(d.total_deducciones || 0).toLocaleString('es-CO');
      document.getElementById('kpi-bruto').textContent = '$' + Number(d.total_devengado || d.total_bruto).toLocaleString('es-CO');
      document.getElementById('kpi-neto').textContent = '$' + Number(d.total_neto).toLocaleString('es-CO');

      destruirCharts();

      var donutCtx = document.getElementById('chart-donut').getContext('2d');
      charts.donut = new Chart(donutCtx, {
        type: 'doughnut',
        data: {
          labels: ['Diurnas (días normales)', 'Nocturnas (días normales)', 'Horas extra diurnas', 'Horas extra nocturnas', 'Dominicales/festivos'],
          datasets: [{
            data: [
              d.horas_normales_diurnas || 0,
              d.horas_normales_nocturnas || 0,
              d.horas_extra_diurnas || 0,
              d.horas_extra_nocturnas || 0,
              d.horas_dominicales || 0
            ],
            backgroundColor: ['#f0b429', '#3b82f6', '#ef4444', '#f97316', '#22c55e'],
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: { labels: { color: '#f1f5f9' } },
            tooltip: {
              callbacks: {
                label: function (ctx) {
                  var total = ctx.dataset.data.reduce(function (a, b) { return a + b; }, 0);
                  var pct = total > 0 ? (ctx.parsed / total * 100).toFixed(1) : 0;
                  return ctx.label + ': ' + ctx.parsed.toFixed(2) + 'h (' + pct + '%)';
                }
              }
            }
          }
        }
      });

      var dias = d.detalle_dias || [];
      var labels = dias.map(function (x) { return x.fecha.slice(8); });
      var valores = dias.map(function (x) { return x.pago_bruto; });

      var barrasCtx = document.getElementById('chart-barras').getContext('2d');
      charts.barras = new Chart(barrasCtx, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Pago diario',
            data: valores,
            backgroundColor: '#f0b429',
            borderRadius: 4
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            x: { ticks: { color: '#64748b' }, grid: { color: '#2e3347' } },
            y: { ticks: { color: '#64748b', callback: function (v) { return '$' + v.toLocaleString('es-CO'); } }, grid: { color: '#2e3347' } }
          }
        }
      });

      var acum = 0;
      var acumulados = valores.map(function (v) { acum += v; return acum; });

      var lineaCtx = document.getElementById('chart-linea').getContext('2d');
      charts.linea = new Chart(lineaCtx, {
        type: 'line',
        data: {
          labels: labels,
          datasets: [{
            label: 'Acumulado',
            data: acumulados,
            borderColor: '#22c55e',
            backgroundColor: 'rgba(34,197,94,0.1)',
            fill: true,
            tension: 0.3,
            pointRadius: 3
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { labels: { color: '#f1f5f9' } } },
          scales: {
            x: { ticks: { color: '#64748b' }, grid: { color: '#2e3347' } },
            y: { ticks: { color: '#64748b', callback: function (v) { return '$' + v.toLocaleString('es-CO'); } }, grid: { color: '#2e3347' } }
          }
        }
      });
    })
    .catch(function () {
      mostrarToast('Error al cargar el resumen mensual', 'error');
    });
}

function fmt(v) { return '$' + Number(v || 0).toLocaleString('es-CO'); }

function cargarQuincenas() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;
  if (!emp) return;

  fetch('/dashboard/api/' + emp + '/' + mes + '/quincenas')
    .then(function (r) { return r.json(); })
    .then(function (data) {
      var qs = data.quincenas || [];
      qs.forEach(function (q) {
        var n = q.numero;
        var rangoEl = document.getElementById('q' + n + '-rango');
        if (rangoEl) rangoEl.textContent = q.rango;
        document.getElementById('q' + n + '-neto').textContent = fmt(q.total_neto);
        document.getElementById('q' + n + '-devengado').textContent = fmt(q.total_devengado);
        document.getElementById('q' + n + '-deducciones').textContent = fmt(q.total_deducciones);
        document.getElementById('q' + n + '-horas').textContent = q.total_horas;
        document.getElementById('q' + n + '-extra').textContent = q.horas_extra;
        document.getElementById('q' + n + '-dias').textContent = q.dias_laborados;
        var elSalario = document.getElementById('q' + n + '-salario');
        var elRecNoct = document.getElementById('q' + n + '-recnoct');
        var elExtras = document.getElementById('q' + n + '-extras');
        if (elSalario) elSalario.textContent = fmt(q.salario_fijo || 0);
        if (elRecNoct) elRecNoct.textContent = fmt(q.pago_recargos_nocturnos || 0);
        if (elExtras) elExtras.textContent = fmt(q.pago_horas_extras || 0);
        document.getElementById('q' + n + '-auxilio').textContent = fmt(q.auxilio_transporte);
      });
    });
}

function descargarPDF() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;
  if (emp && mes) {
    window.location.href = '/dashboard/pdf/' + emp + '/' + mes;
  }
}

function mostrarToast(msg, tipo) {
  var container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.style.cssText = 'position:fixed;top:1rem;right:1rem;z-index:9999;display:flex;flex-direction:column;gap:0.5rem;';
    document.body.appendChild(container);
  }
  var t = document.createElement('div');
  t.className = 'toast toast-' + tipo;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(function () { t.remove(); }, 6000);
}

function enviarCorreo() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;
  const btn = document.getElementById('btn-enviar');
  if (!emp || !mes) { return; }
  btn.disabled = true;
  btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Enviando...';
  fetch('/dashboard/enviar-correo/' + emp + '/' + mes, { method: 'POST' })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      if (data.ok) {
        mostrarToast('Correo enviado correctamente', 'success');
      } else {
        mostrarToast(data.error || 'Error al enviar', 'error');
      }
    })
    .catch(function () {
      mostrarToast('Error de conexion al enviar correo', 'error');
    })
    .finally(function () {
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-envelope-at"></i> Enviar por correo';
    });
}

function descargarCSV() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;
  if (emp && mes) {
    window.location.href = '/dashboard/csv/' + emp + '/' + mes;
  }
}

function abrirComparador() {
  const emp = document.getElementById('emp-select').value;
  const mes = document.getElementById('mes-input').value;
  if (emp && mes) {
    window.location.href = '/dashboard/comparar/' + emp + '/' + mes;
  }
}

function initDashboard() {
  const emp = document.getElementById('emp-select');
  const mes = document.getElementById('mes-input');
  if (!emp || !mes) return;
  emp.addEventListener('change', cargarDashboard);
  mes.addEventListener('change', cargarDashboard);
  if (emp.value) cargarDashboard();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initDashboard);
} else {
  initDashboard();
}
