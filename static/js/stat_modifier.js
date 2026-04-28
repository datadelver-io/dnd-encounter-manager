document.addEventListener('DOMContentLoaded', function() {
  var statNames = ['strength', 'dexterity', 'constitution', 'intelligence', 'wisdom', 'charisma'];

  statNames.forEach(function(stat) {
    var input = document.getElementById('id_' + stat);
    var modDisplay = document.getElementById('mod_' + stat);
    if (!input || !modDisplay) return;

    function update() {
      var val = parseInt(input.value, 10);
      if (isNaN(val)) { modDisplay.textContent = '—'; return; }
      var mod = Math.floor((val - 10) / 2);
      modDisplay.textContent = (mod >= 0 ? '+' : '') + mod;
      modDisplay.style.color = mod >= 0 ? '#7ec47e' : '#ff6666';
    }
    input.addEventListener('input', update);
    update();
  });

  var rollAllBtn = document.getElementById('roll-all-stats');
  if (rollAllBtn) {
    rollAllBtn.addEventListener('click', function() {
      statNames.forEach(function(stat) {
        var input = document.getElementById('id_' + stat);
        var cell = input && input.closest('.stat-input-cell');
        if (!input) return;
        input.value = roll4d6DropLowest();
        input.dispatchEvent(new Event('input'));
        if (cell) flashElement(cell);
      });
    });
  }
});
