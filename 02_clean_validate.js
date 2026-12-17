// 02 - Clean and validate. Run once, after 01:  mongosh --file 02_clean_validate.js
db = db.getSiblingDB('library_a1');
const log = (msg, n) => print(`  ${msg}: ${n}`);
const counts = label => print(`${label}: members=${db.members.countDocuments()}  books=${db.books.countDocuments()}  loans=${db.loans.countDocuments()}  loans_rejected=${db.loans_rejected.countDocuments()}`);
counts('BEFORE');

print('\n1. Duplicates (same business ID) -> keep first, delete the rest');
for (const [c, key] of [['members','member_id'], ['books','book_id'], ['loans','loan_id']]) {
  const seen = new Set(); let n = 0;
  for (const d of db.getCollection(c).find().toArray()) {
    if (seen.has(d[key])) { db.getCollection(c).deleteOne({ _id: d._id }); n++; }
    else seen.add(d[key]);
  }
  log(`${c} duplicates deleted`, n);
}

print('\n2. Spelling / category variants -> canonical value');
function canon(c, field, allowed, typos) {
  let n = 0;
  for (const d of db.getCollection(c).find().toArray()) {
    let k = d[field].trim().toLowerCase();
    k = typos[k] || k;
    const good = allowed.find(a => a.toLowerCase() === k);
    if (!good) throw new Error(`Unmapped ${c}.${field}: ${d[field]}`);
    if (good !== d[field]) { db.getCollection(c).updateOne({ _id: d._id }, { $set: { [field]: good } }); n++; }
  }
  log(`${c}.${field} values fixed`, n);
}
canon('members', 'membership_type', ['Student','Faculty','Public'], { studnet: 'student', facluty: 'faculty' });
canon('books', 'genre', ['Fiction','Science','History','Technology','Business'], { sceince: 'science', buisness: 'business' });
canon('loans', 'status', ['returned','active','lost'], { retruned: 'returned' });

print('\n3. Missing values -> blank emails become null');
let blanks = 0;
for (const d of db.members.find().toArray()) {
  if (d.email === null || d.email.trim() === '') { db.members.updateOne({ _id: d._id }, { $set: { email: null } }); blanks++; }
}
log('members with no email (set to null, record kept)', blanks);

print('\n4. Inconsistent types -> numbers stored as text become numbers');
for (const [c, field] of [['books','price_inr'], ['loans','fine_inr']]) {
  let n = 0;
  for (const d of db.getCollection(c).find().toArray()) {
    if (typeof d[field] === 'string') { db.getCollection(c).updateOne({ _id: d._id }, { $set: { [field]: Number(d[field]) } }); n++; }
  }
  log(`${c}.${field} converted to number`, n);
}

print('\n5. Dates -> text (two different formats) becomes BSON Date');
function toDate(s) {
  const m = s.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
  const d = new Date((m ? `${m[3]}-${m[2]}-${m[1]}` : s) + 'T00:00:00Z');
  if (isNaN(d)) throw new Error('Bad date: ' + s);
  return d;
}
for (const [c, fields] of [['members',['join_date']], ['loans',['issue_date','due_date','return_date']]]) {
  let dmy = 0, converted = 0; const ops = [];
  for (const d of db.getCollection(c).find().toArray()) {
    const set = {};
    for (const f of fields) if (typeof d[f] === 'string') {
      if (d[f].includes('/')) dmy++;
      set[f] = toDate(d[f]); converted++;
    }
    if (Object.keys(set).length) ops.push({ updateOne: { filter: { _id: d._id }, update: { $set: set } } });
  }
  if (ops.length) db.getCollection(c).bulkWrite(ops);
  log(`${c}: date values converted`, converted);
  log(`${c}:   of which were DD/MM/YYYY`, dmy);
}

print('\n6. Invalid ranges in books -> impossible year set to null');
let years = 0;
for (const d of db.books.find().toArray()) {
  if (d.published_year < 1450 || d.published_year > 2026) {
    if (years < 3) print(`  e.g. ${d.book_id}: published_year ${d.published_year} -> null`);
    db.books.updateOne({ _id: d._id }, { $set: { published_year: null } }); years++;
  }
}
log('books.published_year set to null', years);

print('\n7. Broken references and invalid loans -> moved to loans_rejected');
const memberIds = new Set(db.members.find().toArray().map(d => d.member_id));
const bookIds = new Set(db.books.find().toArray().map(d => d.book_id));
let rejected = 0; const reasons = {};
for (const d of db.loans.find().sort({ loan_id: 1 }).toArray()) {
  let reason = null;
  if (!memberIds.has(d.member_id)) reason = `member_id ${d.member_id} does not exist`;
  else if (!bookIds.has(d.book_id)) reason = `book_id ${d.book_id} does not exist`;
  else if (d.return_date && d.return_date < d.issue_date) reason = 'return_date is before issue_date';
  else if (d.fine_inr < 0) reason = `negative fine (${d.fine_inr})`;
  if (reason) {
    const kind = reason.replace(/ [MB]\d+/, '').replace(/ \(.*\)/, '');
    reasons[kind] = (reasons[kind] || 0) + 1;
    db.loans_rejected.insertOne({ ...d, reject_reason: reason });
    db.loans.deleteOne({ _id: d._id }); rejected++;
  }
}
for (const [k, n] of Object.entries(reasons)) log(k, n);
log('loans moved to loans_rejected', rejected);

print('\n8. Unique indexes so duplicate IDs cannot come back');
db.members.createIndex({ member_id: 1 }, { unique: true });
db.books.createIndex({ book_id: 1 }, { unique: true });
db.loans.createIndex({ loan_id: 1 }, { unique: true });
print('  created on member_id, book_id, loan_id\n');
counts('AFTER');

print('\nFINAL VALIDATION (every line should be 0)');
const L = db.loans.find().toArray(), M = db.members.find().toArray(), B = db.books.find().toArray();
const dupes = (a, k) => a.length - new Set(a.map(d => d[k])).size;
log('duplicate IDs', dupes(L,'loan_id') + dupes(M,'member_id') + dupes(B,'book_id'));
log('broken references', L.filter(d => !memberIds.has(d.member_id) || !bookIds.has(d.book_id)).length);
log('non-Date issue_date', L.filter(d => !(d.issue_date instanceof Date)).length);
log('non-numeric fines or prices', L.filter(d => typeof d.fine_inr !== 'number').length + B.filter(d => typeof d.price_inr !== 'number').length);
log('return before issue', L.filter(d => d.return_date && d.return_date < d.issue_date).length);
log('returned without return_date', L.filter(d => d.status === 'returned' && !d.return_date).length);
