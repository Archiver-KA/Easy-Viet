// Offline curriculum coverage report. Reads plans and authoring JSON; writes no files.
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { resolve, basename } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { sourcesDir, nodesDir, reviewsDir, curriculumToolsDir } from '../workspace/paths.mjs';

const contentDir = nodesDir;
function csv(text) {
  text = text.replace(/^\uFEFF/, ''); const rows=[]; let row=[], field='', quoted=false;
  for (let i=0;i<text.length;i++) { const c=text[i];
    if (quoted) { if(c==='"'&&text[i+1]==='"'){field+='"';i++;} else if(c==='"') quoted=false; else field+=c; }
    else if(c==='"') quoted=true; else if(c===','){row.push(field);field='';}
    else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(field);rows.push(row);row=[];field='';} else field+=c;
  }
  if(field||row.length){row.push(field);rows.push(row)}
  const headers=rows.shift(); if(!headers) return [];
  return rows.filter(r=>r.some(Boolean)).map(r=>Object.fromEntries(headers.map((h,i)=>[h,r[i]??''])));
}
const read = f => readFileSync(resolve(sourcesDir,f),'utf8');
const matrix=csv(read('04_MVP_Content_and_Asset_Matrix.csv'));
const master=csv(read('07_Master_Curriculum_Nodes_A1_to_C2.csv'));
const syllabus=read('13b_curriculum_syllabus_full.md');
const planByNode=new Map(); let current='';
for(const line of syllabus.split(/\r?\n/)) {
  const id=line.match(/^- \*\*ID:\*\* `(node_[^`]+)`/); if(id){current=id[1];planByNode.set(current,[]);}
  const p=line.match(/^\| (P\d{3}) \|.*\| (\d+) \|$/); if(p&&current)planByNode.get(current).push({id:p[1],vocab:Number(p[2])});
}
const byMaster=new Map(master.map(r=>[r.node_id,r]));
const byMatrix=new Map(matrix.map(r=>[r.node_id,r]));
const files=readdirSync(contentDir).filter(f=>/^node_.*\.json$/.test(f));
const authored=new Map();
for(const file of files){try{const content=JSON.parse(readFileSync(resolve(contentDir,file),'utf8'));if(content?.node?.id)authored.set(content.node.id,{file,content});}catch(e){authored.set(file,{file,error:String(e)});}}
function reviewState(id,entry){
  if(!entry?.content)return null;
  const path=resolve(reviewsDir,`${id}_review.md`);
  const review=existsSync(path)?readFileSync(path,'utf8'):'';
  const approvedHash=review.match(/SHA-256[^\n]*?`([0-9a-f]{64})`/i)?.[1]??null;
  const contentHash=createHash('sha256').update(readFileSync(resolve(contentDir,entry.file))).digest('hex');
  return {record:review?`reviews/${id}_review.md`:null,approved_hash:approvedHash,content_hash:contentHash,current:!!approvedHash&&approvedHash===contentHash};
}
function optionBalance(slides){
  const positions={}; let keyed=0;
  for(const slide of slides){const interaction=slide.interaction;if(!interaction?.correctOptionId||!Array.isArray(interaction.options))continue;
    const position=interaction.options.findIndex(o=>o.id===interaction.correctOptionId)+1;
    if(position>0){keyed++;positions[position]=(positions[position]??0)+1;}
  }
  const largest=keyed?Math.max(...Object.values(positions)):0;
  return {keyed,positions,largest_share:keyed?Number((largest/keyed).toFixed(3)):null,needs_balance:keyed>=10&&largest/keyed>0.8};
}
const nodes=[]; const mismatches=[];
for(const m of master){const id=m.node_id, matrixRow=byMatrix.get(id), plans=planByNode.get(id)??[], entry=authored.get(id), c=entry?.content;
  const authoredSessions=c?.sessions??[]; const slides=authoredSessions.flatMap(s=>Array.isArray(s.slides)?s.slides:[]);
  const newVocab=new Set(authoredSessions.flatMap(s=>Array.isArray(s.newVocabIds)?s.newVocabIds:[]));
  const expected={sessions:Number(matrixRow?.session_count),slides:Number(matrixRow?.slide_count),newVocabulary:Number(m.vocab_target_count)};
  const from13b={sessions:plans.length,slides:plans.reduce((n,p)=>n+p.vocab,0),newVocabulary:plans.reduce((n,p)=>n+p.vocab,0)};
  // 13b's final numeric column is the session's planned new-vocabulary count; 04 is slide count.
  const mismatch=[];
  if(!matrixRow)mismatch.push('missing 04 row');
  if(!plans.length)mismatch.push('missing 13b session rows');
  if(plans.length&&plans.length!==expected.sessions)mismatch.push(`13b sessions ${plans.length} vs 04 ${expected.sessions}`);
  if(plans.length&&from13b.newVocabulary!==expected.newVocabulary)mismatch.push(`13b vocab sum ${from13b.newVocabulary} vs 07 ${expected.newVocabulary}`);
  if(matrixRow&&Number(matrixRow.vocab_count)!==expected.newVocabulary)mismatch.push(`04 vocab ${matrixRow.vocab_count} vs 07 ${expected.newVocabulary}`);
  if(mismatch.length)mismatches.push({node_id:id,details:mismatch});
  nodes.push({node_id:id,title_vi:m.title_vi,cefr:m.cefr_level,
    planned:{sessions:expected.sessions,slides:expected.slides,new_vocabulary:expected.newVocabulary,syllabus_sessions:plans.length,syllabus_new_vocabulary:from13b.newVocabulary},
    authored:entry?.error?{error:entry.error}:c?{sessions:authoredSessions.length,slides:slides.length,new_vocabulary:newVocab.size,status:c.status??null,session_statuses:count(authoredSessions.map(s=>s.status)),slide_statuses:count(slides.map(s=>s.status)),file:entry.file}:{sessions:0,slides:0,new_vocabulary:0,status:'not_authored'},
    validator:entry?.error?{ok:false,error:entry.error}:c?validateLesson(entry.file):null,
    review:reviewState(id,entry),
    option_balance:optionBalance(slides),
    mismatch});
}
function count(xs){const out={};for(const x of xs)out[x??'(missing)']=(out[x??'(missing)']??0)+1;return out;}
function validateLesson(file){const r=spawnSync(process.execPath,[resolve(curriculumToolsDir,'28_validate_lesson_content.mjs'),resolve(contentDir,file)],{encoding:'utf8'});try{const v=JSON.parse(r.stdout);return {ok:v.ok,errors:v.errors?.length??0,warnings:v.warningCount??0};}catch{return {ok:false,error:(r.stderr||r.stdout||'validator returned no JSON').trim().slice(0,500)};}}
const vocabRun=spawnSync(process.execPath,[resolve(curriculumToolsDir,'27_validate_vocabulary.mjs')],{encoding:'utf8'});
let vocabularyValidator;try{const v=JSON.parse(vocabRun.stdout);vocabularyValidator={ok:v.ok,errors:v.errors?.length??0,summary:v.summary};}catch{vocabularyValidator={ok:false,error:(vocabRun.stderr||vocabRun.stdout||'validator returned no JSON').trim().slice(0,500)};}
const totals={nodes:nodes.length,planned:{sessions:nodes.reduce((n,r)=>n+r.planned.sessions,0),slides:nodes.reduce((n,r)=>n+r.planned.slides,0),new_vocabulary:nodes.reduce((n,r)=>n+r.planned.new_vocabulary,0)},authored:{nodes:nodes.filter(r=>r.authored.status!=='not_authored'&&!r.authored.error).length,sessions:nodes.reduce((n,r)=>n+r.authored.sessions,0),slides:nodes.reduce((n,r)=>n+r.authored.slides,0),new_vocabulary:nodes.reduce((n,r)=>n+r.authored.new_vocabulary,0)},current_pedagogy_approvals:nodes.filter(r=>r.review?.current).length,stale_pedagogy_approvals:nodes.filter(r=>r.authored.status==='pedagogy_approved'&&!r.review?.current).length,pending_reapproval:nodes.filter(r=>r.authored.status==='validated_unreviewed'&&r.review?.record&&!r.review.current).length,option_balance_needed:nodes.filter(r=>r.option_balance.needs_balance).length,source_mismatch_nodes:mismatches.length};
const report={generated_from:['content/sources/04_MVP_Content_and_Asset_Matrix.csv','content/sources/07_Master_Curriculum_Nodes_A1_to_C2.csv','content/sources/13b_curriculum_syllabus_full.md','content/lessons/nodes/*.json'],totals,validators:{vocabulary:vocabularyValidator},source_mismatches:mismatches,nodes};
if(process.argv.includes('--markdown')) { console.log(`# Curriculum coverage\n\nNodes: ${totals.nodes}; authored nodes: ${totals.authored.nodes}; current pedagogy approvals: ${totals.current_pedagogy_approvals}; pending reapproval: ${totals.pending_reapproval}; option-balance needed: ${totals.option_balance_needed}.\n\n| Node | Plan S/S/V | Authored S/S/V | Status | Validator | Review hash | Options |\n|---|---:|---:|---|---|---|---|\n`+nodes.map(n=>`| ${n.node_id} | ${n.planned.sessions}/${n.planned.slides}/${n.planned.new_vocabulary} | ${n.authored.sessions}/${n.authored.slides}/${n.authored.new_vocabulary} | ${n.authored.status} | ${n.validator?.ok===undefined?'—':n.validator.ok?'ok':'failed'} | ${n.review?.current?'current':n.review?.record?'stale':'—'} | ${n.option_balance.needs_balance?'balance':'ok'} |`).join('\n')+`\n\nTotals planned S/S/V: ${totals.planned.sessions}/${totals.planned.slides}/${totals.planned.new_vocabulary}. Authored: ${totals.authored.sessions}/${totals.authored.slides}/${totals.authored.new_vocabulary}. Source mismatch nodes: ${mismatches.length}. Vocabulary validator: ${vocabularyValidator.ok?'ok':'failed'}.`); }
else console.log(JSON.stringify(report,null,2));
