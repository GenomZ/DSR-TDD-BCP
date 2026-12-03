// Allure 3 reads these settings from the folder it runs in.
export default {
  name: "Testing class",
  output: "./allure-report",                  // where the report goes
  historyPath: "./allure-history.jsonl",      // one line per report: the trend graph
  plugins: {
    // singleFile: the report is one index.html that opens without a server
    awesome: { options: { singleFile: true, reportLanguage: "en", groupBy: ["feature"] } },
  },
};
