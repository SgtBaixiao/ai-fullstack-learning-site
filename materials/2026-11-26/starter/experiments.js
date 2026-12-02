'use strict';
const {createReadings, markRead, summarize} = require('./state.js');

const original = {title: '旧标题', progress: {isRead: false}};
const alias = original;
const shallow = {...original};
const separate = {...original, progress: {...original.progress}};
const linksBeforeChange = {aliasSameArticle: alias === original,
                          shallowSameArticle: shallow === original,
                          shallowSameProgress: shallow.progress === original.progress,
                          separateSameProgress: separate.progress === original.progress};
shallow.title = '复制件的标题';
shallow.progress.isRead = true;
console.log(JSON.stringify({copyExperiment: {linksBeforeChange, original, shallow, separate}}, null, 2));

const readings = createReadings();
const before = readings;
const beforeValues = JSON.stringify(before);
const after = markRead(readings, 11);
console.log(JSON.stringify({stateExperiment: {beforeValues: JSON.parse(beforeValues),
                          beforeNow: before, after, oldValuesPreserved: JSON.stringify(before) === beforeValues,
                          sameArray: before === after, sameArticle: before[0] === after[0],
                          sameProgress: before[0].progress === after[0].progress,
                          oldSummary: summarize(before), newSummary: summarize(after)}}, null, 2));
