'use strict';

const API = '';               // same-origin
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const money = n => (n == null ? '—' : '$' + n.toFixed(2));

const state = {
  postal: 'M5E 0C5',
  products: [],
  selectedProduct: null,
  basket: new Map(),          // product_id -> {product, qty}
  meta: null,
  category: 'all',            // single-item filter
  basketCategory: 'all',      // basket catalog filter
};

const CAP = 90;               // max chips/tiles shown before "refine" hint
const catLabel = c => c === 'all' ? 'All' : c.replace('-', ' ');

// Curated "popular items" shown on first load (before any search/filter),
// spanning departments so the landing view feels useful, not just produce.
const POPULAR = [
  'milk-2pct-4l', 'eggs-dozen', 'bread-white', 'bananas-lb', 'chicken-breast-lb',
  'ground-beef-lb', 'salmon-fillet-lb', 'rice-basmati-2kg', 'onions-3lb', 'potatoes-10lb',
  'tomatoes-lb', 'apples-gala-lb', 'avocado-each', 'cheddar-400g', 'butter-454g',
  'greek-yogurt-750g', 'paneer-340g', 'coffee-ground-300g', 'orange-juice-175', 'olive-oil-1l',
  'spaghetti-900g', 'sugar-2kg', 'flour-ap-2.5kg', 'toor-dal', 'bacon-375g',
  'frozen-pizza', 'laundry-detergent-2l', 'toilet-paper-12', 'shampoo-400ml', 'dish-soap-740ml',
];

async function api(path, opts) {
  const res = await fetch(API + path, opts);
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || res.statusText);
  return res.json();
}

/* ------------------------------------------------------------------ init */
async function init() {
  wireTabs();
  wirePostal();
  wireBasketControls();

  try {
    state.meta = await api('/api/meta');
    renderDataBanner(state.meta.data_source);
  } catch (e) { /* non-fatal */ }

  const { products } = await api('/api/products');
  state.products = products;

  const cats = (state.meta && state.meta.categories) || [];
  buildCategoryButtons('#categoryFilter', cats, 'category', renderChips);
  buildCategoryButtons('#basketCategoryFilter', cats, 'basketCategory', renderCatalog);

  renderChips();
  renderCatalog();
  $('#productSearch').addEventListener('input', renderChips);
  $('#basketSearch').addEventListener('input', renderCatalog);
}

/* --------------------------------------------------------- category filter */
function buildCategoryButtons(sel, cats, stateKey, onChange) {
  const box = $(sel);
  const all = ['all', ...cats];
  box.innerHTML = all.map(c =>
    `<button class="cat-btn ${state[stateKey] === c ? 'active' : ''}" data-cat="${c}">${catLabel(c)}</button>`
  ).join('');
  $$('.cat-btn', box).forEach(b => b.addEventListener('click', () => {
    state[stateKey] = b.dataset.cat;
    $$('.cat-btn', box).forEach(x => x.classList.toggle('active', x.dataset.cat === b.dataset.cat));
    onChange();
  }));
}

function filterProducts(query, category) {
  const q = (query || '').toLowerCase().trim();
  return state.products.filter(p =>
    (category === 'all' || p.category === category) &&
    (!q || p.name.toLowerCase().includes(q) || p.category.toLowerCase().includes(q)));
}

/* ------------------------------------------------------------ data banner */
function renderDataBanner(src) {
  if (!src) return;
  const b = $('#dataBanner');
  b.hidden = false;
  b.innerHTML = `<span class="dot"></span><span><b>${src.label}.</b> ${src.note}</span>`;
}

/* -------------------------------------------------------------------- tabs */
function wireTabs() {
  $$('.tab').forEach(t => t.addEventListener('click', () => {
    $$('.tab').forEach(x => x.classList.remove('active'));
    t.classList.add('active');
    const tab = t.dataset.tab;
    $('#tab-single').hidden = tab !== 'single';
    $('#tab-basket').hidden = tab !== 'basket';
  }));
}

/* ----------------------------------------------------------------- postal */
function wirePostal() {
  const input = $('#postal');
  const apply = () => {
    state.postal = input.value.trim() || 'M5E 0C5';
    $('#postalNote').textContent = 'Updated — showing distances from ' + state.postal.toUpperCase();
    if (state.selectedProduct) runCompare(state.selectedProduct);
    if (state.basket.size) $('#compareBasket').disabled = false;
    if (!$('#basketResult').innerHTML.trim() === false) runBasket();
  };
  $('#applyPostal').addEventListener('click', apply);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') apply(); });
}

/* ------------------------------------------------------------ single item */
function renderChips() {
  const q = ($('#productSearch').value || '').trim();
  const isDefault = !q && state.category === 'all';
  const box = $('#productChips');

  let list;
  if (isDefault) {
    const byId = id => state.products.find(p => p.id === id);
    list = POPULAR.map(byId).filter(Boolean);
    $('#chipCount').textContent = `⭐ Popular items — search or pick a department to browse all ${state.products.length}`;
  } else {
    list = filterProducts(q, state.category);
    $('#chipCount').textContent = list.length
      ? `${list.length} item${list.length > 1 ? 's' : ''}${list.length > CAP ? ` — showing first ${CAP}, refine to see more` : ''}`
      : '';
  }
  const shown = list.slice(0, CAP);

  box.innerHTML = shown.map(p => `
    <button class="chip ${state.selectedProduct === p.id ? 'active' : ''}" data-id="${p.id}">
      <span>${p.icon}</span><span>${p.name}</span><span class="u">${p.unit}</span>
    </button>`).join('') || `<div class="empty-hint">No products match your search.</div>`;
  $$('.chip', box).forEach(c => c.addEventListener('click', () => runCompare(c.dataset.id)));
}

async function runCompare(productId) {
  state.selectedProduct = productId;
  renderChips();
  const out = $('#compareResult');
  out.innerHTML = `<div class="loading">Comparing prices…</div>`;
  try {
    const data = await api(`/api/compare?product_id=${encodeURIComponent(productId)}&postal=${encodeURIComponent(state.postal)}`);
    renderCompare(data);
  } catch (e) {
    out.innerHTML = `<div class="empty-hint">Couldn't load prices: ${e.message}</div>`;
  }
}

function renderCompare(d) {
  const inStock = d.offers.filter(o => o.in_stock);
  const cheapest = inStock.find(o => o.store_id === d.cheapest_store_id);
  const value = inStock.find(o => o.store_id === d.best_value_store_id);
  const savings = d.max_savings;

  const reco = `
    <div class="reco">
      <div class="reco-card cheapest">
        <span class="reco-emoji">💰</span>
        <div class="reco-label">Cheapest price</div>
        <div class="reco-store">${cheapest ? cheapest.store_name : '—'}</div>
        <div class="reco-price">${cheapest ? money(cheapest.price) : ''}</div>
        <div class="reco-meta">${cheapest ? `${cheapest.distance_km} km · ${cheapest.walk_min} min walk` : ''}</div>
      </div>
      <div class="reco-card value">
        <span class="reco-emoji">📍</span>
        <div class="reco-label">Best value near you</div>
        <div class="reco-store">${value ? value.store_name : '—'}</div>
        <div class="reco-price">${value ? money(value.price) : ''}</div>
        <div class="reco-meta">${value ? `${value.distance_km} km · ${value.walk_min} min walk` : ''}</div>
      </div>
    </div>`;

  const head = `<div class="result-head">Prices for <strong>${d.product.icon} ${d.product.name}</strong>
    <span style="color:var(--text-dim)">(${d.product.unit})</span> near <strong>${d.postal.toUpperCase()}</strong>
    ${savings != null && savings > 0 ? `<span class="savings-tag">Save up to ${money(savings)}</span>` : ''}
    ${!d.exact_match ? ' · <span style="color:var(--gold)">approx. location</span>' : ''}</div>`;

  const rows = d.offers.map((o, i) => {
    const badges = [];
    if (o.store_id === d.cheapest_store_id) badges.push('<span class="badge green">Cheapest</span>');
    if (o.store_id === d.best_value_store_id && o.store_id !== d.cheapest_store_id)
      badges.push('<span class="badge indigo">Best value</span>');
    const cls = o.store_id === d.cheapest_store_id ? 'best'
      : (o.store_id === d.best_value_store_id ? 'value-best' : '');
    return `
      <div class="store-row ${o.in_stock ? cls : 'out'}">
        <div class="rank">${o.in_stock ? '#' + (i + 1) : '—'}</div>
        <div class="store-main">
          <div class="store-name">${o.store_name} ${badges.join(' ')}</div>
          <div class="store-addr">${o.address} · ${o.hours}</div>
        </div>
        <div class="store-dist"><b>${o.distance_km} km</b><br>${o.walk_min} min walk</div>
        <div class="price ${o.in_stock ? '' : 'na'}">${o.in_stock ? money(o.price) : 'Not carried'}</div>
      </div>`;
  }).join('');

  $('#compareResult').innerHTML = reco + head + `<div class="store-list">${rows}</div>`;
}

/* ----------------------------------------------------------------- basket */
function renderCatalog() {
  const q = $('#basketSearch') ? $('#basketSearch').value : '';
  const list = filterProducts(q, state.basketCategory).slice(0, CAP);
  const box = $('#basketCatalog');
  box.innerHTML = list.map(p => `
    <div class="cat-item" data-id="${p.id}">
      <span class="ic">${p.icon}</span>
      <div><div class="nm">${p.name}</div><div class="un">${p.unit}</div></div>
      <span class="plus">＋</span>
    </div>`).join('') || `<div class="empty-hint">No items match.</div>`;
  $$('.cat-item', box).forEach(el => el.addEventListener('click', () => addToBasket(el.dataset.id)));
}

function addToBasket(id) {
  const p = state.products.find(x => x.id === id);
  if (!p) return;
  const entry = state.basket.get(id) || { product: p, qty: 0 };
  entry.qty += 1;
  state.basket.set(id, entry);
  renderBasket();
}

function changeQty(id, delta) {
  const entry = state.basket.get(id);
  if (!entry) return;
  entry.qty += delta;
  if (entry.qty <= 0) state.basket.delete(id);
  renderBasket();
}

function renderBasket() {
  const list = $('#basketList');
  const count = [...state.basket.values()].reduce((s, e) => s + e.qty, 0);
  $('#basketCount').textContent = count;
  $('#compareBasket').disabled = state.basket.size === 0;
  if (!state.basket.size) {
    list.innerHTML = `<div class="basket-empty">Add items from the left to build your list.</div>`;
    return;
  }
  list.innerHTML = [...state.basket.values()].map(({ product: p, qty }) => `
    <div class="bl-row">
      <span class="ic">${p.icon}</span>
      <span class="nm">${p.name}</span>
      <span class="qty">
        <button data-id="${p.id}" data-d="-1">−</button>
        <span>${qty}</span>
        <button data-id="${p.id}" data-d="1">＋</button>
      </span>
    </div>`).join('');
  $$('.qty button', list).forEach(b =>
    b.addEventListener('click', () => changeQty(b.dataset.id, +b.dataset.d)));
}

function wireBasketControls() {
  $('#clearBasket').addEventListener('click', () => { state.basket.clear(); renderBasket(); $('#basketResult').innerHTML = ''; });
  $('#compareBasket').addEventListener('click', runBasket);
  renderBasket();
}

async function runBasket() {
  if (!state.basket.size) return;
  const out = $('#basketResult');
  out.innerHTML = `<div class="loading">Totalling your basket at each store…</div>`;
  const items = [...state.basket.values()].map(({ product, qty }) => ({ product_id: product.id, qty }));
  try {
    const data = await api('/api/basket', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ postal: state.postal, items }),
    });
    renderBasketResult(data);
  } catch (e) {
    out.innerHTML = `<div class="empty-hint">Couldn't compare basket: ${e.message}</div>`;
  }
}

function renderBasketResult(d) {
  const cheapest = d.stores.find(s => s.store_id === d.cheapest_store_id);
  const head = `<div class="result-head" style="margin-top:6px">Basket of <strong>${d.item_count} item(s)</strong>
    near <strong>${d.postal.toUpperCase()}</strong>
    ${d.max_savings != null && d.max_savings > 0 ? `<span class="savings-tag">Save up to ${money(d.max_savings)} vs. priciest</span>` : ''}</div>`;

  const winner = cheapest ? `
    <div class="reco" style="grid-template-columns:1fr">
      <div class="reco-card cheapest">
        <span class="reco-emoji">🏆</span>
        <div class="reco-label">Cheapest full basket</div>
        <div class="reco-store">${cheapest.store_name}</div>
        <div class="reco-price">${money(cheapest.subtotal)}</div>
        <div class="reco-meta">${cheapest.distance_km} km · ${cheapest.walk_min} min walk · ${cheapest.address}</div>
      </div>
    </div>` : '';

  const stores = d.stores.map(s => {
    const cls = s.store_id === d.cheapest_store_id ? 'best' : '';
    const lines = s.lines.map(ln => `
      <div class="bline ${ln.in_stock ? '' : 'miss'}">
        <span>${ln.icon}</span>
        <span class="nm">${ln.name} ${ln.qty > 1 ? '×' + ln.qty : ''} <span style="color:var(--text-dim)">(${ln.unit})</span></span>
        <span class="lt">${ln.in_stock ? money(ln.line_total) : 'not carried'}</span>
      </div>`).join('');
    const miss = s.missing_count ? `<span class="badge" style="background:#fee2e2;color:#991b1b">${s.missing_count} missing</span>` : '';
    return `
      <div class="bstore ${cls}">
        <div class="bstore-head">
          <div>
            <div class="store-name">${s.store_name} ${s.store_id === d.cheapest_store_id ? '<span class="badge green">Cheapest</span>' : ''} ${miss}</div>
            <div class="store-addr">${s.distance_km} km · ${s.walk_min} min walk · ${s.hours}</div>
          </div>
          <div class="bstore-total">${money(s.subtotal)}</div>
        </div>
        <div class="bstore-detail">${lines}<div class="toggle">▲ hide items</div></div>
      </div>`;
  }).join('');

  $('#basketResult').innerHTML = head + winner + stores;
  $$('.bstore-head').forEach(h => h.addEventListener('click', () => h.parentElement.classList.toggle('open')));
}

init();
