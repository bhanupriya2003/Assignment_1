// 01 - Create the database and insert the raw data.
// Run from this folder:  mongosh --file 01_create_insert.js
const fs = require('fs');
db = db.getSiblingDB('library_a1');
for (const name of ['members', 'books', 'loans', 'loans_rejected']) db.getCollection(name).drop();
for (const name of ['members', 'books', 'loans']) {
  const docs = JSON.parse(fs.readFileSync(`data/${name}_raw.json`, 'utf8'));
  db.getCollection(name).insertMany(docs);
  print(`${name}: inserted ${db.getCollection(name).countDocuments()} raw documents`);
}
