// Check the letter browser against the real manifest.
const fs = require('fs');
const data = JSON.parse(fs.readFileSync('site/data/songs.json', 'utf8'));
const songs = data.songs;

const LETTERS = '#ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');
function letterOf(str) {
  const t = String(str || '').trim();
  const a = t.match(/[a-z]/i);
  if (!a) return '#';
  const m = t.match(/[a-z0-9]/i);
  const c = m ? m[0].toUpperCase() : '#';
  return (c >= 'A' && c <= 'Z') ? c : a[0].toUpperCase();
}

for (const mode of ['artist', 'title']) {
  const key = s => (mode === 'artist' ? s.artist : s.title);
  const counts = {};
  for (const s of songs) {
    const L = letterOf(key(s));
    counts[L] = (counts[L] || 0) + 1;
  }
  console.log('\n=== ' + mode.toUpperCase() + ' mode — letter counts ===');
  console.log(LETTERS.map(L => L + ':' + (counts[L] || 0)).join('  '));

  const L = 'A';
  const groups = new Map();
  for (const s of songs.filter(s => letterOf(key(s)) === L)) {
    const k = s.artist || '—';
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(s);
  }
  const list = [...groups.entries()].map(([name, ss]) => ({ name, ss }))
    .sort((a, b) => b.ss.length - a.ss.length || a.name.localeCompare(b.name));
  console.log('--- letter A, ' + mode + ' mode: ' + list.length + ' groups ---');
  for (const g of list.slice(0, 8)) {
    console.log('  ' + g.name + '  — ' + g.ss.length + ' tabs: ' +
      g.ss.map(s => s.title).join(' | '));
  }
}

// every song must land in exactly one letter bucket
const seen = new Set();
for (const s of songs) {
  const L = letterOf(s.artist);
  if (!LETTERS.includes(L)) throw new Error('bad letter ' + L);
  seen.add(L);
}
const total = LETTERS.reduce((n, L) => n + songs.filter(s => letterOf(s.artist) === L).length, 0);
console.log('\nsongs: ' + songs.length + '  bucketed by artist: ' + total +
  '  letters used: ' + seen.size);
if (total !== songs.length) throw new Error('lost songs');
console.log('OK');
