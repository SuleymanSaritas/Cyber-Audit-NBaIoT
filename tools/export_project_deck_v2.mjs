import fs from 'node:fs/promises';import path from 'node:path';import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';import {build} from './build_project_deck_v2.mjs';
const root=path.resolve(import.meta.dirname,'..'),out=path.join(root,'deliverables/2026-10-29'),b=path.join(out,'.build/revision');
const skill='C:/Users/Suleyman/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const r=JSON.parse(await fs.readFile(path.join(out,'.build/research_data.json'),'utf8')),cover=new Uint8Array(await fs.readFile(path.join(b,'iot_cover.png')));
const p=Presentation.create({slideSize:{width:1280,height:720}});await build(p,r,cover);
for(const s of p.slides.items)for(const c of s.charts.items)applyPresentationChartFont(c,{fontFamily:'Aptos'});
const candidate=path.join(b,'redesigned-draft.pptx');await(await PresentationFile.exportPptx(p)).save(candidate);
const finalized=path.join(b,'finalized','design-pass2.pptx');await fs.mkdir(path.dirname(finalized),{recursive:true});
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:finalized,pythonExecutable:'C:/Users/Suleyman/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...[3,12,14].flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:16,requiredNativeChartOwnerSlides:[4,5,6,8,9,10,11,13],requiredNativeTableOwnerSlides:[3,12,14],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['Aptos']},verifyArtifactToolImport:true,receiptPath:path.join(root,'reports/research_delivery/presentation_v2_final_validation.json')});
await fs.copyFile(finalized,path.join(out,'PROJE_SUNUMU_YENI_TASARIM.pptx'));
console.log(JSON.stringify({status:'done',slides:p.slides.items.length,final:result.finalPath??'validated'}));

