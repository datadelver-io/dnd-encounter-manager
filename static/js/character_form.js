document.addEventListener('DOMContentLoaded', function() {
  var addBtn = document.getElementById('add-inventory-row');
  if (!addBtn) return;

  var totalForms = document.getElementById('id_inventory-TOTAL_FORMS');
  var tbody = document.getElementById('formset-body');
  var templateRow = tbody ? tbody.querySelector('.formset-row') : null;

  if (!totalForms || !tbody || !templateRow) return;

  addBtn.addEventListener('click', function() {
    var formCount = parseInt(totalForms.value, 10);
    var newRow = templateRow.cloneNode(true);
    newRow.innerHTML = newRow.innerHTML.replace(/__prefix__|inventory-0/g, 'inventory-' + formCount);
    newRow.querySelectorAll('input, select').forEach(function(el) {
      el.value = '';
      if (el.type === 'checkbox') el.checked = false;
    });
    tbody.appendChild(newRow);
    totalForms.value = formCount + 1;
  });
});
