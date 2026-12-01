'use strict';

(function () {
  const PATTERNS = {
    inicio: [1, 0, 0, 0, 0, 0],
    acordar: [1, 0, 0, 0, 0, 1],
    vestir: [1, 1, 0, 0, 0, 0],
    cafe: [1, 0, 0, 1, 0, 0],
    escola: [1, 0, 1, 0, 0, 0],
    se: [0, 1, 1, 0, 1, 0],
    a: [1, 0, 0, 0, 0, 0],
    b: [1, 1, 0, 0, 0, 0],
    c: [1, 0, 0, 1, 0, 0],
    print: [1, 1, 1, 0, 0, 0],
    equal: [0, 0, 1, 0, 0, 1],
  };

  const reduceMotion = () =>
    document.body.classList.contains('reduce-motion') ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function cellHTML(patternKey) {
    const bits = PATTERNS[patternKey] || [0, 0, 0, 0, 0, 0];
    return bits
      .map((on, i) => `<span class="bc-dot${on ? ' is-on' : ''}" data-dot="${i + 1}"></span>`)
      .join('');
  }

  function fillCells(root) {
    root.querySelectorAll('.bc-cell[data-pattern]').forEach((cell) => {
      if (!cell.dataset.ready) {
        cell.innerHTML = cellHTML(cell.dataset.pattern);
        cell.dataset.ready = '1';
      }
    });
  }

  function makeBlock(cmd, { removable = false, onActivate } = {}) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'bc-block' + (removable ? ' is-placed' : '');
    btn.setAttribute('role', 'listitem');
    btn.dataset.id = cmd.id;
    btn.innerHTML = `
      <span class="bc-cell" data-pattern="${cmd.pattern}" aria-hidden="true"></span>
      <span class="bc-block__meta">
        <strong>${cmd.label}</strong>
        <span>${removable ? 'remover' : 'adicionar'}</span>
      </span>
    `;
    btn.setAttribute(
      'aria-label',
      removable
        ? `Bloco ${cmd.label} na sequência. Ativar para remover.`
        : `Adicionar bloco ${cmd.label}`,
    );
    fillCells(btn);
    btn.addEventListener('click', onActivate);
    btn.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        onActivate();
      }
    });
    return btn;
  }

  const sequenceRoot = document.getElementById('sequence-demo');
  if (sequenceRoot) initSequenceDemo(sequenceRoot);

  const runDecision = document.getElementById('run-decision');
  if (runDecision) {
    fillCells(document.getElementById('decision-demo') || document);
    runDecision.addEventListener('click', () => evaluateDecision(true));
    ['val-a', 'val-b', 'val-op'].forEach((id) => {
      document.getElementById(id)?.addEventListener('change', () => evaluateDecision(false));
    });
    evaluateDecision(false);
  }

  const bridgeRoot = document.getElementById('bridge-demo');
  if (bridgeRoot) initBridgeDemo(bridgeRoot);

  fillCells(document);

  function initSequenceDemo(root) {
    const commands = [
      { id: 'acordar', label: 'Acordar', pattern: 'acordar' },
      { id: 'vestir', label: 'Vestir', pattern: 'vestir' },
      { id: 'cafe', label: 'Café', pattern: 'cafe' },
      { id: 'escola', label: 'Escola', pattern: 'escola' },
    ];
    const expected = commands.map((c) => c.id);
    const pool = root.querySelector('.demo-pool');
    const program = root.querySelector('.demo-program');
    const feedback = root.querySelector('.demo-feedback');
    const reader = root.querySelector('#sequence-reader');
    let selected = [];
    let playing = false;

    function render() {
      pool.innerHTML = '';
      program.innerHTML = '';
      commands.forEach((cmd) => {
        if (!selected.includes(cmd.id)) {
          pool.appendChild(
            makeBlock(cmd, {
              onActivate: () => {
                if (playing) return;
                selected.push(cmd.id);
                render();
              },
            }),
          );
        }
      });
      selected.forEach((id, index) => {
        const cmd = commands.find((c) => c.id === id);
        const el = makeBlock(cmd, {
          removable: true,
          onActivate: () => {
            if (playing) return;
            selected = selected.filter((x) => x !== id);
            render();
          },
        });
        el.style.setProperty('--i', String(index));
        program.appendChild(el);
      });
      if (!selected.length) {
        program.innerHTML = '<span class="micro">Adicione blocos Braille na ordem desejada.</span>';
      }
      if (reader) reader.classList.remove('is-moving');
    }

    async function play() {
      if (playing) return;
      if (!selected.length) {
        feedback.textContent = 'Adicione ao menos um bloco antes de animar.';
        return;
      }
      playing = true;
      feedback.textContent = 'Lendo a sequência bloco a bloco…';
      const blocks = [...program.querySelectorAll('.bc-block')];
      blocks.forEach((b) => b.classList.remove('is-reading'));

      for (let i = 0; i < blocks.length; i += 1) {
        const block = blocks[i];
        blocks.forEach((b) => b.classList.remove('is-reading'));
        block.classList.add('is-reading');
        pulseDots(block);
        if (reader) {
          reader.classList.add('is-moving');
          reader.style.left = `${block.offsetLeft + block.offsetWidth / 2 - 10}px`;
        }
        feedback.textContent = `Passo ${i + 1}: ${block.querySelector('strong')?.textContent || ''}`;
        await wait(reduceMotion() ? 120 : 700);
      }

      blocks.forEach((b) => b.classList.remove('is-reading'));
      if (reader) reader.classList.remove('is-moving');
      feedback.textContent = 'Leitura concluída. Verifique se a ordem resolve o desafio.';
      playing = false;
    }

    root.querySelector('[data-action="play"]')?.addEventListener('click', play);

    root.querySelector('[data-action="check"]')?.addEventListener('click', () => {
      if (selected.length !== expected.length) {
        feedback.textContent = 'Monte a sequência completa antes de verificar.';
        return;
      }
      const ok = selected.every((id, i) => id === expected[i]);
      feedback.textContent = ok
        ? 'Ordem correta: os blocos formam o algoritmo do dia a dia.'
        : 'A ordem está diferente. Reorganize os blocos e anime de novo.';
    });

    root.querySelector('[data-action="reset"]')?.addEventListener('click', () => {
      selected = [];
      feedback.textContent = '';
      playing = false;
      render();
    });

    render();
  }

  function evaluateDecision(animate) {
    const a = Number(document.getElementById('val-a')?.value || 0);
    const b = Number(document.getElementById('val-b')?.value || 0);
    const op = document.getElementById('val-op')?.value || 'gt';
    let result = false;
    let label = 'A > B';
    if (op === 'gt') {
      result = a > b;
      label = 'A > B';
    }
    if (op === 'lt') {
      result = a < b;
      label = 'A < B';
    }
    if (op === 'eq') {
      result = a === b;
      label = 'A = B';
    }

    const labelEl = document.getElementById('decision-label');
    if (labelEl) labelEl.textContent = label;

    const block = document.getElementById('decision-block');
    const yes = document.getElementById('branch-yes');
    const no = document.getElementById('branch-no');
    const stage = document.getElementById('decision-stage');

    yes?.classList.remove('is-active', 'is-pulse');
    no?.classList.remove('is-active', 'is-pulse');

    const run = () => {
      yes?.classList.toggle('is-active', result);
      no?.classList.toggle('is-active', !result);
      if (animate) {
        (result ? yes : no)?.classList.add('is-pulse');
        if (block) pulseDots(block);
      }
      const feedback = document.getElementById('decision-feedback');
      if (feedback) {
        feedback.textContent = result
          ? `Condição ${label} verdadeira (${a}, ${b}). Seguimos o caminho SE.`
          : `Condição ${label} falsa (${a}, ${b}). Seguimos o caminho SENÃO.`;
      }
    };

    if (animate && !reduceMotion()) {
      stage?.classList.add('is-thinking');
      block?.classList.add('is-reading');
      setTimeout(() => {
        stage?.classList.remove('is-thinking');
        block?.classList.remove('is-reading');
        run();
      }, 480);
    } else {
      run();
    }
  }

  function initBridgeDemo(root) {
    const steps = [
      { id: 'inicio', label: 'INÍCIO', pattern: 'inicio', code: '# início do algoritmo' },
      { id: 'a', label: 'A ← 5', pattern: 'a', code: 'A = 5' },
      { id: 'print', label: 'SAÍDA', pattern: 'print', code: 'print(A)' },
    ];
    const row = root.querySelector('#bridge-blocks');
    const codeEl = root.querySelector('#bridge-code code') || root.querySelector('#bridge-code');
    const feedback = root.querySelector('#bridge-feedback');
    let playing = false;

    function renderIdle() {
      row.innerHTML = '';
      steps.forEach((step, index) => {
        const el = document.createElement('div');
        el.className = 'bc-block bc-block--static';
        el.style.setProperty('--i', String(index));
        el.innerHTML = `
          <span class="bc-cell" data-pattern="${step.pattern}" aria-hidden="true"></span>
          <span class="bc-block__meta"><strong>${step.label}</strong><span>bloco</span></span>
        `;
        fillCells(el);
        row.appendChild(el);
      });
      if (codeEl) codeEl.textContent = '# pressione Animar';
    }

    async function play() {
      if (playing) return;
      playing = true;
      feedback.textContent = 'Interpretando a montagem física…';
      if (codeEl) codeEl.textContent = '';
      const blocks = [...row.querySelectorAll('.bc-block')];
      const lines = [];

      for (let i = 0; i < steps.length; i += 1) {
        blocks.forEach((b) => b.classList.remove('is-reading'));
        blocks[i]?.classList.add('is-reading');
        pulseDots(blocks[i]);
        lines.push(steps[i].code);
        if (codeEl) codeEl.textContent = lines.join('\n');
        feedback.textContent = `Bloco "${steps[i].label}" → representação digital`;
        await wait(reduceMotion() ? 100 : 750);
      }

      blocks.forEach((b) => b.classList.remove('is-reading'));
      feedback.textContent = 'Montagem interpretada. O toque continua sendo o ponto de partida.';
      playing = false;
    }

    root.querySelector('[data-action="bridge-play"]')?.addEventListener('click', play);
    root.querySelector('[data-action="bridge-reset"]')?.addEventListener('click', () => {
      playing = false;
      feedback.textContent = '';
      renderIdle();
    });

    renderIdle();
  }

  function pulseDots(block) {
    if (!block || reduceMotion()) return;
    block.querySelectorAll('.bc-dot.is-on').forEach((dot, i) => {
      dot.classList.remove('is-pulse');
      // force reflow
      void dot.offsetWidth;
      dot.style.animationDelay = `${i * 60}ms`;
      dot.classList.add('is-pulse');
    });
  }

  function wait(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
})();
