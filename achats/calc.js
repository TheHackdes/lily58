'use strict';

const sum = values => values.reduce((a, b) => a + b, 0);

function lineHT(item, meta, vendor) {
  if (item.price === null) return null;
  const eur = item.qty * item.price * (item.currency === 'USD' ? meta.usd_eur : 1);
  // boutiques UE : prix affichés TTC ; hors UE : HT
  return vendor.outside_eu ? eur : eur / (1 + meta.vat);
}

function lineTTC(item, meta, vendor) {
  const ht = lineHT(item, meta, vendor);
  return ht === null ? null : ht * (1 + meta.vat);
}

// clé de la case à cocher, commune aux articles équivalents des deux scénarios
const keyOf = entry => entry.role || entry.id;
const isWanted = (entry, opts) => !(opts.excluded || []).includes(keyOf(entry));

function isSelected(item, opts) {
  return item.scenarios.includes(opts.scenario)
    && (!item.case || item.case === opts.case)
    && (!item.switches || item.switches === opts.switches)
    && (!item.mount || item.mount === opts.mount)
    && (!item.option || Boolean(opts[item.option]))
    && (!item.without || !opts[item.without]);
}

function vendorTotal(id, items, data, opts) {
  const meta = data.meta;
  const vendor = data.vendors[id];
  const bought = items.filter(i => isWanted(i, opts));
  const priced = bought.filter(i => i.price !== null);
  const goodsHT = sum(priced.map(i => lineHT(i, meta, vendor)));
  const typed = (opts.shipping || {})[id];
  const shippingRaw = bought.length === 0 ? 0 : typed === undefined ? vendor.shipping_eur : typed;
  const shipping = shippingRaw === null ? 0 : shippingRaw;
  let vat;
  let fees = 0;
  if (vendor.outside_eu) {
    const groups = new Set(priced.map(i => i.group)).size;
    const duty = goodsHT <= meta.duty_max_goods_eur ? meta.duty_eur : 0;
    fees = groups * (duty + meta.handling_eur);
    vat = (goodsHT + shipping) * meta.vat;
  } else {
    vat = goodsHT * meta.vat;
  }
  return { id, name: vendor.name, items, bought, goodsHT, shipping, shippingUnknown: shippingRaw === null, vat, fees, total: goodsHT + shipping + vat + fees };
}

function printCost(data, opts) {
  const mode = data.print.modes[opts.printMode];
  const jobs = data.print.jobs.filter(j => j.id === 'keycaps' || j.id === opts.case);
  const printed = jobs.filter(j => isWanted(j, opts));
  const raw = sum(printed.map(j => j.grams * mode.petg_per_g + j.tpu_grams * mode.tpu_per_g));
  return { jobs, cost: printed.length ? Math.max(raw, mode.min_order) : 0 };
}

function compute(data, opts) {
  const selected = data.items.filter(i => isSelected(i, opts));
  const vendors = Object.keys(data.vendors)
    .map(id => [id, selected.filter(i => i.vendor === id)])
    .filter(([, items]) => items.length > 0)
    .map(([id, items]) => vendorTotal(id, items, data, opts));
  const print = printCost(data, opts);
  const missing = [
    ...selected.filter(i => i.price === null && isWanted(i, opts)).map(i => i.id),
    ...vendors.filter(v => v.shippingUnknown).map(v => 'port:' + v.id),
  ];
  return { vendors, print, total: sum(vendors.map(v => v.total)) + print.cost, missing };
}

if (typeof module !== 'undefined') module.exports = { compute, lineHT, lineTTC, keyOf, isWanted };
