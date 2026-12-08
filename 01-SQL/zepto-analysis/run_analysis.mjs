import { readFile, writeFile } from 'node:fs/promises';
import { PGlite } from '@electric-sql/pglite';

const db = new PGlite();
try {
  const sql = await readFile(new URL('./Zepto_SQL_data_analysis.sql', import.meta.url), 'utf8');
  const split = sql.indexOf('--data exploration');
  await db.exec(sql.slice(0, split));
  const raw = await readFile(new URL('./zepto_v2.csv', import.meta.url));
  await db.query(
    `COPY zepto(category,name,mrp,discountPercent,availableQuantity,discountedSellingPrice,
                  weightInGms,outOfStock,quantity) FROM '/dev/blob' WITH (FORMAT csv, HEADER true)`,
    [], { blob: new Blob([raw]) },
  );
  const results = await db.exec(sql.slice(split));
  const selects = results.filter(result => result.fields.length);
  if (selects.length !== 16 || selects[0].rows[0].count === 0) {
    throw new Error('Expected 16 populated statement result sets after import.');
  }
  const summary = (await db.query(`SELECT category, COUNT(*) skus,
    COUNT(*) FILTER(WHERE outOfStock) unavailable,
    ROUND(SUM(discountedSellingPrice * availableQuantity),2) AS sale_value,
    ROUND(AVG(discountPercent),2) AS avg_discount,
    SUM(weightInGms::bigint * availableQuantity) AS grams
    FROM zepto GROUP BY category ORDER BY sale_value DESC`)).rows;
  await writeFile(new URL('./query-results.json', import.meta.url),
    JSON.stringify({ postgresql: (await db.query('show server_version')).rows[0].server_version,
      statements: results.map(({fields, rows, affectedRows}) => ({
        columns: fields.map(field=>field.name), rows, affectedRows })), summary }, null, 2)+'\n');
  console.log(`Executed ${results.length} PostgreSQL statements across ${summary.length} categories.`);
} finally {
  await db.close();
}
