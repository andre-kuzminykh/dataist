/* Где лежит собранная страница и куда складывать снимки. Другая папка: OUT=/путь node act.js */
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
const OUT = path.resolve(process.env.OUT || '/tmp/2027-essay'), ROOT = path.resolve(__dirname, '../../../..');
fs.mkdirSync(OUT + '/shots', { recursive: true });
module.exports = { OUT, ROOT, PAGE: pathToFileURL(OUT + '/artifact.html').href, TABS: pathToFileURL(OUT + '/tabs.html').href };
