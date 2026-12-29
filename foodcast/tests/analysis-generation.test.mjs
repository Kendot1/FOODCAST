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
  return ts.isIdentifier(call.expression) && call.expression.text === "useLayoutEffect" &&
    call.arguments[0]?.getText(ast).includes("activeAnalysis.current += 1");
});
assert.equal(resetEffects.length, 1);
const resetCall = resetEffects[0].expression;
assert(ts.isArrowFunction(resetCall.arguments[0]));
assert.equal(resetCall.arguments[1].getText(ast), "[id, researchMode, chartPeriod, analysisEvidenceKey]");
const evidenceNames = ["analysisSelectedForecast", "analysisSelectedPrice", "analysisFreshProvenance", "analysisEvidenceKey"];
const evidenceDeclarations = evidenceNames.map(name => {
  const found = declarations.filter(d => ts.isIdentifier(d.name) && d.name.text === name);
  assert.equal(found.length, 1, name); return "const " + found[0].getText(ast) + ";";
});
const generatorParameters = "{id,product,historicalPreview,researchMode,displayedForecasts,chartPeriod,dailyAverageMode,researchOrigin,researchResult,language}";

const raw = [
  "function evidenceFor(" + generatorParameters + ") {", ...evidenceDeclarations, "return analysisEvidenceKey; }",
  "function createGenerator(" + generatorParameters + ") {", ...evidenceDeclarations,
  "const " + generators[0].getText(ast) + "; return generateAnalysis; }",
  "function resetSelection(analysisEvidenceKey) { return (" + resetCall.arguments[0].getText(ast) + ")(); }",
  "exports.createGenerator = createGenerator; exports.resetSelection = resetSelection; exports.evidenceFor = evidenceFor;"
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
    id: label, product: { id: label, name: "Fictional " + label, variant: "Demo variation", currentPrice: 11, forecastOriginDate: "2026-01-01", lastActualDate: "2025-12-31" },
    historicalPreview: undefined, researchMode: false,
    displayedForecasts: [{ predicted_price: 12, periodLabel: "Fictional target interval", date: "2026-01-02" }],
    chartPeriod: "weekly", dailyAverageMode: false, researchOrigin: undefined, language: "en",
    ...overrides
  };
}
function mockAnalysis() {
  const activeAnalysis = { current: 0 };
  const committedAnalysisEvidenceKey = { current: null };
  const newsCalls = [], analyzeCalls = [], updates = [], loggedErrors = [];
  const state = { reasoning: null, analyzing: false, expanded: "fixture", key:null };
  const exports = {};
  let forbidden = 0;
  const fail = () => { forbidden += 1; throw new Error("Unexpected fixture IO"); };
  vm.runInNewContext(compiled.outputText, {
    exports, activeAnalysis, committedAnalysisEvidenceKey,
    setAnalysisStateEvidenceKey(value) { state.key = value; },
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
  // start represents a direct callback on a currently committed fixture. Explicit
  // commit() exercises the exact effect and cleanup in the refresh cases below.
  let cleanup;
  function start(value) {
    committedAnalysisEvidenceKey.current = exports.evidenceFor(value);
    return exports.createGenerator(value)();
  }
  function commit(value) {
    if (cleanup) cleanup();
    cleanup = exports.resetSelection(exports.evidenceFor(value));
  }
  function captured(value) { return exports.createGenerator(value); }
  function rawStart(value) { return exports.createGenerator(value)(); }
  async function ready(index, news = []) {
    newsCalls[index].resolve(news); await flush();
  }
  function succeed(index, reasoning) {
    analyzeCalls[index].task.resolve({ ok: true, json: async () => ({ reasoning }) });
  }
  function reject(index) {
    analyzeCalls[index].task.reject(new Error("Fictional request rejected"));
  }
  function reset() { if (cleanup) cleanup(); cleanup = exports.resetSelection(null); }
  return { start, rawStart, commit, captured, keyFor: exports.evidenceFor, ready, succeed, reject, reset, activeAnalysis, newsCalls, analyzeCalls, state, updates, loggedErrors, committedAnalysisEvidenceKey, forbidden: () => forbidden };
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

const reasoningNames = ["marketReasoningForecast", "marketReasoningPrice",
  "marketReasoningAvailable", "marketReasoningText", "marketReasoningCanGenerate"];
const marketDeclarations = reasoningNames.map(name => {
  const found = declarations.filter(d => ts.isIdentifier(d.name) && d.name.text === name);
  assert.equal(found.length, 1, name); assert(found[0].initializer);
  return found[0].getText(ast);
});
function jsxAttribute(open, name) {
  return open.attributes.properties.find(a => ts.isJsxAttribute(a) && a.name.getText(ast) === name);
}
let reasoningParagraph, analysisButton;
function findMarketUI(node) {
  if (ts.isJsxElement(node)) {
    const open = node.openingElement;
    const id = jsxAttribute(open, "data-testid");
    if (open.tagName.getText(ast) === "p" && id?.initializer?.getText(ast) === '"market-reasoning-summary"') {
      assert.equal(reasoningParagraph, undefined); reasoningParagraph = node;
    }
    const click = jsxAttribute(open, "onClick");
    if (open.tagName.getText(ast) === "button" && click?.initializer?.getText(ast) === "{generateAnalysis}") {
      assert.equal(analysisButton, undefined); analysisButton = open;
    }
  }
  ts.forEachChild(node, findMarketUI);
}
findMarketUI(ast); assert(reasoningParagraph && analysisButton);
const renderedText = reasoningParagraph.children.filter(c => ts.isJsxExpression(c) && c.expression);
assert.equal(renderedText.length, 1);
const disabled = jsxAttribute(analysisButton, "disabled");
assert(disabled?.initializer && ts.isJsxExpression(disabled.initializer) && disabled.initializer.expression);
const marketCompiled = ts.transpileModule([
  "function marketUI({displayedForecasts,historicalPreview,researchMode,t}) {",
  ...marketDeclarations.map(d => "const " + d + ";"),
  "return {text: (" + renderedText[0].expression.getText(ast) + "), disabled: (" + disabled.initializer.expression.getText(ast) + ")}; }",
  "exports.marketUI = marketUI;"
].join("\n"), {
  compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022},
  reportDiagnostics: true,
});
assert.equal(marketCompiled.diagnostics.filter(d => d.category === ts.DiagnosticCategory.Error).length, 0);
function marketUI(displayedForecasts, opts = {}) {
  const out = {};
  vm.runInNewContext(marketCompiled.outputText, {exports:out, process:undefined, window:undefined, document:undefined, fetch:undefined, require:undefined}, {timeout:1000});
  return JSON.parse(JSON.stringify(out.marketUI({
    displayedForecasts, historicalPreview:undefined, researchMode:false,
    t: key => "lex:" + key, ...opts,
  })));
}
test("market card with zero selected-horizon rows says this period is unavailable and disables AI analysis", () => {
  assert.deepEqual(marketUI([]), {text:"lex:forecastPeriodUnavailable", disabled:true});
});
test("market card does not substitute a later available or generic value for an unavailable first row", () => {
  for (const price of [null, undefined, 0, -1, NaN, Infinity, "12"]) {
    assert.deepEqual(marketUI([{predicted_price:price,reasoning:"unverified generic claim"}, {predicted_price:12,reasoning:"later price"}]),
      {text:"lex:forecastPeriodUnavailable", disabled:true});
  }
});
test("market card repeats the exact first selected-row deterministic explanation", () => {
  const row = {predicted_price:12,reasoning:"Fictional first weekly result; compared with prior known price."};
  assert.deepEqual(marketUI([row, {predicted_price:50,reasoning:"Fictional other period"}]),
    {text:row.reasoning, disabled:false});
});
test("missing reasoning with a valid price uses its own exact price only", () => {
  for (const reasoning of [undefined, null, "", "   "]) {
    assert.deepEqual(marketUI([{predicted_price:12.5,reasoning}]), {text:"lex:predictedPrice: ₱12.50",disabled:false});
  }
});
test("historical and research rows remain visible but cannot initiate AI reasoning", () => {
  const rows = [{predicted_price:12,reasoning:"Fictional source-only explanation."}];
  for (const opts of [{historicalPreview:{}}, {researchMode:true}]) {
    assert.deepEqual(marketUI(rows, opts), {text:rows[0].reasoning,disabled:true});
  }
});
test("zero and negative selected forecast prices cannot enter provider or news path even through direct callback", async () => {
  const f=mockAnalysis();
  for (const predicted_price of [0,-5]) await f.start(selection("unavailable", {displayedForecasts:[{predicted_price}]}));
  assert.equal(f.newsCalls.length,0);
  assert.equal(f.analyzeCalls.length,0);
  assert.equal(f.activeAnalysis.current,0);
  assert.deepEqual(f.updates,[]);
});

// Render the actual outer JSX conditional, including available evidence-state gate,
// in a CPU-only VM. This adapts the independent review's 6-case oracle to exact R1.1 state.
const outerNames = [...reasoningNames, "marketReasoningDisplayCurrent", "marketReasoningLoading", "marketReasoningResult"];
const outerDeclarations = outerNames.map(name => {
  const found = declarations.filter(d => ts.isIdentifier(d.name) && d.name.text === name);
  assert.equal(found.length,1,name); return "const " + found[0].getText(ast) + ";";
});
let whole = [];
function findOuter(n) {
  if(ts.isConditionalExpression(n) && n.condition.getText(ast)==="marketReasoningLoading" && n.getText(ast).includes('market-reasoning-summary')) whole.push(n.getText(ast));
  ts.forEachChild(n,findOuter);
}
findOuter(ast); assert.equal(whole.length,1);
const outer = ts.transpileModule([
  "function ui({id,product,historicalPreview,researchMode,displayedForecasts,chartPeriod,dailyAverageMode,researchOrigin,researchResult,language,analysisStateEvidenceKey,t,aiReasoning,isAnalyzing,generateAnalysis}){",
  ...evidenceDeclarations, ...outerDeclarations, "return ("+whole[0]+");}", "exports.ui=ui;"
].join("\n"),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.React},reportDiagnostics:true});
assert.equal(outer.diagnostics.filter(x=>x.category===ts.DiagnosticCategory.Error).length,0);
function card(value,opts={}) {
  const exports={},React={createElement:(tag,props,...children)=>({tag,props,children})};let calls=0;
  vm.runInNewContext(outer.outputText,{exports,React,process:undefined,window:undefined,document:undefined,fetch:undefined,require:undefined},{timeout:1000});
  const result=exports.ui({...value,analysisStateEvidenceKey:null,aiReasoning:null,isAnalyzing:false,t:key=>"lex:"+key,generateAnalysis:()=>calls++,...opts});
  function find(n,pred){if(!n||typeof n!=="object")return;if(pred(n))return n;for(const c of n.children??[]){const x=find(c,pred);if(x)return x;}}
  function flatten(n){return !n?"":typeof n==="string"?n:(n.children??[]).map(flatten).join("").trim()}
  const summary=find(result,x=>x.props?.["data-testid"]==="market-reasoning-summary"),button=find(result,x=>x.tag==="button");
  return {summary:summary?flatten(summary):null,button:button?{disabled:button.props.disabled}:null,text:flatten(result),providerMockInvocations:calls};
}
const refreshOld = selection("same-id-horizon",{displayedForecasts:[{predicted_price:12,date:"2026-01-02",periodLabel:"Fictional selected week",reasoning:"Exact prior row."}]});
const refreshEmpty = {...refreshOld, displayedForecasts:[]};
const refreshNull = {...refreshOld, displayedForecasts:[{...refreshOld.displayedForecasts[0],predicted_price:null}]};
const refreshChanged = {...refreshOld, displayedForecasts:[{...refreshOld.displayedForecasts[0],predicted_price:14,reasoning:"Exact refreshed row."}]};
test("review whole card empty selected horizon shows unavailable and disabled action",()=>{
  const c=card(refreshEmpty);assert.equal(c.summary,"lex:forecastPeriodUnavailable");assert.equal(c.button.disabled,true);assert.equal(c.providerMockInvocations,0);
});
test("review same-horizon refresh without a row takes precedence over prior generated text",()=>{
  const f=mockAnalysis(); const c=card(refreshEmpty,{aiReasoning:"Fictional earlier forecast explanation",analysisStateEvidenceKey:f.keyFor(refreshOld)});
  assert.equal(c.summary,"lex:forecastPeriodUnavailable");assert.doesNotMatch(c.text,/earlier forecast explanation/);assert.equal(c.button.disabled,true);
});
test("review unavailable selected price takes precedence over a retired loading spinner",()=>{
  const f=mockAnalysis();const c=card(refreshNull,{isAnalyzing:true,analysisStateEvidenceKey:f.keyFor(refreshOld)});
  assert.equal(c.summary,"lex:forecastPeriodUnavailable");assert.equal(c.button.disabled,true);
});
test("review available selected price without explanation presents only its price",()=>{
  const c=card({...refreshOld,displayedForecasts:[{predicted_price:12.75}]});assert.equal(c.summary,"lex:predictedPrice: ₱12.75");assert.equal(c.button.disabled,false);
});
test("review historical and research valid row visible but no enabled provider action",()=>{
  for(const opts of [{historicalPreview:{}},{researchMode:true}]){
    const c=card({...refreshOld,...opts});assert.equal(c.summary,"Exact prior row.");assert.equal(c.button.disabled,true);
  }
});
test("review direct callback rejects absent/nonpositive first row despite later valid rows",async()=>{
  const f=mockAnalysis();
  for(const p of [undefined,null,"12",0,-1,NaN,Infinity])await f.start(selection("fictional",{displayedForecasts:[{predicted_price:p},{predicted_price:30}]}));
  assert.equal(f.newsCalls.length,0);assert.equal(f.analyzeCalls.length,0);assert.equal(f.activeAnalysis.current,0);
});
test("actual committed same-id and same-horizon evidence removal retires old news, prevents provider start and blocks captured old handler",async()=>{
 const f=mockAnalysis();f.commit(refreshOld);const oldHandler=f.captured(refreshOld),old=f.rawStart(refreshOld);assert.equal(f.newsCalls.length,1);assert(f.state.analyzing);
 f.commit(refreshEmpty);assert.equal(f.committedAnalysisEvidenceKey.current,null);assert.equal(f.state.key,null);assert.equal(f.state.analyzing,false);
 await oldHandler();assert.equal(f.newsCalls.length,1);
 await f.ready(0);await old;assert.equal(f.analyzeCalls.length,0);assert.equal(f.state.reasoning,null);assert.equal(f.state.analyzing,false);
});
test("actual committed same-horizon changed evidence retires pending provider; old completion cannot replace loading or reason for new evidence",async()=>{
 const f=mockAnalysis();f.commit(refreshOld);const old=f.rawStart(refreshOld);await f.ready(0);assert.equal(f.analyzeCalls.length,1);
 // Before the commit effect, actual render is already fenced by the evidence key.
 const pre=card(refreshChanged,{analysisStateEvidenceKey:f.state.key,isAnalyzing:f.state.analyzing,aiReasoning:"Prior evidence answer"});
 assert.equal(pre.summary,"Exact refreshed row.");assert.doesNotMatch(pre.text,/Prior evidence answer/);
 f.commit(refreshChanged);assert.notEqual(f.keyFor(refreshOld),f.keyFor(refreshChanged));
 const current=f.rawStart(refreshChanged);await f.ready(1);assert.equal(f.analyzeCalls.length,2);assert.equal(f.state.key,f.keyFor(refreshChanged));
 f.succeed(0,"Retired source response");await old;assert.equal(f.state.reasoning,null);assert.equal(f.state.analyzing,true);
 f.succeed(1,"Current source response");await current;assert.equal(f.state.reasoning,"Current source response");assert.equal(f.state.analyzing,false);
 const c=card(refreshChanged,{analysisStateEvidenceKey:f.state.key,aiReasoning:f.state.reasoning});assert.equal(c.text,"Current source response");
});
test("same id/horizon different origin, price, target, model run, language, anchor and deterministic explanation all change evidence identity",()=>{
 const f=mockAnalysis(),k=f.keyFor(refreshOld);assert.equal(f.keyFor({...refreshOld,product:{...refreshOld.product},displayedForecasts:refreshOld.displayedForecasts.map(r=>({...r}))}),k);
 const changes=[
  {...refreshOld,product:{...refreshOld.product,forecastOriginDate:"2026-01-03"}},
  {...refreshOld,product:{...refreshOld.product,forecastModelRunId:"new-run"}},
  {...refreshOld,product:{...refreshOld.product,currentPrice:15}},
  {...refreshOld,language:"tl"},
  {...refreshOld,displayedForecasts:[{...refreshOld.displayedForecasts[0],date:"2026-01-09"}]},
  {...refreshOld,displayedForecasts:[{...refreshOld.displayedForecasts[0],periodLabel:"new interval"}]},
  {...refreshOld,displayedForecasts:[{...refreshOld.displayedForecasts[0],reasoning:"new deterministic comparison"}]},
  refreshChanged
 ];for(const v of changes)assert.notEqual(f.keyFor(v),k);
});
test("same-horizon refresh with earlier complete answer cannot display it on changed available evidence",()=>{
 const f=mockAnalysis();const c=card(refreshChanged,{analysisStateEvidenceKey:f.keyFor(refreshOld),aiReasoning:"Old answer"});
 assert.equal(c.summary,"Exact refreshed row.");assert.doesNotMatch(c.text,/Old answer/);assert.equal(c.button.disabled,false);
});

// Exact real selection projection for the fresh research-result branch. The
// two display rows remain identical when producer provenance changes.
const projectionDecl = declarations.filter(d=>ts.isIdentifier(d.name)&&d.name.text==="displayedForecasts");
assert.equal(projectionDecl.length,1);
assert(ts.isCallExpression(projectionDecl[0].initializer) && projectionDecl[0].initializer.arguments.length===2);
const projectionFn=projectionDecl[0].initializer.arguments[0];
assert(ts.isArrowFunction(projectionFn));
const projectionCompiled=ts.transpileModule([
  "function project({product,useExperimental,researchResult,dailyAverageMode,analysisHorizon,language,researchObservedAnchor,historicalPreview}) {",
  "return ("+projectionFn.getText(ast)+")();}", "exports.project=project;"
].join("\n"),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022},reportDiagnostics:true});
assert.equal(projectionCompiled.diagnostics.filter(x=>x.category===ts.DiagnosticCategory.Error).length,0);
function freshSelection(metadata={}) {
  const base=selection("fresh-same-id",{chartPeriod:"weekly",dailyAverageMode:true,researchOrigin:"2026-02-01"});
  const researchResult={productId:base.product.id,vintage:"fresh",forecast_origin:"2026-02-01",
    model_origin:"2026-01-31",model_run:"FX-RUN-A",contract:"FX-CONTRACT",source:"FX-FRESH",
    predictions:[{horizon:"weekly",lead:1,target_start:"2026-02-02",target_end:"2026-02-08",prediction:12,unavailable:false}],...metadata};
  const out={};
  vm.runInNewContext(projectionCompiled.outputText,{exports:out,
    rollingPeriodLabel:(start,end)=>start+" to "+end,
    forecastExplanation:()=> "Fictional deterministic identical explanation.",
    marketAnalysisForecasts:()=>{throw new Error("Unexpected incumbent substitution");},
    process:undefined,fetch:undefined,window:undefined,document:undefined,require:undefined},{timeout:1000});
  const displayedForecasts=JSON.parse(JSON.stringify(out.project({...base,researchResult,dailyAverageMode:true,useExperimental:true,analysisHorizon:"weekly",researchObservedAnchor:11})));
  return {...base,researchResult,researchOrigin:researchResult.forecast_origin,displayedForecasts};
}
test("fresh daily-average actual row projection remains equal when the producer vintage changes, but evidence identity changes",()=>{
 const f=mockAnalysis();const old=freshSelection();const next=freshSelection({model_run:"FX-RUN-B"});
 assert.equal(old.displayedForecasts.length,1);assert.deepEqual(next.displayedForecasts,old.displayedForecasts);
 assert.notEqual(f.keyFor(old),f.keyFor(next));
 const c=card(next,{analysisStateEvidenceKey:f.keyFor(old),aiReasoning:"Previous fresh run answer"});
 assert.equal(c.summary,"Fictional deterministic identical explanation.");assert.doesNotMatch(c.text,/Previous fresh run answer/);
});
test("each matching fresh producer field is part of evidence identity and same-value clone remains stable",()=>{
 const f=mockAnalysis();const old=freshSelection(),key=f.keyFor(old);
 assert.equal(f.keyFor(freshSelection()),key);
 for(const meta of [{model_run:"FX-RUN-B"},{model_origin:"2026-01-30"},{contract:"FX-CONTRACT-B"},{source:"FX-FRESH-B"},{forecast_origin:"2026-02-02"}]){
   const next=freshSelection(meta);assert.notEqual(f.keyFor(next),key);
 }
 for(const bad of [{productId:"FX-OTHER-PRODUCT"},{vintage:"historical"}]){
  const missing=freshSelection(bad);assert.deepEqual(missing.displayedForecasts,[]);assert.equal(f.keyFor(missing),null);
 }
 // Incumbent paths do not bind a stray research result.
 assert.equal(f.keyFor(selection("incumbent",{researchResult:old.researchResult})),f.keyFor(selection("incumbent",{researchResult:{...old.researchResult,model_run:"FX-RUN-Z"}})));
});
test("old fresh-run pending request is retired when producer run changes, even if first displayed output stays identical",async()=>{
 const f=mockAnalysis(),old=freshSelection(),next=freshSelection({model_run:"FX-RUN-B"});
 f.commit(old);const pending=f.rawStart(old);assert.equal(f.newsCalls.length,1);
 const gate=card(next,{analysisStateEvidenceKey:f.state.key,isAnalyzing:true});assert.equal(gate.summary,"Fictional deterministic identical explanation.");
 f.commit(next);await f.ready(0);await pending;
 assert.equal(f.analyzeCalls.length,0);assert.equal(f.state.analyzing,false);
 const current=f.rawStart(next);await f.ready(1);assert.equal(f.analyzeCalls.length,1);
 assert.equal(f.analyzeCalls[0].payload.predictedPrice,12);assert.match(f.analyzeCalls[0].payload.newsContext,/origin: 2026-02-01/);
 f.succeed(0,"Fresh current result");await current;assert.equal(f.state.reasoning,"Fresh current result");assert.equal(f.state.key,f.keyFor(next));
});
