// ============================================================
// Portfólio Davi Oliveira — interações do design "Editorial".
// Melhoria progressiva: conteúdo, links e formulário funcionam sem JS.
// Textos vêm do i18n do Django (#pf-i18n) e os projetos da busca, do banco
// (#palette-projects), ambos via json_script. Nada aqui usa innerHTML.
// ============================================================
(() => {
    'use strict';

    const $ = (selector, root = document) => root.querySelector(selector);
    const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

    const readJSON = (id) => {
        const element = document.getElementById(id);
        if (!element) return null;
        try {
            return JSON.parse(element.textContent);
        } catch (error) {
            return null;
        }
    };

    const STRINGS = readJSON('pf-i18n') || {};
    const t = (key, fallback = '') => STRINGS[key] || fallback;
    const paletteProjects = readJSON('palette-projects') || [];

    const root = document.documentElement;
    const body = document.body;
    const hubUrl = body.dataset.hubUrl || '/';
    const resumeUrl = body.dataset.resumeUrl || '/curriculo/';
    const onHub = body.classList.contains('hub');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const scrollBehavior = () => (reducedMotion.matches ? 'auto' : 'smooth');

    // ---------- Toast ----------
    const toastBox = $('#toast');
    let toastTimer;
    function toast(message) {
        if (!toastBox) return;
        toastBox.textContent = message;
        toastBox.classList.add('visible');
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toastBox.classList.remove('visible'), 3500);
    }

    // ---------- Tema (chave "theme", a mesma da versão anterior) ----------
    const themeToggle = $('#themeToggle');
    const currentTheme = () => (root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');

    function syncThemeLabel() {
        if (!themeToggle) return;
        themeToggle.setAttribute(
            'aria-label',
            currentTheme() === 'dark' ? t('themeToLight', 'Ativar tema claro') : t('themeToDark', 'Ativar tema escuro')
        );
    }

    function toggleTheme() {
        const next = currentTheme() === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-theme', next);
        try { localStorage.setItem('theme', next); } catch (error) { /* modo privado */ }
        syncThemeLabel();
    }

    if (themeToggle) themeToggle.addEventListener('click', toggleTheme);

    // Segue o sistema até o visitante escolher um tema
    window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', (event) => {
        let saved = null;
        try { saved = localStorage.getItem('theme'); } catch (error) { /* sem storage */ }
        if (saved !== 'dark' && saved !== 'light') {
            root.setAttribute('data-theme', event.matches ? 'light' : 'dark');
            syncThemeLabel();
        }
    });
    syncThemeLabel();

    // ---------- Idioma: o POST do Django leva junto a âncora atual ----------
    const langForm = $('#langForm');
    const langNext = langForm ? $('input[name="next"]', langForm) : null;
    if (langNext) langNext.dataset.base = langNext.value;

    function rememberHash() {
        if (langNext) langNext.value = langNext.dataset.base + window.location.hash;
    }

    function switchLanguage() {
        if (!langForm) return;
        rememberHash();
        if (typeof langForm.requestSubmit === 'function') langForm.requestSubmit();
        else langForm.submit();
    }

    if (langForm) langForm.addEventListener('submit', rememberHash);

    // ---------- Menu móvel ----------
    const menuToggle = $('#menuToggle');
    const mobileNav = $('#mobile-nav');

    function setMenu(open) {
        if (!menuToggle || !mobileNav) return;
        menuToggle.setAttribute('aria-expanded', String(open));
        menuToggle.setAttribute('aria-label', open ? t('menuClose', 'Fechar menu') : t('menuOpen', 'Abrir menu'));
        mobileNav.hidden = !open;
    }

    if (menuToggle && mobileNav) {
        menuToggle.addEventListener('click', () => setMenu(menuToggle.getAttribute('aria-expanded') !== 'true'));
        mobileNav.addEventListener('click', (event) => {
            if (event.target.closest('a')) setMenu(false);
        });
        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true' && !$('dialog[open]')) {
                setMenu(false);
                menuToggle.focus();
            }
        });
        window.matchMedia('(min-width: 981px)').addEventListener('change', (event) => {
            if (event.matches) setMenu(false);
        });
    }

    // ---------- Seção atual na navegação (scroll-spy) ----------
    const spyLinks = $$('#siteNav a[data-section], #mobile-nav a[data-section]');
    if (!onHub && 'IntersectionObserver' in window && spyLinks.length) {
        const ids = [...new Set(spyLinks.map((link) => link.dataset.section))];
        const spy = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                spyLinks.forEach((link) => {
                    const active = link.dataset.section === entry.target.id;
                    link.classList.toggle('active', active);
                    if (active) link.setAttribute('aria-current', 'location');
                    else link.removeAttribute('aria-current');
                });
            });
        }, { rootMargin: '-20% 0px -65% 0px' });
        ids.map((id) => document.getElementById(id)).filter(Boolean).forEach((section) => spy.observe(section));
    }

    function goToSection(id) {
        const target = document.getElementById(id);
        if (target) {
            target.scrollIntoView({ behavior: scrollBehavior() });
            history.replaceState(null, '', '#' + id);
        } else {
            window.location.href = resumeUrl + '#' + id;
        }
    }

    // ---------- Diálogos ----------
    // Um diálogo por vez. Quem abre um diálogo a partir de outro (paleta →
    // terminal) herda o retorno de foco do primeiro, que é um controle
    // visível da página, e não um item da paleta que já não existe.
    const returnTargets = new WeakMap();
    let handingOff = false;
    const isVisible = (element) => Boolean(element && element.isConnected && element.getClientRects().length);

    function openDialog(dialog, opener) {
        if (!dialog || dialog.open) return;
        let returnTo = opener || document.activeElement;
        const current = $('dialog[open]');
        if (current) {
            returnTo = returnTargets.get(current) || returnTo;
            handingOff = true;
            current.close();
            handingOff = false;
        }
        returnTargets.set(dialog, returnTo);
        setMenu(false);
        dialog.showModal();
    }

    function closeDialog(dialog) {
        if (dialog && dialog.open) dialog.close();
    }

    $$('dialog').forEach((dialog) => {
        dialog.addEventListener('close', () => {
            if (handingOff) return;
            const target = returnTargets.get(dialog);
            const fallback = $('#paletteTrigger');
            const focusTarget = target && target !== body && isVisible(target) ? target : fallback;
            if (isVisible(focusTarget)) focusTarget.focus({ preventScroll: true });
        });
        // Clique no fundo (fora da caixa) fecha
        dialog.addEventListener('click', (event) => {
            if (event.target !== dialog) return;
            const box = dialog.getBoundingClientRect();
            const outside = event.clientX < box.left || event.clientX > box.right
                || event.clientY < box.top || event.clientY > box.bottom;
            if (outside) dialog.close();
        });
        $$('.dialog-close', dialog).forEach((button) => button.addEventListener('click', () => dialog.close()));
    });

    // ---------- Carrossel de arrastar (Soluções, em Projetos) ----------
    // O trilho é uma rolagem horizontal de verdade com scroll-snap: toque e
    // trackpad funcionam nativamente. Aqui entram o arrasto com mouse, as setas,
    // o teclado (← →), a barra de progresso e o contador.
    // Com [data-carousel-pin], no desktop, o palco fica fixo e a rolagem para
    // baixo passa os cards. Nesse modo a posição da página manda no trilho:
    // setas, arrasto, teclado e foco rolam a página, e o trilho acompanha.
    const PIN_RATIO = 0.8; // px de página por px de trilho
    const pinQuery = window.matchMedia('(min-width: 981px) and (hover: hover) and (pointer: fine)');
    const pad = (number) => String(number).padStart(2, '0');

    function initCarousel(root) {
        const track = $('.carousel-track', root);
        if (!track) return;
        const controls = $('.carousel-controls', root);
        const prevButton = $('[data-carousel-prev]', root);
        const nextButton = $('[data-carousel-next]', root);
        const progress = $('.carousel-progress span', root);
        const counter = $('.carousel-count', root);
        const progressBar = $('.carousel-progress', root);
        const stage = root.hasAttribute('data-carousel-pin') ? $('.carousel-stage', root) : null;
        let pin = null; // { top, travel } enquanto o palco está fixo
        let ownLeft = 0; // última posição do trilho escrita pela página

        const slides = () => Array.from(track.children);
        const maxScroll = () => Math.max(0, track.scrollWidth - track.clientWidth);
        const gapSize = () => parseFloat(getComputedStyle(track).columnGap) || 0;

        // Posição de rolagem em que cada slide encosta no início do trilho
        function positions() {
            const items = slides();
            if (!items.length) return [];
            const start = items[0].offsetLeft;
            const max = maxScroll();
            return items.map((slide) => Math.min(slide.offsetLeft - start, max));
        }

        function nearestIndex(x = track.scrollLeft) {
            const list = positions();
            let best = 0;
            list.forEach((position, index) => {
                if (Math.abs(position - x) < Math.abs(list[best] - x)) best = index;
            });
            return best;
        }

        function perView() {
            const items = slides();
            if (items.length < 2) return 1;
            const step = items[1].offsetLeft - items[0].offsetLeft;
            const padding = parseFloat(getComputedStyle(track).paddingLeft) * 2 || 0;
            return Math.max(1, Math.round((track.clientWidth - padding + gapSize()) / step));
        }

        function update() {
            const max = maxScroll();
            const scrollable = max > 2;
            root.classList.toggle('is-scrollable', scrollable);
            // Tudo cabe (ex.: só dois projetos): o CSS tira a ponta do
            // próximo e os slides voltam à largura cheia. Isso não muda o que
            // rola: com --peek abaixo de 1, só a quantidade de slides decide.
            root.classList.toggle('is-static', !scrollable);
            if (controls) controls.hidden = !scrollable;
            if (progressBar) progressBar.hidden = !scrollable;
            if (!scrollable) return;

            const x = track.scrollLeft;
            const atEnd = x >= max - 2;
            if (prevButton) prevButton.disabled = x <= 2;
            if (nextButton) nextButton.disabled = atEnd;
            if (progress) {
                progress.style.width = (track.clientWidth / track.scrollWidth) * 100 + '%';
                progress.style.transform = 'translateX(' + (x / track.clientWidth) * 100 + '%)';
            }
            if (counter) {
                const total = slides().length;
                const visible = Math.min(perView(), total);
                const first = atEnd ? total - visible : nearestIndex(x);
                const last = Math.min(total, first + visible);
                counter.textContent = (visible > 1 ? pad(first + 1) + '–' + pad(last) : pad(first + 1)) + ' / ' + pad(total);
            }
        }

        function scrollToIndex(index, behavior = scrollBehavior()) {
            const list = positions();
            if (!list.length) return;
            const target = list[Math.max(0, Math.min(list.length - 1, index))];
            if (pin) window.scrollTo({ top: pageTopFor(target), behavior });
            else track.scrollTo({ left: target, behavior });
        }

        // Rolagem da página em que o trilho fica na posição x
        const pageTopFor = (x) => root.getBoundingClientRect().top + window.scrollY - pin.top
            + (x / (maxScroll() || 1)) * pin.travel;

        // Página → trilho
        function followPage() {
            if (!pin) return;
            const done = Math.max(0, Math.min(1, (pin.top - root.getBoundingClientRect().top) / pin.travel));
            track.scrollLeft = done * maxScroll();
            ownLeft = track.scrollLeft;
        }

        // Liga ou desliga o palco fixo conforme a tela. Só fixa quando o palco
        // inteiro cabe abaixo do cabeçalho; senão, fica o carrossel comum.
        function layoutPin() {
            if (!stage) return;
            const wasPinned = Boolean(pin);
            pin = null;
            const allowed = pinQuery.matches && !reducedMotion.matches && maxScroll() > 2;
            root.classList.toggle('is-pinned', allowed);
            if (allowed) {
                const header = $('.header');
                const headerHeight = header ? header.offsetHeight : 0;
                const free = window.innerHeight - headerHeight - stage.offsetHeight;
                if (free >= 16) {
                    const travel = Math.round(maxScroll() * PIN_RATIO);
                    pin = { top: Math.round(headerHeight + free / 2), travel };
                    root.style.setProperty('--pin-top', pin.top + 'px');
                    root.style.setProperty('--pin-length', stage.offsetHeight + travel + 'px');
                    followPage();
                } else {
                    root.classList.remove('is-pinned');
                }
            }
            if (wasPinned && !pin) track.scrollLeft = ownLeft;
            update();
        }

        // As setas avançam uma "página": todos os slides inteiros à vista
        const go = (direction) => scrollToIndex(nearestIndex() + direction * perView());
        if (prevButton) prevButton.addEventListener('click', () => go(-1));
        if (nextButton) nextButton.addEventListener('click', () => go(1));

        track.addEventListener('keydown', (event) => {
            if (event.target !== track) return;
            if (event.key === 'ArrowRight') {
                event.preventDefault();
                go(1);
            } else if (event.key === 'ArrowLeft') {
                event.preventDefault();
                go(-1);
            }
        });

        // Arrasto com mouse. Um clique sem arrasto continua abrindo o projeto
        // ou o link; depois de arrastar, o clique de soltar é descartado.
        let drag = null;
        let suppressClick = false;

        track.addEventListener('pointerdown', (event) => {
            if (event.pointerType !== 'mouse' || event.button !== 0 || maxScroll() <= 2) return;
            drag = {
                id: event.pointerId, startX: event.clientX, startLeft: track.scrollLeft, startY: 0, moved: false,
            };
        });

        track.addEventListener('pointermove', (event) => {
            if (!drag || event.pointerId !== drag.id) return;
            const dx = event.clientX - drag.startX;
            if (!drag.moved) {
                if (Math.abs(dx) < 6) return;
                drag.moved = true;
                // Fora do trecho fixo, o arrasto primeiro leva a página até ele
                if (pin) drag.startY = pageTopFor(drag.startLeft);
                track.setPointerCapture(event.pointerId);
                track.classList.add('is-dragging');
            }
            if (pin) {
                const from = pageTopFor(0);
                const top = Math.max(from, Math.min(from + pin.travel, drag.startY - dx * (pin.travel / maxScroll())));
                window.scrollTo({ top, behavior: 'instant' });
            } else {
                track.scrollLeft = drag.startLeft - dx;
            }
        });

        // Gesto horizontal no trackpad: no palco fixo, também rola a página
        track.addEventListener('wheel', (event) => {
            if (!pin || Math.abs(event.deltaX) <= Math.abs(event.deltaY)) return;
            event.preventDefault();
            window.scrollBy({ top: event.deltaX * PIN_RATIO, behavior: 'instant' });
        }, { passive: false });

        function endDrag(event) {
            if (!drag || event.pointerId !== drag.id) return;
            const { moved, startX, startLeft } = drag;
            drag = null;
            if (!moved) return;
            track.classList.remove('is-dragging');
            suppressClick = true;
            setTimeout(() => { suppressClick = false; }, 0);

            // Solta no slide mais próximo; um arrasto decidido vai para o vizinho
            const dx = event.clientX - startX;
            const list = positions();
            let index = nearestIndex();
            if (Math.abs(dx) > 40) {
                if (dx < 0) {
                    const ahead = list.findIndex((position) => position > startLeft + 2);
                    index = ahead === -1 ? list.length - 1 : Math.max(index, ahead);
                } else {
                    let behind = 0;
                    list.forEach((position, i) => { if (position < startLeft - 2) behind = i; });
                    index = Math.min(index, behind);
                }
            }
            scrollToIndex(index);
        }

        track.addEventListener('pointerup', endDrag);
        track.addEventListener('pointercancel', endDrag);
        track.addEventListener('click', (event) => {
            if (!suppressClick) return;
            event.preventDefault();
            event.stopPropagation();
            suppressClick = false;
        }, true);
        track.addEventListener('dragstart', (event) => event.preventDefault());

        let ticking = false;
        track.addEventListener('scroll', () => {
            if (ticking) return;
            ticking = true;
            requestAnimationFrame(() => {
                ticking = false;
                // O navegador moveu o trilho sozinho (Tab, busca na página ou
                // #projeto-<id>): a página vai para a posição equivalente
                if (pin && Math.abs(track.scrollLeft - ownLeft) > 2) {
                    ownLeft = track.scrollLeft;
                    window.scrollTo({ top: pageTopFor(ownLeft), behavior: 'instant' });
                }
                update();
            });
        }, { passive: true });

        if (stage) {
            window.addEventListener('scroll', followPage, { passive: true });
            window.addEventListener('resize', layoutPin);
            pinQuery.addEventListener('change', layoutPin);
            reducedMotion.addEventListener('change', layoutPin);
        }
        // Link direto para um card (#projeto-<id>): com o palco fixo, o salto
        // do navegador não alcança os cards fora da vista
        function goToHashCard() {
            const index = location.hash ? slides().findIndex((slide) => '#' + slide.id === location.hash) : -1;
            if (pin && index !== -1) scrollToIndex(index, 'instant');
        }

        const refresh = stage ? layoutPin : update;
        if ('ResizeObserver' in window) new ResizeObserver(refresh).observe(track);
        else window.addEventListener('resize', refresh);
        window.addEventListener('load', refresh);
        refresh();
        if (stage) {
            window.addEventListener('hashchange', goToHashCard);
            window.addEventListener('load', () => requestAnimationFrame(goToHashCard));
        }
    }

    $$('[data-carousel]').forEach(initCarousel);

    // ---------- Linha do tempo (experiência) ----------
    // A linha se preenche até a altura de leitura (65% da tela). Sem JS ou com
    // animações reduzidas, ela fica neutra.
    const timeline = $('[data-timeline]');
    if (timeline && !reducedMotion.matches) {
        const items = $$('.experience', timeline);
        let waiting = false;
        const fill = () => {
            waiting = false;
            const box = timeline.getBoundingClientRect();
            const reading = window.innerHeight * 0.65;
            const done = Math.max(0, Math.min(1, (reading - box.top) / box.height));
            timeline.style.setProperty('--progress', done.toFixed(4));
            items.forEach((item) => {
                item.classList.toggle('is-reached', item.getBoundingClientRect().top + 12 <= reading);
            });
        };
        const requestFill = () => {
            if (waiting) return;
            waiting = true;
            requestAnimationFrame(fill);
        };
        window.addEventListener('scroll', requestFill, { passive: true });
        window.addEventListener('resize', requestFill);
        fill();
    }

    // ---------- Entrada das seções ----------
    // Cada bloco abaixo da dobra surge uma única vez, ao entrar na tela. Os que
    // entram juntos (cards de uma grade) vêm em sequência curta. O que já está
    // à vista ao abrir a página não é escondido.
    const REVEAL = [
        '.about-note > *', '.section-heading > *', '.group-heading', '.projects-track', '.studies-grid > .project',
        '.skills-grid > .skill', '.experience > div', '.education-grid > .education', '.cert-heading',
        '.certs-grid > .cert', '.contact-section > *', '.project-sheet > section',
    ].join(',');
    if ('IntersectionObserver' in window && !reducedMotion.matches) {
        const reveal = new IntersectionObserver((entries) => {
            let order = 0;
            entries.forEach((entry) => {
                // Quem já ficou para trás (link com âncora) aparece direto
                const passed = entry.boundingClientRect.bottom < 0;
                if (!entry.isIntersecting && !passed) return;
                if (!passed) {
                    entry.target.style.setProperty('--reveal-delay', Math.min(order, 5) * 0.06 + 's');
                    order += 1;
                }
                entry.target.classList.add('is-in');
                reveal.unobserve(entry.target);
            });
        }, { rootMargin: '0px 0px -8% 0px' });
        $$(REVEAL)
            .filter((element) => element.getBoundingClientRect().top > window.innerHeight)
            .forEach((element) => {
                element.classList.add('reveal');
                reveal.observe(element);
            });
    }

    // ---------- Transição do card para a página do projeto ----------
    // O navegador anima a troca de página (@view-transition, no CSS). Aqui só o
    // card de destino, ou o de origem na volta, recebe o nome que a capa do
    // projeto já tem: a imagem cresce de um para o outro.
    function nameCover(event, url) {
        const covers = $$('.project-image');
        covers.forEach((cover) => { cover.style.viewTransitionName = ''; });
        if (!event.viewTransition || !url) return;
        const path = new URL(url, window.location.href).pathname;
        const cover = covers.find((link) => link.pathname === path);
        if (!cover) return;
        cover.style.viewTransitionName = 'project-cover';
        const clear = () => { cover.style.viewTransitionName = ''; };
        event.viewTransition.finished.then(clear, clear);
    }
    window.addEventListener('pageswap', (event) => nameCover(event, event.activation?.entry?.url));
    window.addEventListener('pagereveal', (event) => nameCover(event, window.navigation?.activation?.from?.url));

    // ---------- Galeria da página do projeto ----------
    // A miniatura escolhida vira a tela grande; o clique na tela grande amplia
    // na própria página, com setas (← →) entre as telas. Sem JS, ou com
    // Ctrl/⌘/Shift + clique, os links abrem a imagem.
    // Troca a imagem com fusão: a anterior fica por cima até a nova carregar
    function swapImage(image, src) {
        const box = image.parentElement;
        $$('.swap-old', box).forEach((old) => old.remove());
        const visible = image.getClientRects().length > 0;
        if (reducedMotion.matches || !visible || !image.complete || image.src === src) {
            image.src = src;
            return;
        }
        const old = new Image();
        old.src = image.src;
        old.alt = '';
        old.className = 'swap-old';
        Object.assign(old.style, {
            left: image.offsetLeft + 'px',
            top: image.offsetTop + 'px',
            width: image.offsetWidth + 'px',
            height: image.offsetHeight + 'px',
        });
        box.append(old);
        image.src = src;
        const fade = () => {
            if (!old.isConnected) return;
            const remove = () => old.remove();
            old.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, easing: 'ease-out', fill: 'forwards' })
                .finished.then(remove, remove);
        };
        image.decode().then(fade, fade);
    }

    $$('[data-gallery]').forEach((gallery) => {
        const image = $('[data-gallery-image]', gallery);
        const link = $('[data-gallery-link]', gallery);
        const caption = $('[data-gallery-caption]', gallery);
        const thumbs = $$('[data-gallery-thumb]', gallery);
        const lightbox = $('[data-lightbox]', gallery);
        const view = $('.lightbox-view', lightbox);
        const large = $('[data-lightbox-image]', lightbox);
        const largeCaption = $('[data-lightbox-caption]', lightbox);
        const count = $('[data-lightbox-count]', lightbox);
        const newTab = (event) => event.ctrlKey || event.metaKey || event.shiftKey;
        let current = 0;

        function select(index) {
            current = (index + thumbs.length) % thumbs.length;
            const thumb = thumbs[current];
            const text = thumb.dataset.caption;
            [image, large].forEach((element) => {
                swapImage(element, thumb.href);
                element.alt = text || element.alt;
            });
            link.href = thumb.href;
            [caption, largeCaption].forEach((element) => {
                if (element) element.textContent = text;
            });
            if (count) count.textContent = `${current + 1} / ${thumbs.length}`;
            view.scrollLeft = 0;
            thumbs.forEach((other) => other.removeAttribute('aria-current'));
            thumb.setAttribute('aria-current', 'true');
        }

        thumbs.forEach((thumb, index) => {
            thumb.addEventListener('click', (event) => {
                if (newTab(event)) return;
                event.preventDefault();
                select(index);
            });
        });
        link.addEventListener('click', (event) => {
            if (newTab(event)) return;
            event.preventDefault();
            openDialog(lightbox, link);
        });
        $$('[data-lightbox-step]', lightbox).forEach((button) => {
            button.addEventListener('click', () => select(current + Number(button.dataset.lightboxStep)));
        });
        lightbox.addEventListener('keydown', (event) => {
            const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
            if (!step || thumbs.length < 2) return;
            event.preventDefault();
            select(current + step);
        });
    });

    // ---------- Terminal (visual: nunca executa nada de verdade) ----------
    const terminal = $('#terminal');
    const terminalOutput = $('#terminal-output');
    const terminalInput = $('#terminal-input');
    const terminalForm = $('#terminal-form');
    const terminalHistory = [];
    let historyIndex = 0;
    let terminalBooted = false;

    function print(text) {
        terminalOutput.textContent += (terminalOutput.textContent ? '\n' : '') + text;
        const scroller = terminalOutput.parentElement;
        scroller.scrollTop = scroller.scrollHeight;
    }

    function openTerminal(opener) {
        if (!terminal) return;
        if (!terminalBooted) {
            terminalBooted = true;
            print(t('termWelcome', 'Bem-vindo ao meu terminal. Digite help para começar.'));
        }
        openDialog(terminal, opener);
        terminalInput.focus();
    }

    const TERMINAL_ROUTES = {
        projetos: 'projetos',
        projects: 'projetos',
        skills: 'habilidades',
        habilidades: 'habilidades',
        experiencia: 'experiencia',
        experiencias: 'experiencia',
        experience: 'experiencia',
        formacao: 'formacao',
        education: 'formacao',
        contato: 'contatos',
        contact: 'contatos',
    };

    function helpText() {
        const rows = [
            ['whoami', t('termDescWhoami')],
            [t('termCmdProjects', 'projetos'), t('termDescProjects')],
            ['skills', t('termDescSkills')],
            [t('termCmdExperience', 'experiencia'), t('termDescExperience')],
            [t('termCmdEducation', 'formacao'), t('termDescEducation')],
            [t('termCmdContact', 'contato'), t('termDescContact')],
            ['social', t('termDescSocial')],
            ['github', t('termDescGithub')],
            ['linkedin', t('termDescLinkedin')],
            ['theme', t('termDescTheme')],
            ['clear', t('termDescClear')],
            ['exit', t('termDescExit')],
        ];
        return t('termHelp', 'Comandos disponíveis:') + '\n' + rows.map(([name, description]) => '  ' + name.padEnd(13) + description).join('\n');
    }

    const openExternal = (url) => window.open(url, '_blank', 'noopener');

    function runTerminal(raw) {
        const command = raw.trim().toLowerCase();
        print('davi@portfolio:~$ ' + raw);
        if (!command) return;
        terminalHistory.push(raw);
        historyIndex = terminalHistory.length;

        if (TERMINAL_ROUTES[command]) {
            print(t('termGoing', 'Indo para') + ' #' + TERMINAL_ROUTES[command] + '...');
            closeDialog(terminal);
            goToSection(TERMINAL_ROUTES[command]);
            return;
        }

        switch (command) {
            case 'help':
                print(helpText());
                break;
            case 'whoami':
                print(t('termWhoami'));
                break;
            case 'social':
                print('github.com/davioliveiraes\nlinkedin.com/in/davioliveiraes\ninstagram.com/davioliveiraes\nyoutube.com/@davioliveiraES');
                break;
            case 'github':
                openExternal('https://github.com/davioliveiraes');
                print('GitHub ↗');
                break;
            case 'linkedin':
                openExternal('https://www.linkedin.com/in/davioliveiraes/');
                print('LinkedIn ↗');
                break;
            case 'theme':
                toggleTheme();
                print(t('termTheme', 'Tema alternado.'));
                break;
            case 'ls':
                print('inicio/  projetos/  habilidades/  experiencia/  formacao/  contatos/');
                break;
            case 'pwd':
                print('/home/davi/portfolio');
                break;
            case 'date':
                print(new Date().toLocaleString(root.lang && root.lang.startsWith('en') ? 'en-US' : 'pt-BR'));
                break;
            case 'sudo':
                print(t('termSudo'));
                break;
            case 'clear':
                terminalOutput.textContent = '';
                break;
            case 'exit':
                closeDialog(terminal);
                break;
            default:
                print(t('termNotFound', 'comando não encontrado: {cmd}. Digite help.').replace('{cmd}', raw.trim()));
        }
    }

    if (terminal && terminalForm && terminalInput) {
        terminalForm.addEventListener('submit', (event) => {
            event.preventDefault();
            const raw = terminalInput.value;
            terminalInput.value = '';
            runTerminal(raw);
        });
        terminalInput.addEventListener('keydown', (event) => {
            if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
            event.preventDefault();
            historyIndex += event.key === 'ArrowUp' ? -1 : 1;
            historyIndex = Math.max(0, Math.min(terminalHistory.length, historyIndex));
            terminalInput.value = terminalHistory[historyIndex] || '';
        });
        $('.terminal-body', terminal).addEventListener('click', () => terminalInput.focus());
        $$('.terminal-trigger').forEach((button) => button.addEventListener('click', () => openTerminal(button)));
    }

    // ---------- Command palette ----------
    const palette = $('#palette');
    const paletteInput = $('#palette-input');
    const paletteResults = $('#palette-results');
    const paletteEmpty = $('#palette-empty');
    const normalize = (text) => String(text).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();

    function downloadResume() {
        const source = $('[data-resume-pdf]');
        if (!source) return;
        const link = document.createElement('a');
        link.href = source.href;
        link.download = source.getAttribute('download') || '';
        body.appendChild(link);
        link.click();
        link.remove();
    }

    const sectionCommands = [];
    const seenSections = new Set();
    $$('#mobile-nav a[data-section]').forEach((link) => {
        if (seenSections.has(link.dataset.section)) return;
        seenSections.add(link.dataset.section);
        sectionCommands.push({
            label: link.textContent.trim(),
            hint: t('section', 'Seção'),
            run: () => goToSection(link.dataset.section),
        });
    });

    // opensDialog: o comando abre outro diálogo e herda o retorno de foco
    const commands = [
        ...sectionCommands,
        ...(onHub ? [] : [{ label: t('hub', 'Hub'), hint: t('page', 'Página'), run: () => { window.location.href = hubUrl; } }]),
        { label: t('toggleTheme', 'Alternar tema claro / escuro'), hint: t('action', 'Ação'), run: toggleTheme },
        { label: t('switchLanguage', 'Switch to English'), hint: t('language', 'Idioma'), run: switchLanguage },
        { label: t('downloadResume', 'Baixar currículo PDF'), hint: t('pdf', 'PDF'), run: downloadResume },
        { label: 'GitHub', hint: t('link', 'Link'), run: () => openExternal('https://github.com/davioliveiraes') },
        { label: 'LinkedIn', hint: t('link', 'Link'), run: () => openExternal('https://www.linkedin.com/in/davioliveiraes/') },
        { label: t('terminal', 'Terminal'), hint: 'Ctrl + `', opensDialog: true, run: () => openTerminal() },
        ...paletteProjects.map((project) => ({
            label: project.title,
            hint: t('project', 'Projeto'),
            run: () => { window.location.href = project.url; },
        })),
    ];

    let filteredCommands = commands;
    let selectedIndex = 0;

    function updateSelection() {
        $$('.command', paletteResults).forEach((item, index) => item.setAttribute('aria-selected', String(index === selectedIndex)));
        const current = document.getElementById('cmd-' + selectedIndex);
        if (current) {
            paletteInput.setAttribute('aria-activedescendant', current.id);
            current.scrollIntoView({ block: 'nearest' });
        } else {
            paletteInput.removeAttribute('aria-activedescendant');
        }
    }

    function renderPalette() {
        const query = normalize(paletteInput.value);
        filteredCommands = query
            ? commands.filter((command) => normalize(command.label).includes(query) || normalize(command.hint).includes(query))
            : commands;
        if (selectedIndex >= filteredCommands.length) selectedIndex = 0;

        paletteResults.textContent = '';
        filteredCommands.forEach((command, index) => {
            const item = document.createElement('li');
            item.className = 'command';
            item.id = 'cmd-' + index;
            item.setAttribute('role', 'option');
            const label = document.createElement('span');
            label.textContent = command.label;
            const hint = document.createElement('small');
            hint.textContent = command.hint;
            item.append(label, hint);
            item.addEventListener('click', () => runCommand(index));
            item.addEventListener('mousemove', () => {
                if (selectedIndex !== index) {
                    selectedIndex = index;
                    updateSelection();
                }
            });
            paletteResults.appendChild(item);
        });
        paletteResults.hidden = filteredCommands.length === 0;
        paletteEmpty.hidden = filteredCommands.length > 0;
        updateSelection();
    }

    function runCommand(index) {
        const command = filteredCommands[index];
        if (!command) return;
        if (!command.opensDialog) closeDialog(palette);
        command.run();
    }

    function openPalette(opener) {
        if (!palette) return;
        paletteInput.value = '';
        selectedIndex = 0;
        renderPalette();
        openDialog(palette, opener);
        paletteInput.focus();
    }

    if (palette && paletteInput && paletteResults && paletteEmpty) {
        paletteInput.addEventListener('input', () => {
            selectedIndex = 0;
            renderPalette();
        });
        paletteInput.addEventListener('keydown', (event) => {
            const total = filteredCommands.length;
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
                event.preventDefault();
                if (!total) return;
                selectedIndex = (selectedIndex + (event.key === 'ArrowDown' ? 1 : -1) + total) % total;
                updateSelection();
            } else if (event.key === 'Enter') {
                event.preventDefault();
                runCommand(selectedIndex);
            } else if (event.key === 'Escape') {
                // Num campo de busca preenchido o Esc só limparia o texto: aqui
                // ele sempre fecha a paleta, como nos demais diálogos.
                event.preventDefault();
                closeDialog(palette);
            }
        });
        const trigger = $('#paletteTrigger');
        if (trigger) trigger.addEventListener('click', () => openPalette(trigger));
    }

    // ---------- Atalhos globais ----------
    document.addEventListener('keydown', (event) => {
        const modifier = event.ctrlKey || event.metaKey;
        if (!modifier) return;
        if (event.key.toLowerCase() === 'k' && palette) {
            event.preventDefault();
            if (palette.open) closeDialog(palette);
            else if (!$('dialog[open]')) openPalette(document.activeElement);
        } else if ((event.key === '`' || event.key === "'" || event.code === 'Backquote') && terminal) {
            event.preventDefault();
            if (terminal.open) closeDialog(terminal);
            else if (!$('dialog[open]')) openTerminal(document.activeElement);
        }
    });

    // ---------- Contato: copiar e-mail ----------
    $$('.copy-email').forEach((button) => {
        button.addEventListener('click', async () => {
            const email = button.dataset.email;
            try {
                await navigator.clipboard.writeText(email);
                toast(t('emailCopied', 'E-mail copiado.'));
            } catch (error) {
                toast(t('emailFallback', 'E-mail:') + ' ' + email);
            }
        });
    });

    // Dica para quem abre o DevTools
    console.log('%c$ davi@portfolio:~  —  Ctrl + `', 'font-family: monospace; color: #33adcc;');
})();
