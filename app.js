'use strict';
const $ = id => document.getElementById(id);
const data = JSON.parse($('bundle').textContent);
const inputs = Object.keys(data.input.properties);
const terms = ['keyword', 'tag', 'location'];
const formats = {
  json: ['input.json', 'Paste into the Actor’s JSON input.'],
  python: ['jobs.py', 'Preview by default. Add --run for a paid call.'],
  shell: ['jobs.sh', 'Runs a paid request with APIFY_TOKEN.']
};
let mode = 'json', selected, body, matches, generated;

function el(tag, value) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  return node;
}

function read() {
  const values = {};
  for (const key of terms) {
    const value = $(key).value.trim().replace(/\s+/gu, ' ');
    if (/<[^>]*>|&(?:#\d+|#x[\da-f]+|[a-z]+);/i.test(value))
      throw Error('Use plain text without markup or HTML entities.');
    values[key] = value;
  }
  const n = $('maxResults').valueAsNumber;
  const {minimum, maximum} = data.input.properties.maxResults;
  if (!Number.isInteger(n) || n < minimum || n > maximum)
    throw Error('Enter a whole number from 1 to 500.');
  return {...values, maxResults:n};
}

function trace(row, filters) {
  const text = {...row, tags:row.tags.join(' ')};
  const reasons = [];
  for (const filter of terms) {
    const query = filters[filter];
    if (!query) continue;
    const keys = {keyword:['title','company','location','description','tags'], tag:['tags'], location:['location']}[filter];
    const found = keys.filter(k => text[k]?.toLowerCase().includes(query.toLowerCase()));
    if (found.length) {
      for (const key of found) reasons.push([key, text[key], query]);
    } else {
      // The Actor searches one space-joined string, so phrases can span fields.
      const joined = keys.map(k => text[k] || '').join(' ');
      if (!joined.toLowerCase().includes(query.toLowerCase())) return null;
      reasons.push(['combined text', joined, query]);
    }
  }
  return reasons;
}

function renderTrace() {
  matches = data.rows.map(row => ({row, why:trace(row, body)})).filter(item => item.why);
  const shown = matches.slice(0, body.maxResults);
  if (!shown.some(item => item.row === selected)) selected = shown[0]?.row;
  $('count').textContent = matches.length+' of '+data.rows.length+' match · '+shown.length+' shown';
  $('trace').replaceChildren();
  if (!shown.length) $('trace').append(el('p','No sample matches. Clear a filter or reset to Python. Live results can differ.'));
  for (const {row,why} of shown) {
    const button = el('button');
    button.className = 'job';
    button.setAttribute('aria-pressed', row === selected);
    const title = el('span',row.title);
    title.append(el('small',row.company));
    const area = el('span',row.location || 'Unspecified');
    area.append(el('small',row.tags.join(', ')));
    const evidence = el('span',why.length ? '' : 'All filters empty');
    evidence.className = 'reason';
    for (const [field, text, query] of why) {
      const i = text.toLowerCase().indexOf(query.toLowerCase());
      const line = el('span',field+' · '+text.slice(0,i));
      line.append(el('mark',text.slice(i,i+query.length)),text.slice(i+query.length));
      evidence.append(line,el('br'));
    }
    button.append(title,area,evidence,el('em',row === selected ? 'Selected' : 'Inspect'));
    button.onclick = () => {
      selected = row;
      $('schema').value = 'row';
      $('find').value = '';
      renderTrace();
      renderFields();
      $('record').focus();
    };
    $('trace').append(button);
  }
}

function renderFields() {
  const key = $('schema').value;
  const details = $('details');
  const current = selected && {...selected, search:Object.fromEntries(terms.map(k=>[k,body[k] || null]))};
  const notes = {
    row:'15 fields inferred from the Actor code. The Store overview lists scraped_at, while rows use posted_at.',
    raw:'Fictional output with the active filters. Empty filters appear as null.',
    input:'Published input schema. The explorer uses a smaller limit of five for the first call.',
    dataset:'Published overview columns only. This view does not define the complete row.',
    output:'Published link template for the default dataset.'
  };
  $('record').textContent = key === 'row' || key === 'raw' ? current?.title || 'Output fields' : $('schema').selectedOptions[0].text;
  $('note').textContent = notes[key];
  $('find').hidden = key !== 'row';
  details.replaceChildren();
  if (key !== 'row') {
    const value = key === 'raw' ? current : data[key];
    details.append(el('pre',value ? JSON.stringify(value,null,2) : 'Select a matching sample to view its JSON.'));
    return;
  }
  for (const [name,spec] of Object.entries(data.row.properties)) {
    if (!name.includes($('find').value.trim().toLowerCase())) continue;
    const prop = el('div');
    prop.className = 'prop';
    const label = el('span',name);
    label.className = 'key';
    label.append(el('small',[spec.type].flat().join(' or ')));
    prop.append(label,el('code',current ? JSON.stringify(current[name]) : 'No row'),el('p',spec.description));
    details.append(prop);
  }
  if (!details.childElementCount) details.append(el('p','No field with that name. Try salary or search.'));
}

function update() {
  $('copy').textContent = 'Copy';
  $('estimate').className = '';
  $('hint').textContent = formats[mode][1];
  try {
    body = read();
  } catch (error) {
    $('estimate').className = 'error';
    $('estimate').textContent = error.message;
    $('copy').disabled = $('save').disabled = true;
    $('code').textContent = 'Fix the filters to generate a request.';
    $('trace').replaceChildren();
    $('count').textContent = 'Preview paused';
    selected = null;
    renderFields();
    return;
  }
  $('copy').disabled = $('save').disabled = false;
  const cap = ((300 * body.maxResults + 5) / 100000).toFixed(5);
  $('estimate').textContent = 'Free plan estimate up to $'+cap+' for one start and '+body.maxResults+' result'+(body.maxResults === 1 ? '' : 's')+'.';
  const json = JSON.stringify(body,null,2);
  generated = mode === 'json' ? json : data[mode].replace('@CAP@',cap).replace('@API@',data.api).replace('@BODY@',()=>json);
  $('code').replaceChildren();
  for (const part of generated.split(/("(?:keyword|tag|location|maxResults)"(?=:))/g))
    $('code').append(part.endsWith('"') && part.startsWith('"') ? el('span',part) : part);
  $('code').scrollTop = 0;
  renderTrace();
  renderFields();
}

function reset() {
  inputs.forEach(key => { $(key).value = data.defaults[key]; });
  selected = null;
  $('schema').value = 'row';
  $('find').value = '';
  update();
}
$('record').tabIndex = -1;
$('reset').onclick = reset;
$('find').oninput = $('schema').onchange = renderFields;
inputs.forEach(key => { $(key).oninput = update; });
document.querySelectorAll('[data-mode]').forEach(button => {
  button.onclick = () => {
    mode = button.dataset.mode;
    document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b === button));
    update();
  };
});
$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(generated);
    $('copy').textContent = 'Copied';
  } catch {
    const range = document.createRange();
    range.selectNodeContents($('code'));
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    $('hint').textContent = 'Text selected. Use your device’s Copy command.';
  }
};
$('save').onclick = () => {
  const a = el('a');
  a.download = formats[mode][0];
  a.href = URL.createObjectURL(new Blob([generated],{type:'text/plain;charset=utf-8'}));
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
reset();
