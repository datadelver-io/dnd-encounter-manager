document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.roll-initiative').forEach(function(btn) {
    btn.addEventListener('click', function() {
      var targetName = btn.getAttribute('data-target');
      var input = document.querySelector('[name="' + targetName + '"]');
      if (!input) return;
      var roll = rollDie(20);
      input.value = roll;
      flashElement(input);
    });
  });

  var rollNewBtn = document.querySelector('.roll-new-initiative');
  if (rollNewBtn) {
    rollNewBtn.addEventListener('click', function() {
      var initiativeInput = rollNewBtn.previousElementSibling;
      if (initiativeInput && initiativeInput.type === 'number') {
        initiativeInput.value = rollDie(20);
        flashElement(initiativeInput);
      }
    });
  }
});
