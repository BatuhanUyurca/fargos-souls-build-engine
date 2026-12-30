(function () {
  'use strict';

  const { EN, T, translateData } = window.I18N; // T: Turkish source text -> the reader's language, see i18n.js
  const DATA = window.GUIDE_DATA;
  const SPRITES = window.SPRITES || {};
  const WEAPON_AMMO = (DATA && DATA.weaponAmmo) || {}; // weapon -> the ammo its score assumes

  if (!DATA || !Array.isArray(DATA.bosses)) {
    document.body.innerHTML =
      '<div style="padding:40px;color:#fda4af;font-family:sans-serif;text-align:center;">' +
      T('<h2>Veri dosyası yüklenemedi</h2>') +
      T('<p><code>site/data/guide-data.js</code> ve <code>site/data/sprites.js</code> dosyalarının mevcut olduğundan emin olun.</p>') +
      '</div>';
    return;
  }

  if (EN) translateData(DATA);
  const LOCALE = EN ? 'en-US' : 'tr-TR';
  const percent = (n) => (EN ? n + '%' : '%' + n);

  // =========================================================================
  // CONSTANTS & STATE
  // =========================================================================

  const STORAGE_DEFEATED = 'fargo2_defeated_bosses_v1';
  const STORAGE_CRAFTED = 'fargo2_crafted_souls_v1';
  const STORAGE_POTIONS = 'fargo2_potions_v1';
  const STORAGE_COMPACT = 'fargo2_compact_mode_v1';
  const STORAGE_ARC_STEPS = 'fargo2_arc_steps_v1';
  const STORAGE_BANNED = 'fargo2_banned_v1';
  const STORAGE_CLASS = 'fargo2_class_v1';

  const CLASS_META = {
    all: { label: T('Tümü (En OP)'), icon: '👑' },
    melee: { label: 'Melee', icon: '⚔️' },
    ranged: { label: 'Ranged', icon: '🏹' },
    magic: { label: 'Magic', icon: '🔮' },
    summoner: { label: 'Summoner', icon: '👻' },
    mixed: { label: 'Mixed', icon: '🔀' }
  };

  const INFINITE_POTIONS = [
    'Endurance Potion',
    'Wrath Potion',
    'Rage Potion',
    'Lifeforce Potion',
    'Ironskin Potion',
    'Swiftness Potion',
    'Regeneration Potion',
    'Heartreach Potion',
    'Inferno Potion',
    'Summoning Potion',
    'Magic Power Potion',
    'Mana Regeneration Potion',
    'Ammo Reservation Potion',
    'Archery Potion',
    'Thorns Potion',
    'Warmth Potion',
    'Obsidian Skin Potion',
    'Gills Potion',
    'Flipper Potion',
    'Seafood Dinner'
  ];

  const STAGE_META = [
    { key: 'Pre-HM', label: 'Pre-Hardmode', pillClass: 'pill-stage-pre' },
    { key: 'HM', label: 'Hardmode', pillClass: 'pill-stage-hm' },
    { key: 'Post-ML', label: 'Post-Moon Lord', pillClass: 'pill-stage-post' }
  ];

  const ALL_DIFFS = ['classic', 'expert', 'eternity', 'masochist'];

  const DIFF_LABELS = {
    classic: 'Classic (Normal)',
    expert: 'Expert',
    eternity: 'Eternity Mode',
    masochist: 'Masochist Mode'
  };

  const CAT_LABELS = {
    boss: 'Boss',
    weapon: T('Silah'),
    armor: T('Zırh'),
    accessory: T('Aksesuar'),
    mount: T('Binek'),
    enchantment: 'Enchantment',
    soul: 'Force / Soul',
    summon: 'Summon',
    potion: T('İksir')
  };

  const state = {
    difficulty: 'eternity',
    selectedClass: loadClassFilter(),
    activeTab: 'bosses',
    selectedBossId: DATA.bosses[0].id,
    selectedBuildIdx: 0,
    searchQuery: '',
    collapsedStages: {},
    compactMode: loadBool(STORAGE_COMPACT),
    customScorerOpen: false,
    swapOpen: false,
    swap: null, // item swap panel: { key, gear, locks, original, base, now, advice, error }, see refreshSwap()
    customBuild: null, // filled by copyBuildToCustomScorer() before the first render
    defeated: loadSet(STORAGE_DEFEATED),
    craftedSouls: loadSet(STORAGE_CRAFTED),
    potions: loadSet(STORAGE_POTIONS),
    arcSteps: loadSet(STORAGE_ARC_STEPS),
    banned: loadSet(STORAGE_BANNED), // items the swap panel never suggests
    fishFilter: { query: '', stage: 'all' },
    calc: {
      rawDamage: 180,
      defense: 80,
      dr: 20,
      diffKey: 'eternity',
      kDiff: 0.75,
      stage: 'hm',
      debuff: 'none',
      slots: 6,
      hp: 500,
      regen: 5.5,
      crossNecklace: false,
      defenseless: false
    }
  };

  // =========================================================================
  // STORAGE & FORMAT HELPERS
  // =========================================================================

  function loadSet(key) {
    try {
      const raw = localStorage.getItem(key);
      if (!raw) return new Set();
      const arr = JSON.parse(raw);
      return Array.isArray(arr) ? new Set(arr) : new Set();
    } catch (_) {
      return new Set();
    }
  }

  function saveSet(key, set) {
    try {
      localStorage.setItem(key, JSON.stringify(Array.from(set)));
    } catch (_) {
      // Ignore storage errors
    }
  }

  function loadBool(key) {
    try {
      return localStorage.getItem(key) === '1';
    } catch (_) {
      return false;
    }
  }

  function saveBool(key, val) {
    try {
      localStorage.setItem(key, val ? '1' : '0');
    } catch (_) {
      // Ignore storage errors
    }
  }

  function loadClassFilter() {
    try {
      const v = localStorage.getItem(STORAGE_CLASS);
      return v && CLASS_META[v] ? v : 'all';
    } catch (_) {
      return 'all';
    }
  }

  function saveClassFilter(val) {
    try {
      localStorage.setItem(STORAGE_CLASS, val);
    } catch (_) {
      // Ignore storage errors
    }
  }

  function renderClassBadge(classKey, classLabel) {
    const key = classKey || 'mixed';
    const meta = CLASS_META[key] || CLASS_META.mixed;
    return (
      '<span class="class-badge class-badge-' + escHtml(key) + '">' +
      meta.icon + ' ' + escHtml(classLabel || meta.label) +
      '</span>'
    );
  }

  function renderV2RegimeBadge(sc) {
    if (!sc) return '';
    if (sc.isImmortal || sc.regime === 'immortal') {
      return T('<span class="v2-badge v2-badge-immortal" title="1.15x tavan zarda bile Net Regen >= Gelen DPS (Ölümsüz Facetank)">🛡️ Ölümsüz Facetank</span>');
    }
    if (sc.hardFail || sc.regime === 'hard_fail') {
      return '<span class="v2-badge v2-badge-fail" title="' + escHtml(sc.hardFailReason || T('Katman 1 Hard Gate İhlali')) + '">⛔ HARD FAIL</span>';
    }
    return '<span class="v2-badge v2-badge-physics">⚡ Normal</span>';
  }

  function escHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function renderTactics(boss, diff, classKey) {
    const easy = boss.easiest && boss.easiest[diff] && boss.builds.find((b) => b.name === boss.easiest[diff]);
    let html = T('<section class="glass-card card-tactics"><h3 class="card-title">🧭 Nasıl Oynanır</h3><ul class="sw-list">');
    (boss.tactics || []).forEach((t) => {
      html += '<li>' + formatRichText(t) + '</li>';
    });
    html += '</ul>';
    if (easy) {
      html +=
        T('<p class="easy-pick"><strong>🌿 En rahat build:</strong> ') + escHtml(easy.name) +
        ' (' + easy.scores[diff].total.toFixed(1) + T(' puan, kolaylık ') + easy.ease[diff].score.toFixed(1) + '/5)</p>';
    }
    const tank = boss.tank && boss.tank[diff];
    if (tank) {
      const own = tank.classes[classKey];
      html += T('<div class="easy-pick"><strong>🛡️ Kaçmakta zorlanıyorsan (') + escHtml(CLASS_META[classKey].label) + '):</strong> ' +
        formatRichText(own.weapons + ', `' + tank.armor + T('`, yanında ') + own.support + T('. Zırhın hasar bonusu yalnız Melee silahlara işler, dayanıklılık için giyilir.')) +
        '<ul class="sw-list">' + tank.sets.map((s, i) => {
          const r = own.results[i];
          return '<li>' + formatRichText('**' + s.label + '** (' + r.reforge + '): ' + s.accessories.map((n) => '`' + n + '`').join(', ')) +
            '<br>' + r.score.toFixed(1) + T(' puan · vuruş başına ') + r.dmgTaken + T(' hasar · ') + r.dps.toLocaleString(LOCALE) + ' DPS</li>';
        }).join('') + '</ul></div>';
    }
    const end = boss.endgame && boss.endgame[diff];
    if (end) {
      html += T('<div class="easy-pick"><strong>🏆 Mutant’ı kestikten sonra (') + escHtml(CLASS_META[classKey].label) + '):</strong> ' +
        formatRichText('`' + end.armor + '` + ' + end.accessories.map((n) => '`' + n + '`').join(', ') + '. ' +
          (classKey === 'mixed' ? T('Silahlar: her sınıfın en iyisi.') : T('Silahlar, puan sırasıyla:'))) +
        '<ul class="sw-list">' + end.classes[classKey].map((r) =>
          '<li>' + formatRichText('`' + r.weapon + '` (' + r.reforge + '): ' + r.how) +
          '<br>' + r.score.toFixed(1) + T(' puan · vuruş başına ') + r.dmgTaken + T(' hasar · ~') + r.dps.toLocaleString(LOCALE) + T(' DPS (tahmin)</li>')
        ).join('') + '</ul></div>';
    }
    return html + '</section>';
  }

  function renderAfter(boss, diff) {
    return T('<section class="glass-card card-after"><h3 class="card-title">🏁 Kestikten Sonra</h3><ul class="sw-list">') +
      boss.after[diff].map((t) => '<li>' + formatRichText(t) + '</li>').join('') + '</ul></section>';
  }

  function formatRichText(str) {
    let s = escHtml(str);
    s = s.replace(/`([^`]+)`/g, '<span class="item-inline">$1</span>');
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    return s;
  }

  // =========================================================================
  // WIKI LINKS & SPRITE RENDERING
  // =========================================================================

  // Items whose wiki page has another name: [wiki, page]
  const WIKI_PAGES = {
    'Platinum/Gold Bow': ['terraria', 'Platinum Bow'],
    'Dart Rifle/Pistol': ['terraria', 'Dart Rifle'],
    'Wooden Arrows': ['terraria', 'Wooden Arrow'],
    'Ichor Bullets': ['terraria', 'Ichor Bullet'],
    'Stakes': ['terraria', 'Stake'],
    'Tail Whip': ['fargo', 'Tail Whip'],
    'Champion of Death': ['fargo', 'Champion of Death'],
    'Deviantt (2.0)': ['fargo', 'Deviantt (boss)'],
    'The Destroyer Whip': ['fargo', 'The Destroyer (weapon)'],
    'Double Obsidian Instabridge': ['fargo', 'Obsidian Instabridge'],
    'Gaia Offense Armor': ['fargo', 'Gaia armor'],
    'Explorer Hat': ['fargo', 'Explorer armor'],
    'Explorer Vest': ['fargo', 'Explorer armor'],
    'Bramblemage Hat': ['fargo', 'Bramblemage armor'],
    'Bramblemage Robe': ['fargo', 'Bramblemage armor'],
    'Bramblemage Leggings': ['fargo', 'Bramblemage armor'],
    'Adept Robe': ['fargo', 'Adept armor'],
    'Adept Leggings': ['fargo', 'Adept armor']
  };
  // No page of their own yet: the 2.0 changelog lists them
  ['Death Bloom', 'The Squirrel Workshop', 'Cursed Urn', 'Slime Queen\'s Scepter', 'Hallowed Pendant', 'Rolling Cactus Staff', 'Organ Pile', 'Ommatophore Staff']
    .forEach((n) => { WIKI_PAGES[n] = ['fargo', '2.0 (Souls)']; });

  function getWikiUrl(name, forceSource) {
    // "Item - Mode" shares one page; the wikis write armor sets as "Platinum armor"
    const [src, page] = WIKI_PAGES[name] ||
      [forceSource || (SPRITES[name] && SPRITES[name].source) || 'terraria', String(name || '').split(' - ')[0].replace(/ Armor$/, ' armor')];
    return 'https://' + (src === 'fargo' ? 'fargosmods' : 'terraria') + '.wiki.gg/wiki/' + encodeURIComponent(page.replace(/ /g, '_'));
  }

  function renderWikiLink(name, forceSource, labelText) {
    const url = getWikiUrl(name, forceSource);
    const cls = labelText ? 'wiki-link wiki-link-pill' : 'wiki-link';
    const inner = labelText ? escHtml(labelText) + ' ↗' : '↗';
    return (
      '<a class="' + cls + '" href="' + escHtml(url) + '" target="_blank" rel="noopener noreferrer" ' +
      T('title="Wiki\'de aç: ') + escHtml(name) + '" onclick="event.stopPropagation()">' +
      inner +
      '</a>'
    );
  }

  function getFallbackSvg(category, size) {
    const iconSize = Math.max(14, Math.round(size * 0.58));
    let paths = '';
    switch (category) {
      case 'boss':
        paths =
          '<circle cx="12" cy="10" r="6"/><path d="M9 16v3h6v-3"/><circle cx="9.5" cy="9.5" r="1" fill="currentColor"/><circle cx="14.5" cy="9.5" r="1" fill="currentColor"/>';
        break;
      case 'weapon':
        paths = '<path d="M14.5 17.5 3 6V3h3l11.5 11.5"/><path d="m13 19 6-6"/><path d="m16 16 4 4"/>';
        break;
      case 'armor':
        paths = '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>';
        break;
      case 'enchantment':
      case 'soul':
        paths = '<path d="M12 2 14.8 9.2 22 12 14.8 14.8 12 22 9.2 14.8 2 12 9.2 9.2 12 2z"/>';
        break;
      case 'summon':
        paths = '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>';
        break;
      case 'potion':
        paths = '<path d="M10 2v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V2"/><path d="M8.5 2h7"/><path d="M7 15h10"/>';
        break;
      case 'accessory':
      default:
        paths = '<circle cx="12" cy="13" r="6"/><path d="M9 6 12 3l3 3"/>';
        break;
    }
    return (
      '<span class="sprite-fallback" data-cat="' + escHtml(category) + '" style="width:' + size + 'px;height:' + size + 'px;">' +
      '<svg width="' + iconSize + '" height="' + iconSize + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      paths +
      '</svg></span>'
    );
  }

  // Icons only: the wikis block their images on other sites, and the Terraria sprites are not ours to host
  function renderSprite(name, category, size) {
    const sz = size || 32;
    const cat = category || (SPRITES[name] && SPRITES[name].category) || 'accessory';
    return '<span class="sprite-box" style="width:' + sz + 'px;height:' + sz + 'px;">' + getFallbackSvg(cat, sz) + '</span>';
  }

  // =========================================================================
  // DATA HELPERS
  // =========================================================================

  // Weapons, armor and accessories differ per difficulty: put the chosen one's on every build
  function setDifficulty(diff) {
    state.difficulty = diff;
    DATA.bosses.forEach((boss) => boss.builds.forEach((b) => Object.assign(b, b.byDiff[diff])));
  }

  function getSortedBuildsForBoss(boss, diff) {
    return boss.builds
      .map((b, origIdx) => ({ build: b, origIdx, scoreObj: b.scores[diff] || b.scores.eternity }))
      .sort((a, b) => b.scoreObj.total - a.scoreObj.total);
  }

  // Kazananla farkı, silah başına isabet tahmininin ±%25 hata payı içinde kalan sınıflar
  function getCloseOptions(boss, difficulty) {
    return (boss.closeOptions && boss.closeOptions[difficulty]) || [];
  }

  function getWinnerForBoss(boss, diff) {
    return getSortedBuildsForBoss(boss, diff)[0];
  }

  function getPrimaryBuildForBoss(boss, diff, classFilter) {
    const sorted = getSortedBuildsForBoss(boss, diff);
    const cls = classFilter || state.selectedClass;
    if (cls && cls !== 'all') {
      const match = sorted.find((x) => x.build.classKey === cls);
      if (match) return match;
    }
    return sorted[0];
  }

  function getBossById(id) {
    return DATA.bosses.find((b) => b.id === id) || DATA.bosses[0];
  }

  function getSlotCountInfo(boss, diff) {
    const dMeta = DATA.meta.difficulties[diff] || DATA.meta.difficulties.eternity;
    const isPreHM = boss.stage === 'Pre-HM';
    const isPostCultist = boss.order >= 24;
    const slots = isPreHM
      ? dMeta.slotsPreHM
      : isPostCultist && dMeta.slotsPostCultist
      ? dMeta.slotsPostCultist
      : dMeta.slotsHM;
    const hasPact = isPostCultist && dMeta.slotsPostCultist > dMeta.slotsHM;
    return {
      slots,
      hasPact,
      text: hasPact ? slots + T(' Slot (Mutant\'s Pact +1 Fargo)') : slots + T(' Aksesuar Slotu')
    };
  }

  function applyDrCurve20(rawDrFrac, isEternityOrMaso) {
    const dr = Number(rawDrFrac) || 0; // negative DR means more damage
    if (!isEternityOrMaso) {
      return Math.min(0.95, dr);
    }
    return dr <= 0.15 ? dr : 1 - Math.pow(0.85, dr / 0.15);
  }

  function formatNumber(n) {
    return Number(n || 0).toLocaleString(LOCALE);
  }

  function getBarColor(val, max) {
    const ratio = val / max;
    if (ratio >= 0.85) return 'linear-gradient(90deg, #f5c542, #fb923c)';
    if (ratio >= 0.65) return 'linear-gradient(90deg, #a855f7, #38bdf8)';
    if (ratio >= 0.4) return 'linear-gradient(90deg, #38bdf8, #34d399)';
    return 'rgba(148, 163, 184, 0.45)';
  }

  function computeDamage(rawDmg, baseDef, drPct, kDiff, debuff, isEternityOrMaso) {
    const effDef = Math.max(0, baseDef);
    const effDR = applyDrCurve20(drPct / 100, isEternityOrMaso !== false);

    const defMitigation = Math.ceil(effDef * kDiff);
    const afterDef = rawDmg - defMitigation;
    const finalDmg = Math.max(1, Math.floor(afterDef * (1 - effDR)));
    return { effDef, effDR, defMitigation, finalDmg };
  }

  // Same score as evaluate_v3() in data/score_builds.py: kill speed (45) + survival (45) + debuff immunity (10)
  function computeCustomBuildScore(boss, diff) {
    const cb = state.customBuild;
    const sc = cb.base;
    const p = sc.panel;
    const dMeta = DATA.meta.difficulties[diff] || DATA.meta.difficulties.eternity;
    const dmg = computeDamage(boss.rawDamageByDiff[diff], cb.defense, cb.dr, dMeta.defMult, 'none', !!dMeta.eternityDrops).finalDmg;
    const logistic = (z) => 1 / (1 + Math.exp(-1.7 * z));
    const hitRateAt = (mobility) => Math.max(0.09, 0.48 - 0.033 * mobility);

    const hitRate = (p.hitRate * hitRateAt(cb.mobility)) / hitRateAt(p.mobility);
    const incoming = (dmg / (dmg === 1 ? p.iframeOne : p.iframe)) * hitRate * (1 - p.dodge) + p.bypassDot;
    const htd = (cb.hp + p.overhealHp) / dmg / Math.max(0.55, 1 - p.dodge);
    const drain = incoming - cb.regen;
    const ttd = drain <= 0.1 ? 999 : (cb.hp + p.reviveEhp) / drain;

    const ttk = boss.hpByDiff[diff] / Math.max(1, cb.dps);
    const speed = p.targetSec / ttk;
    const margin = (cb.hp + p.reviveEhp + Math.max(0, cb.regen) * p.targetSec) / (Math.max(0.1, incoming) * p.targetSec);
    const pWin = logistic(Math.log(margin) / Math.sqrt(p.skillSpread ** 2 + 1 / Math.max(0.5, htd)));
    const limit = sc.timeLimitSec;
    const inTime = limit === null ? 1 : logistic(Math.log(limit / ttk) / p.projUncertainty);

    let total = inTime * ((45 * speed) / (speed + 1) + 45 * pWin + cb.immunity / 10);
    if ((limit !== null && ttk >= limit) || (p.needsTtd20 && ttd < 20)) total = Math.min(35, total);
    return { total, dmgTaken: dmg, hitsToDie: htd, ttk, pWin };
  }

  function mountVerdict(m) {
    const pts = (m.delta >= 0 ? '+' : '') + m.delta.toFixed(1) + T(' puan');
    return (
      (m.used
        ? T('**Bin.** Yayadan daha iyi (') + pts + ').'
        : m.tie
        ? T('**Fark hata payı içinde** (') + pts + T('), hangisi rahatsa. Bu puan yaya hesaplandı.')
        : T('**Yaya kal.** Kanat ve dash daha iyi; binmek istersen en iyisi bu (') + pts + ').') +
      (m.warn ? ' ' + m.warn : '')
    );
  }

  function toDrPercent(rawDr) {
    const n = Number(rawDr) || 0;
    return n > 0 && n <= 1 ? Math.round(n * 100) : Math.round(n);
  }

  function copyBuildToCustomScorer(boss, buildIdx) {
    const b = boss.builds[buildIdx];
    if (!b) return;
    const sc = b.scores[state.difficulty] || b.scores.eternity;
    state.customBuild = {
      base: sc,
      dps: sc.effectiveDps,
      mobility: sc.panel.mobility,
      regen: sc.netSustainHps,
      immunity: sc.panel.debuffImm * 100,
      hp: sc.panel.hp,
      defense: sc.panel.def,
      dr: sc.panel.rawDr * 100
    };
  }

  // =========================================================================
  // PROGRESS, DIFFICULTY & COMPACT UI
  // =========================================================================

  function renderProgress() {
    const count = state.defeated.size;
    const total = DATA.bosses.length;
    const pct = Math.round((count / total) * 100);
    const textEl = document.getElementById('progress-text');
    const barEl = document.getElementById('progress-bar-fill');
    if (textEl) textEl.textContent = count + ' / ' + total + T(' Boss Kesildi');
    if (barEl) barEl.style.width = pct + '%';
  }

  function updateDifficultyUI() {
    document.body.dataset.difficulty = state.difficulty;
    document.querySelectorAll('.diff-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.diff === state.difficulty);
    });
    const badge = document.getElementById('sidebar-diff-badge');
    if (badge) {
      const dText =
        state.difficulty === 'classic'
          ? 'Classic'
          : state.difficulty === 'expert'
          ? 'Expert'
          : state.difficulty === 'eternity'
          ? 'Eternity'
          : 'Masochist';
      const cMeta = state.selectedClass !== 'all' ? CLASS_META[state.selectedClass] : null;
      badge.textContent = cMeta ? dText + ' • ' + cMeta.label : dText;
    }
  }

  function updateClassUI() {
    document.querySelectorAll('.class-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.class === state.selectedClass);
    });
    updateDifficultyUI();
  }

  function updateCompactUI() {
    document.body.classList.toggle('compact-mode', state.compactMode);
    const btn = document.getElementById('compact-toggle-btn');
    if (btn) {
      btn.classList.toggle('active', state.compactMode);
      btn.setAttribute('aria-pressed', state.compactMode ? 'true' : 'false');
    }
  }

  // =========================================================================
  // SIDEBAR (35 BOSSES IN 3 COLLAPSIBLE TIERS)
  // =========================================================================

  function renderSidebar() {
    const container = document.getElementById('sidebar-groups');
    if (!container) return;

    const q = state.searchQuery.trim().toLowerCase();
    let html = '';

    STAGE_META.forEach((stageObj) => {
      const stageBosses = DATA.bosses.filter((b) => b.stage === stageObj.key);
      const visibleBosses = q
        ? stageBosses.filter((b) => {
            if (b.name.toLowerCase().includes(q) || b.biome.toLowerCase().includes(q)) return true;
            if (b.summon && b.summon.toLowerCase().includes(q)) return true;
            if (b.eternityDrop && b.eternityDrop.name.toLowerCase().includes(q)) return true;
            return b.builds.some((bld) => {
              const accs = bld.accessories;
              const supps = bld.supportWeapons || [];
              const armor = bld.armor;
              const mount = bld.mount;
              return (
                bld.name.toLowerCase().includes(q) ||
                armor.toLowerCase().includes(q) ||
                (mount && mount.name.toLowerCase().includes(q)) ||
                bld.weapons.some((w) => w.toLowerCase().includes(q)) ||
                supps.some((s) => s.toLowerCase().includes(q)) ||
                accs.some((a) => a.toLowerCase().includes(q))
              );
            });
          })
        : stageBosses;

      if (q && visibleBosses.length === 0) return;

      const defeatedInStage = stageBosses.filter((b) => state.defeated.has(b.id)).length;
      const isCollapsed = !q && !!state.collapsedStages[stageObj.key];

      html += '<div class="tier-group' + (isCollapsed ? ' collapsed' : '') + '" data-stage="' + stageObj.key + '">';
      html +=
        '<button type="button" class="tier-group-btn" data-toggle-stage="' + stageObj.key + '">' +
        '<span class="tier-group-left"><span class="tier-chevron">▼</span><span>' + escHtml(stageObj.label) + '</span></span>' +
        '<span class="tier-count">' + defeatedInStage + '/' + stageBosses.length + '</span>' +
        '</button>';

      html += '<div class="tier-list">';
      visibleBosses.forEach((boss) => {
        const primary = getPrimaryBuildForBoss(boss, state.difficulty, state.selectedClass);
        const isActive = boss.id === state.selectedBossId;
        const isDefeated = state.defeated.has(boss.id);
        const isClose = getCloseOptions(boss, state.difficulty).length > 0;
        const scoreTitle =
          state.selectedClass === 'all'
            ? (isClose ? T('≈ Yakın seçenekler var, en yüksek puan (') : T('En yüksek puan (')) + DIFF_LABELS[state.difficulty] + ')'
            : (CLASS_META[state.selectedClass] ? CLASS_META[state.selectedClass].label : '') + T(' Build Puanı (') + DIFF_LABELS[state.difficulty] + ')';
        html +=
          '<div class="boss-row' + (isActive ? ' active' : '') + (isDefeated ? ' defeated' : '') + '" data-boss-id="' + escHtml(boss.id) + '">' +
          '<button type="button" class="boss-check' + (isDefeated ? ' checked' : '') + '" data-check-boss="' + escHtml(boss.id) + T('" title="Kesildi olarak işaretle" aria-label="') + escHtml(boss.name) + T(' kesildi">') +
          (isDefeated ? '✓' : '') +
          '</button>' +
          '<span class="boss-row-order">' + boss.order + '.</span>' +
          renderSprite(boss.name, 'boss', 26) +
          '<span class="boss-row-name" title="' + escHtml(boss.name) + '">' + escHtml(boss.name) + '</span>' +
          '<span class="boss-row-score" title="' + escHtml(scoreTitle) + '">' + primary.scoreObj.total.toFixed(1) + '</span>' +
          '</div>';
      });
      html += '</div></div>';
    });

    if (!html) {
      html = '<div class="search-empty">"' + escHtml(state.searchQuery) + T('" için eşleşen boss bulunamadı.</div>');
    }

    container.innerHTML = html;
  }

  // =========================================================================
  // COMPACT MODE BOSS VIEW (SECOND MONITOR HUD)
  // =========================================================================

  function renderCompactBossView(boss, diff) {
    const primary = getPrimaryBuildForBoss(boss, diff, state.selectedClass);
    const bld = primary.build;
    const sc = primary.scoreObj;
    const isClassFiltered = state.selectedClass !== 'all';
    const slotInfo = getSlotCountInfo(boss, diff);
    const isDefeated = state.defeated.has(boss.id);
    const bossIndex = DATA.bosses.findIndex((b) => b.id === boss.id);
    const prevBoss = bossIndex > 0 ? DATA.bosses[bossIndex - 1] : null;
    const nextBoss = bossIndex < DATA.bosses.length - 1 ? DATA.bosses[bossIndex + 1] : null;
    const nextUndefeated = DATA.bosses.find((b) => !state.defeated.has(b.id));

    let html = '<article class="glass-card compact-hud-card">';

    // Top Quick Action Strip
    html += '<div class="compact-nav-strip">';
    html +=
      '<button type="button" class="btn btn-next-undefeated" data-jump-undefeated="1"' + (nextUndefeated ? '' : ' disabled') + '>' +
      (nextUndefeated ? T('⚡ Sıradaki Kesilmemiş Boss (#') + nextUndefeated.order + ')' : T('🏆 Tüm 35 Boss Kesildi!')) +
      '</button>';
    html += '<div style="display:flex;gap:6px;flex-wrap:wrap;">';
    html += '<button type="button" class="btn" data-jump-boss="' + (prevBoss ? escHtml(prevBoss.id) : '') + '"' + (prevBoss ? '' : ' disabled') + T('>← Önceki</button>');
    html += '<button type="button" class="btn" data-jump-boss="' + (nextBoss ? escHtml(nextBoss.id) : '') + '"' + (nextBoss ? '' : ' disabled') + T('>Sonraki →</button>');
    html +=
      '<button type="button" class="btn btn-defeated' + (isDefeated ? ' active' : '') + '" data-toggle-defeated="' + escHtml(boss.id) + '">' +
      (isDefeated ? T('✓ Kesildi') : T('○ Kesildi')) +
      '</button>';
    html += '</div></div>';

    // Boss Header + #1 Build Summary
    html += '<div class="compact-boss-head">';
    html += '<div class="hero-sprite-frame" style="width:64px;height:64px;">' + renderSprite(boss.name, 'boss', 52) + '</div>';
    html += '<div style="flex:1;min-width:180px;">';
    html +=
      '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px;">' +
      '<span class="pill pill-accent">#' + boss.order + ' • ' + escHtml(DIFF_LABELS[diff]) + '</span>' +
      renderClassBadge(bld.classKey, bld.classLabel) +
      '<span class="winner-badge">' + (isClassFiltered ? '★ ' : getCloseOptions(boss, diff).length ? '≈ ' : '👑 ') + sc.total.toFixed(1) + '/100</span>' +
      renderWikiLink(boss.name, null, 'Wiki') +
      '</div>';
    html += '<h2 style="margin:0;font-family:var(--font-display);font-size:22px;">' + escHtml(boss.name) + '</h2>';
    html +=
      '<div style="font-size:12px;color:var(--text-secondary);margin-top:2px;">' +
      '<strong>' + (isClassFiltered ? escHtml(bld.classLabel || '') + ' Build:' : getCloseOptions(boss, diff).length ? T('≈ Yakın seçeneklerden:') : '#1 Build:') + '</strong> ' + escHtml(bld.name) + ' • ' +
      '<strong>Reforge:</strong> <code>' + escHtml(sc.reforge || bld.reforge[diff]) + '</code>' +
      '</div>';
    html += '</div></div>';

    // Compact Loadout Slots (with +X.X puan badges, Mixed Armor, Passive Support & Exact Diff Slots)
    const breakdownList = (bld.itemBreakdown && bld.itemBreakdown[diff]) || [];
    const findPts = (itemName, slotType) => {
      const found =
        breakdownList.find((x) => x.name === itemName && (!slotType || x.slot === slotType)) ||
        breakdownList.find((x) => x.name === itemName);
      return found ? '<span class="item-points-badge">+' + found.points.toFixed(1) + '</span>' : '';
    };

    const compactArmors = bld.armor.split(' + ');
    const compactSupports = Array.isArray(bld.supportWeapons) ? bld.supportWeapons : [];
    const compactAccs = bld.accessories;
    const compactWeaponEntries = breakdownList.filter((x) => x.slot === 'weapon');
    const compactWeaponList =
      compactWeaponEntries.length > 0
        ? compactWeaponEntries
        : (bld.isRotationBuild ? bld.weapons : bld.weapons.slice(0, 1)).map((w) => ({
            name: w,
            ammo: (bld.weaponAmmo && bld.weaponAmmo[w]) || null
          }));

    html += '<div class="loadout-section">';
    html +=
      '<h4 class="loadout-sec-title"><span>' +
      (bld.isRotationBuild ? T('Ana Silahlar (🔄 Aktif Rotasyon)') : T('Ana Silah (1 Aktif)')) +
      T(' &amp; Zırh</span>') +
      '<span style="display:inline-flex;gap:6px;">' +
      (bld.isRotationBuild ? T('<span class="rotation-badge">🔄 Rotasyon</span>') : '') +
      '</span></h4>';
    html += '<div class="item-slots">';
    compactWeaponList.forEach((wObj) => {
      const w = wObj.name;
      const cat = (SPRITES[w] && SPRITES[w].category) || 'weapon';
      html +=
        '<div class="item-slot">' +
        renderSprite(w, cat, 28) +
        '<span class="item-slot-name">' + escHtml(w) + '</span>' +
        (wObj.ammo
          ? '<span class="ammo-pill" style="padding:2px 6px;font-size:11px;">' +
            renderSprite(wObj.ammo, 'weapon', 16) +
            '<span>' + escHtml(wObj.ammo) + '</span>' +
            renderWikiLink(wObj.ammo) +
            '</span>'
          : '') +
        findPts(w, 'weapon') +
        renderWikiLink(w) +
        '</div>';
    });
    compactArmors.forEach((ar) => {
      html +=
        '<div class="item-slot">' +
        renderSprite(ar, 'armor', 28) +
        '<span class="item-slot-name">' + escHtml(ar) + '</span>' +
        findPts(ar, 'armor') +
        renderWikiLink(ar) +
        '</div>';
    });
    html += '</div></div>';

    if (compactSupports.length > 0) {
      html += '<div class="loadout-section support-section-card">';
      html += T('<h4 class="loadout-sec-title"><span>👻 Bedava Pasif Destek &amp; Weapon Mix</span><span>') + compactSupports.length + T(' eşya</span></h4>');
      html += '<div class="item-slots">';
      compactSupports.forEach((sw) => {
        const cat = (SPRITES[sw] && SPRITES[sw].category) || 'weapon';
        html +=
          '<div class="item-slot">' +
          renderSprite(sw, cat, 28) +
          '<span class="item-slot-name">' + escHtml(sw) + '</span>' +
          findPts(sw, 'support') +
          renderWikiLink(sw) +
          '</div>';
      });
      html += '</div></div>';
    }

    html += '<div class="loadout-section">';
    html +=
      T('<h4 class="loadout-sec-title"><span>Aksesuarlar (') + compactAccs.length + ' / ' + slotInfo.slots + T(' Slot — ') + escHtml(DIFF_LABELS[diff]) + ')</span></h4>';
    html += '<div class="item-slots">';
    compactAccs.forEach((acc) => {
      const cat = (SPRITES[acc] && SPRITES[acc].category) || 'accessory';
      html +=
        '<div class="item-slot">' +
        renderSprite(acc, cat, 28) +
        '<span class="item-slot-name">' + escHtml(acc) + '</span>' +
        findPts(acc, 'accessory') +
        renderWikiLink(acc) +
        '</div>';
    });
    html += '</div></div>';

    const compactMount = bld.mount;
    if (compactMount) {
      html += T('<div class="loadout-section"><h4 class="loadout-sec-title"><span>Binek</span></h4><div class="item-slots"><div class="item-slot">') +
        renderSprite(compactMount.name, 'mount', 28) +
        '<span class="item-slot-name">' + escHtml(compactMount.name) + '</span>' +
        renderWikiLink(compactMount.name) +
        '</div></div><div class="loadout-note-text">' + formatRichText(mountVerdict(compactMount)) + '</div></div>';
    }

    // Short Tactical Note + Farm Tip
    const topTactic = (boss.tactics && boss.tactics[0]) || '';
    const diffNote = (boss.difficultyNotes && boss.difficultyNotes[diff]) || '';
    html += '<div class="compact-tactic-box">';
    if (topTactic) {
      html += T('<div style="margin-bottom:6px;"><strong>🧭 Taktik:</strong> ') + formatRichText(topTactic) + '</div>';
    }
    if (boss.farmTip) {
      html += T('<div style="margin-bottom:6px;"><strong>⛏️ Hızlı Hazırlık / Farm:</strong> ') + formatRichText(boss.farmTip) + '</div>';
    }
    html += T('<div style="margin-bottom:6px;"><strong>🏁 Kestikten Sonra:</strong><ul class="sw-list">') + boss.after[diff].map((t) => '<li>' + formatRichText(t) + '</li>').join('') + '</ul></div>';
    if (diffNote) {
      html += T('<div><strong>⚡ Zorluk Notu:</strong> ') + formatRichText(diffNote) + '</div>';
    }
    html += '</div>';

    html += '</article>';
    return html;
  }

  // =========================================================================
  // CUSTOM BUILD SCORER PANEL (KENDİ BUİLD'İNİ KIYASLA)
  // =========================================================================

  function renderCustomScorerPanel(boss, diff, winnerEntry) {
    const isOpen = state.customScorerOpen;
    let html = '<section class="glass-card custom-scorer-card" id="custom-scorer-panel">';
    html += '<div class="custom-scorer-header">';
    html += '<div>';
    html += T('<h3 class="card-title" style="margin:0;">🧪 Kendi Build\'ini Kıyasla (Özel Skorlayıcı)</h3>');
    html += T('<span style="font-size:12px;color:var(--text-secondary);">Bir build\'i kopyala, değerlerini değiştir ve <strong>') + escHtml(boss.name) + T('</strong> (En yüksek puan: ') + winnerEntry.scoreObj.total.toFixed(1) + T('/100) ile canlı kıyasla.</span>');
    html += '</div>';
    html +=
      '<button type="button" class="btn" id="toggle-custom-scorer-btn" data-toggle-custom-scorer="1">' +
      (isOpen ? T('▲ Paneli Kapat') : T('▼ Kıyaslama Panelini Aç')) +
      '</button>';
    html += '</div>';

    if (isOpen) {
      const cb = state.customBuild;
      const customRes = computeCustomBuildScore(boss, diff);
      const delta = customRes.total - winnerEntry.scoreObj.total;
      const sortedBuilds = getSortedBuildsForBoss(boss, diff);

      html += '<div class="custom-scorer-body">';

      // Template copy buttons
      html += '<div class="template-copy-row">';
      html += T('<span style="font-size:12px;color:var(--text-secondary);font-weight:600;">Şablon Kopyala:</span>');
      sortedBuilds.forEach((entry, idx) => {
        html +=
          '<button type="button" class="btn" data-copy-template="' + entry.origIdx + '">' +
          '#' + (idx + 1) + ' ' + escHtml(entry.build.name) +
          '</button>';
      });
      html += '</div>';

      html += '<div class="custom-scorer-grid">';

      // Left: Sliders
      html += '<div>';
      html += '<div class="custom-sliders-grid">';
      const sliders = [
        { key: 'hp', label: 'Max HP', min: 200, max: 800, step: 20, val: cb.hp, suffix: ' HP' },
        { key: 'defense', label: T('Savunma (Defense)'), min: 0, max: 250, step: 2, val: cb.defense, suffix: '' },
        { key: 'dr', label: T('Hasar Azaltma (DR)'), min: -50, max: 100, step: 1, val: cb.dr, suffix: '%' },
        { key: 'dps', label: T('Etkili DPS'), min: 0, max: Math.ceil((cb.base.effectiveDps * 3) / 100) * 100, step: 1, val: cb.dps, suffix: '' },
        { key: 'mobility', label: T('Mobilite (kanat, bot, dash)'), min: 0, max: 15, step: 0.1, val: cb.mobility, suffix: '' },
        { key: 'regen', label: T('Net can yenileme'), min: -20, max: 100, step: 0.5, val: cb.regen, suffix: ' HP/s' },
        { key: 'immunity', label: T('Debuff bağışıklığı'), min: 0, max: 100, step: 5, val: cb.immunity, suffix: '%' }
      ];

      sliders.forEach((s) => {
        html +=
          '<div class="calc-field" style="margin-bottom:4px;">' +
          '<div class="field-head"><label>' + escHtml(s.label) + '</label><span class="field-val" id="cb-val-' + s.key + '">' + Math.round(s.val * 10) / 10 + s.suffix + '</span></div>' +
          '<input type="range" class="custom-slider" data-cb-key="' + s.key + '" data-cb-suffix="' + s.suffix + '" min="' + s.min + '" max="' + s.max + '" step="' + s.step + '" value="' + s.val + '" style="width:100%;accent-color:var(--amethyst);" />' +
          '</div>';
      });
      html += '</div></div>';

      // Right: Side-by-side Live Score Comparison
      html += '<div class="custom-compare-box" id="custom-scorer-results">';
      html += renderCustomScorerResultsInner(customRes, winnerEntry, delta);
      html += '</div>';

      html += '</div></div>';
    }

    html += '</section>';
    return html;
  }

  function renderCustomScorerResultsInner(customRes, winnerEntry, delta) {
    const sign = delta >= 0 ? '+' : '';
    const deltaClass = delta >= 0 ? 'pos' : 'neg';
    return (
      '<div class="custom-score-card yours">' +
      '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">' +
      T('<span style="font-size:12px;font-weight:700;color:#d8b4fe;">SENİN BUILD\'İN</span>') +
      '<span class="custom-delta-badge ' + deltaClass + '">' + sign + delta.toFixed(1) + T(' puan</span>') +
      '</div>' +
      '<div class="candidate-score" style="font-size:32px;margin:4px 0;">' + customRes.total.toFixed(1) + '<small> / 100</small></div>' +
      '<div class="candidate-mini-stats">' +
      T('<span class="mini-stat">Alınan: ') + customRes.dmgTaken + ' dmg</span>' +
      '<span class="mini-stat">HTD: ' + customRes.hitsToDie.toFixed(1) + T(' vuruş</span>') +
      '<span class="mini-stat">TTK: ' + customRes.ttk.toFixed(0) + 's</span>' +
      T('<span class="mini-stat">Dayanma: ') + percent(Math.round(customRes.pWin * 100)) + '</span>' +
      '</div></div>' +
      '<div class="custom-score-card">' +
      '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">' +
      T('<span class="winner-badge">EN YÜKSEK PUANLI BUILD</span>') +
      '<span style="font-size:12px;color:var(--text-secondary);">' + escHtml(winnerEntry.build.name) + '</span>' +
      '</div>' +
      '<div class="candidate-score" style="font-size:26px;margin:4px 0;">' + winnerEntry.scoreObj.total.toFixed(1) + '<small> / 100</small></div>' +
      '<div class="candidate-mini-stats">' +
      T('<span class="mini-stat">Alınan: ') + winnerEntry.scoreObj.dmgTaken + ' dmg</span>' +
      '<span class="mini-stat">HTD: ' + winnerEntry.scoreObj.hitsToDie.toFixed(1) + T(' vuruş</span>') +
      '</div></div>'
    );
  }

  // =========================================================================
  // ITEM SWAP PANEL: runs data/score_builds.py itself in the browser (Pyodide), so there is no second copy of the formula
  // =========================================================================

  const PYODIDE = 'https://cdn.jsdelivr.net/npm/pyodide@314.0.8/';
  const PYODIDE_HASH = 'sha256-1OHg8GwpFi6t8MPzI8dGiEJCslfR+qlHYEQqSskp6aE=';
  const EMPTY_SLOT = T('— Boş —');
  let enginePromise = null;

  function loadEngine() {
    if (!enginePromise) {
      enginePromise = new Promise((resolve, reject) => {
        const s = document.createElement('script');
        s.src = PYODIDE + 'pyodide.js';
        s.integrity = PYODIDE_HASH;
        s.crossOrigin = 'anonymous';
        s.onload = resolve;
        s.onerror = () => reject(new Error(T('Pyodide indirilemedi')));
        document.head.appendChild(s);
      })
        .then(() => window.loadPyodide({ indexURL: PYODIDE }))
        .then((py) => {
          py.FS.writeFile('score_builds.py', window.ENGINE_SOURCE);
          return py.runPython('import score_builds\nscore_builds');
        });
      enginePromise.catch(() => { enginePromise = null; }); // so the next click tries again
    }
    return enginePromise;
  }

  function gearOf(build) {
    return {
      weapons: build.weapons.slice(),
      support: build.supportWeapons.slice(),
      armor: build.armor, // a set name or "A + B + C"; the engine's first answer replaces it with its three pieces
      accessories: build.accessories.slice(),
      reforges: build.accessories.map(() => ''), // '' = the engine picks
      mount: [build.mount && build.mount.used ? build.mount.name : '']
    };
  }

  // What the engine's swap_panel and swap_advice read
  function swapRequest(swap) {
    const [boss, diff, classKey] = [getBossById(state.selectedBossId), state.difficulty, swap.key.split('|')[2]];
    const g = swap.gear;
    return {
      boss: boss.order, diff, classKey, weapons: g.weapons, support: g.support,
      armor: g.armor, accessories: g.accessories, reforges: g.reforges, mount: g.mount[0] || null
    };
  }

  // Score the gear on screen. The first call for a build also stores the untouched result to compare with.
  function refreshSwap() {
    const boss = getBossById(state.selectedBossId);
    const build = boss.builds[state.selectedBuildIdx];
    const diff = state.difficulty;
    const key = [boss.id, diff, build.classKey].join('|');
    if (!state.swap || state.swap.key !== key) state.swap = { key, gear: gearOf(build), locks: new Set(), original: null, base: null, now: null, error: '' };
    const swap = state.swap;
    renderSwapPanel();
    return loadEngine().then(
      (engine) => {
        if (state.swap !== swap) return; // another build was opened meanwhile
        const g = swap.gear;
        swap.now = JSON.parse(engine.swap_panel(JSON.stringify(swapRequest(swap))));
        swap.advice = null;
        if (!swap.base) {
          swap.base = swap.now;
          g.armor = swap.now.armor;
          swap.original = JSON.parse(JSON.stringify(g));
        }
        swap.error = '';
        renderSwapPanel();
        // The advice takes about a second, so the new numbers are painted first
        const now = swap.now;
        if (document.getElementById('swap-advice')) setTimeout(() => {
          if (state.swap !== swap || swap.now !== now || !document.getElementById('swap-advice')) return;
          try {
            swap.advice = JSON.parse(engine.swap_advice(JSON.stringify({
              ...swapRequest(swap),
              keep: Object.fromEntries(SWAP_SLOTS.map(({ key }) => [key, g[key].map((_, i) => i).filter((i) => swap.locks.has(key + ':' + i))])),
              banned: [...state.banned]
            })));
          } catch (err) {
            console.error(err);
            swap.advice = 'error';
          }
          document.getElementById('swap-advice').innerHTML = renderSwapAdvice(swap);
        }, 60);
      }
    ).catch((err) => {
      console.error(err);
      if (state.swap !== swap) return;
      swap.error = T('Hesap motoru çalıştırılamadı. İlk açılışta internet gerekir (yaklaşık 6 MB iner).');
      renderSwapPanel();
    });
  }

  const SWAP_SLOTS = [
    { key: 'weapons', label: T('Silah'), cat: 'weapon' },
    { key: 'support', label: T('Destek'), cat: 'weapon', empty: EMPTY_SLOT },
    { key: 'armor', labels: [T('Başlık'), T('Gövde'), T('Bacak')], cat: 'armor' },
    { key: 'accessories', label: T('Aksesuar'), cat: 'accessory', empty: EMPTY_SLOT },
    { key: 'mount', label: T('Binek'), cat: 'mount', empty: T('— Yaya —') }
  ];

  // [label, value, decimals, suffix, is higher better]
  const SWAP_STATS = [
    [T('Puan'), (r) => r.raw_score, 1, '', true],
    ['DPS', (r) => r.effective_dps, 0, '', true],
    [T('Boss\'u öldürme süresi'), (r) => r.ttk_sec, 0, T(' sn'), false],
    [T('Dayanma olasılığı'), (r) => r.p_win * 100, 0, '%', true],
    [T('Maks. can'), (r) => r.hp, 0, '', true],
    [T('Savunma'), (r) => r.effective_def, 0, '', true],
    [T('Hasar azaltma (DR)'), (r) => r.effective_dr * 100, 1, '%', true],
    [T('Vuruş başına aldığın hasar'), (r) => r.dmg_taken, 0, '', false],
    [T('Kaç vuruşta ölürsün'), (r) => r.hits_to_die, 1, '', true],
    [T('Can yenileme'), (r) => r.net_sustain_hps, 1, T(' can/sn'), true],
    [T('Hareket'), (r) => r.mobility, 1, '', true],
    [T('Debuff bağışıklığı'), (r) => r.debuff_imm * 100, 0, '%', true]
  ];

  const REFORGE_BONUS = [
    ['def', (v) => '+' + v + T(' savunma')],
    ['dr', (v) => '+' + percent(Math.round(v * 100)) + ' DR'],
    ['dmg', (v) => '+' + percent(Math.round(v * 100)) + T(' hasar')],
    ['crit', (v) => '+' + percent(Math.round(v * 100)) + T(' kritik')],
    ['atk_spd', (v, r) => '+' + percent(Math.round(v * 100)) + (r.melee_only_spd ? T(' melee hızı') : T(' saldırı hızı'))]
  ];

  function reforgeSelect(i, chosen, used, options) {
    const label = (name) => name + ' (' + REFORGE_BONUS.filter(([k]) => options[name][k]).map(([k, text]) => text(options[name][k], options[name])).join(', ') + ')';
    return (
      '<select class="calc-select" id="swap-reforge-' + i + '" data-swap-reforge="' + i + T('" aria-label="Aksesuar ') + (i + 1) + ' reforge">' +
      T('<option value="">Otomatik: ') + escHtml(chosen ? T('en iyisi') : used) + '</option>' +
      Object.keys(options).map((n) => '<option value="' + n + '"' + (n === chosen ? ' selected' : '') + '>' + label(n) + '</option>').join('') +
      '</select>'
    );
  }

  // "Warding" or "5× Warding, 2× Lucky"
  function reforgeSummary(list) {
    const names = [...new Set(list)];
    return names.length > 1 ? names.map((n) => list.filter((x) => x === n).length + '× ' + n).join(', ') : names[0] || T('Yok');
  }

  // Same three pieces, two modes: the set key switches between them and the engine scores the better one
  const GAIA_MODES = { 'Gaia Armor': T('Gaia Armor (normal mod)'), 'Gaia Offense Armor': T('Gaia Armor (saldırı modu, set tuşuyla açılır)') };

  function renderSwapTable(before, after) {
    const [base, now] = [before.result, after.result];
    const [baseSet, nowSet] = [before, after].map((r) => GAIA_MODES[r.set] || r.set || T('Yok (karışık)'));
    let html = T('<table class="data-table swap-table"><thead><tr><th>Değer</th><th>Önce</th><th>Sonra</th><th>Fark</th></tr></thead><tbody>');
    SWAP_STATS.forEach(([label, get, dec, suffix, higher]) => {
      const a = Number(get(base).toFixed(dec));
      const b = Number(get(now).toFixed(dec));
      const d = Number((b - a).toFixed(dec));
      const cls = d === 0 ? '' : (d > 0) === higher ? ' pos' : ' neg';
      html +=
        '<tr><td>' + label + '</td><td>' + a.toFixed(dec) + suffix + '</td><td>' + b.toFixed(dec) + suffix + '</td>' +
        '<td>' + (d === 0 ? '=' : '<span class="custom-delta-badge' + cls + '">' + (d > 0 ? '+' : '') + d.toFixed(dec) + suffix + '</span>') + '</td></tr>';
    });
    [['Reforge', reforgeSummary(before.reforges), reforgeSummary(after.reforges)], [T('Set bonusu'), baseSet, nowSet]].forEach(([label, a, b]) => {
      html += '<tr><td>' + label + '</td><td>' + escHtml(a) + '</td><td>' + escHtml(b) + '</td><td>' + (a === b ? '=' : T('değişti')) + '</td></tr>';
    });
    html += '</tbody></table>';
    if (now.hard_fail_reason) html += '<p class="swap-msg neg">⚠️ ' + escHtml(T(now.hard_fail_reason)) + '</p>';
    return html;
  }

  // The ammo a weapon needs; `old`: the weapon it replaces
  function ammoText(name, old) {
    const [ammo, before] = [WEAPON_AMMO[name], WEAPON_AMMO[old]];
    if (ammo === before) return ammo ? T('Mermi: ') + ammo : '';
    if (!ammo) return old && before ? T('Mermi gerekmez (önce: ') + before + ')' : '';
    return old ? T('Mermiyi de değiştir: ') + (before || T('yok')) + ' → ' + ammo : T('Mermi: ') + ammo;
  }

  function renderSwapAdvice(swap) {
    if (!swap.advice) return T('<p class="swap-msg">Öneri hesaplanıyor…</p>');
    if (swap.advice === 'error') return T('<p class="swap-msg neg">Öneri hesaplanamadı.</p>');
    const reforges = '<strong>' + escHtml(reforgeSummary(swap.advice.reforges)) + '</strong>';
    if (!swap.advice.steps.length) return T('<p class="swap-msg">Kilitli eşyalara dokunmadan puanı artıran bir değişiklik bulunamadı. En iyi reforge: ') + reforges + '.</p>';
    let before = swap.now.result.raw_score;
    const item = (name) => '<strong>' + escHtml(name) + '</strong>';
    const rows = swap.advice.steps.map((s) => {
      const gain = Math.round((s.score - before) * 10) / 10 || 0; // no "-0.0"
      before = s.score;
      const pieces = s.key === 'armor' ? [0, 1, 2].filter((i) => s.old[i] !== s.new[i]) : [];
      const text = s.key === 'reforges' ? T('Reforge\'ları şöyle yap: ') + reforges
        : s.key === 'armor' ? T('Zırh: ') + pieces.map((i) => item(s.old[i]) + T(' çıkar, ') + item(s.new[i]) + T(' giy')).join('; ')
        : s.key === 'mount'
        ? (s.new ? item(s.new) + T(' bineğine bin') : item(s.old) + T(' bineğinden in'))
        : s.old ? item(s.old) + T(' çıkar') + (s.new ? T(', yerine ') + item(s.new) + T(' tak') : T(', slot boş kalsın')) : T('Boş slota ') + item(s.new) + T(' tak');
      const ammo = s.key === 'weapons' ? ammoText(s.new, s.old) : '';
      const offered = s.slot < 0 && s.key !== 'mount' ? '' : s.new;
      return '<li>' + text + (ammo ? ' <span class="swap-ammo">' + escHtml(ammo) + '</span>' : '') + (s.idle ? T(' (kanat, bot ve normal dash binekteyken çalışmaz)') : '') +
        ' <span class="custom-delta-badge ' + (gain < 0 ? 'neg' : 'pos') + '">' + (gain < 0 ? '' : '+') + gain.toFixed(1) + '</span>' +
        (offered ? ' <button type="button" class="swap-icon" data-swap-ban="' + escHtml(offered) + T('" title="Bende yok, önerme" aria-label="') + escHtml(offered) + T(' yasakla">🚫</button>') : '') + '</li>';
    }).join('');
    return T('<h4>💡 Buna göre sıradaki değişiklikler</h4><ol>') + rows + '</ol>' +
      T('<p class="swap-msg">Hepsiyle puan: ') + swap.now.result.raw_score.toFixed(1) + ' → ' + before.toFixed(1) + '. Reforge: ' + reforges + T('. Kilitli (🔒) eşyalara dokunmaz.</p>') +
      T('<button type="button" class="btn" data-swap-apply="1">Önerileri uygula</button>');
  }

  // Items the advice must avoid: a box to add one, and a chip per item to allow it again
  function renderBans(names) {
    return T('<div class="swap-bans"><label for="swap-ban">🚫 Yasakla</label>') +
      T('<input class="calc-select" id="swap-ban" list="swap-ban-list" data-swap-ban-input="1" autocomplete="off" spellcheck="false" placeholder="Önerilmesini istemediğin eşya" />') +
      '<datalist id="swap-ban-list">' + names.filter((n) => !state.banned.has(n)).map((n) => '<option value="' + escHtml(n) + '"></option>').join('') + '</datalist>' +
      [...state.banned].map((n) => '<button type="button" class="swap-chip" data-swap-unban="' + escHtml(n) + '" aria-label="' + escHtml(n) + T(' yasağını kaldır">') + escHtml(n) + ' ✕</button>').join('') + '</div>';
  }

  function banItem(name) {
    state.banned.add(name);
    saveSet(STORAGE_BANNED, state.banned);
    SWAP_SLOTS.forEach(({ key }) => state.swap.gear[key].forEach((n, i) => { if (n === name) state.swap.locks.delete(key + ':' + i); }));
    refreshSwap();
  }

  function renderSwapPanel() {
    const box = document.getElementById('swap-panel-body');
    if (!box) return;
    const swap = state.swap;
    if (swap.error) {
      box.innerHTML = '<p class="swap-msg neg">' + escHtml(swap.error) + T('</p><button type="button" class="btn" data-swap-retry="1">Tekrar dene</button>');
      return;
    }
    if (!swap.now) {
      box.innerHTML = T('<p class="swap-msg" role="status">Hesap motoru yükleniyor… (ilk açılışta birkaç saniye)</p>');
      return;
    }
    const focused = document.activeElement && document.activeElement.id;
    let changes = swap.gear.reforges.filter((r, i) => r && swap.gear.accessories[i]).length;
    let filled = 0;
    let html = '<div class="swap-grid"><div>';
    SWAP_SLOTS.forEach((slot) => {
      swap.gear[slot.key].forEach((name, i) => {
        const old = swap.original[slot.key][i];
        const changed = name !== old;
        if (changed) changes += 1;
        const names = swap.now.options[slot.key][i];
        const id = 'swap-' + slot.key + '-' + i;
        const count = swap.gear[slot.key].length;
        const locked = swap.locks.has(slot.key + ':' + i);
        const banned = state.banned.has(name);
        const ammo = slot.key === 'weapons' ? ammoText(name, changed ? old : '') : '';
        html +=
          '<div class="swap-row' + (changed ? ' changed' : '') + (banned ? ' banned' : '') + '">' + renderSprite(name, slot.cat, 28) +
          '<label for="' + id + '">' + (slot.labels ? slot.labels[i] : slot.label + (count > 1 ? ' ' + (i + 1) : '')) + '</label>' +
          '<div class="swap-pick"><input class="calc-select" id="' + id + '" list="' + id + '-list" data-swap-slot="' + slot.key + '" data-swap-idx="' + i + '" ' +
          'autocomplete="off" spellcheck="false" value="' + escHtml(name || slot.empty) + '" />' +
          '<datalist id="' + id + '-list">' + [...(slot.empty ? [slot.empty] : []), ...names].map((n) => '<option value="' + escHtml(n) + '"></option>').join('') + '</datalist>' +
          (slot.key === 'accessories' && name ? reforgeSelect(i, swap.gear.reforges[i], swap.now.reforges[filled++], swap.now.reforgeOptions) : '') +
          (ammo ? '<span class="swap-ammo">' + escHtml(ammo) + '</span>' : '') +
          (changed ? T('<span class="swap-old">Önce: ') + escHtml(old || slot.empty) + '</span>' : '') + '</div>' +
          '<button type="button" class="swap-icon" data-swap-lock="' + slot.key + ':' + i + '" aria-pressed="' + locked + '" title="' + (locked ? T('Kilitli: öneri buna dokunmaz') : T('Kilitle: öneri buna dokunmasın')) + '" aria-label="' + escHtml(name || slot.empty) + T(' kilidi">') + (locked ? '🔒' : '🔓') + '</button>' +
          (name ? '<button type="button" class="swap-icon" data-swap-ban="' + escHtml(name) + T('" title="Yasakla: yerine başkasını öner" aria-label="') + escHtml(name) + T(' yasakla') + '"' + (banned ? ' disabled' : '') + '>🚫</button>' : '<span></span>') + '</div>';
      });
    });
    const all = Object.values(swap.now.options).flat(2).concat(...SWAP_SLOTS.map(({ key }) => swap.gear[key].filter(Boolean)));
    html += renderBans([...new Set(all)].sort());
    html += '</div><div>' + renderSwapTable(swap.base, swap.now);
    if (changes || swap.locks.size || state.banned.size) html += '<div id="swap-advice" class="swap-advice" role="status">' + renderSwapAdvice(swap) + '</div>';
    html += changes
      ? T('<button type="button" class="btn" data-swap-reset="1">↺ Önerilen build\'e dön (') + changes + (EN ? (changes === 1 ? ' change)' : ' changes)') : ' değişiklik)') + '</button>'
      : T('<p class="swap-msg">Soldan bir eşya değiştir, kilitle (🔒) veya yasakla (🚫); fark ve öneri burada görünür.</p>');
    html += '</div></div>';
    box.innerHTML = html;
    const again = focused && document.getElementById(focused);
    if (again) again.focus();
  }

  function renderSwapCard(build) {
    return (
      '<section class="glass-card custom-scorer-card" id="swap-panel"><div class="custom-scorer-header"><div>' +
      T('<h3 class="card-title" style="margin:0;">🔄 Eşya Değiştir, Farkı Gör</h3>') +
      T('<span style="font-size:12px;color:var(--text-secondary);">Seçili build: <strong>') + escHtml(build.name) + T('</strong>. Kutuya tıklayıp eşya adının bir kısmını yaz. Yalnız bu bosstan önce alabildiklerin çıkar.</span></div>') +
      '<button type="button" class="btn" data-swap-toggle="1" aria-expanded="' + state.swapOpen + '">' + (state.swapOpen ? T('▲ Paneli Kapat') : T('▼ Eşya Değiştir')) + '</button></div>' +
      (state.swapOpen ? '<div class="custom-scorer-body" id="swap-panel-body"></div>' : '') +
      '</section>'
    );
  }

  // =========================================================================
  // MAIN BOSS DETAIL PANE
  // =========================================================================

  function renderBossDetail() {
    const container = document.getElementById('boss-detail');
    if (!container) return;

    const boss = getBossById(state.selectedBossId);
    const diff = state.difficulty;

    if (state.compactMode) {
      container.innerHTML = renderCompactBossView(boss, diff);
      return;
    }

    const sortedBuilds = getSortedBuildsForBoss(boss, diff);
    let activeEntry = sortedBuilds.find((x) => x.origIdx === state.selectedBuildIdx);
    if (!activeEntry) {
      activeEntry = sortedBuilds[0];
      state.selectedBuildIdx = activeEntry.origIdx;
    }

    const stageObj = STAGE_META.find((s) => s.key === boss.stage) || STAGE_META[0];
    const slotInfo = getSlotCountInfo(boss, diff);
    const isDefeated = state.defeated.has(boss.id);
    const bossIndex = DATA.bosses.findIndex((b) => b.id === boss.id);
    const prevBoss = bossIndex > 0 ? DATA.bosses[bossIndex - 1] : null;
    const nextBoss = bossIndex < DATA.bosses.length - 1 ? DATA.bosses[bossIndex + 1] : null;

    // 1. Hero Header
    let html = '<article class="boss-hero">';
    html += '<div class="hero-top-row">';
    html += '<div class="hero-identity">';
    html += '<div class="hero-sprite-frame">' + renderSprite(boss.name, 'boss', 68) + '</div>';
    html += '<div>';
    html +=
      '<div class="hero-badges">' +
      '<span class="pill ' + stageObj.pillClass + '">#' + boss.order + ' • ' + escHtml(stageObj.label) + '</span>' +
      '<span class="pill">' + escHtml(boss.tier) + '</span>' +
      '<span class="pill pill-accent">' + escHtml(slotInfo.text) + '</span>' +
      renderWikiLink(boss.name, null, 'Wiki') +
      '</div>';
    html += '<h2 class="hero-title">' + escHtml(boss.name) + '</h2>';
    const bossHp = boss.hpByDiff && boss.hpByDiff[diff] ? formatNumber(boss.hpByDiff[diff]) : null;
    const bossDrPct = boss.bossDr ? Math.round(boss.bossDr * 100) : 0;
    html +=
      '<div class="hero-meta-row">' +
      T('<span class="meta-chip"><strong>Biyom:</strong> ') + escHtml(boss.biome) + '</span>' +
      T('<span class="meta-chip"><strong>Çağırma:</strong> ') + renderSprite(boss.summon, 'summon', 20) + '<span>' + escHtml(boss.summon) + '</span>' + renderWikiLink(boss.summon) + '</span>' +
      (bossHp ? '<span class="meta-chip"><strong>HP (' + escHtml(DIFF_LABELS[diff]) + '):</strong> <code>' + bossHp + '</code></span>' : '') +
      T('<span class="meta-chip"><strong>Ham Hasar:</strong> <code>') + boss.rawDamageByDiff[diff] + '</code></span>' +
      '<span class="meta-chip"><strong>Boss Def:</strong> <code>' + boss.bossDefense + (bossDrPct > 0 ? ' • ' + percent(bossDrPct) + ' DR' : '') + '</code></span>' +
      '</div>';
    html += '</div></div>';

    // Actions (Prev / Next / Defeated)
    html += '<div class="hero-actions">';
    html +=
      '<button type="button" class="btn btn-defeated' + (isDefeated ? ' active' : '') + '" data-toggle-defeated="' + escHtml(boss.id) + '">' +
      (isDefeated ? T('✓ Kesildi') : T('○ Kesildi İşaretle')) +
      '</button>';
    html +=
      '<button type="button" class="btn" id="btn-prev-boss"' + (prevBoss ? '' : ' disabled') + ' data-jump-boss="' + (prevBoss ? escHtml(prevBoss.id) : '') + T('">← Önceki</button>');
    html +=
      '<button type="button" class="btn" id="btn-next-boss"' + (nextBoss ? '' : ' disabled') + ' data-jump-boss="' + (nextBoss ? escHtml(nextBoss.id) : '') + T('">Sonraki →</button>');
    html += '</div></div>';

    // Eternity Drop Highlight Card
    if (boss.eternityDrop && boss.eternityDrop.name) {
      const dMeta = DATA.meta.difficulties[diff] || DATA.meta.difficulties.eternity;
      const disabledInVanilla = !dMeta.eternityDrops;
      html += '<div class="eternity-drop-card' + (disabledInVanilla ? ' disabled-in-normal' : '') + '">';
      html += renderSprite(boss.eternityDrop.name, 'accessory', 40);
      html += '<div style="flex:1;">';
      html +=
        '<div class="drop-label">Eternity Mode Drop' +
        (disabledInVanilla ? ' (' + escHtml(DIFF_LABELS[diff]) + T(' modunda kapalı)') : '') +
        '</div>';
      html += '<div class="drop-name" style="display:flex;align-items:center;gap:8px;"><span>' + escHtml(boss.eternityDrop.name) + '</span>' + renderWikiLink(boss.eternityDrop.name) + '</div>';
      html += '<div class="drop-effect">' + formatRichText(boss.eternityDrop.effect) + '</div>';
      html += '</div></div>';
    }
    html += '</article>';

    // 2. Tactics and the easiest build
    html += renderTactics(boss, diff, activeEntry.build.classKey);

    // 2b. Strengths vs Weaknesses
    html += '<div class="analysis-grid">';
    html += '<section class="glass-card card-threats">';
    html += T('<h3 class="card-title">⚔️ Güçlü Yönler (Tehditler)</h3>');
    html += '<ul class="sw-list">';
    (boss.strengths || []).forEach((s) => {
      html += '<li>' + formatRichText(s) + '</li>';
    });
    html += '</ul></section>';

    html += '<section class="glass-card card-weaknesses">';
    html += T('<h3 class="card-title">🎯 Zayıflıklar (Karşı Oyun)</h3>');
    html += '<ul class="sw-list">';
    (boss.weaknesses || []).forEach((w) => {
      html += '<li>' + formatRichText(w) + '</li>';
    });
    html += '</ul></section>';
    html += '</div>';

    // 3. 7-Axis Weight Bars
    const axisKeys7 = ['burst', 'pierce', 'homing', 'mobility', 'def_dr', 'sustain', 'debuff'];
    html += '<section class="glass-card">';
    html += T('<h3 class="card-title">📊 Boss Profili</h3>');
    html += T('<p style="margin-top:0;font-size:12px;color:var(--text-secondary);">Bossun neyi öne çıkardığını anlatır. Puan ağırlığı değildir; yalnız Mobility değeri, silahın ne kadar süre isabet ettiği tahminine girer.</p>');
    html += '<div class="weights-grid">';
    axisKeys7.forEach((k) => {
      const val = boss.weights[k] || 0;
      const pct = Math.min(100, Math.round((val / 10) * 100));
      html +=
        '<div class="weight-row">' +
        '<div class="weight-head"><span class="weight-label">' + escHtml(DATA.meta.axisLabels[k] || k) + '</span><span class="weight-val">' + val + ' / 10</span></div>' +
        '<div class="bar-track"><div class="bar-fill" style="width:' + pct + '%;background:' + getBarColor(val, 10) + ';"></div></div>' +
        '</div>';
    });
    html += '</div></section>';

    // 4. Puanlama Tablosu (5 Sınıf Karşılaştırması)
    html += '<section class="glass-card">';
    html +=
      T('<h3 class="card-title">🏆 Puanlama Tablosu — 5 Sınıf Karşılaştırması (') + escHtml(DIFF_LABELS[diff]) + ')' +
      (state.selectedClass !== 'all' ? ' ' + renderClassBadge(state.selectedClass, CLASS_META[state.selectedClass].label) : '') +
      '</h3>';
    const closeKeys = getCloseOptions(boss, diff);
    html += '<div class="candidates-grid">';
    sortedBuilds.forEach((entry, rankIdx) => {
      const b = entry.build;
      const sc = entry.scoreObj;
      const isWinner = rankIdx === 0;
      const isSelected = entry.origIdx === state.selectedBuildIdx;
      const isClassFocused = state.selectedClass !== 'all' && b.classKey === state.selectedClass;
      const extraCls = sc.hardFail ? ' hard-fail-card' : sc.isImmortal ? ' immortal-card' : '';
      html +=
        '<button type="button" class="candidate-card' + (isSelected ? ' selected' : '') + (isClassFocused ? ' class-focused' : '') + extraCls + '" data-select-build="' + entry.origIdx + '" data-class-key="' + escHtml(b.classKey || '') + '">' +
        '<div class="candidate-top">' +
        (closeKeys.length && (isWinner || closeKeys.includes(b.classKey))
          ? T('<span class="winner-badge" title="Puan farkı, silah başına isabet tahmininin hata payı (±%25) içinde">≈ YAKIN SEÇENEK</span>')
          : isWinner ? T('<span class="winner-badge">👑 #1 EN İYİ</span>') : '<span class="rank-badge">#' + (rankIdx + 1) + '</span>') +
        renderClassBadge(b.classKey, b.classLabel) +
        '</div>' +
        '<div class="candidate-name">' + escHtml(b.name) + '</div>' +
        '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' +
        renderV2RegimeBadge(sc) +
        '</div>' +
        '<div class="candidate-score-row">' +
        '<span class="candidate-score">' + sc.total.toFixed(1) + '<small> / 100</small></span>' +
        '<span class="pill pill-accent">' + escHtml(sc.reforge || b.reforge[diff]) + '</span>' +
        '</div>' +
        T('<div class="candidate-ease" title="Bu build ile bu bossa karşı oynama rahatlığı. Kurala dayalı tahmindir, puanı etkilemez.">🌿 Kolaylık <strong>') + b.ease[diff].score.toFixed(1) + '/5</strong><small>' + escHtml([b.ease[diff].reach].concat(b.ease[diff].why).join(' · ')) + '</small></div>' +
        '<div class="candidate-mini-stats">' +
        T('<span class="mini-stat">Hasar: ') + sc.dmgTaken + (sc.dmgTakenMaxRoll ? ' (' + sc.dmgTakenMaxRoll + ')' : '') + '</span>' +
        '<span class="mini-stat">TTK: ' + (sc.ttkSec ? sc.ttkSec.toFixed(0) + 's' : '-') + '</span>' +
        '</div>' +
        '</button>';
    });
    html += '</div></section>';

    // 5. Görsel Build Loadout Grid (Inspector)
    const selBuild = activeEntry.build;
    const selScore = activeEntry.scoreObj;
    const breakdown = (selBuild.itemBreakdown && selBuild.itemBreakdown[diff]) || [];

    const weaponItems = breakdown.filter((x) => x.slot === 'weapon');
    const supportItems = breakdown.filter((x) => x.slot === 'support');
    const armorItems = breakdown.filter((x) => x.slot === 'armor');
    const accItems = breakdown.filter((x) => x.slot === 'accessory');
    const mountItem = breakdown.find((x) => x.slot === 'mount');
    const mount = selBuild.mount;

    const activeAccList = selBuild.accessories;
    const activeSupportList = Array.isArray(selBuild.supportWeapons) ? selBuild.supportWeapons : [];
    const activeArmorPieces = selBuild.armor.split(' + ');

    const sumPts = (arr) => arr.reduce((acc, it) => acc + (Number(it.points) || 0), 0);
    const wSum = sumPts(weaponItems);
    const supSum = sumPts(supportItems);
    const aSum = sumPts(armorItems);
    const accSum = sumPts(accItems);
    const totalSum = wSum + supSum + aSum + accSum;

    const renderBreakdownCard = (item, fallbackCat, spriteSize) => {
      const cat = (SPRITES[item.name] && SPRITES[item.name].category) || fallbackCat;
      const roleCls =
        item.role === 'Kritik'
          ? 'role-badge-kritik'
          : item.role === 'Çekirdek'
          ? 'role-badge-cekirdek'
          : 'role-badge-destek';
      const pctWidth = Math.min(100, Math.max(4, Math.round((item.pct || 0) * 2.5)));

      let card = '<div class="item-card-rich" data-role="' + escHtml(item.role || 'Destek') + '">';
      card += '<div class="item-card-top">';
      card += renderSprite(item.name, cat, spriteSize || 32);
      card += '<div class="item-card-info">';
      card += '<div class="item-card-title-row">';
      card += '<span class="item-slot-name">' + escHtml(item.name) + '</span>';
      card += '<span class="item-points-badge">+' + Number(item.points).toFixed(1) + T(' puan</span>');
      card += '<span class="role-badge ' + roleCls + '">' + escHtml(T(item.role || 'Destek')) + '</span>';
      card += '</div>';
      if (Array.isArray(item.topAxes) && item.topAxes.length > 0) {
        card += '<div class="item-axes-tags" style="margin-top:3px;">';
        item.topAxes.forEach((ax) => {
          card += '<span class="axis-tag-mini">' + escHtml(ax) + '</span>';
        });
        card += '</div>';
      }
      card += '</div>';
      card += renderWikiLink(item.name);
      card += '</div>';

      // Ammo chip for weapon cards that use special ammo
      if (item.ammo) {
        const ammoCat = (SPRITES[item.ammo] && SPRITES[item.ammo].category) || 'weapon';
        card +=
          '<div class="ammo-pill">' +
          T('<span class="ammo-pill-label">Cephane:</span>') +
          renderSprite(item.ammo, ammoCat, 20) +
          '<span>' + escHtml(item.ammo) + '</span>' +
          renderWikiLink(item.ammo) +
          '</div>';
      }

      // Percentage contribution bar
      card +=
        '<div class="item-pct-row">' +
        '<div class="item-pct-track"><div class="item-pct-fill" style="width:' + pctWidth + '%;"></div></div>' +
        '<span class="item-pct-label">' + percent(item.pct || 0) + '</span>' +
        '</div>';

      // Reason
      if (item.reason) {
        card += '<div class="item-reason">' + formatRichText(item.reason) + '</div>';
      }

      // Expandable Alternatives
      if (Array.isArray(item.alternatives) && item.alternatives.length > 0) {
        card += '<details class="alt-details">';
        card += T('<summary><span class="alt-caret">▶</span><span>Alternatifler (') + item.alternatives.length + ')</span></summary>';
        card += '<div class="alt-list">';
        item.alternatives.forEach((alt) => {
          const altCat = (SPRITES[alt.name] && SPRITES[alt.name].category) || fallbackCat;
          const dVal = Number(alt.delta) || 0;
          const dText = (dVal >= 0 ? '+' : '') + dVal.toFixed(1) + T(' puan');
          card +=
            '<div class="alt-row">' +
            renderSprite(alt.name, altCat, 24) +
            '<div class="alt-row-body">' +
            '<div class="alt-row-head">' +
            '<span class="alt-name">' + escHtml(alt.name) + '</span>' +
            (WEAPON_AMMO[alt.name] ? T('<span class="swap-ammo">Mermi: ') + escHtml(WEAPON_AMMO[alt.name]) + '</span>' : '') +
            '<span class="alt-delta' + (dVal >= 0 ? ' pos' : '') + '">' + dText + '</span>' +
            renderWikiLink(alt.name) +
            '</div>' +
            (alt.note ? '<div class="alt-note">' + formatRichText(alt.note) + '</div>' : '') +
            '</div></div>';
        });
        card += '</div></details>';
      }

      card += '</div>';
      return card;
    };

    html += '<section class="glass-card">';
    html +=
      '<div class="loadout-header">' +
      '<div>' +
      T('<h3 class="card-title" style="margin:0;">🛡️ Görsel Build Loadout &amp; Eşya Puan Kırılımı — ') + escHtml(selBuild.name) + ' ' + renderClassBadge(selBuild.classKey, selBuild.classLabel) + ' ' + renderV2RegimeBadge(selScore) + '</h3>' +
      T('<span style="font-size:12px;color:var(--text-secondary);">Seçili sınıf: <strong>') + escHtml(selBuild.classLabel || selBuild.archetype) + T('</strong> • Puan: <strong>') + selScore.total.toFixed(1) + '/100</strong> (' + escHtml(DIFF_LABELS[diff]) + ')</span>' +
      '</div>' +
      T('<span class="pill pill-accent">Oto-Reforge: ') + escHtml(selScore.reforge || selBuild.reforge[diff]) + '</span>' +
      '</div>';

    // v2 Fizik Telemetri Şeridi
    const stripCls = selScore.isImmortal ? ' immortal' : selScore.hardFail ? ' hard-fail' : '';
    const maxRollVal = selScore.dmgTakenMaxRoll != null ? selScore.dmgTakenMaxRoll : selScore.dmgTaken;
    const iframeVal = selScore.iframeSec != null ? Number(selScore.iframeSec).toFixed(2) : '0.67';
    const regenVal = selScore.netSustainHps != null ? Number(selScore.netSustainHps).toFixed(1) : '0.0';
    const inDpsVal = selScore.incomingDps != null ? Number(selScore.incomingDps).toFixed(1) : '0.0';
    const ttkVal = selScore.ttkSec != null ? Number(selScore.ttkSec).toFixed(1) : '—';
    const limitTxt = selScore.timeLimitSec ? ' / ' + selScore.timeLimitSec + 's' : T(' / Limitsiz');
    const marginVal =
      selScore.ttkSec && selScore.ttkSec > 0 && selScore.ttdSec != null
        ? (selScore.ttdSec >= 900 ? '∞' : (selScore.ttdSec / selScore.ttkSec).toFixed(2) + 'x')
        : '—';
    const refDeltaTxt =
      selScore.reforgeDelta && Number(selScore.reforgeDelta) > 0
        ? ' (+' + Number(selScore.reforgeDelta).toFixed(1) + ')'
        : '';

    html += '<div class="v2-telemetry-strip' + stripCls + '" id="v2-telemetry-strip">';
    html += '<div class="v2-telemetry-row">';
    html += renderV2RegimeBadge(selScore);
    if (selScore.effectiveDps != null) {
      html += T('<span class="v2-metric-chip">Efektif DPS: <strong style="color:var(--amber);">') + formatNumber(Math.round(selScore.effectiveDps)) + '</strong></span>';
    }
    html += T('<span class="v2-metric-chip">Hasar: <strong>') + selScore.dmgTaken + ' (1.15x: ' + maxRollVal + ')</strong></span>';
    html += '<span class="v2-metric-chip">i-frame: <strong>' + iframeVal + 's</strong></span>';
    html += '<span class="v2-metric-chip">Net Regen: <strong style="color:var(--emerald);">+' + regenVal + ' HP/s</strong></span>';
    html += T('<span class="v2-metric-chip">Gelen DPS: <strong>') + inDpsVal + '</strong></span>';
    html += '<span class="v2-metric-chip">TTK: <strong>' + ttkVal + 's' + limitTxt + '</strong></span>';
    html += '<span class="v2-metric-chip">TTD/TTK: <strong>' + marginVal + '</strong></span>';
    html += T('<span class="v2-metric-chip" title="Zorluğa göre hedeflenen dövüş süresi boyunca hayatta kalma olasılığı (tahmin)">Dayanma: <strong>') + percent(Math.round(selScore.pWin * 100)) + '</strong></span>';
    html += T('<span class="v2-metric-chip" title="Puanın üç parçası">Puan: <strong>Hız ') + selScore.parts.speed.toFixed(1) + T('/45 + Dayanma ') + selScore.parts.survival.toFixed(1) + T('/45 + Bağışıklık ') + selScore.parts.immunity.toFixed(1) + '/10</strong></span>';
    html += T('<span class="v2-metric-chip">Oto-Reforge: <strong style="color:var(--gold);">') + escHtml(selScore.reforge || selBuild.reforge[diff]) + refDeltaTxt + '</strong></span>';
    html += '</div>';
    if (selScore.hardFail && selScore.hardFailReason) {
      html += T('<div class="v2-fail-reason">⛔ <strong>Hard Gate Sebebi:</strong> ') + formatRichText(selScore.hardFailReason) + '</div>';
    }
    html += '</div>';

    // Score Distribution Summary Bar (Weapons + Passive Support + Armor + Accessories = Total)
    if (breakdown.length > 0) {
      const denom = totalSum > 0 ? totalSum : 100;
      const wPct = (wSum / denom) * 100;
      const supPct = (supSum / denom) * 100;
      const aPct = (aSum / denom) * 100;
      const accPct = (accSum / denom) * 100;
      html += '<div class="score-summary-bar" id="loadout-score-summary">';
      html += '<div class="score-summary-text">';
      html += T('<strong style="color:var(--text-primary);">Puan Dağılımı Özeti:</strong>');
      html += '<div class="score-summary-parts">';
      html += T('<span class="sum-part sum-part-weapon">Silahlar ') + wSum.toFixed(1) + '</span>';
      html += '<span>+</span>';
      html += T('<span class="sum-part sum-part-support">Pasif Destek ') + supSum.toFixed(1) + '</span>';
      html += '<span>+</span>';
      html += T('<span class="sum-part sum-part-armor">Zırh ') + aSum.toFixed(1) + '</span>';
      html += '<span>+</span>';
      html += T('<span class="sum-part sum-part-acc">Aksesuarlar ') + accSum.toFixed(1) + '</span>';
      if (mountItem) html += T('<span>+</span><span class="sum-part">Binek ') + mountItem.points.toFixed(1) + '</span>';
      html += '<span>=</span>';
      html += T('<span class="sum-part sum-part-total">Toplam ') + totalSum.toFixed(1) + ' / 100</span>';
      html += '</div></div>';
      html +=
        T('<div class="stacked-bar" aria-label="Kategori puan dağılımı">') +
        '<div class="stacked-seg-weapon" style="width:' + wPct.toFixed(1) + T('%" title="Silahlar: ') + wSum.toFixed(1) + '"></div>' +
        '<div class="stacked-seg-support" style="width:' + supPct.toFixed(1) + T('%" title="Pasif Destek: ') + supSum.toFixed(1) + '"></div>' +
        '<div class="stacked-seg-armor" style="width:' + aPct.toFixed(1) + T('%" title="Zırh: ') + aSum.toFixed(1) + '"></div>' +
        '<div class="stacked-seg-acc" style="width:' + accPct.toFixed(1) + T('%" title="Aksesuarlar: ') + accSum.toFixed(1) + '"></div>' +
        '</div>';
      html += '</div>';
    }

    html += '<div class="loadout-grid">';

    // Ana Silah (1 Aktif) veya Ana Silahlar (Aktif Rotasyon)
    html += '<div class="loadout-section full-span" id="loadout-weapons-section">';
    html +=
      '<h4 class="loadout-sec-title"><span style="display:inline-flex;align-items:center;gap:8px;">' +
      (selBuild.isRotationBuild
        ? T('Ana Silahlar (🔄 Aktif Rotasyon)<span class="rotation-badge">🔄 Çoklu Sınıf Rotasyonu</span>')
        : T('Ana Silah (1 Aktif)')) +
      '</span><span style="color:#fdba74;">+' + wSum.toFixed(1) + T(' puan</span></h4>');
    html += '<div class="item-cards-list">';
    if (weaponItems.length > 0) {
      weaponItems.forEach((item) => {
        html += renderBreakdownCard(item, 'weapon', 32);
      });
    } else {
      selBuild.weapons.slice(0, selBuild.isRotationBuild ? undefined : 1).forEach((w) => {
        const cat = (SPRITES[w] && SPRITES[w].category) || 'weapon';
        html +=
          '<div class="item-slot" title="' + escHtml(w) + '">' +
          renderSprite(w, cat, 32) +
          '<div><span class="item-slot-name">' + escHtml(w) + '</span><span class="item-slot-cat">' + escHtml(CAT_LABELS[cat] || T('Silah')) + '</span></div>' +
          renderWikiLink(w) +
          '</div>';
      });
    }
    html += '</div>';
    if (selBuild.isRotationBuild && selBuild.rotationNote) {
      html += '<div class="rotation-note-banner">🔄 ' + formatRichText(selBuild.rotationNote) + '</div>';
    } else if (selBuild.weaponsText) {
      html += '<div class="loadout-note-text">' + formatRichText(selBuild.weaponsText) + '</div>';
    }
    html += '</div>';

    // Bedava Pasif Destek & Weapon Mix (Minion / Sentry / Debuff)
    if (supportItems.length > 0 || activeSupportList.length > 0) {
      html += '<div class="loadout-section full-span support-section-card" id="loadout-support-section">';
      html +=
        T('<h4 class="loadout-sec-title"><span>👻 Bedava Pasif Destek &amp; Weapon Mix (Minion / Sentry / Debuff)</span>') +
        '<span style="color:#6ee7b7;">+' + supSum.toFixed(1) + T(' puan</span></h4>');
      html += '<div class="item-cards-list">';
      if (supportItems.length > 0) {
        supportItems.forEach((item) => {
          html += renderBreakdownCard(item, 'weapon', 32);
        });
      } else {
        activeSupportList.forEach((sw) => {
          const cat = (SPRITES[sw] && SPRITES[sw].category) || 'weapon';
          html +=
            '<div class="item-slot" title="' + escHtml(sw) + '">' +
            renderSprite(sw, cat, 32) +
            '<div><span class="item-slot-name">' + escHtml(sw) + T('</span><span class="item-slot-cat">Pasif Destek</span></div>') +
            renderWikiLink(sw) +
            '</div>';
        });
      }
      html += '</div></div>';
    }

    // Zırh (Karma Zırh Mix veya Tam Set)
    html += '<div class="loadout-section full-span" id="loadout-armor-section">';
    html +=
      '<h4 class="loadout-sec-title"><span style="display:inline-flex;align-items:center;gap:8px;">' + (selBuild.armor.split(' + ').length > 1 ? T('Zırh Parçaları') : T('Zırh Seti')) + '</span><span style="color:#7dd3fc;">+' + aSum.toFixed(1) + T(' puan</span></h4>');
    html += '<div class="item-cards-list">';
    if (armorItems.length > 0) {
      armorItems.forEach((item) => {
        html += renderBreakdownCard(item, 'armor', 36);
      });
    } else {
      activeArmorPieces.forEach((ar) => {
        html +=
          '<div class="item-slot" title="' + escHtml(ar) + '">' +
          renderSprite(ar, 'armor', 36) +
          '<div><span class="item-slot-name">' + escHtml(ar) + T('</span><span class="item-slot-cat">Zırh</span></div>') +
          renderWikiLink(ar) +
          '</div>';
      });
    }
    html += '</div>';
    html += '<div class="loadout-note-text" style="color:#bae6fd;">🛡️ ' + formatRichText(selBuild.armorNote) + '</div>';
    html += '</div>';

    // Aksesuarlar & Enchantment'lar (Aktif zorluğa göre TAM slot sayısı!)
    const shownAccCount = accItems.length || activeAccList.length;
    html += '<div class="loadout-section full-span" id="loadout-accessories-section">';
    html +=
      T('<h4 class="loadout-sec-title"><span>Aksesuarlar (') + shownAccCount + ' / ' + slotInfo.slots + T(' Slot — ') + escHtml(DIFF_LABELS[diff]) + ')</span>' +
      '<span style="color:#d8b4fe;">+' + accSum.toFixed(1) + T(' puan</span></h4>');
    html += '<div class="item-cards-list">';
    if (accItems.length > 0) {
      accItems.forEach((item) => {
        html += renderBreakdownCard(item, 'accessory', 32);
      });
    } else {
      activeAccList.forEach((acc) => {
        const cat = (SPRITES[acc] && SPRITES[acc].category) || 'accessory';
        html +=
          '<div class="item-slot" title="' + escHtml(acc) + '">' +
          renderSprite(acc, cat, 32) +
          '<div><span class="item-slot-name">' + escHtml(acc) + '</span><span class="item-slot-cat">' + escHtml(CAT_LABELS[cat] || T('Aksesuar')) + '</span></div>' +
          renderWikiLink(acc) +
          '</div>';
      });
    }
    html += '</div>';
    html += '</div>';

    // Binek
    if (mount) {
      html += '<div class="loadout-section full-span" id="loadout-mount-section">';
      html += T('<h4 class="loadout-sec-title"><span>Binek (aksesuar slotu harcamaz)</span></h4>');
      html += '<div class="item-cards-list">';
      if (mountItem) {
        html += renderBreakdownCard(mountItem, 'mount', 32);
      } else {
        html +=
          '<div class="item-slot" title="' + escHtml(mount.name) + '">' +
          renderSprite(mount.name, 'mount', 32) +
          '<div><span class="item-slot-name">' + escHtml(mount.name) + '</span><span class="item-slot-cat">' + escHtml(mount.note) + '</span></div>' +
          renderWikiLink(mount.name) +
          '</div>';
      }
      html += '</div><div class="loadout-note-text">' + formatRichText(mountVerdict(mount)) + '</div></div>';
    }

    // Reforge & Build Stats
    html += '<div class="loadout-section">';
    html += T('<h4 class="loadout-sec-title"><span>Reforge &amp; Savaş İstatistikleri</span></h4>');
    html += '<div class="stats-strip">';
    html += '<span class="stat-pill">Reforge: <strong>' + escHtml(selScore.reforge || selBuild.reforge[diff]) + '</strong></span>';
    html += '<span class="stat-pill">HP: <strong>' + selBuild.stats.hp + '</strong></span>';
    html += '<span class="stat-pill">Def: <strong>' + selBuild.stats.defense + '</strong></span>';
    html += '<span class="stat-pill">DR: <strong>' + toDrPercent(selBuild.stats.dr) + '%</strong></span>';
    html += T('<span class="stat-pill">Alınan Hasar: <strong>') + selScore.dmgTaken + '</strong></span>';
    html += '<span class="stat-pill">HTD: <strong>' + selScore.hitsToDie.toFixed(1) + '</strong></span>';
    if (selBuild.stats.grazeMult && selBuild.stats.grazeMult > 1) {
      html += '<span class="stat-pill">Graze: <strong>' + selBuild.stats.grazeMult.toFixed(2) + 'x</strong></span>';
    }
    if (selBuild.stats.hasRevive) {
      html += T('<span class="stat-pill">Dirilme: <strong>Var</strong></span>');
    }
    html += '</div>';
    if (selScore.note) {
      html += '<div class="loadout-note-text">' + formatRichText(selScore.note) + '</div>';
    }
    html += '</div>';

    // Buff & Arena
    html += '<div class="loadout-section">';
    html += T('<h4 class="loadout-sec-title"><span>Buff &amp; Arena Hazırlığı</span></h4>');
    html += '<div class="buff-chips">';
    (selBuild.buffs || []).forEach((bf) => {
      html += '<span class="buff-chip">' + escHtml(bf) + '</span>';
    });
    html += '</div></div>';

    html += '</div>'; // end loadout-grid

    // 7-Axis Score Breakdown
    const axisKeys = ['burst', 'pierce', 'homing', 'mobility', 'def_dr', 'sustain', 'debuff'];
    html += '<div class="axes-breakdown">';
    html += T('<h4 class="loadout-sec-title"><span>7 Eksen (0–10, bilgi; puana girmez)</span></h4>');
    html += '<div class="weights-grid">';
    axisKeys.forEach((k) => {
      const val = (selScore.axes && selScore.axes[k]) || 0;
      const pct = Math.min(100, Math.round((val / 10) * 100));
      html +=
        '<div class="weight-row">' +
        '<div class="weight-head"><span class="weight-label">' + escHtml(DATA.meta.axisLabels[k] || k) + '</span><span class="weight-val">' + val.toFixed(1) + '</span></div>' +
        '<div class="bar-track"><div class="bar-fill" style="width:' + pct + '%;background:' + getBarColor(val, 10) + ';"></div></div>' +
        '</div>';
    });
    html += '</div></div>';

    html += '</section>';

    html += renderSwapCard(selBuild);

    // 6. Hızlı Hazırlık / İtem Kasma İpucu (farmTip)
    if (boss.farmTip) {
      html += '<section class="glass-card farm-tip-box" id="boss-farm-tip">';
      html += T('<h3 class="card-title">⛏️ Hızlı Hazırlık / İtem Kasma İpucu</h3>');
      html += '<p class="diff-note-body">' + formatRichText(boss.farmTip) + '</p>';
      html += '</section>';
    }

    // 6b. What to do after the kill
    html += renderAfter(boss, diff);

    // 7. Custom Build Scorer Panel
    html += renderCustomScorerPanel(boss, diff, sortedBuilds[0]);

    // 8. Zorluk Notları (4 Zorluk Modu)
    const otherDiffs = ALL_DIFFS.filter((d) => d !== diff);
    html += '<section class="glass-card diff-notes-box">';
    html += T('<h3 class="card-title">⚡ Zorluk Notları — ') + escHtml(DIFF_LABELS[diff]) + '</h3>';
    html += '<p class="diff-note-body">' + formatRichText((boss.difficultyNotes && boss.difficultyNotes[diff]) || '') + '</p>';
    html += '<div class="diff-notes-others">';
    otherDiffs.forEach((od) => {
      html +=
        '<div class="other-note">' +
        '<strong>' + escHtml(DIFF_LABELS[od]) + '</strong>' +
        '<span>' + formatRichText((boss.difficultyNotes && boss.difficultyNotes[od]) || '') + '</span>' +
        '</div>';
    });
    html += '</div></section>';

    container.innerHTML = html;
    if (state.swapOpen) refreshSwap();
  }

  // =========================================================================
  // GLOBAL SEARCH DROPDOWN (BOSSES + ITEMS)
  // =========================================================================

  function renderSearchDropdown() {
    const dropdown = document.getElementById('search-dropdown');
    const clearBtn = document.getElementById('search-clear');
    if (!dropdown) return;

    const q = state.searchQuery.trim().toLowerCase();
    if (clearBtn) clearBtn.hidden = !q;

    if (!q) {
      dropdown.hidden = true;
      dropdown.innerHTML = '';
      return;
    }

    const bossMatches = DATA.bosses.filter(
      (b) => b.name.toLowerCase().includes(q) || b.biome.toLowerCase().includes(q)
    );

    const itemMatches = [];
    const seen = new Set();

    DATA.bosses.forEach((boss) => {
      if (boss.eternityDrop && boss.eternityDrop.name.toLowerCase().includes(q)) {
        const key = 'drop|' + boss.id + '|' + boss.eternityDrop.name;
        if (!seen.has(key)) {
          seen.add(key);
          itemMatches.push({
            item: boss.eternityDrop.name,
            cat: 'accessory',
            bossId: boss.id,
            bossName: boss.name,
            buildIdx: 0,
            context: 'Eternity Drop • ' + boss.name
          });
        }
      }

      boss.builds.forEach((bld, bIdx) => {
        const checkItem = (name, defaultCat) => {
          if (!name || !name.toLowerCase().includes(q)) return;
          const key = boss.id + '|' + bIdx + '|' + name;
          if (seen.has(key)) return;
          seen.add(key);
          itemMatches.push({
            item: name,
            cat: (SPRITES[name] && SPRITES[name].category) || defaultCat,
            bossId: boss.id,
            bossName: boss.name,
            buildIdx: bIdx,
            context: boss.name + ' (' + bld.name + ')'
          });
        };

        bld.weapons.forEach((w) => checkItem(w, 'weapon'));
        (bld.supportWeapons || []).forEach((s) => checkItem(s, 'weapon'));
        bld.armor.split(' + ').forEach((a) => checkItem(a, 'armor'));
        const mountForSearch = bld.mount;
        if (mountForSearch) checkItem(mountForSearch.name, 'mount');
        const accsForSearch = bld.accessories;
        accsForSearch.forEach((a) => checkItem(a, 'accessory'));
      });
    });

    let html = '';
    if (bossMatches.length > 0) {
      html += T('<div class="search-group-label">Bosslar (') + bossMatches.length + ')</div>';
      bossMatches.slice(0, 8).forEach((b) => {
        html +=
          '<button type="button" class="search-item" data-search-boss="' + escHtml(b.id) + '">' +
          renderSprite(b.name, 'boss', 24) +
          '<span><strong>#' + b.order + ' ' + escHtml(b.name) + '</strong></span>' +
          '<span class="search-item-meta">' + escHtml(b.tier) + '</span>' +
          '</button>';
      });
    }

    if (itemMatches.length > 0) {
      html += T('<div class="search-group-label">Eşya &amp; Build Eşleşmeleri (') + itemMatches.length + ')</div>';
      itemMatches.slice(0, 12).forEach((m) => {
        html +=
          '<button type="button" class="search-item" data-search-boss="' + escHtml(m.bossId) + '" data-search-build="' + m.buildIdx + '">' +
          renderSprite(m.item, m.cat, 24) +
          '<span>' + escHtml(m.item) + '</span>' +
          '<span class="search-item-meta">' + escHtml(m.context) + '</span>' +
          '</button>';
      });
    }

    if (!html) {
      html = T('<div class="search-empty">Eşleşen boss veya eşya bulunamadı.</div>');
    }

    dropdown.innerHTML = html;
    dropdown.hidden = false;
  }

  // =========================================================================
  // TAB 2: SİSTEMLER & FORMÜLLER
  // =========================================================================

  function renderVanillaTab() {
    const container = document.getElementById('vanilla-content');
    const v = DATA.mechanics && DATA.mechanics.vanillaDiff;
    if (!container || !v) return;
    container.innerHTML = Object.keys(v.tiers).map((tier) => (
      '<article class="glass-card mech-full"><h3 class="card-title">' + escHtml(v.tiers[tier]) + '</h3><div class="mech-list">' +
      v.rows.filter((r) => r.tier === Number(tier)).map((r) => (
        '<div class="mech-item">' +
        '<div class="mech-item-title">' + r.n + '. ' + escHtml(r.title) + '</div>' +
        '<div class="vd-meta">' + escHtml(r.scope) + (r.silent ? T(' · 🔇 kolay kaçar') : '') + '</div>' +
        '<div class="vd-old"><strong>Vanilla:</strong> ' + formatRichText(r.vanilla) + '</div>' +
        T('<div><strong>Burada:</strong> ') + formatRichText(r.here) + '</div>' +
        T('<div class="vd-do"><strong>Yap:</strong> ') + formatRichText(r.do) + '</div>' +
        '</div>'
      )).join('') + '</div></article>'
    )).join('');
  }

  function renderMechanicsTab() {
    const container = document.getElementById('mechanics-content');
    if (!container || !DATA.mechanics) return;

    const m = DATA.mechanics;
    let html = '';

    const perm = m.permanent;
    html += T('<article class="glass-card mech-full" id="permanent-card"><h3 class="card-title">Kalıcı Güçlendirmeler: Basmalı mı?</h3>');
    html += T('<p style="margin-top:0;color:var(--text-secondary);">Bir kez kullanılır, etkisi karakterinde (bazıları dünyada) kalır. Fargo eşyalarının dash gibi etkilerini toggle menüsünden kapatabilirsin.</p>');
    Object.keys(perm.verdicts).forEach((key) => {
      html += '<h4>' + escHtml(perm.verdicts[key]) + '</h4><div class="mech-list">';
      perm.rows.filter((r) => r.verdict === key).forEach((r) => {
        html += '<div class="mech-item"><div class="mech-item-title">' + escHtml(r.name) + '</div>' +
          '<div class="vd-meta">' + escHtml(r.scope) + ' · ' + formatRichText(r.when) + '</div>' +
          '<div>' + formatRichText(r.effect) + '</div>' +
          '<div class="vd-do">' + formatRichText(r.do) + '</div></div>';
      });
      html += '</div>';
    });
    html += '</article>';

    // 0. Engine card
    html += '<article class="glass-card mech-full" id="v2-engine-card" style="border-top:3px solid var(--sky);">';
    html += T('<h3 class="card-title">⚡ v7 Puanlama Motoru</h3>');
    html += T('<p style="margin-top:0;color:var(--text-secondary);">Tüm <strong>700 değerlendirme</strong> (35 Boss × 5 Sınıf × 4 Zorluk: <code>Classic</code>, <code>Expert</code>, <code>Eternity</code>, <code>Masochist</code>) doğrudan kuşanılan silah, zırh ve aksesuarların statlarından hesaplanır. <strong>Fargo eşya ve bossları</strong> modun 2.0 kaynak kodundan alındı. <strong>Tahmin olanlar:</strong> silahın kullanım başına isabet sayısı ve "ek DPS" değerleri. Bu yüzden isabet tahmini ±%25 oynayınca birincinin değiştiği yerde tek kazanan yerine <strong>≈ yakın seçenekler</strong> gösterilir. Vanilla silah/zırh/boss değerleri bu sürümde yeniden doğrulanmadı.</p>');
    html += '<div class="mech-list">';
    html += T('<div class="mech-item"><div class="mech-item-title">Puan = Öldürme Hızı (45) + Dayanma (45) + Debuff Bağışıklığı (10)</div><div>Hız, bossu hedef sürede öldürünce 22.5 puandır; hedef süre zorluğun boss canına göre uzar. Dayanma, hedef süre boyunca hayatta kalma olasılığıdır ve DPS\'ten bağımsızdır. Süre sınırı olan bosslarda sınıra yaklaşmak puanı düşürür; sınırı aşan build en fazla 35 alır. 45/45/10 dağılımı ve oyuncu beceri farkı <strong>tahmindir</strong>. Silahlar, zırh ve aksesuarlar her zorluk için ayrı seçilir.</div></div>');
    html += T('<div class="mech-item"><div class="mech-item-title">1. Gerçek Stat Tabanlı Dinamik DPS &amp; EHP (WEAPON_DB / ARMOR_DB / ACCESSORY_DB)</div><div>Tüm silahlar taban hasar, <code>useTime</code>, cephane ve 2.0 nerf\'leriyle (<code>Zenith</code> hit CD, <code>Star Cannon</code> -%40, <code>Daedalus</code> -%30 hız, <code>Phantasm</code>/<code>Nebula</code> -%20, <code>Betsy\'s Curse</code> -25 Def; <code>Demon Scythe</code>/<code>Snowman Cannon</code> nerfsiz!) hesaplanır. Zırh/aksesuar çıkarıldığında puan deterministik düşer.</div></div>');
    html += T('<div class="mech-item"><div class="mech-item-title">2. Fargo 2.0 Azalan Verimli DR Eğrisi &amp; Yeni Reforge\'lar</div><div>Eski %75 sert tavan kaldırıldı: Eternity/Masochist\'te %15 üstü DR <code>1 - 0.85^(dr/0.15)</code> eğrisine girer (örn. %75 ham DR → %55.63 efektif DR). Pre-HM <code>Warding</code> <strong>+2 Def</strong> (HM +3, Post-ML +4 Def), <code>Armored</code> <strong>+%3 DR</strong>, <code>Violent</code> <strong>+%2 evrensel Attack Speed</strong> verir.</div></div>');
    html += T('<div class="mech-item"><div class="mech-item-title">3. 2.0 Enchantment\'lar, Enchanted Tree &amp; Mutant\'s Pact</div><div>Tüm Enchantment\'lar Pre-HM <code>Enchanted Tree</code> istasyonunda üretilir (<code>Wizard</code> hâlâ <code>Crystal Ball</code> malzemesiyle HM kapılı). <code>Tin</code> (+%5→25%/35%), <code>Adamantite</code> (+%20/%33 hız, homing yarılanır), <code>Hallowed</code> (+%10/%15 heal + 100/150 overheal, dodge/HoT yok). <code>Mutant\'s Pact</code> Lunatic Cultist Eternity drop\'udur ve +1 Fargo-only slot (Eternity 7 / Masochist 8) açar.</div></div>');
    html += T('<div class="mech-item"><div class="mech-item-title">4. 2.0 Mutant Presence &amp; Abominable Presence</div><div>2.0\'da <code>Abominable Presence</code> ve <code>Mutant Presence</code> artık Defense/DR düşürmez; <code>Mutant Presence</code> dodge/lifesteal kapatır, Graze\'i <code>0.5×</code> ve iyileşmeyi <code>0.8×</code> yapar. Masochist\'te küresel +%10 düşman DR yoktur.</div></div>');
    html += T('<div class="mech-item"><div class="mech-item-title">5. Otomatik 5-Reforge Seçimi + Leave-One-Out Ablation</div><div>Her <code>(boss, sınıf, zorluk)</code> için <code>Warding / Armored / Menacing / Lucky / Violent</code> arasından en yüksek puanı veren otomatik seçilir ve eşya puanları gerçek marjinal <code>ΔSkor</code> ile (<code>sum === total</code>) dağıtılır.</div></div>');
    html += '</div></article>';

    html += '<article class="glass-card mech-full">';
    html += T('<h3 class="card-title">🧮 Savunma (Defense) &amp; Hasar Formülü</h3>');
    html += '<div class="formula-box">' + escHtml(m.defenseFormula.formula) + '</div>';
    html += '<div class="formula-box" style="border-color:rgba(56,189,248,0.28);color:#bae6fd;">' + escHtml(m.defenseFormula.enemyFormula) + '</div>';
    html += T('<table class="data-table"><thead><tr><th>Zorluk</th><th>Savunma Çarpanı (k_diff)</th><th>100 Defans =</th><th>Aksesuar Slotu (Pre-HM / HM)</th></tr></thead><tbody>');
    (m.defenseFormula.multipliers || []).forEach((row) => {
      html +=
        '<tr><td><strong>' + escHtml(row.difficulty) + '</strong></td>' +
        '<td><code>' + row.k.toFixed(2) + 'x</code></td>' +
        '<td>-' + row.per100Def + T(' düz hasar</td>') +
        '<td>' + escHtml(row.slots) + '</td></tr>';
    });
    html += '</tbody></table>';
    html += '<p style="margin:8px 0 4px;color:var(--emerald);">✓ ' + formatRichText(m.defenseFormula.noDefenseDamage) + '</p>';
    html += '<p style="margin:0;color:var(--text-secondary);">⚔️ ' + formatRichText(m.defenseFormula.shred) + '</p>';
    html += '</article>';

    html += '<article class="glass-card">';
    html += T('<h3 class="card-title">⚖️ DR Tavanı &amp; Warding / Lucky / Menacing</h3>');
    html += '<p>' + formatRichText(m.drAndReforge.drRule) + '</p>';
    html += '<p>' + formatRichText(m.drAndReforge.reforgeRule) + '</p>';
    html += '<ul class="sw-list">';
    (m.drAndReforge.exceptions || []).forEach((ex) => {
      html += '<li>' + formatRichText(ex) + '</li>';
    });
    html += '</ul></article>';

    html += '<article class="glass-card">';
    html +=
      '<h3 class="card-title">' + renderSprite('Wizard Enchantment', 'enchantment', 24) + T('<span>Wizard Enchantment — Erken Force Hilesi</span>') + renderWikiLink('Wizard Enchantment', 'fargo') + '</h3>';
    html += '<p><span class="pill pill-stage-hm">' + escHtml(m.wizardEnchantment.gate) + '</span></p>';
    html += '<p>' + formatRichText(m.wizardEnchantment.rule) + '</p>';
    html += '<div class="mech-list">';
    (m.wizardEnchantment.topCombos || []).forEach((c) => {
      html += '<div class="mech-item">' + formatRichText(c) + '</div>';
    });
    html += '</div></article>';

    html += '<article class="glass-card mech-full">';
    html += T('<h3 class="card-title">✨ Dodge, Parry, Graze &amp; Aktif I-Frame Mekanikleri</h3>');
    html += '<div class="mech-list">';
    (m.dodgeParryGraze || []).forEach((item) => {
      html +=
        '<div class="mech-item">' +
        '<div class="mech-item-title">' + escHtml(item.name) + '</div>' +
        '<div>' + formatRichText(item.detail) + '</div>' +
        '</div>';
    });
    html += '</div></article>';

    html += '<article class="glass-card mech-full">';
    html += T('<h3 class="card-title">☠️ Kritik Fargo\'s Boss Debuff\'ları</h3>');
    html += '<div class="debuff-grid">';
    (m.debuffs || []).forEach((d) => {
      html +=
        '<div class="debuff-card">' +
        '<div class="debuff-head"><span class="debuff-name">' + escHtml(d.name) + '</span><span class="debuff-src">' + escHtml(d.source) + '</span></div>' +
        '<div style="font-size:13px;color:#e2e8f0;">' + formatRichText(d.effect) + '</div>' +
        '</div>';
    });
    html += '</div></article>';

    html += '<article class="glass-card mech-full">';
    html += T('<h3 class="card-title">🛠️ Fargo\'s Mutant Mod QoL &amp; Kalıcı Tüketilebilirler</h3>');
    html += '<ul class="sw-list">';
    (m.mutantQol || []).forEach((q) => {
      html += '<li>' + formatRichText(q) + '</li>';
    });
    html += '</ul></article>';

    container.innerHTML = html;
  }

  // =========================================================================
  // TAB 3: INTERACTIVE DEFENSE / DR / WARDING VS MENACING CALCULATOR
  // =========================================================================

  function populateCalcPresets() {
    const sel = document.getElementById('calc-preset');
    if (!sel) return;
    const chosen = sel.value;
    sel.querySelectorAll('option:not([value=""])').forEach((o) => o.remove());
    DATA.bosses.forEach((b) => {
      const opt = document.createElement('option');
      opt.value = b.id;
      opt.textContent = '#' + b.order + ' ' + b.name + T(' (Ham Hasar: ') + b.rawDamageByDiff[state.calc.diffKey] + ')';
      sel.appendChild(opt);
    });
    sel.value = chosen;
  }

  // Fills the calculator from the chosen boss at the calculator's own difficulty; no boss = just redraw
  function applyCalcPreset() {
    const sel = document.getElementById('calc-preset');
    if (sel && sel.value) {
      const boss = getBossById(sel.value);
      const winner = getWinnerForBoss(boss, state.calc.diffKey).scoreObj;

      state.calc.rawDamage = boss.rawDamageByDiff[state.calc.diffKey];
      state.calc.defense = winner.effectiveDef;
      state.calc.dr = Math.round(winner.panel.rawDr * 100);
      if (boss.id === 'mutant') state.calc.debuff = 'mutant';
      else if (boss.id === 'abominationn') state.calc.debuff = 'abom';
      else state.calc.debuff = 'none';

      document.getElementById('calc-raw-dmg').value = String(state.calc.rawDamage);
      document.getElementById('calc-raw-dmg-range').value = String(Math.min(500, state.calc.rawDamage));
      document.getElementById('calc-raw-dmg-val').textContent = String(state.calc.rawDamage);

      document.getElementById('calc-def').value = String(state.calc.defense);
      document.getElementById('calc-def-range').value = String(Math.min(250, state.calc.defense));
      document.getElementById('calc-def-val').textContent = String(state.calc.defense);

      document.getElementById('calc-dr').value = String(state.calc.dr);
      document.getElementById('calc-dr-range').value = String(Math.min(100, state.calc.dr));
      document.getElementById('calc-dr-val').textContent = state.calc.dr + '%';

      document.getElementById('calc-debuff').value = state.calc.debuff;
    }
    renderCalculator();
  }

  function computeV2Calc(rawDmg, baseDef, drPct, diffKey, debuff, crossNecklace, defenseless) {
    const dMeta = DATA.meta.difficulties[diffKey] || DATA.meta.difficulties.eternity;
    const kDiff = dMeta.defMult;
    const isEt = !!dMeta.eternityDrops;
    // 2.0 Defenseless: each hit strips a third of its damage from defense, up to 2/3 of it
    const def = defenseless ? baseDef - Math.min((baseDef * 2) / 3, rawDmg / 3) : baseDef;
    const baseRes = computeDamage(rawDmg, def, drPct, kDiff, debuff, isEt);
    const maxRaw = Math.ceil(rawDmg * 1.15);
    const maxRes = computeDamage(maxRaw, def, drPct, kDiff, debuff, isEt);

    const dmg = baseRes.finalDmg;
    const dmgMax = maxRes.finalDmg;
    const baseIframe = dmgMax <= 1 ? 20 / 60 : 40 / 60;
    const crossActive = !!crossNecklace;
    const iframeSec = crossActive ? baseIframe * 2 : baseIframe;
    const incomingMaxDps = dmgMax / iframeSec;

    return {
      effDef: baseRes.effDef,
      effDR: baseRes.effDR,
      defMitigation: baseRes.defMitigation,
      finalDmg: dmg,
      maxRollDmg: dmgMax,
      iframeSec,
      crossActive,
      incomingMaxDps
    };
  }

  function renderCalculator() {
    const resContainer = document.getElementById('calc-results');
    if (!resContainer) return;

    const c = state.calc;
    const wardingPerSlot = { prehm: 2, hm: 3, postml: 4 }[c.stage];
    const wardingBonusDef = c.slots * wardingPerSlot;
    const armoredBonusDrPct = c.slots * 3;
    const menacingBonusDmgPct = c.slots * 4;
    const effRegen = c.debuff === 'mutant' ? c.regen * 0.8 : c.regen;

    const wardingRes = computeV2Calc(c.rawDamage, c.defense + wardingBonusDef, c.dr, c.diffKey, c.debuff, c.crossNecklace, c.defenseless);
    const armoredRes = computeV2Calc(c.rawDamage, c.defense, c.dr + armoredBonusDrPct, c.diffKey, c.debuff, c.crossNecklace, c.defenseless);
    const menacingRes = computeV2Calc(c.rawDamage, c.defense, c.dr, c.diffKey, c.debuff, c.crossNecklace, c.defenseless);

    const htdWarding = c.hp / wardingRes.finalDmg;
    const htdArmored = c.hp / armoredRes.finalDmg;
    const htdMenacing = c.hp / menacingRes.finalDmg;

    const dmgSavedWarding = menacingRes.finalDmg - wardingRes.finalDmg;
    const dmgSavedArmored = menacingRes.finalDmg - armoredRes.finalDmg;
    const extraHitsW = htdWarding - htdMenacing;

    const wardingImmortal = wardingRes.maxRollDmg <= 2 && effRegen >= wardingRes.incomingMaxDps && c.debuff !== 'mutant';
    const armoredImmortal = armoredRes.maxRollDmg <= 2 && effRegen >= armoredRes.incomingMaxDps && c.debuff !== 'mutant';
    const menacingImmortal = menacingRes.maxRollDmg <= 2 && effRegen >= menacingRes.incomingMaxDps && c.debuff !== 'mutant';
    const anyImmortal = wardingImmortal || armoredImmortal || menacingImmortal;

    const bestTankRes = armoredRes.finalDmg < wardingRes.finalDmg ? armoredRes : wardingRes;
    const wNetLoss = Math.max(0, bestTankRes.incomingMaxDps - effRegen);
    const wTtdSec = wNetLoss > 0 ? c.hp / wNetLoss : 999;

    let detectorHtml = '';
    if (anyImmortal) {
      const who = menacingImmortal ? T('Menacing dahil tüm Reforge\'lar') : wardingImmortal ? 'Full Warding' : 'Full Armored';
      detectorHtml =
        '<div class="glass-card immortal-detector-card" id="calc-immortal-banner">' +
        T('<h3 class="card-title" style="margin-bottom:6px;color:var(--emerald);">🛡️ ÖLÜMSÜZ FACETANK! (') + who + ')</h3>' +
        T('<p style="margin:0;">1.15× tavan zarda bile alınan hasar <strong>') + bestTankRes.maxRollDmg + '</strong> (i-frame: <strong>' + bestTankRes.iframeSec.toFixed(2) + T('s</strong> → Gelen Max DPS: <strong>') + bestTankRes.incomingMaxDps.toFixed(1) + T(' HP/s</strong>) ve Efektif Net Regen (<strong>+') + effRegen.toFixed(1) + T(' HP/s</strong>) gelen hasarı tamamen sıfırlıyor!</p>') +
        '</div>';
    } else {
      const reasonExtra =
        c.debuff === 'mutant'
          ? T('Mutant Presence (2.0) Def/DR düşürmez ama Dodge/Lifesteal kapatır, Graze\'i 0.5× ve iyileşmeyi 0.8× (+') + effRegen.toFixed(1) + T(' HP/s) yapar.')
          : c.defenseless
          ? T('Defenseless her isabette savunma sildiği için gelen DPS yüksek.')
          : bestTankRes.maxRollDmg > 2
          ? T('1.15× tavan zar hasarı (') + bestTankRes.maxRollDmg + T(') ≤ 2 eşiğinin üstünde.')
          : T('Efektif Net Regen (+') + effRegen.toFixed(1) + T(' HP/s), Gelen Max DPS\'in (') + bestTankRes.incomingMaxDps.toFixed(1) + T(' HP/s) altında.');
      detectorHtml =
        '<div class="glass-card immortal-detector-card danger" id="calc-immortal-banner">' +
        T('<h3 class="card-title" style="margin-bottom:6px;color:#fda4af;">⚠️ Tehlike — Facetank Eşiği Altında (Kaçınma Gerekli)</h3>') +
        '<p style="margin:0;">' + reasonExtra + T(' En iyi savunma reforge\'uyla net kayıp: <strong>-') + wNetLoss.toFixed(1) + T(' HP/s</strong> (tavan zarda TTD: <strong>') + wTtdSec.toFixed(1) + 's</strong>, i-frame: <strong>' + bestTankRes.iframeSec.toFixed(2) + 's</strong>).</p>' +
        '</div>';
    }

    let verdict = '';
    if (c.debuff === 'mutant') {
      verdict =
        T('<strong>Fargo 2.0 Mutant Presence:</strong> Eski 1.x\'in aksine 2.0\'da Def ve DR yarıya düşmez; bunun yerine Dodge/Lifesteal kapanır, Graze <code>0.5×</code> ve iyileşme <code>0.8×</code> olur. Yüksek ham hasarda <strong>Armored (+') + armoredBonusDrPct + T('% ham DR → ') + (armoredRes.effDR * 100).toFixed(1) + T('% ef. DR)</strong> veya <strong>Menacing/Lucky (+') + menacingBonusDmgPct + T('% DPS)</strong> öne çıkar.');
    } else if (dmgSavedArmored > dmgSavedWarding) {
      verdict =
        T('<strong>Full Armored (+3% DR/slot) Warding\'i Geçiyor!</strong> Armored vuruş başına <strong>-') + dmgSavedArmored + T(' hasar</strong> (efektif DR: <strong>') + percent((armoredRes.effDR * 100).toFixed(1)) + T('</strong>) keserken Warding (') + '+' + wardingPerSlot + '/slot' + ') <strong>-' + dmgSavedWarding + T(' hasar</strong> kesiyor.');
    } else if (dmgSavedWarding >= 14 || extraHitsW >= 1.2) {
      verdict =
        '<strong>Full Warding (+' + wardingBonusDef + T(' Def) Çok Güçlü!</strong> Vuruş başına <strong>-') + dmgSavedWarding + T(' hasar</strong> kesiyor ve ') + c.hp + T(' HP ile <strong>+') + extraHitsW.toFixed(1) + T(' ekstra vuruş</strong> dayanıklılık kazandırıyor.');
    } else {
      verdict =
        T('<strong>DPS Tercihi:</strong> Warding <strong>-') + dmgSavedWarding + '</strong>, Armored <strong>-' + dmgSavedArmored + T('</strong> hasar kesiyor. <strong>Menacing / Lucky / Violent (+') + menacingBonusDmgPct + T('% DPS)</strong> savaşı kısaltarak daha fazla değer üretebilir.');
    }

    resContainer.innerHTML =
      detectorHtml +
      '<div class="calc-compare-grid-3">' +
      '<div class="glass-card calc-result-card warding">' +
      '<div class="card-title" style="margin-bottom:4px;">🛡️ Warding (' + c.slots + '× = +' + wardingBonusDef + ' Def)</div>' +
      '<div class="big-metric">' + wardingRes.finalDmg + ' <span style="font-size:13px;font-weight:500;">(1.15×: ' + wardingRes.maxRollDmg + ')</span></div>' +
      T('<div class="metric-sub">Ef. Def: <strong>') + wardingRes.effDef.toFixed(0) + T('</strong> • Ef. DR: <strong>') + (wardingRes.effDR * 100).toFixed(1) + '%</strong> • i-frame: <strong>' + wardingRes.iframeSec.toFixed(2) + 's</strong></div>' +
      '<div class="calc-kv-list">' +
      T('<div class="calc-kv"><span>Gelen Max DPS</span><span style="color:var(--sky);">') + wardingRes.incomingMaxDps.toFixed(1) + ' HP/s</span></div>' +
      '<div class="calc-kv"><span>HTD (' + c.hp + ' HP)</span><span style="color:var(--sky);">' + htdWarding.toFixed(2) + T(' vuruş</span></div>') +
      T('<div class="calc-kv"><span>Kurtarılan</span><span style="color:var(--emerald);">-') + dmgSavedWarding + T(' / vuruş</span></div>') +
      '</div></div>' +
      '<div class="glass-card calc-result-card armored">' +
      '<div class="card-title" style="margin-bottom:4px;">💎 Armored (' + c.slots + '× = +' + armoredBonusDrPct + '% DR)</div>' +
      '<div class="big-metric">' + armoredRes.finalDmg + ' <span style="font-size:13px;font-weight:500;">(1.15×: ' + armoredRes.maxRollDmg + ')</span></div>' +
      T('<div class="metric-sub">Ef. Def: <strong>') + armoredRes.effDef.toFixed(0) + T('</strong> • Ef. DR: <strong>') + (armoredRes.effDR * 100).toFixed(1) + '%</strong> • i-frame: <strong>' + armoredRes.iframeSec.toFixed(2) + 's</strong></div>' +
      '<div class="calc-kv-list">' +
      T('<div class="calc-kv"><span>Gelen Max DPS</span><span style="color:var(--emerald);">') + armoredRes.incomingMaxDps.toFixed(1) + ' HP/s</span></div>' +
      '<div class="calc-kv"><span>HTD (' + c.hp + ' HP)</span><span style="color:var(--emerald);">' + htdArmored.toFixed(2) + T(' vuruş</span></div>') +
      T('<div class="calc-kv"><span>Kurtarılan</span><span style="color:var(--emerald);">-') + dmgSavedArmored + T(' / vuruş</span></div>') +
      '</div></div>' +
      '<div class="glass-card calc-result-card menacing">' +
      '<div class="card-title" style="margin-bottom:4px;">🔥 Menacing (' + c.slots + '× = +' + menacingBonusDmgPct + '% Dmg)</div>' +
      '<div class="big-metric">' + menacingRes.finalDmg + ' <span style="font-size:13px;font-weight:500;">(1.15×: ' + menacingRes.maxRollDmg + ')</span></div>' +
      T('<div class="metric-sub">Ef. Def: <strong>') + menacingRes.effDef.toFixed(0) + T('</strong> • Ef. DR: <strong>') + (menacingRes.effDR * 100).toFixed(1) + '%</strong> • i-frame: <strong>' + menacingRes.iframeSec.toFixed(2) + 's</strong></div>' +
      '<div class="calc-kv-list">' +
      T('<div class="calc-kv"><span>Gelen Max DPS</span><span style="color:#fda4af;">') + menacingRes.incomingMaxDps.toFixed(1) + ' HP/s</span></div>' +
      '<div class="calc-kv"><span>HTD (' + c.hp + ' HP)</span><span style="color:#fda4af;">' + htdMenacing.toFixed(2) + T(' vuruş</span></div>') +
      T('<div class="calc-kv"><span>Ekstra Hasar</span><span style="color:var(--gold);">+') + menacingBonusDmgPct + '% DPS</span></div>' +
      '</div></div>' +
      '</div>' +
      '<div class="glass-card calc-verdict">' +
      T('<h3 class="card-title" style="margin-bottom:6px;">💡 Fargo 2.0 Matematiksel Değerlendirme</h3>') +
      '<p style="margin:0;">' + verdict + '</p>' +
      '</div>';
  }

  // =========================================================================
  // TAB 4: SOUL OF ETERNITY TREE + 30'LU SONSUZ İKSİR CHECKLIST
  // =========================================================================

  function renderSoulTree() {
    const container = document.getElementById('tree-content');
    if (!container || !DATA.mechanics || !DATA.mechanics.soulOfEternityTree) return;

    const tree = DATA.mechanics.soulOfEternityTree;
    const allNodes = [tree.root.name];
    (tree.pillars || []).forEach((p) => {
      allNodes.push(p.name);
      p.children.forEach((ch) => allNodes.push(ch));
    });

    const totalNodes = allNodes.length;
    const doneNodes = allNodes.filter((n) => state.craftedSouls.has(n)).length;
    const totalPct = Math.round((doneNodes / totalNodes) * 100);

    let html = '';

    // Overall Tree Progress Bar
    html += '<div class="checklist-summary-bar">';
    html += '<div class="checklist-summary-left">';
    html += '<span class="checklist-summary-pct" id="soul-tree-pct">' + percent(totalPct) + '</span>';
    html += '<div class="checklist-bar-wrap">';
    html += T('<div class="checklist-bar-label">Soul of Eternity Craft İlerlemesi: <strong>') + doneNodes + ' / ' + totalNodes + T('</strong> parça</div>');
    html += '<div class="progress-bar-track"><div class="progress-bar-fill" style="width:' + totalPct + '%"></div></div>';
    html += '</div></div>';
    html += T('<button type="button" class="btn" id="reset-souls-btn" data-reset-souls="1">Ağacı Sıfırla</button>');
    html += '</div>';

    // Root Showcase (Clickable)
    const rootCrafted = state.craftedSouls.has(tree.root.name);
    html += '<div class="tree-root-wrap">';
    html += '<div class="tree-root-card' + (rootCrafted ? ' crafted' : '') + '" data-craft-node="' + escHtml(tree.root.name) + '" role="button" tabindex="0">';
    html += renderSprite(tree.root.name, 'soul', 60);
    html += '<h3>' + escHtml(tree.root.name) + (rootCrafted ? ' ✓' : '') + '</h3>';
    html += '<div style="margin-bottom:6px;"><span class="pill pill-stage-post">' + escHtml(tree.root.gate) + '</span></div>';
    html += '<p style="margin:0;color:var(--text-secondary);">' + escHtml(tree.root.desc) + '</p>';
    html += '<div class="tree-root-actions">' +
      '<span class="pill" style="color:' + (rootCrafted ? 'var(--emerald)' : 'var(--text-secondary)') + ';">' + (rootCrafted ? T('✓ Craft Edildi') : T('○ Craft İçin Tıkla')) + '</span>' +
      renderWikiLink(tree.root.name, 'fargo', 'Wiki') +
      '</div>';
    html += '</div>';
    html += '<div class="tree-connector" aria-hidden="true"></div>';
    html += '</div>';

    // 4 Pillars
    html += '<div class="tree-pillars-grid">';
    (tree.pillars || []).forEach((pillar) => {
      const doneChildren = pillar.children.filter((ch) => state.craftedSouls.has(ch)).length;
      const pillarCrafted = state.craftedSouls.has(pillar.name);
      const pillarPct = Math.round((doneChildren / pillar.children.length) * 100);

      html += '<section class="pillar-card" data-color="' + escHtml(pillar.color) + '">';
      html += '<div class="pillar-head" style="flex-direction:column;align-items:stretch;gap:6px;">';
      html += '<div style="display:flex;align-items:center;gap:8px;">';
      html +=
        '<button type="button" class="pillar-head-btn' + (pillarCrafted ? ' crafted' : '') + '" data-craft-node="' + escHtml(pillar.name) + '">' +
        renderSprite(pillar.name, 'soul', 40) +
        '<div style="flex:1;"><h4>' + escHtml(pillar.name) + (pillarCrafted ? ' ✓' : '') + '</h4>' +
        '<div class="pillar-gate">' + escHtml(pillar.gate) + ' • ' + doneChildren + '/' + pillar.children.length + ' (' + percent(pillarPct) + ')</div></div>' +
        '</button>' +
        renderWikiLink(pillar.name, 'fargo');
      html += '</div>';
      html += '<div class="pillar-progress-track"><div class="pillar-progress-fill" style="width:' + pillarPct + '%"></div></div>';
      html += '</div>';

      html += '<div class="pillar-children">';
      pillar.children.forEach((child) => {
        const isCrafted = state.craftedSouls.has(child);
        const cat = (SPRITES[child] && SPRITES[child].category) || 'soul';
        html +=
          '<button type="button" class="tree-node' + (isCrafted ? ' crafted' : '') + '" data-craft-node="' + escHtml(child) + '">' +
          renderSprite(child, cat, 28) +
          '<span style="flex:1;">' + escHtml(child) + '</span>' +
          renderWikiLink(child, 'fargo') +
          '<span class="tree-node-check">' + (isCrafted ? '✓' : '○') + '</span>' +
          '</button>';
      });
      html += '</div></section>';
    });
    html += '</div>';

    container.innerHTML = html;
  }

  function renderPotionsChecklist() {
    const container = document.getElementById('potions-content');
    if (!container) return;

    const total = INFINITE_POTIONS.length;
    const done = INFINITE_POTIONS.filter((p) => state.potions.has(p)).length;
    const pct = Math.round((done / total) * 100);

    let html = '<div class="section-header" style="margin-bottom:14px;">';
    html += T('<h2>🧪 30\'lu Sonsuz İksir Checklist (Fargo\'s Mutant Mod)</h2>');
    html += T('<p>Envanterinde veya <code>Piggy Bank</code> içinde 30 adet bulundurduğunda sınırsız buff veren temel 20 iksir.</p>');
    html += '</div>';

    html += '<div class="checklist-summary-bar">';
    html += '<div class="checklist-summary-left">';
    html += '<span class="checklist-summary-pct" style="color:var(--sky);" id="potions-count-badge">' + done + ' / ' + total + '</span>';
    html += '<div class="checklist-bar-wrap">';
    html += T('<div class="checklist-bar-label">Sonsuz İksir Hazırlığı: <strong>') + done + ' / ' + total + T(' İksir Hazır</strong> (') + percent(pct) + ')</div>';
    html += '<div class="progress-bar-track"><div class="progress-bar-fill" style="width:' + pct + '%;background:linear-gradient(90deg,var(--sky),var(--emerald));"></div></div>';
    html += '</div></div>';
    html += T('<button type="button" class="btn" id="reset-potions-btn" data-reset-potions="1">İksirleri Sıfırla</button>');
    html += '</div>';

    html += '<div class="potions-grid">';
    INFINITE_POTIONS.forEach((name) => {
      const isChecked = state.potions.has(name);
      html +=
        '<button type="button" class="potion-card' + (isChecked ? ' checked' : '') + '" data-toggle-potion="' + escHtml(name) + '">' +
        renderSprite(name, 'potion', 28) +
        '<span class="potion-name" title="' + escHtml(name) + '">' + escHtml(name) + '</span>' +
        '<span class="potion-stack-tag">30×</span>' +
        renderWikiLink(name, 'terraria') +
        '<span class="tree-node-check">' + (isChecked ? '✓' : '○') + '</span>' +
        '</button>';
    });
    html += '</div>';

    container.innerHTML = html;
  }

  // =========================================================================
  // TAB 5: İTEM KASMA & ARC REHBERİ (ARC 0 – ARC 9)
  // =========================================================================

  function renderFarmingTab() {
    const container = document.getElementById('farming-content');
    if (!container || !Array.isArray(DATA.farmingArcs)) return;

    const arcs = DATA.farmingArcs;
    const shortcuts = DATA.antiGrindShortcuts || [];

    let totalSteps = 0;
    let doneSteps = 0;
    arcs.forEach((arc) => {
      (arc.checklist || []).forEach((step) => {
        totalSteps += 1;
        if (state.arcSteps.has(step.id)) doneSteps += 1;
      });
    });

    const totalPct = totalSteps > 0 ? Math.round((doneSteps / totalSteps) * 100) : 0;
    let html = '';

    // 1. Overall Arc Progress Bar
    html += '<div class="checklist-summary-bar">';
    html += '<div class="checklist-summary-left">';
    html += '<span class="checklist-summary-pct" id="arc-progress-pct">' + percent(totalPct) + '</span>';
    html += '<div class="checklist-bar-wrap">';
    html += T('<div class="checklist-bar-label" id="arc-progress-label">Arc Hazırlık İlerlemesi: <strong>') + doneSteps + ' / ' + totalSteps + T(' Adım Tamamlandı</strong></div>');
    html += '<div class="progress-bar-track"><div class="progress-bar-fill" style="width:' + totalPct + '%"></div></div>';
    html += '</div></div>';
    html += T('<button type="button" class="btn" id="reset-arcs-btn" data-reset-arcs="1">Arc İlerlemesini Sıfırla</button>');
    html += '</div>';

    // 2. Arc 0..9 Quick Jump Pills
    html += T('<div class="arc-jump-bar" aria-label="Arc Hızlı Atlama">');
    arcs.forEach((arc) => {
      const steps = arc.checklist || [];
      const arcDone = steps.filter((s) => state.arcSteps.has(s.id)).length;
      const isComplete = steps.length > 0 && arcDone === steps.length;
      html +=
        '<a href="#' + escHtml(arc.id) + '" class="arc-jump-pill' + (isComplete ? ' done' : '') + '" data-stage="' + escHtml(arc.stage) + '">' +
        '<span>Arc ' + arc.arcNumber + '</span>' +
        '<span class="arc-jump-count">' + arcDone + '/' + steps.length + '</span>' +
        '</a>';
    });
    html += '</div>';

    // 3. Collapsible Anti-Grind & Shimmer Shortcuts Panel
    if (shortcuts.length > 0) {
      html += '<details class="glass-card antigrind-details" id="antigrind-panel" open>';
      html += T('<summary><span>⚡ Mutant Mod Anti-Grind &amp; Shimmer Kısayolları (') + shortcuts.length + T(')</span><span class="pill pill-accent">Aç / Kapat</span></summary>');
      html += '<div class="antigrind-grid">';
      shortcuts.forEach((sc) => {
        html += '<div class="shortcut-card">';
        html += '<div class="shortcut-head"><span class="shortcut-title">' + escHtml(sc.title) + '</span><span class="pill">' + escHtml(sc.category) + '</span></div>';
        html += '<div class="arc-step-detail">' + formatRichText(sc.detail) + '</div>';
        if (Array.isArray(sc.items) && sc.items.length > 0) {
          html += '<div class="arc-items-row">';
          sc.items.forEach((it) => {
            const cat = (SPRITES[it] && SPRITES[it].category) || 'accessory';
            html +=
              '<span class="arc-item-chip">' +
              renderSprite(it, cat, 20) +
              '<span>' + escHtml(it) + '</span>' +
              renderWikiLink(it) +
              '</span>';
          });
          html += '</div>';
        }
        html += '</div>';
      });
      html += '</div></details>';
    }

    // 4. All 10 Arc Cards
    html += '<div class="arcs-stack">';
    arcs.forEach((arc) => {
      const stageObj = STAGE_META.find((s) => s.key === arc.stage) || STAGE_META[0];
      const steps = arc.checklist || [];
      const arcDone = steps.filter((s) => state.arcSteps.has(s.id)).length;
      const arcPct = steps.length > 0 ? Math.round((arcDone / steps.length) * 100) : 0;

      html += '<article class="glass-card arc-card" id="' + escHtml(arc.id) + '" data-stage="' + escHtml(arc.stage) + '">';
      html += '<div class="arc-card-head">';
      html += '<div>';
      html +=
        '<div class="hero-badges">' +
        '<span class="pill ' + stageObj.pillClass + '">Arc ' + arc.arcNumber + ' • ' + escHtml(stageObj.label) + '</span>' +
        '<span class="pill">' + escHtml(arc.bossRange) + '</span>' +
        '</div>';
      html += '<h3 class="arc-card-title">' + escHtml(arc.title) + '</h3>';
      html += '<p class="arc-card-sub">' + formatRichText(arc.subtitle) + '</p>';
      html += '</div>';
      html += '<div class="arc-progress-mini">';
      html += '<div style="font-family:var(--font-mono);font-size:12px;font-weight:700;color:var(--emerald);">' + arcDone + ' / ' + steps.length + ' (' + percent(arcPct) + ')</div>';
      html += '<div class="pillar-progress-track"><div class="pillar-progress-fill" style="width:' + arcPct + '%"></div></div>';
      html += '</div></div>';

      // Clickable Checklist Steps
      html += '<div class="arc-checklist">';
      steps.forEach((step) => {
        const isChecked = state.arcSteps.has(step.id);
        html += '<div class="arc-step' + (isChecked ? ' checked' : '') + '" data-toggle-arc-step="' + escHtml(step.id) + '" role="checkbox" aria-checked="' + (isChecked ? 'true' : 'false') + '" tabindex="0">';
        html += '<span class="arc-step-check">' + (isChecked ? '✓' : '') + '</span>';
        html += '<div class="arc-step-body">';
        html += '<div class="arc-step-title">' + escHtml(step.title) + '</div>';
        html += '<div class="arc-step-detail">' + formatRichText(step.detail) + '</div>';
        if (Array.isArray(step.items) && step.items.length > 0) {
          html += '<div class="arc-items-row">';
          step.items.forEach((it) => {
            const cat = (SPRITES[it] && SPRITES[it].category) || 'accessory';
            html +=
              '<span class="arc-item-chip">' +
              renderSprite(it, cat, 22) +
              '<span>' + escHtml(it) + '</span>' +
              renderWikiLink(it) +
              '</span>';
          });
          html += '</div>';
        }
        html += '</div></div>';
      });
      html += '</div>';

      // Fast Farm Tips vs Avoid Mistakes
      html += '<div class="arc-tips-grid">';
      html += '<div class="arc-tip-panel fast">';
      html += T('<h4>⚡ Hızlı Farm İpuçları</h4>');
      html += '<ul class="sw-list">';
      (arc.fastFarmTips || []).forEach((tip) => {
        html += '<li>' + formatRichText(tip) + '</li>';
      });
      html += '</ul></div>';

      html += '<div class="arc-tip-panel avoid">';
      html += T('<h4>⚠️ Kaçınılması Gereken Hatalar</h4>');
      html += '<ul class="sw-list">';
      (arc.avoidMistakes || []).forEach((err) => {
        html += '<li>' + formatRichText(err) + '</li>';
      });
      html += '</ul></div>';
      html += '</div>';

      html += '</article>';
    });
    html += '</div>';

    container.innerHTML = html;
  }

  // =========================================================================
  // TAB 6: BALIKÇILIK & TRAWLER REHBERİ (VANILLA 1.4.4 + FARGO'S 2.0)
  // =========================================================================

  function renderPotionFishRows() {
    const fg = DATA.fishingGuide;
    if (!fg || !Array.isArray(fg.potionFish)) return '';
    const q = state.fishFilter.query.trim().toLowerCase();
    const st = state.fishFilter.stage;

    const filtered = fg.potionFish.filter((row) => {
      if (st === 'pre' && row.stage.toLowerCase().includes('hardmode')) return false;
      if (st === 'hm' && !row.stage.toLowerCase().includes('hardmode')) return false;
      if (!q) return true;
      return (
        row.fish.toLowerCase().includes(q) ||
        row.potion.toLowerCase().includes(q) ||
        row.biome.toLowerCase().includes(q) ||
        row.effect.toLowerCase().includes(q)
      );
    });

    if (filtered.length === 0) {
      return T('<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:16px;">Eşleşen iksir balığı bulunamadı.</td></tr>');
    }

    return filtered
      .map((row) => {
        const isHM = row.stage.toLowerCase().includes('hardmode');
        const fishNames = row.fish.split(' + ').map((s) => s.trim());
        const fishHtml = fishNames
          .map(
            (fn) =>
              '<span class="fish-cell-flex">' +
              renderSprite(fn, 'accessory', 24) +
              '<strong>' + escHtml(fn) + '</strong>' +
              renderWikiLink(fn, 'terraria') +
              '</span>'
          )
          .join(' + ');

        return (
          '<tr>' +
          '<td>' + fishHtml + '</td>' +
          '<td><span class="fish-cell-flex">' +
          renderSprite(row.potion, 'potion', 24) +
          '<span>' + escHtml(row.potion) + '</span>' +
          renderWikiLink(row.potion, 'terraria') +
          '</span></td>' +
          '<td>' + formatRichText(row.effect) + '</td>' +
          '<td>' + escHtml(row.biome) + '</td>' +
          '<td>' + escHtml(row.layer) + '</td>' +
          '<td><span class="pill ' + (isHM ? 'pill-stage-hm' : 'pill-stage-pre') + '">' + escHtml(row.stage) + '</span></td>' +
          '</tr>'
        );
      })
      .join('');
  }

  function renderFishingTab() {
    const container = document.getElementById('fishing-content');
    const fg = DATA.fishingGuide;
    if (!container || !fg) return;

    const mech = fg.mechanics || {};
    let html = '<div class="fishing-grid">';

    // 0. Hangi Arc'ta, Nerede, Ne Zaman Balık Tutmak Worth?
    if (Array.isArray(fg.arcWorthTable) && fg.arcWorthTable.length > 0) {
      const getVerdictClass = (v) => {
        const up = String(v || '').toUpperCase();
        if (up.includes('ÇOK')) return 'verdict-cok-worth';
        if (up.includes('ZORUNLU')) return 'verdict-zorunlu';
        if (up.includes('WORTH')) return 'verdict-worth';
        if (up.includes('OPSİYONEL') || up.includes('OPSIYONEL')) return 'verdict-opsiyonel';
        return 'verdict-atla';
      };

      html += '<article class="glass-card fishing-full" id="arc-worth-section" style="border-top:3px solid var(--gold);">';
      html += T('<h3 class="card-title">📊 Hangi Arc\'ta, Nerede, Ne Zaman Balık Tutmak Worth?</h3>');
      html += T('<div class="fish-table-wrap"><table class="data-table"><thead><tr><th>Arc / Aşama</th><th>Karar</th><th>Nerede?</th><th>Ne Zaman?</th><th>Hedef Eşyalar</th><th>Neden?</th></tr></thead><tbody>');
      fg.arcWorthTable.forEach((row) => {
        const targetsHtml = (row.targets || [])
          .map((t) => {
            const cat = (SPRITES[t] && SPRITES[t].category) || 'accessory';
            return (
              '<span class="arc-item-chip">' +
              renderSprite(t, cat, 20) +
              '<span>' + escHtml(t) + '</span>' +
              renderWikiLink(t) +
              '</span>'
            );
          })
          .join('');
        html +=
          '<tr>' +
          '<td><strong>' + escHtml(row.arc) + '</strong></td>' +
          '<td><span class="verdict-badge ' + getVerdictClass(row.verdict) + '">' + escHtml(T(row.verdict)) + '</span></td>' +
          '<td>' + escHtml(row.where) + '</td>' +
          '<td style="color:#cbd5e1;">' + escHtml(row.when) + '</td>' +
          '<td><div class="arc-items-row" style="margin-top:0;">' + (targetsHtml || '<span style="color:var(--text-muted);">—</span>') + '</div></td>' +
          '<td style="color:var(--text-secondary);">' + formatRichText(row.why) + '</td>' +
          '</tr>';
      });
      html += '</tbody></table></div></article>';
    }

    // 1A. 1.4.4 Pool Sizes & FP Formula
    html += '<article class="glass-card">';
    html += T('<h3 class="card-title">💧 1.4.4 Havuz Boyutları &amp; Fishing Power</h3>');
    html += '<div class="formula-box" style="border-color:rgba(56,189,248,0.3);color:#bae6fd;">' + escHtml(mech.fpFormula || '') + '</div>';
    html += T('<table class="data-table"><thead><tr><th>Sıvı</th><th>Min Blok</th><th>0% Ceza</th><th>Not</th></tr></thead><tbody>');
    (mech.poolSizes || []).forEach((p) => {
      html +=
        '<tr><td><strong>' + escHtml(p.liquid) + '</strong></td>' +
        '<td><code>' + escHtml(p.minTiles) + '</code></td>' +
        '<td><code style="color:var(--emerald);">' + escHtml(p.zeroPenalty) + '</code></td>' +
        '<td style="color:var(--text-secondary);">' + escHtml(p.note) + '</td></tr>';
    });
    html += '</tbody></table>';
    html += '<div class="mech-list" style="margin-top:10px;">';
    (mech.fpStacking || []).forEach((s) => {
      html +=
        '<div class="mech-item">' +
        '<div style="display:flex;justify-content:space-between;gap:8px;"><strong style="color:var(--gold);">' + escHtml(s.name) + '</strong><code>' + escHtml(s.bonus) + '</code></div>' +
        '<div style="font-size:12px;color:var(--text-secondary);margin-top:2px;">' + formatRichText(s.note) + '</div>' +
        '</div>';
    });
    html += '</div></article>';

    // 1B. Lava Fishing + 1.4.4 Crate & Fact-Check Warning
    html += '<article class="glass-card">';
    html += T('<h3 class="card-title">🌋 Lav Balıkçılığı (2-Kaynak Hızlandırma)</h3>');
    if (mech.lavaFishing) {
      html += '<ul class="sw-list" style="margin-bottom:10px;">';
      (mech.lavaFishing.sources || []).forEach((src) => {
        html += '<li>' + formatRichText(src) + '</li>';
      });
      html += '</ul>';
      html += T('<div class="mech-item" style="border-left:3px solid var(--amber);margin-bottom:14px;"><strong>⚡ Hız Kuralı:</strong> ') + formatRichText(mech.lavaFishing.speedRule) + '</div>';
    }
    html += '<div class="glass-card fishing-warning-box" style="padding:13px 15px;">';
    html += T('<h4 style="margin:0 0 6px;color:var(--amber);font-size:13px;">⚠️ 1.4.4 Kritik Sandık &amp; Fact-Check Uyarıları</h4>');
    if (mech.crateWarning144) {
      html += '<p style="margin:0 0 8px;font-size:13px;">' + formatRichText(mech.crateWarning144) + '</p>';
    }
    html += '<ul class="sw-list" style="font-size:12.5px;">';
    (mech.factChecks144 || []).forEach((fc) => {
      html += '<li>' + formatRichText(fc) + '</li>';
    });
    html += '</ul></div></article>';

    // 2. Shimmer Angler Anti-Grind Cycles
    html += '<article class="glass-card fishing-full">';
    html += T('<h3 class="card-title">✨ Shimmer Angler Anti-Grind Döngüleri (1.4.4)</h3>');
    html += '<div class="shimmer-cycles-grid">';
    (mech.shimmerCycles || []).forEach((sc) => {
      html += '<div class="shimmer-cycle-card">';
      html += '<div style="font-weight:700;color:#e9d5ff;font-size:13px;">' + escHtml(sc.title) + '</div>';
      html += '<div class="shimmer-chain">';
      (sc.cycle || []).forEach((it, idx) => {
        if (idx > 0) html += '<span class="shimmer-arrow">→</span>';
        html +=
          '<span class="arc-item-chip">' +
          renderSprite(it, 'accessory', 22) +
          '<span>' + escHtml(it) + '</span>' +
          renderWikiLink(it, 'terraria') +
          '</span>';
      });
      html += '</div>';
      html += '<div style="font-size:12px;color:var(--text-secondary);">' + formatRichText(sc.note) + '</div>';
      html += '</div>';
    });
    html += '</div></article>';

    // 3. 14 Potion Fish Table (Interactive Filter)
    html += '<article class="glass-card fishing-full">';
    html += T('<h3 class="card-title">🧪 14 Temel İksir Balığı (Biyom &amp; Katman Tablosu)</h3>');
    html += '<div class="fish-filter-bar">';
    html +=
      T('<input type="search" id="fish-search-input" class="fish-search-input" placeholder="Balık, iksir veya biyom ara... (örn. Prismite, Lav, Crimson)" value="') + escHtml(state.fishFilter.query) + '" />';
    html += '<div class="segmented-control" id="fish-stage-filter">';
    html += '<button type="button" class="seg-btn' + (state.fishFilter.stage === 'all' ? ' active' : '') + T('" data-fish-stage="all">Tümü (14)</button>');
    html += '<button type="button" class="seg-btn' + (state.fishFilter.stage === 'pre' ? ' active' : '') + '" data-fish-stage="pre">Pre-HM</button>';
    html += '<button type="button" class="seg-btn' + (state.fishFilter.stage === 'hm' ? ' active' : '') + '" data-fish-stage="hm">Hardmode</button>';
    html += '</div></div>';
    html += T('<div class="fish-table-wrap"><table class="data-table"><thead><tr><th>Balık</th><th>İksir / Kullanım</th><th>Etki</th><th>Biyom</th><th>Katman</th><th>Aşama</th></tr></thead>');
    html += '<tbody id="potion-fish-tbody">' + renderPotionFishRows() + '</tbody>';
    html += '</table></div></article>';

    // 4. Top Progression Crates & Rare Catches
    html += '<article class="glass-card fishing-full">';
    html += T('<h3 class="card-title">📦 En İyi İlerleme Sandıkları &amp; Nadir Avlar</h3>');
    html += '<div class="crates-grid">';
    (fg.cratesAndCatches || []).forEach((cr) => {
      const isHM = cr.stage.toLowerCase().includes('hardmode');
      html += '<div class="crate-card">';
      html += '<div class="crate-card-head">';
      html += renderSprite(cr.name, 'accessory', 36);
      html += '<div style="flex:1;">';
      html += '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;"><strong>' + escHtml(cr.name) + '</strong>' + renderWikiLink(cr.name, 'terraria') + '</div>';
      html += '<div style="font-size:11px;color:var(--text-secondary);">' + escHtml(cr.biome) + ' • <span style="color:' + (isHM ? '#c4b5fd' : '#86efac') + ';">' + escHtml(cr.stage) + '</span></div>';
      html += '</div></div>';
      html += '<div class="arc-items-row">';
      (cr.drops || []).forEach((dr) => {
        const cat = (SPRITES[dr] && SPRITES[dr].category) || 'accessory';
        html +=
          '<span class="arc-item-chip">' +
          renderSprite(dr, cat, 20) +
          '<span>' + escHtml(dr) + '</span>' +
          renderWikiLink(dr) +
          '</span>';
      });
      html += '</div>';
      if (cr.highlight) {
        html += '<div style="font-size:12px;color:#cbd5e1;">' + formatRichText(cr.highlight) + '</div>';
      }
      html += '</div>';
    });
    html += '</div></article>';

    // 5. Multi-Biome Fishing Hub (1.4.4 Tile Counts & Priority)
    const hub = fg.multiBiomeHub || {};
    html += '<article class="glass-card fishing-full">';
    html += T('<h3 class="card-title">🏗️ Çoklu Biyom Balıkçılık Merkezi (1.4.4 Blok Sayıları &amp; Öncelik Sırası)</h3>');
    html += T('<div style="font-size:12px;font-weight:700;color:var(--text-secondary);text-transform:uppercase;">Biyom Öncelik Sırası (En Yüksek → En Düşük)</div>');
    html += '<div class="priority-chain">';
    (hub.priorityOrder || []).forEach((bName, idx) => {
      if (idx > 0) html += '<span class="shimmer-arrow">&gt;</span>';
      html += '<span class="priority-step">' + escHtml(bName) + '</span>';
    });
    html += '</div>';
    html += T('<table class="data-table"><thead><tr><th>Biyom</th><th>Gereken Blok</th><th>Katman</th><th>Not</th></tr></thead><tbody>');
    (hub.thresholds || []).forEach((t) => {
      html +=
        '<tr><td><strong>' + escHtml(t.biome) + '</strong></td>' +
        '<td><code>' + escHtml(t.tiles) + '</code></td>' +
        '<td>' + escHtml(t.layer) + '</td>' +
        '<td style="color:var(--text-secondary);">' + escHtml(t.note) + '</td></tr>';
    });
    html += '</tbody></table>';
    html += '<ul class="sw-list" style="margin-top:10px;">';
    (hub.hubTips || []).forEach((tip) => {
      html += '<li>' + formatRichText(tip) + '</li>';
    });
    html += '</ul></article>';

    // 6. Fargo's Souls 2.0 (Angler Enchantment -> Trawler Soul) & Mutant Mod QoL
    const ff = fg.fargoFishing || {};
    html += '<article class="glass-card fishing-full" id="fargo-trawler-section">';
    html += '<h3 class="card-title">🌟 Fargo\'s Souls 2.0 (Angler Enchantment → Trawler Soul) &amp; Mutant Mod QoL</h3>';
    html += '<div class="fargo-fishing-cards">';
    (ff.items || []).forEach((it) => {
      const cat = (SPRITES[it.name] && SPRITES[it.name].category) || 'soul';
      html += '<div class="fargo-fish-card">';
      html += '<div style="display:flex;align-items:center;gap:12px;">';
      html += renderSprite(it.name, cat, 44);
      html += '<div style="flex:1;">';
      html += '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;"><strong style="font-size:15px;color:#fef08a;">' + escHtml(it.name) + '</strong>' + renderWikiLink(it.name, 'fargo', 'Wiki') + '</div>';
      html += '<div style="margin-top:3px;"><span class="pill pill-stage-post">' + escHtml(it.gate) + '</span></div>';
      html += '</div></div>';
      html += T('<div style="font-size:12.5px;color:#bae6fd;"><strong>Tarif:</strong> ') + formatRichText(it.recipeSummary) + '</div>';
      html += '<div style="font-size:13px;color:#e2e8f0;">' + formatRichText(it.effect) + '</div>';
      html += T('<div style="font-size:12px;color:var(--emerald);"><strong>İlerleme Yolu:</strong> ') + formatRichText(it.feedsInto) + '</div>';
      html += '</div>';
    });
    html += '</div>';
    html += T('<h4 style="margin:6px 0 8px;font-size:13px;color:var(--text-secondary);text-transform:uppercase;">Fargo\'s Mutant Mod Balıkçılık QoL</h4>');
    html += '<ul class="sw-list">';
    (ff.mutantQol || []).forEach((q) => {
      html += '<li>' + formatRichText(q) + '</li>';
    });
    html += '</ul></article>';

    html += '</div>';
    container.innerHTML = html;
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll('.nav-tab').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    document.querySelectorAll('.tab-panel').forEach((panel) => {
      const match = panel.id === 'tab-' + tabName;
      panel.hidden = !match;
      panel.classList.toggle('active', match);
    });
  }

  function selectBoss(bossId, optionalBuildIdx) {
    const boss = getBossById(bossId);
    state.selectedBossId = boss.id;
    if (typeof optionalBuildIdx === 'number' && boss.builds[optionalBuildIdx]) {
      state.selectedBuildIdx = optionalBuildIdx;
    } else {
      state.selectedBuildIdx = getPrimaryBuildForBoss(boss, state.difficulty, state.selectedClass).origIdx;
    }
    copyBuildToCustomScorer(boss, state.selectedBuildIdx);
    renderSidebar();
    renderBossDetail();
  }

  function bindEvents() {
    // Difficulty Switcher
    document.querySelectorAll('.diff-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const nextDiff = btn.dataset.diff;
        if (!nextDiff || nextDiff === state.difficulty) return;
        setDifficulty(nextDiff);
        const boss = getBossById(state.selectedBossId);
        state.selectedBuildIdx = getPrimaryBuildForBoss(boss, state.difficulty, state.selectedClass).origIdx;
        copyBuildToCustomScorer(boss, state.selectedBuildIdx);
        updateDifficultyUI();
        renderSidebar();
        renderBossDetail();

        // Sync calculator difficulty
        state.calc.diffKey = nextDiff;
        const dMeta = DATA.meta.difficulties[nextDiff] || DATA.meta.difficulties.eternity;
        state.calc.kDiff = dMeta.defMult;
        const diffSel = document.getElementById('calc-diff');
        if (diffSel) diffSel.value = nextDiff;
        populateCalcPresets();
        applyCalcPreset();
      });
    });

    // Global Class Switcher
    document.querySelectorAll('.class-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const nextClass = btn.dataset.class;
        if (!nextClass || !CLASS_META[nextClass] || nextClass === state.selectedClass) return;
        state.selectedClass = nextClass;
        saveClassFilter(nextClass);
        const boss = getBossById(state.selectedBossId);
        state.selectedBuildIdx = getPrimaryBuildForBoss(boss, state.difficulty, state.selectedClass).origIdx;
        copyBuildToCustomScorer(boss, state.selectedBuildIdx);
        updateClassUI();
        renderSidebar();
        renderBossDetail();
      });
    });

    // Compact Mode Toggle
    const compactBtn = document.getElementById('compact-toggle-btn');
    if (compactBtn) {
      compactBtn.addEventListener('click', () => {
        state.compactMode = !state.compactMode;
        saveBool(STORAGE_COMPACT, state.compactMode);
        updateCompactUI();
        if (state.compactMode && state.activeTab !== 'bosses') {
          switchTab('bosses');
        }
        renderBossDetail();
      });
    }

    // Navigation Tabs
    document.querySelectorAll('.nav-tab').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    // Reset Boss Progress
    const resetBtn = document.getElementById('reset-progress-btn');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        if (state.defeated.size === 0) return;
        state.defeated.clear();
        saveSet(STORAGE_DEFEATED, state.defeated);
        renderProgress();
        renderSidebar();
        renderBossDetail();
      });
    }

    // Global Search
    const searchInput = document.getElementById('global-search');
    const searchClear = document.getElementById('search-clear');
    const searchDropdown = document.getElementById('search-dropdown');

    if (searchInput) {
      searchInput.addEventListener('input', () => {
        state.searchQuery = searchInput.value;
        renderSidebar();
        renderSearchDropdown();
      });
      searchInput.addEventListener('focus', () => {
        if (state.searchQuery.trim()) renderSearchDropdown();
      });
    }

    if (searchClear) {
      searchClear.addEventListener('click', () => {
        state.searchQuery = '';
        if (searchInput) searchInput.value = '';
        renderSidebar();
        renderSearchDropdown();
      });
    }

    if (searchDropdown) {
      searchDropdown.addEventListener('click', (e) => {
        const itemBtn = e.target.closest('[data-search-boss]');
        if (!itemBtn) return;
        const bId = itemBtn.dataset.searchBoss;
        const bIdx = itemBtn.dataset.searchBuild !== undefined ? Number(itemBtn.dataset.searchBuild) : undefined;
        switchTab('bosses');
        selectBoss(bId, bIdx);
        searchDropdown.hidden = true;
      });
    }

    document.addEventListener('click', (e) => {
      const wrap = document.getElementById('global-search-wrap');
      if (wrap && !wrap.contains(e.target) && searchDropdown) {
        searchDropdown.hidden = true;
      }
    });

    // Sidebar delegation
    const sidebar = document.getElementById('sidebar-groups');
    if (sidebar) {
      sidebar.addEventListener('click', (e) => {
        const checkBtn = e.target.closest('[data-check-boss]');
        if (checkBtn) {
          e.stopPropagation();
          const bId = checkBtn.dataset.checkBoss;
          if (state.defeated.has(bId)) state.defeated.delete(bId);
          else state.defeated.add(bId);
          saveSet(STORAGE_DEFEATED, state.defeated);
          renderProgress();
          renderSidebar();
          if (bId === state.selectedBossId) renderBossDetail();
          return;
        }

        const toggleBtn = e.target.closest('[data-toggle-stage]');
        if (toggleBtn) {
          const st = toggleBtn.dataset.toggleStage;
          state.collapsedStages[st] = !state.collapsedStages[st];
          renderSidebar();
          return;
        }

        const row = e.target.closest('[data-boss-id]');
        if (row) {
          selectBoss(row.dataset.bossId);
        }
      });
    }

    // Boss Detail delegation (including Compact Mode & Custom Build Scorer)
    const detail = document.getElementById('boss-detail');
    if (detail) {
      detail.addEventListener('click', (e) => {
        if (e.target.closest('.wiki-link')) return;

        const buildBtn = e.target.closest('[data-select-build]');
        if (buildBtn) {
          state.selectedBuildIdx = Number(buildBtn.dataset.selectBuild);
          renderBossDetail();
          return;
        }

        const jumpUndef = e.target.closest('[data-jump-undefeated]');
        if (jumpUndef && !jumpUndef.disabled) {
          const nextUndef = DATA.bosses.find((b) => !state.defeated.has(b.id));
          if (nextUndef) {
            selectBoss(nextUndef.id);
            window.scrollTo({ top: 0, behavior: 'smooth' });
          }
          return;
        }

        const jumpBtn = e.target.closest('[data-jump-boss]');
        if (jumpBtn && !jumpBtn.disabled && jumpBtn.dataset.jumpBoss) {
          selectBoss(jumpBtn.dataset.jumpBoss);
          window.scrollTo({ top: 0, behavior: 'smooth' });
          return;
        }

        const defBtn = e.target.closest('[data-toggle-defeated]');
        if (defBtn) {
          const bId = defBtn.dataset.toggleDefeated;
          if (state.defeated.has(bId)) state.defeated.delete(bId);
          else state.defeated.add(bId);
          saveSet(STORAGE_DEFEATED, state.defeated);
          renderProgress();
          renderSidebar();
          renderBossDetail();
          return;
        }

        if (e.target.closest('[data-swap-toggle]')) {
          state.swapOpen = !state.swapOpen;
          renderBossDetail();
          return;
        }

        if (e.target.closest('[data-swap-reset]')) {
          state.swap = null;
          refreshSwap();
          return;
        }

        if (e.target.closest('[data-swap-apply]')) {
          state.swap.advice.steps.forEach((s) => {
            if (s.key === 'mount') state.swap.gear.mount[0] = s.new;
            else if (s.slot < 0) state.swap.gear[s.key] = s.new; // armor or reforges, the whole list
            else state.swap.gear[s.key][s.slot] = s.new;
          });
          refreshSwap();
          return;
        }

        const lock = e.target.closest('[data-swap-lock]');
        if (lock) {
          const slot = lock.dataset.swapLock;
          if (state.swap.locks.delete(slot)) return void refreshSwap();
          state.swap.locks.add(slot);
          const [key, i] = slot.split(':');
          state.banned.delete(state.swap.gear[key][i]); // wanted and banned at once makes no sense
          saveSet(STORAGE_BANNED, state.banned);
          refreshSwap();
          return;
        }

        const ban = e.target.closest('[data-swap-ban]');
        if (ban) {
          banItem(ban.dataset.swapBan);
          return;
        }

        const unban = e.target.closest('[data-swap-unban]');
        if (unban) {
          state.banned.delete(unban.dataset.swapUnban);
          saveSet(STORAGE_BANNED, state.banned);
          refreshSwap();
          return;
        }

        if (e.target.closest('[data-swap-retry]')) {
          state.swap.error = '';
          refreshSwap();
          return;
        }

        const toggleCustom = e.target.closest('[data-toggle-custom-scorer]');
        if (toggleCustom) {
          state.customScorerOpen = !state.customScorerOpen;
          renderBossDetail();
          return;
        }

        const copyBtn = e.target.closest('[data-copy-template]');
        if (copyBtn) {
          const boss = getBossById(state.selectedBossId);
          copyBuildToCustomScorer(boss, Number(copyBtn.dataset.copyTemplate));
          renderBossDetail();
        }
      });

      detail.addEventListener('change', (e) => {
        if (e.target.matches('[data-swap-reforge]')) {
          state.swap.gear.reforges[Number(e.target.dataset.swapReforge)] = e.target.value;
          refreshSwap();
          return;
        }
        const pick = e.target.closest('[data-swap-slot], [data-swap-ban-input]');
        const q = pick && pick.value.trim().toLowerCase();
        if (!q) return;
        const names = [...pick.list.options].map((o) => o.value);
        const hits = names.filter((n) => n.toLowerCase().includes(q));
        const name = names.find((n) => n.toLowerCase() === q) || (hits.length === 1 && hits[0]);
        if (!name) {
          if (q === pick.defaultValue.toLowerCase()) return;
          pick.setCustomValidity(hits.length ? hits.length + T(' eşya uyuyor, listeden birini seç.') : pick.dataset.swapSlot ? T('Bu slota uyan böyle bir eşya yok.') : T('Bu bossta böyle bir eşya yok.'));
          pick.reportValidity();
          return;
        }
        if (!pick.dataset.swapSlot) return banItem(name);
        const empty = SWAP_SLOTS.some((s) => s.empty === name);
        state.swap.gear[pick.dataset.swapSlot][Number(pick.dataset.swapIdx)] = empty ? '' : name;
        // What the reader picks is locked; an emptied slot waits for advice, but going on foot is a choice
        const slot = pick.dataset.swapSlot + ':' + pick.dataset.swapIdx;
        if (empty && pick.dataset.swapSlot !== 'mount') state.swap.locks.delete(slot);
        else state.swap.locks.add(slot);
        if (state.banned.delete(name)) saveSet(STORAGE_BANNED, state.banned);
        refreshSwap();
      });

      // The browser lists only what matches the text in the box, so a click empties it to show every item
      detail.addEventListener('click', (e) => {
        if (!e.target.matches('[data-swap-slot]') || e.target.value !== e.target.defaultValue) return;
        e.target.placeholder = e.target.defaultValue;
        e.target.value = '';
      });
      detail.addEventListener('input', (e) => {
        if (e.target.matches('[data-swap-slot], [data-swap-ban-input]')) e.target.setCustomValidity('');
      });
      detail.addEventListener('focusout', (e) => {
        if (e.target.matches('[data-swap-slot]')) e.target.value = e.target.defaultValue;
      });

      // Live slider updates for Custom Build Scorer without full re-render
      detail.addEventListener('input', (e) => {
        const slider = e.target.closest('.custom-slider');
        if (!slider) return;
        const key = slider.dataset.cbKey;
        const suffix = slider.dataset.cbSuffix || '';
        const val = Number(slider.value);
        state.customBuild[key] = val;

        const valLabel = document.getElementById('cb-val-' + key);
        if (valLabel) valLabel.textContent = val + suffix;

        const boss = getBossById(state.selectedBossId);
        const winnerEntry = getWinnerForBoss(boss, state.difficulty);
        const customRes = computeCustomBuildScore(boss, state.difficulty);
        const delta = customRes.total - winnerEntry.scoreObj.total;
        const resultsBox = document.getElementById('custom-scorer-results');
        if (resultsBox) {
          resultsBox.innerHTML = renderCustomScorerResultsInner(customRes, winnerEntry, delta);
        }
      });
    }

    // Calculator bindings
    const syncRangeNum = (rangeId, numId, valId, prop, suffix) => {
      const r = document.getElementById(rangeId);
      const n = document.getElementById(numId);
      const v = document.getElementById(valId);
      const update = (val) => {
        const parsed = Math.max(Number(n.min) || 0, Math.min(Number(n.max) || 2000, Number(val) || 0));
        state.calc[prop] = parsed;
        r.value = String(Math.min(Number(r.max), parsed));
        n.value = String(parsed);
        if (v) v.textContent = parsed + (suffix || '');
        renderCalculator();
      };
      if (r) r.addEventListener('input', () => update(r.value));
      if (n) n.addEventListener('input', () => update(n.value));
    };

    syncRangeNum('calc-raw-dmg-range', 'calc-raw-dmg', 'calc-raw-dmg-val', 'rawDamage', '');
    syncRangeNum('calc-def-range', 'calc-def', 'calc-def-val', 'defense', '');
    syncRangeNum('calc-dr-range', 'calc-dr', 'calc-dr-val', 'dr', '%');

    // v2 Calculator: Net Regen, Cross Necklace, Defenseless
    const regenR = document.getElementById('calc-regen-range');
    const regenN = document.getElementById('calc-regen');
    const regenV = document.getElementById('calc-regen-val');
    const updateRegen = (val) => {
      const parsed = Math.max(0, Math.min(100, Number(val) || 0));
      state.calc.regen = parsed;
      if (regenR) regenR.value = String(Math.min(30, parsed));
      if (regenN) regenN.value = String(parsed);
      if (regenV) regenV.textContent = '+' + parsed.toFixed(1) + ' HP/s';
      renderCalculator();
    };
    if (regenR) regenR.addEventListener('input', () => updateRegen(regenR.value));
    if (regenN) regenN.addEventListener('input', () => updateRegen(regenN.value));

    const crossCb = document.getElementById('calc-cross');
    if (crossCb) {
      crossCb.addEventListener('change', () => {
        state.calc.crossNecklace = crossCb.checked;
        renderCalculator();
      });
    }

    const defenselessCb = document.getElementById('calc-defenseless');
    if (defenselessCb) {
      defenselessCb.addEventListener('change', () => {
        state.calc.defenseless = defenselessCb.checked;
        renderCalculator();
      });
    }

    const diffSel = document.getElementById('calc-diff');
    if (diffSel) {
      diffSel.addEventListener('change', () => {
        state.calc.diffKey = diffSel.value;
        const dMeta = DATA.meta.difficulties[diffSel.value] || DATA.meta.difficulties.eternity;
        state.calc.kDiff = dMeta.defMult;
        populateCalcPresets();
        applyCalcPreset();
      });
    }

    const stageGroup = document.getElementById('calc-stage-group');
    if (stageGroup) {
      stageGroup.addEventListener('click', (e) => {
        const b = e.target.closest('[data-calc-stage]');
        if (!b) return;
        state.calc.stage = b.dataset.calcStage;
        stageGroup.querySelectorAll('.seg-btn').forEach((x) => x.classList.toggle('active', x === b));
        renderCalculator();
      });
    }

    const debuffSel = document.getElementById('calc-debuff');
    if (debuffSel) {
      debuffSel.addEventListener('change', () => {
        state.calc.debuff = debuffSel.value;
        renderCalculator();
      });
    }

    const slotsGroup = document.getElementById('calc-slots-group');
    if (slotsGroup) {
      slotsGroup.addEventListener('click', (e) => {
        const b = e.target.closest('[data-slots]');
        if (!b) return;
        state.calc.slots = Number(b.dataset.slots);
        slotsGroup.querySelectorAll('.seg-btn').forEach((x) => x.classList.toggle('active', x === b));
        renderCalculator();
      });
    }

    const hpGroup = document.getElementById('calc-hp-group');
    if (hpGroup) {
      hpGroup.addEventListener('click', (e) => {
        const b = e.target.closest('[data-hp]');
        if (!b) return;
        state.calc.hp = Number(b.dataset.hp);
        hpGroup.querySelectorAll('.seg-btn').forEach((x) => x.classList.toggle('active', x === b));
        renderCalculator();
      });
    }

    const presetSel = document.getElementById('calc-preset');
    if (presetSel) presetSel.addEventListener('change', applyCalcPreset);

    // Soul Tree checklist delegation
    const treeEl = document.getElementById('tree-content');
    if (treeEl) {
      treeEl.addEventListener('click', (e) => {
        if (e.target.closest('.wiki-link')) return;

        if (e.target.closest('[data-reset-souls]')) {
          state.craftedSouls.clear();
          saveSet(STORAGE_CRAFTED, state.craftedSouls);
          renderSoulTree();
          return;
        }

        const nodeBtn = e.target.closest('[data-craft-node]');
        if (!nodeBtn) return;
        const name = nodeBtn.dataset.craftNode;
        if (state.craftedSouls.has(name)) state.craftedSouls.delete(name);
        else state.craftedSouls.add(name);
        saveSet(STORAGE_CRAFTED, state.craftedSouls);
        renderSoulTree();
      });
    }

    // 30'lu Sonsuz İksir checklist delegation
    const potionsEl = document.getElementById('potions-content');
    if (potionsEl) {
      potionsEl.addEventListener('click', (e) => {
        if (e.target.closest('.wiki-link')) return;

        if (e.target.closest('[data-reset-potions]')) {
          state.potions.clear();
          saveSet(STORAGE_POTIONS, state.potions);
          renderPotionsChecklist();
          return;
        }

        const potBtn = e.target.closest('[data-toggle-potion]');
        if (!potBtn) return;
        const name = potBtn.dataset.togglePotion;
        if (state.potions.has(name)) state.potions.delete(name);
        else state.potions.add(name);
        saveSet(STORAGE_POTIONS, state.potions);
        renderPotionsChecklist();
      });
    }

    // Farming & Arc Guide checklist delegation
    const farmingEl = document.getElementById('farming-content');
    if (farmingEl) {
      farmingEl.addEventListener('click', (e) => {
        if (e.target.closest('.wiki-link')) return;

        if (e.target.closest('[data-reset-arcs]')) {
          state.arcSteps.clear();
          saveSet(STORAGE_ARC_STEPS, state.arcSteps);
          renderFarmingTab();
          return;
        }

        const stepEl = e.target.closest('[data-toggle-arc-step]');
        if (!stepEl) return;
        const stepId = stepEl.dataset.toggleArcStep;
        if (state.arcSteps.has(stepId)) state.arcSteps.delete(stepId);
        else state.arcSteps.add(stepId);
        saveSet(STORAGE_ARC_STEPS, state.arcSteps);
        renderFarmingTab();
      });
    }

    // Fishing Tab filter delegation
    const fishingEl = document.getElementById('fishing-content');
    if (fishingEl) {
      fishingEl.addEventListener('input', (e) => {
        if (e.target.id === 'fish-search-input') {
          state.fishFilter.query = e.target.value;
          const tbody = document.getElementById('potion-fish-tbody');
          if (tbody) tbody.innerHTML = renderPotionFishRows();
        }
      });
      fishingEl.addEventListener('click', (e) => {
        const stBtn = e.target.closest('[data-fish-stage]');
        if (!stBtn) return;
        state.fishFilter.stage = stBtn.dataset.fishStage;
        fishingEl.querySelectorAll('[data-fish-stage]').forEach((b) => b.classList.toggle('active', b === stBtn));
        const tbody = document.getElementById('potion-fish-tbody');
        if (tbody) tbody.innerHTML = renderPotionFishRows();
      });
    }
  }

  // =========================================================================
  // INIT
  // =========================================================================

  function init() {
    const emblem = document.getElementById('brand-emblem');
    if (emblem) {
      emblem.innerHTML = renderSprite('Soul of Eternity', 'soul', 28);
    }

    setDifficulty(state.difficulty);
    const firstBoss = DATA.bosses[0];
    state.selectedBuildIdx = getPrimaryBuildForBoss(firstBoss, state.difficulty, state.selectedClass).origIdx;
    copyBuildToCustomScorer(firstBoss, state.selectedBuildIdx);

    updateClassUI();
    updateCompactUI();
    renderProgress();
    renderSidebar();
    renderBossDetail();
    renderVanillaTab();
    renderMechanicsTab();
    populateCalcPresets();
    renderCalculator();
    renderSoulTree();
    renderPotionsChecklist();
    renderFarmingTab();
    renderFishingTab();
    bindEvents();
  }

  init();
})();
