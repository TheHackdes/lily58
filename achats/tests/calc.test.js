const test = require('node:test');
const assert = require('node:assert');
const { compute } = require('../calc.js');

const base = (id, vendor, qty, price, extra = {}) =>
  ({ id, vendor, qty, price, currency: vendor === 'cn' ? 'USD' : 'EUR', group: 'g1', scenarios: ['x'], ...extra });

const data = () => ({
  meta: { usd_eur: 0.5, vat: 0.2, duty_eur: 3, duty_max_goods_eur: 150, handling_eur: 2 },
  vendors: {
    cn: { name: 'CN', outside_eu: true, shipping_eur: 10 },
    eu: { name: 'EU', outside_eu: false, shipping_eur: 5 },
  },
  items: [
    base('a', 'cn', 10, 1),
    base('b', 'cn', 2, 5),
    base('c', 'cn', 1, 4, { group: 'g2', option: 'oled' }),
    base('d', 'eu', 1, 12),
    base('e', 'eu', 1, null),
    base('f', 'cn', 1, 99, { case: 'ergo' }),
    base('g', 'cn', 1, 99, { scenarios: ['autre'] }),
  ],
  print: {
    modes: {
      service: { petg_per_g: 0.1, tpu_per_g: 0.2, min_order: 10 },
      filament: { petg_per_g: 0.01, tpu_per_g: 0.03, min_order: 0 },
    },
    jobs: [
      { id: 'keycaps', grams: 85, tpu_grams: 0 },
      { id: 'sine', grams: 100, tpu_grams: 5 },
      { id: 'ergo', grams: 500, tpu_grams: 0 },
    ],
  },
});

const opts = (o = {}) => ({ scenario: 'x', case: 'sine', printMode: 'service', oled: true, shipping: {}, ...o });
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} != ${b}`);
const vendor = (r, id) => r.vendors.find(v => v.id === id);

test('hors UE : TVA sur marchandise et port, frais par catégorie', () => {
  const v = vendor(compute(data(), opts()), 'cn');
  near(v.goodsHT, 12); near(v.vat, 4.4); near(v.fees, 10); near(v.total, 36.4);
});

test('option décochée : une catégorie en moins', () => {
  near(vendor(compute(data(), opts({ oled: false })), 'cn').total, 29);
});

test('au-delà de 150 EUR : plus de droit forfaitaire', () => {
  const d = data();
  d.items = [base('z', 'cn', 1, 400)];
  const v = vendor(compute(d, opts()), 'cn');
  near(v.fees, 2); near(v.total, 254);
});

test('UE : prix TTC, pas de frais d import', () => {
  const v = vendor(compute(data(), opts()), 'eu');
  near(v.goodsHT, 10); near(v.vat, 2); near(v.fees, 0); near(v.total, 17);
});

test('impression : masse, TPU et minimum de commande', () => {
  near(compute(data(), opts()).print.cost, 19.5);
  near(compute(data(), opts({ printMode: 'filament' })).print.cost, 2);
});

test('total général et éléments à chiffrer', () => {
  const r = compute(data(), opts());
  near(r.total, 72.9);
  assert.deepStrictEqual(r.missing, ['e']);
});

test('port saisi à la main, port inconnu signalé', () => {
  near(vendor(compute(data(), opts({ shipping: { eu: 8 } })), 'eu').total, 20);
  assert.ok(compute(data(), opts({ shipping: { eu: null } })).missing.includes('port:eu'));
});

test('choix du type de switch', () => {
  const d = data();
  d.items = [base('t', 'eu', 1, 12, { switches: 'tactile' }), base('l', 'eu', 1, 24, { switches: 'lineaire' })];
  near(vendor(compute(d, opts({ switches: 'tactile' })), 'eu').total, 17);
  near(vendor(compute(d, opts({ switches: 'lineaire' })), 'eu').total, 29);
});

test('article décoché : retiré du prix et des frais, toujours affiché', () => {
  const v = vendor(compute(data(), opts({ excluded: ['c'] })), 'cn');
  near(v.total, 29);
  assert.deepStrictEqual(v.items.map(i => i.id), ['a', 'b', 'c']);
  assert.deepStrictEqual(v.bought.map(i => i.id), ['a', 'b']);
});

test('boutique entièrement décochée : ni port, ni douane, ni alerte', () => {
  const r = compute(data(), opts({ excluded: ['a', 'b', 'c', 'e'], shipping: { cn: null } }));
  const v = vendor(r, 'cn');
  near(v.total, 0); near(v.shipping, 0); near(v.fees, 0);
  assert.deepStrictEqual(r.missing, []);
  near(r.total, 17 + 19.5);
});

test('un rôle décoché vaut pour tous les articles équivalents', () => {
  const d = data();
  d.items = [base('m1', 'eu', 1, 12, { role: 'mcu' }), base('m2', 'eu', 1, 24, { role: 'mcu', scenarios: ['y'] })];
  for (const scenario of ['x', 'y']) near(vendor(compute(d, opts({ scenario, excluded: ['mcu'] })), 'eu').total, 0);
});

test('impression décochée : minimum de commande seulement si on imprime', () => {
  near(compute(data(), opts({ excluded: ['sine'] })).print.cost, 10);
  near(compute(data(), opts({ excluded: ['sine', 'keycaps'] })).print.cost, 0);
});

test('carte soudée ou démontable : un seul jeu de pièces compté', () => {
  const d = data();
  d.items = [base('s', 'eu', 1, 12, { mount: 'soudee' }), base('p', 'eu', 1, 24, { mount: 'demontable' })];
  near(vendor(compute(d, opts({ mount: 'soudee' })), 'eu').total, 17);
  near(vendor(compute(d, opts({ mount: 'demontable' })), 'eu').total, 29);
});

test('pièce réservée au montage sans écran', () => {
  const d = data();
  d.items = [base('bas', 'eu', 1, 24, { option: 'oled' }), base('paire', 'eu', 1, 12, { without: 'oled' })];
  near(vendor(compute(d, opts({ oled: true })), 'eu').total, 29);
  near(vendor(compute(d, opts({ oled: false })), 'eu').total, 17);
});
