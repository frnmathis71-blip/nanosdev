/*
	nanosdev HUD : affichage seulement.
	Le serveur calcule, le client Lua transmet, cette page affiche.

	Événements reçus depuis Lua (HUD:CallEvent(nom, ...)) :
	  "HUD:SetPlayer"  (name, grade)       nom et grade affichés en bas à gauche
	  "HUD:SetHealth"  (current, max)      barre de vie
	  "HUD:SetEnergy"  (current, max)      barre d'énergie occulte
	  "HUD:SetStamina" (current, max)      fine barre d'endurance
	  "HUD:SetChanneling" (active)         illumine la barre d'énergie pendant la canalisation
	  "HUD:SetVisible" (visible)           cache ou montre tout le HUD

	Ouverte dans un navigateur (hors nanos world), la page passe en mode démo
	avec des boutons pour tester les barres.
*/
(function () {
	'use strict';

	var DESIGN_WIDTH = 1280;
	var DESIGN_HEIGHT = 720;
	var LOW_HEALTH_RATIO = 0.25;

	// ---------- Mise à l'échelle (1280×720 → 1920×1080…) ----------
	function updateScale() {
		var k = Math.min(window.innerWidth / DESIGN_WIDTH, window.innerHeight / DESIGN_HEIGHT);
		document.documentElement.style.setProperty('--k', Math.max(0.6, k).toFixed(3));
	}
	window.addEventListener('resize', updateScale);
	updateScale();

	// ---------- Composant : barre ----------
	function Bar(id, format) {
		this.el = document.getElementById(id);
		this.fill = this.el.querySelector('.bar__fill');
		this.trail = this.el.querySelector('.bar__trail');
		this.value = this.el.querySelector('.bar__value');
		this.format = format;
		this.ratio = 1;
	}

	Bar.prototype.set = function (current, max) {
		max = Number(max) > 0 ? Number(max) : 1;
		current = Math.max(0, Math.min(Number(current) || 0, max));
		var ratio = current / max;
		var pct = (ratio * 100).toFixed(2) + '%';

		this.fill.style.width = pct;
		// La traînée blanche ne suit qu'à la baisse, pour montrer les dégâts reçus
		if (this.trail) {
			if (ratio < this.ratio) {
				this.trail.style.width = pct;
			} else {
				this.trail.style.transition = 'none';
				this.trail.style.width = pct;
				void this.trail.offsetWidth;
				this.trail.style.transition = '';
			}
		}
		this.value.textContent = this.format(current, max, ratio);
		this.el.setAttribute('aria-valuenow', Math.round(current));
		this.el.setAttribute('aria-valuemax', Math.round(max));
		this.ratio = ratio;
		return ratio;
	};

	var health = new Bar('health', function (c, m) { return Math.round(c) + ' / ' + Math.round(m); });
	var energy = new Bar('energy', function (c, m, r) { return Math.round(r * 100) + ' %'; });
	var stamina = new Bar('stamina', function (c, m, r) { return Math.round(r * 100) + ' %'; });

	var nameEl = document.getElementById('player-name');
	var gradeEl = document.getElementById('player-grade');

	// ---------- API exposée ----------
	var HUD = {
		setPlayer: function (name, grade) {
			nameEl.textContent = name || 'Exorciste';
			gradeEl.textContent = grade || '';
			gradeEl.hidden = !grade;
		},
		setHealth: function (current, max) {
			var r = health.set(current, max);
			health.el.classList.toggle('is-low', r > 0 && r <= LOW_HEALTH_RATIO);
		},
		setEnergy: function (current, max) {
			var r = energy.set(current, max);
			energy.el.classList.toggle('is-empty', r <= 0);
		},
		setStamina: function (current, max) {
			var r = stamina.set(current, max);
			stamina.el.classList.toggle('is-full', r >= 1);
		},
		setChanneling: function (active) {
			energy.el.classList.toggle('is-channeling', !!active);
		},
		setVisible: function (visible) {
			document.body.style.visibility = visible ? 'visible' : 'hidden';
		}
	};
	window.HUD = HUD;

	// ---------- Branchement sur nanos world ----------
	var inGame = typeof window.Events !== 'undefined' && typeof window.Events.Subscribe === 'function';

	if (inGame) {
		Events.Subscribe('HUD:SetPlayer', HUD.setPlayer);
		Events.Subscribe('HUD:SetHealth', HUD.setHealth);
		Events.Subscribe('HUD:SetEnergy', HUD.setEnergy);
		Events.Subscribe('HUD:SetStamina', HUD.setStamina);
		Events.Subscribe('HUD:SetChanneling', HUD.setChanneling);
		Events.Subscribe('HUD:SetVisible', HUD.setVisible);
		return;
	}

	// ---------- Mode démo (navigateur) ----------
	document.body.classList.add('is-demo');

	var state = { hp: 780, hpMax: 1000, en: 55, enMax: 100 };
	HUD.setPlayer('Ren Takeda', 'Grade 3');
	HUD.setHealth(state.hp, state.hpMax);
	HUD.setEnergy(state.en, state.enMax);
	HUD.setStamina(70, 100);

	var actions = [
		['Coup −120', function () { state.hp = Math.max(0, state.hp - 120); HUD.setHealth(state.hp, state.hpMax); }],
		['Soin', function () { state.hp = state.hpMax; HUD.setHealth(state.hp, state.hpMax); }],
		['Technique −20', function () { state.en = Math.max(0, state.en - 20); HUD.setEnergy(state.en, state.enMax); }],
		['Énergie 100', function () { state.en = state.enMax; HUD.setEnergy(state.en, state.enMax); }],
		['Canalisation', function () { HUD.setChanneling(!energy.el.classList.contains('is-channeling')); }],
		['Sorts / items', function () {
			document.getElementById('spellbar').hidden = !document.getElementById('spellbar').hidden;
			document.getElementById('itembar').hidden = !document.getElementById('itembar').hidden;
			document.querySelector('.spell').classList.add('is-active');
		}]
	];

	var panel = document.createElement('div');
	panel.className = 'demo-panel';
	actions.forEach(function (a) {
		var b = document.createElement('button');
		b.type = 'button';
		b.textContent = a[0];
		b.addEventListener('click', a[1]);
		panel.appendChild(b);
	});
	document.body.appendChild(panel);

	// Recharge lente de l'énergie, comme prévu côté serveur
	setInterval(function () {
		if (state.en < state.enMax) {
			state.en = Math.min(state.enMax, state.en + 1);
			HUD.setEnergy(state.en, state.enMax);
		}
	}, 250);
})();
