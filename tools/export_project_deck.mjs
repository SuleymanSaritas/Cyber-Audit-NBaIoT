// Export the same session-authored builder to a durable local PPTX.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
import {build} from './build_project_deck.mjs';
const root=path.resolve(import.meta.dirname,'..');
const work=path.join(root,'deliverables','2026-10-29');
const skill='C:/Users/Suleyman/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations';
const python='C:/Users/Suleyman/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const data=JSON.parse(await fs.readFile(path.join(work,'.build/research_data.json'),'utf8'));
const p=Presentation.create({slideSize:{width:1280,height:720}});await build(p,data);
for(const s of p.slides.items)for(const c of s.charts.items)applyPresentationChartFont(c,{fontFamily:'Aptos'});
const candidate=path.join(work,'.build/project_draft.pptx');await(await PresentationFile.exportPptx(p)).save(candidate);
const finalPath=path.join(work,'PROJE_SUNUMU_DENEYLER_VE_SONUCLAR.pptx');
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,pythonExecutable:python,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...[2,3,12,13].flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:14,requiredNativeChartOwnerSlides:[4,5,6,7,8,9,10,11],requiredNativeTableOwnerSlides:[2,3,12,13],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['Aptos']},verifyArtifactToolImport:true,receiptPath:path.join(root,'reports/research_delivery/presentation_validation.json')});
console.log(JSON.stringify(result));
