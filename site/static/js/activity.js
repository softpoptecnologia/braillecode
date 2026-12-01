'use strict';

(function () {
  const root = document.querySelector('[data-activity-play]');
  if (!root) return;

  const topic = (root.dataset.topic || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
  const pool = root.querySelector('[data-play-pool]');
  const program = root.querySelector('[data-play-program]');
  const feedback = root.querySelector('[data-play-feedback]');
  const brief = root.querySelector('[data-play-brief]');
  const xpEl = root.querySelector('[data-xp]');
  const goalEl = root.querySelector('[data-play-goal]');

  const packs = {
    sequencias: {
      goal: 'Objetivo: montar a rotina do dia para chegar à escola sem pular etapas.',
      brief: 'Ordem correta: Acordar → Vestir → Café → Escola. Se a ordem mudar, a rotina “quebra”.',
      hint: 'Ninguém toma café dormindo. Comece por Acordar.',
      success: 'Missão cumprida! A sequência resolve o problema do dia a dia — isso é um algoritmo.',
      fail: 'Ordem incorreta. Na vida real essa rotina não funciona. Reorganize e valide de novo.',
      expected: ['acordar', 'vestir', 'cafe', 'escola'],
      pieces: [
        { id: 'acordar', label: 'Acordar', pattern: 'acordar' },
        { id: 'vestir', label: 'Vestir', pattern: 'vestir' },
        { id: 'cafe', label: 'Café', pattern: 'cafe' },
        { id: 'escola', label: 'Escola', pattern: 'escola' },
      ],
    },
    algoritmos: {
      goal: 'Objetivo: levar o marcador da partida até a chegada com o menor caminho válido.',
      brief: 'Use Partida → Frente → Frente → Chegada. Comando errado tira você do caminho.',
      hint: 'Sempre comece em Partida e termine em Chegada.',
      success: 'Caminho válido! Você programou um algoritmo que alcança o objetivo.',
      fail: 'Esse caminho não chega. Corrija os comandos — depurar faz parte do jogo.',
      expected: ['inicio', 'frente', 'frente', 'chegada'],
      pieces: [
        { id: 'inicio', label: 'Partida', pattern: 'inicio' },
        { id: 'frente', label: 'Frente', pattern: 'a' },
        { id: 'direita', label: 'Direita', pattern: 'b' },
        { id: 'chegada', label: 'Chegada', pattern: 'escola' },
      ],
      allowDup: true,
    },
    padroes: {
      goal: 'Objetivo: completar o padrão ● ■ ● ■ sem quebrar a regra.',
      brief: 'Monte: Círculo → Quadrado → Círculo → Quadrado.',
      hint: 'Depois de Círculo vem Quadrado. Depois de Quadrado, Círculo de novo.',
      success: 'Padrão correto! Você descobriu e aplicou a regra de repetição.',
      fail: 'A regra foi quebrada. Compare com ● ■ ● ■ e ajuste.',
      expected: ['circulo', 'quadrado', 'circulo', 'quadrado'],
      pieces: [
        { id: 'circulo', label: 'Círculo', pattern: 'a' },
        { id: 'quadrado', label: 'Quadrado', pattern: 'b' },
        { id: 'triangulo', label: 'Triângulo', pattern: 'c' },
      ],
      allowDup: true,
    },
    atribuicao: {
      goal: 'Objetivo: fazer A receber o valor de B (B ← 5, depois A ← B).',
      brief: 'Ordem importa: primeiro B ← 5, depois A ← B, depois Saída A.',
      hint: 'Se A ← B vier antes de definir B, A não recebe 5.',
      success: 'Atribuição correta! A agora guarda o valor que estava em B.',
      fail: 'Sequência inválida. Variável só copia valor depois que a origem existe.',
      expected: ['b5', 'ab', 'saida'],
      pieces: [
        { id: 'b5', label: 'B ← 5', pattern: 'b' },
        { id: 'ab', label: 'A ← B', pattern: 'a' },
        { id: 'saida', label: 'Saída A', pattern: 'print' },
        { id: 'a5', label: 'A ← 5', pattern: 'equal' },
      ],
    },
    condicoes: {
      goal: 'Objetivo: com A=4 e B=2, seguir o caminho verdadeiro de SE A > B.',
      brief: 'Monte: valores → condição SE → Caminho SE (verdadeiro).',
      hint: '4 > 2 é verdadeiro. O caminho SENÃO não deve ser escolhido neste caso.',
      success: 'Decisão correta! A condição é verdadeira e o fluxo segue o SE.',
      fail: 'Caminho errado para estes valores. Reavalie a condição A > B.',
      expected: ['vals', 'se', 'sim'],
      pieces: [
        { id: 'vals', label: 'A=4 B=2', pattern: 'equal' },
        { id: 'se', label: 'SE A>B', pattern: 'se' },
        { id: 'sim', label: 'Caminho SE', pattern: 'print' },
        { id: 'nao', label: 'Caminho SENÃO', pattern: 'c' },
      ],
    },
    default: {
      goal: 'Objetivo: montar Início → Ação → Fim na ordem certa.',
      brief: 'Todo algoritmo precisa de começo, meio e fim.',
      hint: 'Comece por Início e termine em Fim.',
      success: 'Sequência válida! Objetivo alcançado.',
      fail: 'Ordem inválida. Reorganize os blocos.',
      expected: ['inicio', 'acao', 'fim'],
      pieces: [
        { id: 'inicio', label: 'Início', pattern: 'inicio' },
        { id: 'acao', label: 'Ação', pattern: 'a' },
        { id: 'fim', label: 'Fim', pattern: 'print' },
      ],
    },
  };

  const aliases = [
    ['sequencias', ['sequencia', 'rotina']],
    ['algoritmos', ['algoritmo', 'caminho']],
    ['padroes', ['padrao', 'padroes']],
    ['atribuicao', ['atribuicao', 'variavel']],
    ['condicoes', ['condicao', 'decis']],
  ];
  let key = 'default';
  for (const [packKey, words] of aliases) {
    if (words.some((w) => topic.includes(w)) || topic.includes(packKey.slice(0, 5))) {
      key = packKey;
      break;
    }
  }
  const pack = packs[key] || packs.default;
  const allowDup = Boolean(pack.allowDup);
  if (brief) brief.textContent = pack.brief;
  if (goalEl) goalEl.textContent = pack.goal;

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

  let selected = [];
  let xp = 0;
  let solved = false;

  function cellHTML(patternKey) {
    const bits = PATTERNS[patternKey] || [0, 0, 0, 0, 0, 0];
    return bits
      .map((on) => `<span class="bc-dot${on ? ' is-on' : ''}"></span>`)
      .join('');
  }

  function pieceById(id) {
    return pack.pieces.find((p) => p.id === id);
  }

  function setFeedback(message, type) {
    if (!feedback) return;
    feedback.textContent = message;
    feedback.classList.remove('is-ok', 'is-bad', 'is-info');
    if (type) feedback.classList.add(type);
  }

  function setXp(value) {
    xp = value;
    if (xpEl) {
      xpEl.textContent = String(xp);
      xpEl.parentElement?.classList.add('is-pop');
      setTimeout(() => xpEl.parentElement?.classList.remove('is-pop'), 400);
    }
  }

  function liveCheck() {
    if (!selected.length) {
      setFeedback('Monte a sequência. A ordem tem que resolver o objetivo da missão.', 'is-info');
      return;
    }
    for (let i = 0; i < selected.length; i += 1) {
      if (selected[i] !== pack.expected[i]) {
        const got = pieceById(selected[i])?.label || selected[i];
        const want = pieceById(pack.expected[i])?.label || pack.expected[i];
        setFeedback(
          `Passo ${i + 1} está fora do objetivo: você colocou “${got}”, mas a missão pede “${want}” nessa posição.`,
          'is-bad',
        );
        return;
      }
    }
    if (selected.length < pack.expected.length) {
      setFeedback(
        `Bom caminho até aqui (${selected.length}/${pack.expected.length}). Continue até completar o objetivo.`,
        'is-info',
      );
      return;
    }
    setFeedback('Sequência completa e correta. Clique em “Validar missão” para conquistar o XP.', 'is-ok');
  }

  function makeBlock(piece, indexInProgram) {
    const inProgram = indexInProgram >= 0;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'bc-block' + (inProgram ? ' is-placed' : '');
    btn.setAttribute('role', 'listitem');
    btn.dataset.id = piece.id;
    if (inProgram) {
      const expectedId = pack.expected[indexInProgram];
      if (expectedId && piece.id === expectedId) btn.classList.add('is-right');
      else if (expectedId) btn.classList.add('is-wrong');
    }
    btn.innerHTML = `
      <span class="bc-cell" aria-hidden="true">${cellHTML(piece.pattern)}</span>
      <span class="bc-block__meta">
        <strong>${piece.label}</strong>
        <span>${inProgram ? 'remover' : '+ missão'}</span>
      </span>
    `;
    btn.setAttribute(
      'aria-label',
      inProgram
        ? `Passo ${indexInProgram + 1}: ${piece.label}. Ativar para remover.`
        : `Adicionar ${piece.label} à missão`,
    );
    btn.addEventListener('click', () => {
      if (solved) return;
      if (inProgram) {
        selected.splice(indexInProgram, 1);
      } else {
        const count = selected.filter((id) => id === piece.id).length;
        const expectedCount = pack.expected.filter((id) => id === piece.id).length;
        if (!allowDup && selected.includes(piece.id)) return;
        if (allowDup && count >= Math.max(expectedCount, 2)) return;
        if (selected.length >= pack.expected.length) {
          setFeedback('Sequência cheia. Remova um bloco ou valide a missão.', 'is-bad');
          return;
        }
        selected.push(piece.id);
      }
      render();
      liveCheck();
    });
    return btn;
  }

  function render() {
    pool.innerHTML = '';
    program.innerHTML = '';

    pack.pieces.forEach((piece) => {
      const used = selected.filter((id) => id === piece.id).length;
      const maxCopies = Math.max(
        pack.expected.filter((id) => id === piece.id).length,
        allowDup ? 1 : 1,
      );
      const available = allowDup ? used < maxCopies : used === 0;
      if (available) pool.appendChild(makeBlock(piece, -1));
    });

    selected.forEach((id, index) => {
      const piece = pieceById(id);
      if (piece) program.appendChild(makeBlock(piece, index));
    });

    if (!selected.length) {
      program.innerHTML = '<span class="micro">Toque nos blocos para montar a missão na ordem do objetivo.</span>';
    }
  }

  function isCorrect() {
    return (
      selected.length === pack.expected.length
      && selected.every((id, i) => id === pack.expected[i])
    );
  }

  async function celebrate() {
    const blocks = [...program.querySelectorAll('.bc-block')];
    for (let i = 0; i < blocks.length; i += 1) {
      blocks.forEach((b) => b.classList.remove('is-reading'));
      blocks[i].classList.add('is-reading');
      setFeedback(`Executando passo ${i + 1}: ${blocks[i].querySelector('strong')?.textContent || ''}`, 'is-ok');
      await new Promise((r) => setTimeout(r, 450));
    }
    blocks.forEach((b) => b.classList.add('is-reading'));
    setFeedback(pack.success + ' +50 XP', 'is-ok');
  }

  root.querySelector('[data-play-check]')?.addEventListener('click', () => {
    if (solved) {
      setFeedback('Missão já concluída. Reinicie para jogar de novo.', 'is-info');
      return;
    }
    if (selected.length < pack.expected.length) {
      setFeedback(
        `Faltam peças. Objetivo incompleto (${selected.length}/${pack.expected.length}).`,
        'is-bad',
      );
      return;
    }
    if (!isCorrect()) {
      // Highlight wrong positions
      [...program.querySelectorAll('.bc-block')].forEach((el, i) => {
        el.classList.toggle('is-wrong', selected[i] !== pack.expected[i]);
        el.classList.toggle('is-right', selected[i] === pack.expected[i]);
      });
      const firstBad = selected.findIndex((id, i) => id !== pack.expected[i]);
      const got = pieceById(selected[firstBad])?.label;
      const want = pieceById(pack.expected[firstBad])?.label;
      setXp(Math.max(0, xp - 5));
      setFeedback(
        `${pack.fail} Erro no passo ${firstBad + 1}: “${got}” no lugar de “${want}”. −5 XP`,
        'is-bad',
      );
      return;
    }
    solved = true;
    setXp(xp + 50);
    celebrate();
  });

  root.querySelector('[data-play-reset]')?.addEventListener('click', () => {
    selected = [];
    solved = false;
    setFeedback('Missão reiniciada. Lembre o objetivo e monte de novo.', 'is-info');
    render();
  });

  root.querySelector('[data-play-hint]')?.addEventListener('click', () => {
    if (solved) return;
    const nextIndex = selected.length;
    if (nextIndex >= pack.expected.length) {
      setFeedback('Sequência cheia. Valide ou remova um bloco fora do lugar.', 'is-info');
      return;
    }
    // Only hint if current prefix is correct or empty
    const prefixOk = selected.every((id, i) => id === pack.expected[i]);
    if (!prefixOk) {
      setFeedback('Antes da dica: corrija os passos já marcados em vermelho.', 'is-bad');
      return;
    }
    const next = pieceById(pack.expected[nextIndex]);
    setFeedback(`Dica: o próximo bloco do objetivo é “${next?.label}”.`, 'is-info');
  });

  setFeedback(pack.goal, 'is-info');
  render();
})();
