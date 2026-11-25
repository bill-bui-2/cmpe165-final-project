import fs from "node:fs/promises";
import path from "node:path";
import {pathToFileURL} from "node:url";
import {Presentation, PresentationFile} from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const deck = Presentation.create({ slideSize:{width:1280,height:720} });
const dark="#123832", ink="#162D29", accent="#14645A", paper="#FAFCFB", muted="#47645D";
function text(s,value,x,y,w,h,size=28,color=ink,bold=false,align="left"){
    const a=s.shapes.add({geometry:"textbox",position:{left:x,top:y,width:w,height:h}});
    a.text=value;
    a.text.style={fontFamily:"Arial",fontSize:size,color,bold,alignment:align,verticalAlignment:"middle",insets:{left:0,right:0,top:0,bottom:0}};
    return a;
}
function box(s,x,y,w,h,fill){
    s.shapes.add({geometry:"rect",position:{left:x,top:y,width:w,height:h},fill,line:{fill:"none",width:0}});
}
function page(title){
    const s=deck.slides.add();
    s.background.fill=paper;
    text(s,title,72,55,1136,83,50,ink,true);
    box(s,72,153,1136,3,"#B6D8CE");
    return s;
}
function row(s,label,body,y){
    text(s,label,74,y,300,62,28,accent,true);
    text(s,body,378,y,815,62,26);
    box(s,74,y+70,1120,1,"#D6E5E0");
}
function note(s,value){s.speakerNotes.textFrame.setText(value);}

{
 const s=deck.slides.add(); s.background.fill=dark;
 text(s,"CMPE 165 FINAL PROJECT",76,89,1000,40,23,"#9CE3D0",true);
 text(s,"Stock Portfolio\nSuggestion Engine",76,192,1130,235,83,"#FFFFFF",true);
 text(s,"Using historical prices to teach diversification and weighting",78,510,1100,68,31,"#D6EBE6");
 note(s,"30 seconds. Introduce your team and the financial-literacy audience. Add team names before presenting. Source: repository README and assignment brief.");
}
{
 const s=page("What a beginner can compare");
 row(s,"Enter","A dollar amount and one of three risk profiles.",205);
 row(s,"Inspect","Four holdings, at least three sectors, and a reason for each pick.",305);
 row(s,"Compare","Profile weights versus 25% per stock on the same holdings.",405);
 row(s,"Stress-test","A 10% decline from the starting dollars.",505);
 note(s,"50 seconds. Explain that holding the stock choices fixed isolates the effect of allocation. The app is educational and does not execute trades. Source: app.py and portfolio.py.");
}
{
 const s=page("Eight stocks, one fixed year");
 row(s,"Technology","AAPL · MSFT",190);
 row(s,"Healthcare","JNJ · UNH",266);
 row(s,"Financial Services","JPM · BAC",342);
 row(s,"Energy","XOM · CVX",418);
 text(s,"250 aligned sessions · Jan 2 to Dec 31, 2025",74,534,1125,43,30,accent,true);
 text(s,"Adjusted closes from Yahoo Finance via yfinance, saved to local CSV.",74,590,1125,56,26,muted);
 note(s,"55 seconds. Explain that the downloader requests adjusted daily closes, sorts trading dates, and rejects missing or invalid prices. Source: scripts/fetch_data.py, market_data.py, and data/adjusted_close_2025.csv. API: https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html");
}
{
 const s=page("The app runs from a local snapshot");
 const stages=[
   ["Yahoo Finance","yfinance"],
   ["Downloader","fetch_data(output)"],
   ["Local CSV","250 trading dates"]
 ];
 for(let i=0;i<3;i++){
   const x=74+i*382;
   box(s,x,213,302,115,"#E5F2EE");
   text(s,stages[i][0],x+16,228,270,36,28,accent,true);
   text(s,stages[i][1],x+16,267,270,37,22);
   if(i<2)text(s,"→",x+310,235,60,65,44,accent,true,"center");
 }
 text(s,"Refresh",74,173,250,35,22,accent,true);
 text(s,"App runtime",74,371,250,35,22,accent,true);
 const runtime=[["Streamlit UI","amount + profile"],["CSV loader","load_stocks() → Stock records"],["Portfolio engine","suggest(...) → Portfolio"]];
 for(let i=0;i<3;i++){
   const x=74+i*382;
   box(s,x,412,302,115,"#E5F2EE");
   text(s,runtime[i][0],x+16,427,270,36,28,accent,true);
   text(s,runtime[i][1],x+16,465,276,38,18);
   if(i<2)text(s,"→",x+310,434,60,65,44,accent,true,"center");
 }
 text(s,"CSV loader reads the saved snapshot. The UI displays the engine’s result.",74,565,1120,61,26,muted);
 note(s,"75 seconds. Walk through the offline refresh row, then the runtime row. app.py calls market_data.load_stocks(path=PRICE_FILE), then portfolio.parse_amount(value) and suggest(stocks, amount, profile). Source: four application modules in repo.");
}
{
 const s=page("Three profiles share one algorithm");
 row(s,"Conservative","Lowest volatility rank first · 28 / 26 / 24 / 22%",196);
 row(s,"Balanced","Lowest sum of return and volatility ranks · 30 / 27 / 23 / 20%",285);
 row(s,"Growth","Highest historical return first · 40 / 30 / 20 / 10%",374);
 text(s,"Pick across three sectors, add the best unused stock, then weight by rank.",74,478,1120,60,25,ink,true);
 text(s,"One Strategy configuration table keeps the sector and rounding rules shared.\nSeparate strategy classes would allow different selection algorithms.",74,562,1120,78,25,muted);
 note(s,"85 seconds. Return rank 1 is highest return and volatility rank 1 is smallest daily variation. Alphabetical ticker order breaks ties. Ranks hide the distance between stocks. The configuration table is a variation of Strategy and avoids duplicating common logic. Source: portfolio.py.");
}
{
 const s=page("What weighting changed for $1,000");
 text(s,"Balanced picks and allocations",74,184,1100,45,30,accent,true);
 text(s,"JNJ $300   ·   JPM $270   ·   XOM $230   ·   MSFT $200",74,239,1132,68,34,ink,true);
 row(s,"Balanced weights","31.46% historical return  ·  $1,314.63 estimated value",330);
 row(s,"Equal weights","29.46% historical return  ·  $1,294.61 estimated value",420);
 text(s,"Separate 10% decline: $100 lost from $1,000, leaving $900.",74,546,1120,65,30,accent,true);
 note(s,"65 seconds. Show the running app if time permits. All figures come from the checked-in 2025 snapshot and the Streamlit audit. Selection and evaluation use the same window. Source: docs/Verification.md.");
}
{
 const s=page("Verified against a hand calculation");
 text(s,"Synthetic Balanced fixture",74,185,1120,42,29,accent,true);
 text(s,"0.30 × 21% + 0.27 × 30% + 0.23 × 10% + 0.20 × 5% = 17.70%",74,239,1136,63,30,ink,true);
 row(s,"$1,177 vs. $1,165","Weighted and equal-weight ending values on a $1,000 fixture.",321);
 row(s,"10 unit tests passed","Ranking, diversification, rounding, math, and CSV validation.",412);
 row(s,"Streamlit checks","Three profiles, seven invalid amounts, and valid-input recovery.",503);
 note(s,"65 seconds. The fixture uses invented stocks, with starts of 100 and ending prices of 121, 130, 110, and 105. Show how multiplying by 1.177 gets 1,177 dollars. Source: tests/test_portfolio.py, tests/test_market_data.py, and docs/Verification.md.");
}
{
 const s=page("What the results can teach");
 row(s,"Data quality","Validate the snapshot and keep the app independent of live downloads.",199);
 row(s,"Concentration","Require at least three sectors and show each holding’s exposure.",285);
 row(s,"Rounding","Distribute leftover cents so the allocations equal the starting amount.",371);
 row(s,"Interpretation","Label results historical. The same year drives selection and evaluation.",457);
 text(s,"A later evaluation window would test whether the rules generalize.",74,565,1120,71,29,accent,true);
 note(s,"55 seconds. A uniform 10% decline is an illustration, not a worst case. Codex assisted with development, testing, and documentation. No AI is called at runtime. Source: docs/Final-Report.md.");
}

await fs.mkdir(".deck-build/render",{recursive:true});
for (const [i,slide] of deck.slides.items.entries()){
    const img=await deck.export({slide,format:"png",scale:1});
    await fs.writeFile(`.deck-build/render/slide-${i+1}.png`,new Uint8Array(await img.arrayBuffer()));
}
const candidate=path.resolve(".deck-build/candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidate);
const skill="C:/Users/Bill/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations";
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,"container_tools/artifact_tool_utils.mjs")).href);
const result=await finalizePresentation({
    workspaceDir:process.cwd(),candidatePath:candidate,finalPath:path.resolve("docs/Stock-Portfolio-Presentation.pptx"),
    pythonExecutable:"C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe",
    integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
    layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
    layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],
    explicitTotalSlideCount:8,fontPolicy:{basis:"design",families:["Arial"]},
    verifyArtifactToolImport:true,receiptPath:path.resolve(".deck-build/deck.validation.json")
});
console.log(result);
