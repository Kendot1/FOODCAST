import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import ts from "typescript";

// Source-only fictional regression. Transpile exactly the Product.tsx analysis
// callback and its selection-reset effect; no Product render or real I/O.
const source = readFileSync(new URL("../app/client/Product.tsx", import.meta.url), "utf8");
const ast = ts.createSourceFile("Product.tsx", source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
const products = ast.statements.filter(s => ts.isFunctionDeclaration(s) && s.name?.text === "Product");
assert.equal(products.length, 1);
const statements = products[0].body.statements;
const declarations = statements.flatMap(s => ts.isVariableStatement(s) ? Array.from(s.declarationList.declarations) : []);
const generators = declarations.filter(d => ts.isIdentifier(d.name) && d.name.text === "generateAnalysis");
assert.equal(generators.length, 1);
assert(ts.isArrowFunction(generators[0].initializer));
const resetEffects = statements.filter(s => {
  if (!ts.isExpressionStatement(s) || !ts.isCallExpression(s.expression)) return false;
  const call = s.expression;
  return ts.isIdentifier(call.expression) && call.expression.text === "useEffect" &&
    call.arguments[0]?.getText(ast).includes("activeAnalysis.current += 1");
});
assert.equal(resetEffects.length, 1);
const resetCall = resetEffects[0].expression;
assert(ts.isArrowFunction(resetCall.arguments[0]));
assert.equal(resetCall.arguments[1].getText(ast), "[id, researchMode, chartPeriod]");
const raw = [
  "function createGenerator({product, historicalPreview, researchMode, displayedForecasts, chartPeriod, dailyAverageMode, researchOrigin, language}) {",
  "const " + generators[0].getText(ast) + "; return generateAnalysis; }",
  "function resetSelection() { (" + resetCall.arguments[0].getText(ast) + ")(); }",
  "exports.createGenerator = createGenerator; exports.resetSelection = resetSelection;"
].join("\n");
const compiled = ts.transpileModule(raw, {
  compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  reportDiagnostics: true
});
assert.equal(compiled.diagnostics.filter(d => d.category === ts.DiagnosticCategory.Error).length, 0);
function deferred() {
  let resolve, reject;
  const promise = new Promise((a, b) => { resolve = a; reject = b; });
  return { promise, resolve, reject };
}
async function flush() { for (let i = 0; i < 8; i++) await Promise.resolve(); }
function selection(label, overrides = {}) {
  return {
    product: { name: "Fictional " + label, variant: "Demo variation", currentPrice: 11, forecastOriginDate: "2026-01-01", lastActualDate: "2025-12-31" },
    historicalPreview: undefined, researchMode: false,
    displayedForecasts: [{ predicted_price: 12, periodLabel: "Fictional target interval", date: "2026-01-02" }],
    chartPeriod: "weekly", dailyAverageMode: false, researchOrigin: undefined, language: "en",
    ...overrides
  };
}
function mockAnalysis() {
  const activeAnalysis = { current: 0 };
  const newsCalls = [], analyzeCalls = [], updates = [], loggedErrors = [];
  const state = { reasoning: null, analyzing: false, expanded: "fixture" };
  const exports = {};
  let forbidden = 0;
  const fail = () => { forbidden += 1; throw new Error("Unexpected fixture IO"); };
  vm.runInNewContext(compiled.outputText, {
    exports, activeAnalysis,
    setIsAnalyzing(value) { state.analyzing = value; updates.push(["loading", value]); },
    setAiReasoning(value) { state.reasoning = value; updates.push(["reasoning", value]); },
    setExpandedDate(value) { state.expanded = value; updates.push(["expanded", value]); },
    fetchNews(limit) { assert.equal(limit, 3); const task = deferred(); newsCalls.push(task); return task.promise; },
    fetch(path, init) {
      // This is a mocked function, not global fetch. Exactly the existing route.
      assert.equal(path, "/api/analyze"); assert.equal(init.method, "POST");
      assert.equal(init.headers["Content-Type"], "application/json");
      const task = deferred(); analyzeCalls.push({ task, payload: JSON.parse(init.body), serialized: init.body });
      return task.promise;
    },
    console: { error: (...args) => loggedErrors.push(String(args[0])), log: fail },
    window: undefined, document: undefined, process: undefined, require: fail
  }, { timeout: 1000 });
  function start(value) { return exports.createGenerator(value)(); }
  async function ready(index, news = []) {
    newsCalls[index].resolve(news); await flush();
  }
  function succeed(index, reasoning) {
    analyzeCalls[index].task.resolve({ ok: true, json: async () => ({ reasoning }) });
  }
  function reject(index) {
    analyzeCalls[index].task.reject(new Error("Fictional request rejected"));
  }
  function reset() { exports.resetSelection(); }
  return { start, ready, succeed, reject, reset, activeAnalysis, newsCalls, analyzeCalls, state, updates, loggedErrors, forbidden: () => forbidden };
}
const newer = selection("B", { chartPeriod: "monthly" });
test("retired product response cannot clear a newer selected horizon's loading state", async () => {
  const f = mockAnalysis(), old = f.start(selection("A"));
  await f.ready(0); assert.equal(f.analyzeCalls.length, 1);
  f.reset(); const current = f.start(newer);
  await f.ready(1); assert.equal(f.analyzeCalls.length, 2);
  assert.equal(f.state.analyzing, true);
  f.succeed(0, "Fictional old reasoning"); await old;
  assert.equal(f.state.reasoning, null);
  assert.equal(f.state.analyzing, true, "retired finally must not stop the newer spinner");
  f.succeed(1, "Fictional new reasoning"); await current;
  assert.equal(f.state.reasoning, "Fictional new reasoning"); assert.equal(f.state.analyzing, false);
  assert.equal(f.forbidden(), 0);
});
test("retired failed request cannot clear active generation loading", async () => {
  const f = mockAnalysis(), old = f.start(selection("A")); await f.ready(0);
  f.reset(); const current = f.start(newer); await f.ready(1);
  f.reject(0); await old;
  assert.equal(f.state.analyzing, true); assert.equal(f.state.reasoning, null);
  f.succeed(1, "Current after error"); await current;
  assert.equal(f.state.reasoning, "Current after error"); assert.equal(f.state.analyzing, false);
  assert.equal(f.forbidden(), 0);
});
test("news that completes after selection retirement cannot initiate an avoidable stale provider request", async () => {
  const f = mockAnalysis(), old = f.start(selection("A"));
  f.reset(); const current = f.start(newer); await f.ready(1);
  assert.equal(f.analyzeCalls.length, 1); assert.equal(f.analyzeCalls[0].payload.productName, "Fictional B (Demo variation)");
  await f.ready(0);
  assert.equal(f.analyzeCalls.length, 1, "retired news result must not start another provider call");
  await old; assert.equal(f.state.analyzing, true); assert.equal(f.state.reasoning, null);
  f.succeed(0, "Current with no stale provider"); await current;
  assert.equal(f.state.analyzing, false); assert.equal(f.state.reasoning, "Current with no stale provider");
  assert.equal(f.forbidden(), 0);
});
test("newest of two rapid same-selection actions owns loading and reasoning", async () => {
  const f = mockAnalysis(), old = f.start(selection("same")); await f.ready(0);
  const current = f.start(selection("same")); await f.ready(1);
  f.succeed(0, "Earlier action"); await old;
  assert.equal(f.state.analyzing, true); assert.equal(f.state.reasoning, null);
  f.succeed(1, "Latest action"); await current;
  assert.equal(f.state.reasoning, "Latest action"); assert.equal(f.state.analyzing, false); assert.equal(f.forbidden(), 0);
});
test("a retired delayed response body cannot clear the newer spinner or replace reasoning", async () => {
  const f = mockAnalysis(), old = f.start(selection("A")); await f.ready(0);
  const body = deferred(); f.analyzeCalls[0].task.resolve({ ok: true, json: () => body.promise });
  await flush(); f.reset(); const current = f.start(newer); await f.ready(1);
  body.resolve({ reasoning: "Late parsed body" }); await old;
  assert.equal(f.state.reasoning, null); assert.equal(f.state.analyzing, true);
  f.succeed(1, "New parsed body"); await current;
  assert.equal(f.state.reasoning, "New parsed body"); assert.equal(f.state.analyzing, false); assert.equal(f.forbidden(), 0);
});
test("newer completed reasoning cannot be overwritten by an older response", async () => {
  const f = mockAnalysis(), old = f.start(selection("A")); await f.ready(0);
  f.reset(); const current = f.start(newer); await f.ready(1);
  f.succeed(1, "Newest completed"); await current;
  f.succeed(0, "Retired completed"); await old;
  assert.equal(f.state.reasoning, "Newest completed"); assert.equal(f.state.analyzing, false); assert.equal(f.forbidden(), 0);
});
test("selection reset and retired news rejection never restore old reasoning or change new-generation loading", async () => {
  const f = mockAnalysis(), old = f.start(selection("A"));
  f.reset(); assert.equal(f.state.analyzing, false); assert.equal(f.state.reasoning, null); assert.equal(f.state.expanded, null);
  const current = f.start(newer); await f.ready(1); f.newsCalls[0].reject(new Error("Fictional old news failure")); await old;
  assert.equal(f.analyzeCalls.length, 1); assert.equal(f.state.analyzing, true);
  f.succeed(0, "New reasoning"); await current;
  assert.equal(f.state.reasoning, "New reasoning"); assert.equal(f.state.analyzing, false); assert.equal(f.forbidden(), 0);
});
test("unavailable or ineligible analysis never increments generation or initiates news/provider work", async () => {
  const f = mockAnalysis();
  for (const value of [
    selection("no product", { product: null }), selection("historical", { historicalPreview: {} }),
    selection("research", { researchMode: true }), selection("no forecast", { displayedForecasts: [] }),
    selection("bad price", { displayedForecasts: [{ predicted_price: Number.NaN }] }),
    selection("bad price", { displayedForecasts: [{ predicted_price: Infinity }] })
  ]) await f.start(value);
  assert.equal(f.newsCalls.length, 0); assert.equal(f.analyzeCalls.length, 0); assert.equal(f.activeAnalysis.current, 0);
  assert.deepEqual(f.updates, []); assert.equal(f.forbidden(), 0);
});
test("current provider request keeps exact existing horizon, price, origin, target, variant and news payload", async () => {
  const f = mockAnalysis(), current = f.start(selection("A"));
  await f.ready(0, [{ title: "Fictional headline", excerpt: "Fictional excerpt" }]);
  assert.deepEqual(f.analyzeCalls[0].payload, {
    productName: "Fictional A (Demo variation)", currentPrice: 11, predictedPrice: 12,
    newsContext: "Forecast horizon: weekly; origin: 2026-01-01; target: Fictional target interval.\n- Fictional headline: Fictional excerpt",
    language: "en"
  });
  f.succeed(0, "Current payload"); await current;
  assert.equal(f.state.reasoning, "Current payload"); assert.equal(f.state.analyzing, false); assert.equal(f.forbidden(), 0);
});
test("current daily-average origin and no-news fallback preserve existing payload; current failures release loading", async () => {
  const f = mockAnalysis();
  const current = f.start(selection("standard", { product: { ...selection("standard").product, variant: "Standard" }, dailyAverageMode: true, researchOrigin: "2026-02-01", displayedForecasts: [{ predicted_price: 12, date: "2026-02-02" }], chartPeriod: "daily", language: "tl" }));
  await f.ready(0);
  assert.deepEqual(f.analyzeCalls[0].payload, {
    productName: "Fictional standard", currentPrice: 11, predictedPrice: 12,
    newsContext: "Forecast horizon: daily; origin: 2026-02-01; target: 2026-02-02.\nNo recent news available.",
    language: "tl"
  });
  f.reject(0); await current; assert.equal(f.state.analyzing, false);
  const failedNews = f.start(selection("news failure")); f.newsCalls[1].reject(new Error("Fictional failure")); await failedNews;
  assert.equal(f.analyzeCalls.length, 1); assert.equal(f.state.analyzing, false);
  const nonOK = f.start(selection("provider failure")); await f.ready(2);
  f.analyzeCalls[1].task.resolve({ ok: false }); await nonOK;
  assert.equal(f.state.analyzing, false); assert.equal(f.state.reasoning, null);
  assert.equal(f.forbidden(), 0);
});
