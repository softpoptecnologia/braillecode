'use strict';

(function () {
  const sequenceRoot = document.getElementById('sequence-demo');
  if (sequenceRoot) initSequenceDemo(sequenceRoot);

  const runDecision = document.getElementById('run-decision');
  if (runDecision) {
    runDecision.addEventListener('click', evaluateDecision);
    ['val-a', 'val-b', 'val-op'].forEach((id) => {
      document.getElementById(id)?.addEventListener('change', evaluateDecision);
    });
  }

  function initSequenceDemo(root) {
    const commands = [
      { id: 'acordar', label: 'Acordar' },
      { id: 'vestir', label: 'Vestir-se' },
      { id: 'cafe', label: 'Tomar café' },
      { id: 'escola', label: 'Ir à escola' },
    ];
    const expected = commands.map((c) => c.id);
    const pool = root.querySelector('.demo-pool');
    const program = root.querySelector('.demo-program');
    const feedback = root.querySelector('.demo-feedback');
    let selected = [];

    function render() {
      pool.innerHTML = '';
      program.innerHTML = '';
      commands.forEach((cmd) => {
        if (!selected.includes(cmd.id)) {
          pool.appendChild(chip(cmd, () => {
            selected.push(cmd.id);
            render();
          }));
        }
      });
      selected.forEach((id, index) => {
        const cmd = commands.find((c) => c.id === id);
        const el = chip(cmd, () => {
          selected = selected.filter((x) => x !== id);
          render();
        }, true);
        el.setAttribute('aria-label', `Passo ${index + 1}: ${cmd.label}. Ativar para remover.`);
        program.appendChild(el);
      });
      if (!selected.length) {
        program.innerHTML = '<span class="micro">Adicione comandos na ordem desejada.</span>';
      }
    }

    function chip(cmd, onActivate, inProgram) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cmd-chip' + (inProgram ? ' in-program' : '');
      btn.textContent = cmd.label;
      btn.setAttribute('role', 'listitem');
      btn.addEventListener('click', onActivate);
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onActivate();
        }
      });
      return btn;
    }

    root.querySelector('[data-action="check"]')?.addEventListener('click', () => {
      if (selected.length !== expected.length) {
        feedback.textContent = 'Monte a sequência completa antes de verificar.';
        return;
      }
      const ok = selected.every((id, i) => id === expected[i]);
      feedback.textContent = ok
        ? 'Ordem correta: a sequência resolve o problema do dia a dia.'
        : 'A ordem está diferente. Compare com a rotina e ajuste os passos.';
    });

    root.querySelector('[data-action="reset"]')?.addEventListener('click', () => {
      selected = [];
      feedback.textContent = '';
      render();
    });

    render();
  }

  function evaluateDecision() {
    const a = Number(document.getElementById('val-a')?.value || 0);
    const b = Number(document.getElementById('val-b')?.value || 0);
    const op = document.getElementById('val-op')?.value || 'gt';
    let result = false;
    let label = 'A > B';
    if (op === 'gt') { result = a > b; label = 'A > B'; }
    if (op === 'lt') { result = a < b; label = 'A < B'; }
    if (op === 'eq') { result = a === b; label = 'A = B'; }

    const yes = document.getElementById('branch-yes');
    const no = document.getElementById('branch-no');
    yes?.classList.toggle('is-active', result);
    no?.classList.toggle('is-active', !result);

    const feedback = document.getElementById('decision-feedback');
    if (feedback) {
      feedback.textContent = result
        ? `Condição ${label} é verdadeira (${a}, ${b}). Seguimos o caminho SE.`
        : `Condição ${label} é falsa (${a}, ${b}). Seguimos o caminho SENÃO.`;
    }
  }
})();
