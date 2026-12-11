// GP-centered deck in the supplied WSU Aptos/crimson visual style.
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Presentation,PresentationFile} from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {makeNativeBulletParagraphs,makeSpeakerNotesParagraphs,finalizePresentation,applyPresentationChartFont} from 'file:///C:/Users/laman.mirzayeva/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations/container_tools/artifact_tool_utils.mjs';
import {defineLayoutSlot,fillLayoutSlot,addSlideNumber} from 'file:///C:/Users/laman.mirzayeva/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations/container_tools/native_layout_slots.mjs';
const root='C:/Users/laman.mirzayeva/Documents/ChatGPT/Project_570';
const skill='C:/Users/laman.mirzayeva/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations';
const runtime='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies';
process.env.RUNTIME_NODE_MODULES=runtime+'/node/node_modules';process.env.RUNTIME_NODE=runtime+'/node/bin/node.exe';
const build=root+'/tmp/final_slides';await fs.mkdir(build,{recursive:true});
const summary=JSON.parse(await fs.readFile(root+'/reports/final/summary.json','utf8'));
const red='#981E32',dark='#303030',gray='#686868',light='#F2F0EF',blue='#769BAC';
const p=Presentation.create({slideSize:{width:1280,height:720}});
const style=(pt=20,color=dark,bold=false)=>({typeface:'Aptos',fontSize:pt+'pt',color,bold});
function text(s,value,x,y,w,h,pt=20,color=dark,bold=false,name='Body'){
 const sh=s.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=value;sh.text.style=style(pt,color,bold);sh.text.insets=0;return sh;
}
function rect(s,x,y,w,h,color){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:color,line:{fill:'none',width:0}});}
const master=p.masters.add('WSU body');master.background.fill='#FFFFFF';
rect(master,0,0,1280,4,red);rect(master,56,671,1168,1,'#D5D5D5');
text(master,'WASHINGTON STATE UNIVERSITY / CPTS 570',56,685,1040,22,8,gray,true,'Footer');
addSlideNumber(master,{position:{left:1175,top:685,width:45,height:22},style:style(8,red,true)});
const layout=p.layouts.add('Research content');layout.setParentLayoutId(master.id);
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:1,position:{left:56,top:75,width:1168,height:66},style:style(32,dark,true)});
const subSlot=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:2,position:{left:56,top:155,width:1168,height:60},style:style(18,gray)});
function slide(section,title,subtitle){const s=p.slides.add({layoutId:layout.id});text(s,section,56,26,1168,30,11,red,true,'Section');fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subSlot,subtitle);return s;}
function panel(s,title,body,x,y,w,h){rect(s,x,y,w,h,light);rect(s,x,y,6,h,red);text(s,title,x+20,y+20,w-40,48,22,red,true,'Panel heading');text(s,body,x+20,y+88,w-40,h-100,19);}
function bullets(s,items,x,y,w,h,pt=19){const sh=text(s,'',x,y,w,h,pt);sh.text=makeNativeBulletParagraphs(items,{marginLeftPoints:16,hangingPoints:8,spaceAfterPoints:12});sh.text.style=style(pt);return sh;}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});}
function table(s,rows,x,y,w,h,widths){const tb=s.tables.add({rows:rows.length,columns:rows[0].length,left:x,top:y,width:w,height:h,columnWidths:widths,values:rows});tb.borders.assign({fill:'#FFFFFF',width:1});for(let r=0;r<rows.length;r++)for(let c=0;c<rows[0].length;c++){const cell=tb.getCell(r,c);cell.fill=r===0?red:(r%2?light:'#FFFFFF');cell.text.style={...style(18,r===0?'#FFFFFF':dark,r===0||c===0),alignment:c?'right':'left'};}return tb;}
function score(l,h){return summary.metrics.find(r=>r.label===l&&r.horizon===h);}
function csv(raw){const lines=raw.trim().split(/\r?\n/),keys=lines.shift().split(',');return lines.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[keys[i],v])));}
function scatter(s,rows,series,x,y,w,h,xmin,xmax,ymin,ymax,xlabel='Day of 2024'){
const ch=s.charts.add('scatter',{position:{left:x,top:y,width:w,height:h},scatterOptions:{style:'line'},hasLegend:true,legend:{position:'top',textStyle:{typeface:'Aptos',fontSize:'10pt'}},series:series.map(([name,key,color])=>({name,xValues:rows.map(r=>+r.x),values:rows.map(r=>Number((+r[key]).toFixed(6))),line:{fill:color,width:name==='Observed'?1:1.5},marker:{symbol:'none'}})),xAxis:{min:xmin,max:xmax,majorUnit:xmax>400?365:60,crossesAt:ymin,title:xlabel,textStyle:{typeface:'Aptos',fontSize:'10pt'}},yAxis:{min:ymin,max:ymax,majorUnit:10,crossesAt:xmin,title:'Temperature °C',textStyle:{typeface:'Aptos',fontSize:'10pt'},majorGridlines:{fill:'#EEEEEE',width:1}},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF'});applyPresentationChartFont(ch,{fontFamily:'Aptos'});return ch;}

let s=p.slides.add();s.background.fill='#8F2232';rect(s,938,0,342,720,'#741A29');
text(s,'WASHINGTON STATE UNIVERSITY',65,59,820,40,17,'#FFFFFF',true,'Section');
text(s,'Daily Temperature\nForecasting',65,168,835,175,42,'#FFFFFF',true,'Title');
text(s,'Composite Gaussian Processes',70,377,815,55,25,'#FFFFFF',false,'Subtitle');rect(s,70,451,130,6,'#FFFFFF');
text(s,'Laman Mirzayeva & Jiayu Tian',70,510,825,44,21,'#FFFFFF');text(s,'CPTS 570 Machine Learning\nFall 2026',70,556,825,76,19,'#FFFFFF');
text(s,'1 / 7',1036,238,225,95,42,'#FFFFFF',true);text(s,'DAY FORECAST\nHORIZONS',990,365,265,82,19,'#FFFFFF',true);
notes(s,['We study daily temperature forecasting at Pullman/Moscow Regional Airport. Our main method is a Gaussian process that combines an annual periodic kernel with local Matérn dependence. We compare it with simpler GP kernels and our earlier statistical models.'],['paper/main.tex; reports/final/summary.json.']);

s=slide('RESEARCH QUESTION','Can seasonal and local kernels improve forecasts?','Compare forecast accuracy and observation uncertainty at one and seven days');
panel(s,'Annual seasonality','Temperatures at similar times of year tend to share a recurring pattern.',56,240,570,160);
panel(s,'Local departures','Recent unusually warm or cold conditions may inform the next few days.',654,240,570,160);
panel(s,'Kernel comparison','Compare composite, periodic-only, and RBF-only Gaussian processes.',56,420,570,180);
panel(s,'Evaluation objective','Measure RMSE, MAE, predictive density, and 95% interval coverage.',654,420,570,180);
notes(s,['We ask whether the annual cycle and short-term variation provide useful information at different horizons. A kernel determines how temperatures at different dates are related. The GP combines that relationship with observations to predict a distribution for a future temperature.','We assess the model against both simpler kernels and strong statistical baselines. These are research objectives rather than claims that one method must win.'],['paper/main.tex, Sections 1 and 3.']);

s=slide('DATA','Six years of daily temperature observations','NOAA GSOD, Pullman/Moscow Regional Airport, January 2019 through December 2024');
const daily=csv(await fs.readFile(root+'/data/processed/72785794129_daily.csv','utf8')).filter(r=>r.temperature_c!=='').map(r=>({...r,x:(Date.parse(r.date)-Date.parse('2019-01-01'))/86400000}));
scatter(s,daily,[['Daily mean','temperature_c',blue]],56,235,780,300,0,2192,-25,35,'Days since January 1, 2019');
panel(s,'2,191 observations','Celsius temperatures\nOne missing date: Dec 31, 2021',865,240,359,252);
table(s,[['Training','Validation','Evaluation'],['2019–2022','2023','2024'],['1,460 observed','365 observed','366 observed']],56,535,1168,114,[450,359,359]);
notes(s,['We preserve every calendar position, including leap days. The one missing temperature is excluded from GP conditioning rather than filled. Absolute elapsed days keep a seven-day forecast seven calendar days ahead.','Fit and normalize on 2019–2022, validate on 2023, then refit through 2023. Temperature history is our only weather input.'],['NOAA GSOD station 72785794129; data/processed/72785794129_daily.csv; paper/main.tex, Section 2.']);

s=slide('GP METHOD','One GP combines seasonal and local covariance','Latent temperature function plus independent Gaussian observation noise');
table(s,[['Kernel component','What it represents'],['Periodic, P = 365.25 days','Recurring annual phase'],['Matérn 3/2','Dependence between nearby dates'],['White noise','Independent unexplained variation']],56,245,1168,258,[470,698]);
rect(s,56,535,1168,70,red);text(s,'Observation covariance = Periodic + Matérn + White noise',77,551,1126,45,23,'#FFFFFF',true);
text(s,'We combine kernels inside one GP, rather than average separate forecasts',56,625,1168,33,16,gray);
notes(s,['The periodic kernel relates dates at similar annual phases. Matérn covariance captures departures that persist across nearby days. White noise represents the remaining independent variation.','A GP is a distribution over functions. The sum of covariance functions gives one valid composite covariance. This kernel design represents seasonal structure and local temperature departures within one GP.'],['Rasmussen and Williams (2006), Gaussian Processes for Machine Learning, https://gaussianprocess.org/gpml/.','scripts/gp_forecasting.py, make_kernel; paper/main.tex, Section 3.']);

s=slide('LEARNING AND PREDICTION','Learn the kernel, then condition on history','Exact Gaussian-process regression with fixed parameters during evaluation');
panel(s,'Learn covariance parameters','Maximize training log marginal likelihood. Select configurations using 2023 RMSE.',56,240,570,225);
panel(s,'Predict a distribution','Condition on observations available at the forecast origin. Report a mean and variance.',654,240,570,225);
text(s,'Nominal 95% observation interval = forecast mean ± 1.96 × predictive standard deviation',56,510,1168,90,22,dark,true);
text(s,'Includes observation noise. Kernel-parameter uncertainty is outside these intervals.',56,615,1168,35,16,gray);
notes(s,['Marginal likelihood learns how strong each covariance component should be and how quickly dependence decays. The annual period stays fixed at 365.25 days. We center and scale using fitting data only.','Conditioning gives a predictive Gaussian. The interval describes a future observed temperature and includes noise. Nominal 95% is the model probability assigned to this range, which we check against actual coverage.'],['paper/main.tex, Sections 3–4; scripts/gp_forecasting.py.']);

s=slide('EXPERIMENTAL DESIGN','Advance the forecast origin one day at a time','Matched target dates and frozen hyperparameters for all 2024 comparisons');
panel(s,'Example origin: December 31','Use observations through Dec 31. Predict Jan 1 and Jan 7. Reveal Jan 1 only after forecasting.',56,240,570,225);
panel(s,'Next origin: January 1','Add Jan 1 to the available history. Predict Jan 2 and Jan 8. Keep kernel parameters fixed.',654,240,570,225);
text(s,'Baselines',56,495,1168,42,22,red,true,'Panel heading');
text(s,'Persistence, Fourier-only regression, nonseasonal ARIMA, and Fourier–ARMA',56,548,1168,71,21);
text(s,'Retrospective comparison: we had examined 2024 before developing the GP',56,624,1168,32,16,red,true);
notes(s,['Rolling origin simulates what could be known at each forecast issuance. The history grows every day, but the learned parameters do not change. January 1 cannot influence a forecast already issued on December 31.','We keep the original statistical forecasts as baselines, including Fourier–ARMA with K=3 and ARMA(1,1). The GP is main by design, not because it wins every score. Research-level reuse of 2024 means a fresh prospective test is still needed.'],['reports/gp/protocol.json; reports/test/test_metrics.csv; paper/main.tex, Sections 4–5.']);

s=slide('VALIDATION','The composite GP improves next-day accuracy','2023 validation RMSE in °C, lower is better');
const vals=[['Model','1 day','7 days']];for(const [model,label] of [['gp_rbf','RBF GP'],['gp_periodic','Periodic GP'],['gp_composite_a','Composite GP']]){vals.push([label,...[1,7].map(h=>summary.validation.find(r=>r.model===model&&r.horizon===h).rmse.toFixed(3))]);}
table(s,vals,56,245,745,280,[355,195,195]);
panel(s,'Selection','Mean one-day and seven-day validation RMSE, within each family',835,245,389,220);
text(s,'Five GP fits',56,565,745,42,23,red,true,'Panel heading');text(s,'RBF, periodic, and three composite initializations',56,616,745,40,18);
text(s,'All five initial fits and three refits report optimizer convergence',835,503,389,132,18);
notes(s,['The three composite initializations give almost identical validation scores. The first has the lowest recorded average across horizons, so we retain it. At one day local covariance helps considerably over the periodic GP. At seven days annual structure explains most of the useful information.','Convergence means numerical optimization met its stopping condition. It does not validate model assumptions. After selection we refit each chosen GP through the end of 2023.'],['reports/gp/validation_metrics.csv; reports/gp/selected_models.csv; paper/main.tex, Section 6.']);

s=slide('POINT FORECAST RESULTS','Composite GP and Fourier–ARMA perform similarly','2024 retrospective RMSE in °C on identical targets');
const labels=summary.model_order;
const chart=s.charts.add('bar',{position:{left:56,top:240,width:810,height:356},categories:labels.map(l=>l==='Nonseasonal ARIMA'?'ARIMA':l==='Fourier + ARMA'?'Fourier–ARMA':l),series:[{name:'1 day',values:labels.map(l=>Number(score(l,1).rmse.toFixed(6))),fill:red},{name:'7 days',values:labels.map(l=>Number(score(l,7).rmse.toFixed(6))),fill:blue}],barOptions:{direction:'column',grouping:'clustered',gapWidth:80},hasLegend:true,legend:{position:'bottom',textStyle:{typeface:'Aptos',fontSize:'11pt'}},yAxis:{min:0,max:9,majorUnit:2,title:'RMSE °C',textStyle:{typeface:'Aptos',fontSize:'11pt'},majorGridlines:{fill:'#DDDDDD',width:1}},xAxis:{textStyle:{typeface:'Aptos',fontSize:'10pt'}},chartFill:'#FFFFFF'});applyPresentationChartFont(chart,{fontFamily:'Aptos'});
panel(s,'Composite GP','1 day: 2.412°C\n7 days: 4.017°C',899,240,325,172);
panel(s,'Fourier–ARMA','1 day: 2.405°C\n7 days: 4.019°C',899,432,325,172);
text(s,'A seven-day difference of about 0.002°C does not establish an accuracy advantage',56,624,1168,33,17,red,true);
notes(s,['The composite GP produces useful forecasts and clearly improves on the selected RBF-only GP at seven days. However, a strong Fourier–ARMA baseline performs almost identically. It has slightly lower one-day RMSE, while the GP seven-day difference is negligible.','The GP is our principal method, but the evidence supports comparable performance rather than superiority. RMSE, MAE, and predictive density are all available in the report.'],['reports/gp/comparison_metrics.csv; paper/main.tex, Section 7.']);

s=slide('UNCERTAINTY','Prediction intervals widen with the horizon','Composite GP observation forecasts, nominal 95% Gaussian intervals');
const predictions=csv(await fs.readFile(root+'/reports/gp/gp_composite_a_test.csv','utf8'));
for(const [h,y] of [[1,229],[7,442]]){text(s,h+'-day horizon',56,y,760,28,14,dark,true,'Panel heading');const rows=predictions.filter(r=>+r.horizon===h).map(r=>({...r,x:(Date.parse(r.target)-Date.parse('2024-01-01'))/86400000+1}));scatter(s,rows,[['Observed','actual',dark],['Forecast','prediction','#1674A5'],['Lower 95%','lower','#91B8CB'],['Upper 95%','upper','#91B8CB']],56,y+29,780,183,1,366,-25,35);}
table(s,[['Horizon','Coverage','Width °C'],...[1,7].map(h=>[h+' day'+(h===7?'s':''),(score('Composite GP',h).coverage*100).toFixed(1)+'%',score('Composite GP',h).mean_width.toFixed(3)])],865,245,359,174,[105,127,127]);
panel(s,'January cold event','The seven-day forecast misses the depth of the sharp cold departure.',865,458,359,183);
notes(s,['The pale upper and lower lines bound each observation prediction interval. Each plotted value comes from a different origin, using only the available history. The seven-day intervals are wider because there is less information about the target.','Actual coverage is 93.7% at one day and 95.8% at seven days. This is the fraction of targets inside their individual intervals, rather than a guarantee that every winter forecast is reliable. The January cold event exposes an important limitation.'],['reports/gp/gp_composite_a_test.csv; reports/gp/test_metrics.csv; paper/main.tex, Section 8.']);

s=slide('SEASONAL PERFORMANCE','Annual coverage conceals winter undercoverage','Composite GP seven-day predictions grouped by target-date season');
table(s,[['Season','RMSE °C','95% coverage'],...summary.seasonal_7day.map(r=>[{DJF:'Winter',MAM:'Spring',JJA:'Summer',SON:'Autumn'}[r.season],r.rmse.toFixed(3),(r.coverage*100).toFixed(1)+'%'])],56,245,745,316,[325,210,210]);
panel(s,'Fixed noise variance','The model does not explicitly adapt noise variance to weather regime.',835,245,389,190);
panel(s,'Interpretation','87.1% winter coverage is below the nominal 95% target.',835,455,389,185);
text(s,'Winter combines January, February, and December 2024, with 85 forecast targets',56,609,745,48,15,gray);
notes(s,['Winter has RMSE 5.699°C and coverage 87.1%, much lower than the annual rate. Wider coverage in other seasons offsets this in the yearly average. This is why we check conditional performance rather than only a pooled percentage.','We have not run new GP Jarque–Bera or ARCH tests. Those earlier diagnostic results describe the Fourier–ARMA baseline. The GP limitation here follows directly from its observed seasonal coverage.'],['reports/gp/seasonal_metrics.csv; paper/main.tex, Section 9.']);

s=slide('CODE AND DEMO','Reconstruct a GP forecast from available history','Python implementation, executed notebook, and saved experiment outputs');
panel(s,'Notebook walkthrough','Load frozen kernel parameters. Choose an origin. Compute a direct GP forecast and compare with saved predictions.',56,240,570,270);
panel(s,'Verification','Check matching dates, score calculations, and future-response invariance. Preserve calendar gaps and leap days.',654,240,570,270);
text(s,'github.com/lamanmirzayeva/Weather-Forecasting',56,559,1168,49,25,red,true);
text(s,'Run instructions and cached data support reproduction',56,622,1168,32,18,gray);
notes(s,['The notebook makes a real prediction using the fitted GP, rather than merely showing a results table. Its direct scikit-learn calculation matches our efficient rolling implementation. A presenter can change the origin inside the allowed test range and rerun the cell.','The repository contains both GP and statistical baseline code, source documents, and full saved metrics. Unit tests perturb future temperatures to check that forecasts already issued cannot change.'],['notebooks/temperature_forecasting_demo.ipynb; scripts/test_gp_forecasting.py; scripts/verify_submission.py.']);

s=slide('CONCLUSIONS AND NEXT STEPS','Seasonal covariance supports useful GP forecasts','Local dependence helps most at one day, while winter uncertainty remains a limitation');
panel(s,'What we learned','Composite GP improves on simpler GP kernels. Accuracy is comparable to Fourier–ARMA. Winter coverage remains below target.',56,240,570,282);
panel(s,'Future work','Test genuinely new years and additional weather stations. Explore flexible noise variance and predictors available at issuance.',654,240,570,282);
rect(s,56,559,1168,80,red);text(s,'Thank you / Questions?',82,575,1116,58,32,'#FFFFFF',true);
notes(s,['Our main result is a working GP forecasting model with interpretable periodic and local kernel components. It performs about as well as the strong statistical baseline. We should not overstate a very small seven-day difference.','A fresh prospective test is necessary because GP development followed inspection of the original evaluation year. Future work should test new stations and improve uncertainty during difficult winter conditions. Atmospheric predictors must be available when forecasts are issued.'],['paper/main.tex, Section 9; reports/gp/comparison_metrics.csv; reports/gp/seasonal_metrics.csv.']);

for(let i=0;i<p.slides.items.length;i++)await fs.writeFile(build+`/slide-${i+1}.png`,new Uint8Array(await (await p.slides.getItem(i).export({format:'png',scale:1})).arrayBuffer()));
const draft=build+'/candidate.pptx';await (await PresentationFile.exportPptx(p)).save(draft);
const ref=root+'/tmp/gp_integration_backup/reference.pptx';
await fs.mkdir(build+'/export',{recursive:true});
const result=await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:build+'/export/'+Date.now()+'.pptx',pythonExecutable:runtime+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',requiredNativeTableOwnerSlides:[3,4,7,9,10],requiredNativeChartOwnerSlides:[3,8,9],chartSources:{'ppt/slides/charts/chart1.xml':'NOAA GSOD station 72785794129, daily Celsius temperatures 2019–2024','ppt/slides/charts/chart2.xml':'Frozen 2024 GP and baseline comparison metrics, RMSE in Celsius','ppt/slides/charts/chart3.xml':'Frozen composite GP one-day forecasts and Gaussian observation bounds, 2024','ppt/slides/charts/chart4.xml':'Frozen composite GP seven-day forecasts and Gaussian observation bounds, 2024'},materializeLiteralChartWorkbooks:true,layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[3,4,7,9,10].flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:['Aptos']},verifyArtifactToolImport:true,receiptPath:build+'/validation-'+Date.now()+'.json'});
await fs.copyFile(result.finalPath,root+'/presentation/CPTS570_GP_Temperature_Forecasting.pptx');
console.log('Validated 12-slide GP presentation with editable tables, charts, and notes.');