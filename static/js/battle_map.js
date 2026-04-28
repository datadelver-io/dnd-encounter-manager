document.addEventListener('DOMContentLoaded', function () {
  var combatants = JSON.parse(document.getElementById('combatants-data').textContent);
  var selectedId = null;
  var tokenEls = {};   // combatant id → token element on grid
  var savingEl = createSavingIndicator();

  // ── Place tokens that already have saved positions ──────────────────
  combatants.forEach(function (c) {
    if (c.grid_x !== null && c.grid_y !== null) {
      placeToken(c, c.grid_x, c.grid_y);
    }
  });

  // ── Single unified click handler on the grid ────────────────────────
  document.getElementById('battle-grid').addEventListener('click', function (e) {

    // Priority 1: was a token clicked?
    var token = e.target.closest('.bm-token');
    if (token) {
      var id = parseInt(token.dataset.combatantId, 10);
      if (selectedId === id) {
        deselectAll();
      } else {
        selectCombatant(id);
      }
      return;
    }

    // Priority 2: was an empty cell clicked while a token is selected?
    var cell = e.target.closest('.bm-cell');
    if (!cell || selectedId === null) return;

    // Block if the cell is occupied by a different token
    var occupant = cell.querySelector('.bm-token');
    if (occupant && occupant.dataset.combatantId !== String(selectedId)) return;

    var x = parseInt(cell.dataset.x, 10);
    var y = parseInt(cell.dataset.y, 10);
    moveToken(selectedId, x, y);
    savePosition(selectedId, x, y);
    deselectAll();
  });

  // ── Sidebar row click (delegated) ───────────────────────────────────
  var initiativeList = document.getElementById('initiative-list');
  if (initiativeList) {
    initiativeList.addEventListener('click', function (e) {
      var row = e.target.closest('.bm-combatant-row');
      if (!row) return;
      var id = parseInt(row.dataset.combatantId, 10);
      if (isNaN(id)) return;
      if (selectedId === id) {
        deselectAll();
      } else {
        selectCombatant(id);
      }
    });
  }

  // ── Deselect button ─────────────────────────────────────────────────
  var clearBtn = document.getElementById('clear-selection');
  if (clearBtn) {
    clearBtn.addEventListener('click', deselectAll);
  }

  // ── Cell hover highlight while token is selected ────────────────────
  var grid = document.getElementById('battle-grid');
  grid.addEventListener('mouseover', function (e) {
    if (selectedId === null) return;
    var cell = e.target.closest('.bm-cell');
    if (!cell) return;
    document.querySelectorAll('.bm-cell.cell-highlight').forEach(function (c) {
      c.classList.remove('cell-highlight');
    });
    cell.classList.add('cell-highlight');
  });
  grid.addEventListener('mouseleave', function () {
    document.querySelectorAll('.bm-cell.cell-highlight').forEach(function (c) {
      c.classList.remove('cell-highlight');
    });
  });

  // ── Helpers ─────────────────────────────────────────────────────────

  function placeToken(combatant, x, y) {
    var cell = document.getElementById('cell-' + x + '-' + y);
    if (!cell) return;

    // Remove old token element if it exists
    var existing = tokenEls[combatant.id];
    if (existing) existing.remove();

    var token = document.createElement('div');
    token.className = 'bm-token' +
      (combatant.is_npc ? ' token-npc' : ' token-pc') +
      (combatant.is_current_turn ? ' token-active' : '');
    token.dataset.combatantId = String(combatant.id);
    token.textContent = combatant.initials;
    token.title = combatant.name + ' — ' + combatant.hp_current + '/' + combatant.hp_max + ' HP';

    var hpBar = document.createElement('div');
    hpBar.className = 'token-hp-bar';
    var hpFill = document.createElement('div');
    hpFill.className = 'token-hp-fill' + (combatant.hp_percent < 25 ? ' hp-critical' : '');
    hpFill.style.width = combatant.hp_percent + '%';
    hpBar.appendChild(hpFill);
    token.appendChild(hpBar);

    cell.appendChild(token);
    tokenEls[combatant.id] = token;

    updateSidebarPosition(combatant.id, x, y);
  }

  function moveToken(id, x, y) {
    var combatant = combatants.find(function (c) { return c.id === id; });
    if (!combatant) return;
    combatant.grid_x = x;
    combatant.grid_y = y;
    placeToken(combatant, x, y);
  }

  function selectCombatant(id) {
    deselectAll();
    selectedId = id;

    var token = tokenEls[id];
    if (token) token.classList.add('token-selected');

    var sidebarRow = document.getElementById('sidebar-' + id);
    if (sidebarRow) {
      sidebarRow.classList.add('sidebar-selected');
      sidebarRow.scrollIntoView({ block: 'nearest' });
    }

    if (clearBtn) clearBtn.style.display = '';

    var combatant = combatants.find(function (c) { return c.id === id; });
    var hint = document.getElementById('bm-hint');
    if (hint && combatant) {
      hint.textContent = 'Moving: ' + combatant.name + ' — click any empty cell to place';
    }
  }

  function deselectAll() {
    selectedId = null;

    document.querySelectorAll('.bm-token.token-selected').forEach(function (el) {
      el.classList.remove('token-selected');
    });
    document.querySelectorAll('.bm-combatant-row.sidebar-selected').forEach(function (el) {
      el.classList.remove('sidebar-selected');
    });
    document.querySelectorAll('.bm-cell.cell-highlight').forEach(function (c) {
      c.classList.remove('cell-highlight');
    });

    if (clearBtn) clearBtn.style.display = 'none';

    var hint = document.getElementById('bm-hint');
    if (hint) hint.textContent = 'Click a token to select it, then click a cell to move it';
  }

  function updateSidebarPosition(id, x, y) {
    var row = document.getElementById('sidebar-' + id);
    if (!row) return;
    var posEl = row.querySelector('.bm-position-text');
    if (!posEl) return;
    posEl.classList.remove('bm-unplaced');
    posEl.textContent = '📍 (' + x + ', ' + y + ')';
  }

  function savePosition(id, x, y) {
    var url = UPDATE_URL_TEMPLATE.replace('{id}', id);
    showSaving(true);
    fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': CSRF_TOKEN,
      },
      body: JSON.stringify({ grid_x: x, grid_y: y }),
    })
      .then(function (r) { return r.json(); })
      .then(function () { showSaving(false); })
      .catch(function () { showSaving(false); });
  }

  function showSaving(on) {
    savingEl.classList.toggle('visible', on);
  }

  function createSavingIndicator() {
    var el = document.createElement('div');
    el.className = 'bm-saving';
    el.textContent = 'Saving…';
    document.body.appendChild(el);
    return el;
  }
});
