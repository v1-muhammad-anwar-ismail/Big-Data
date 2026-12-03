const fs = require('fs');
const database = db.getSiblingDB('uas_bigdata');

database.issue_summaries.drop();
database.ml_predictions.drop();

const summaries = JSON.parse(fs.readFileSync('/tmp/mongo_issue_summaries.json', 'utf8'));
const preds = JSON.parse(fs.readFileSync('/tmp/mongo_ml_predictions.json', 'utf8'));

const resSum = database.issue_summaries.insertMany(summaries);
const resPred = database.ml_predictions.insertMany(preds);

print('Inserted issue_summaries:', Object.keys(resSum.insertedIds).length);
print('Inserted ml_predictions :', Object.keys(resPred.insertedIds).length);
print('=== COUNT DOCUMENTS ===');
print('issue_summaries countDocuments =', database.issue_summaries.countDocuments());
print('ml_predictions countDocuments  =', database.ml_predictions.countDocuments());

print('=== SAMPLE READ: issue_summaries (5 keywords) ===');
printjson(
  database.issue_summaries
    .find(
      {},
      {
        _id: 0,
        keyword: 1,
        active_days: 1,
        peak_date: 1,
        peak_volume: 1,
        decay_rate_3d_pct: 1,
        discussion_ratio: 1,
      }
    )
    .sort({ peak_volume: -1 })
    .toArray()
);

print('=== AGGREGATION READ: ml_predictions per keyword ===');
printjson(
  database.ml_predictions
    .aggregate([
      {
        $group: {
          _id: {
            keyword: '$keyword',
            actual: '$actual_class',
            predicted: '$predicted_class',
          },
          count: { $sum: 1 },
        },
      },
      { $sort: { '_id.keyword': 1, count: -1 } },
    ])
    .toArray()
);
