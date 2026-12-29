// Runs the tracker page's own counting code and prints JSON. Usage: node gaps.js page.html jobs.json options
const fs = require("fs");
const [, , page, jobs, options] = process.argv;
const code = fs.readFileSync(page, "utf8").split("/* gaps:start")[1].split("/* gaps:end */")[0];
const run = new Function("jobs", "options", "/*" + code + "; return computeGaps(jobs, options);");
console.log(JSON.stringify(run(JSON.parse(fs.readFileSync(jobs, "utf8")), JSON.parse(options || "{}"))));
