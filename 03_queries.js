// 03 - MongoDB basics on the cleaned data:  mongosh --file 03_queries.js
db = db.getSiblingDB('library_a1');
const show = (title, result) => { print(`\n--- ${title}`); printjson(result); };

show('Q1 Count: documents per collection',
  { members: db.members.countDocuments(), books: db.books.countDocuments(), loans: db.loans.countDocuments() });

show('Q2 Filter: number of loans still active',
  db.loans.countDocuments({ status: 'active' }));

show('Q3 Filter + projection: first 5 Technology books, title and price only',
  db.books.find({ genre: 'Technology' }, { _id: 0, title: 1, price_inr: 1 }).sort({ title: 1 }).limit(5).toArray());

show('Q4 Sorting + limit: 5 most expensive books',
  db.books.find({}, { _id: 0, title: 1, genre: 1, price_inr: 1 }).sort({ price_inr: -1, title: 1 }).limit(5).toArray());

show('Q5 Embedded field filter: members living in Pune (count + first 5)', {
  total: db.members.countDocuments({ 'address.city': 'Pune' }),
  first5: db.members.find({ 'address.city': 'Pune' }, { _id: 0, member_id: 1, name: 1 }).sort({ member_id: 1 }).limit(5).toArray()
});

show('Q6 Date range: loans issued in January 2026',
  db.loans.countDocuments({ issue_date: { $gte: new Date('2026-01-01'), $lt: new Date('2026-02-01') } }));

show('Q7 Relationship (two-step): who borrowed loan L00001, and which book?', (() => {
  const loan = db.loans.findOne({ loan_id: 'L00001' });
  return { loan_id: loan.loan_id,
    member: db.members.findOne({ member_id: loan.member_id }).name,
    book: db.books.findOne({ book_id: loan.book_id }).title,
    status: loan.status };
})());

show('Q8 Relationship ($lookup): loans per genre', db.loans.aggregate([
  { $lookup: { from: 'books', localField: 'book_id', foreignField: 'book_id', as: 'book' } },
  { $unwind: '$book' },
  { $group: { _id: '$book.genre', loans: { $sum: 1 } } },
  { $sort: { loans: -1, _id: 1 } }
]).toArray());

show('Q9 Relationship ($lookup): top 5 members by total fines', db.loans.aggregate([
  { $group: { _id: '$member_id', loans: { $sum: 1 }, total_fine_inr: { $sum: '$fine_inr' } } },
  { $sort: { total_fine_inr: -1, _id: 1 } },
  { $limit: 5 },
  { $lookup: { from: 'members', localField: '_id', foreignField: 'member_id', as: 'member' } },
  { $unwind: '$member' },
  { $project: { _id: 0, name: '$member.name', type: '$member.membership_type', loans: 1, total_fine_inr: 1 } }
]).toArray());
