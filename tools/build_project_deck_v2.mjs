// Evidence remains native and editable. Cover illustration is embedded separately.
export async function build(p,r,cover){
 p.slides.keep([]);p.theme.defaultFont='Aptos';
 const C={ink:'#101C2C',paper:'#F5F2EC',white:'#FFFFFF',green:'#136F68',mint:'#A9D6C5',copper:'#C46544',gray:'#647182',pale:'#D7DDE1'};
 const pct=v=>100*v, num=(v,d=2)=>v.toLocaleString('tr-TR',{minimumFractionDigits:d,maximumFractionDigits:d});
 const text=(s,t,x,y,w,h,size=28,color=C.ink,bold=false)=>{const z=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});z.text=t;z.text.style={fontFamily:'Aptos',fontSize:size,color,bold};return z;};
 const notes=[];
 function slide(title,{dark=false,foot='',note='',refs=[],source=''}={}){
  const s=p.slides.add();s.background.fill=dark?C.ink:C.paper;
  const fg=dark?C.paper:C.ink;const n=p.slides.items.length;
  text(s,title,66,43,1148,110,49,fg,true);
  if(foot)text(s,foot,68,646,1080,44,18,dark?C.mint:C.gray);
  text(s,String(n).padStart(2,'0'),1173,650,52,30,18,dark?C.mint:C.gray);
  notes.push({s,note,refs,source});return s;
 }
 function chart(s,cats,series,{x=66,y=205,w=1120,h=385,max=100,horizontal=false,fmt='0.00',dark=false,legend=series.length>1,major=null}={}){
  const bg=dark?C.ink:C.paper,fg=dark?C.paper:C.ink;
  return s.charts.add('bar',{position:{left:x,top:y,width:w,height:h},categories:cats,series:series.map(a=>({...a,values:a.values.map(v=>Number(v.toFixed(6)))})),barOptions:{direction:horizontal?'bar':'column',grouping:'clustered',gapWidth:80},hasLegend:legend,legend:{position:'bottom',textStyle:{fontSize:20,fill:fg}},xAxis:{textStyle:{fontSize:21,fill:fg}},yAxis:{min:0,max,majorUnit:major??(max<=10?1:max/4),numberFormatCode:'0',textStyle:{fontSize:18,fill:dark?C.pale:C.gray},majorGridlines:{fill:dark?'#344152':'#D8D9D5',width:0.7,style:'solid'}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:fmt,textStyle:{fontSize:20,fill:fg}},chartFill:bg,plotAreaFill:bg});
 }
 function table(s,values,widths,{x=68,y=330,w=1140,h=260,size=24}={}){
  let t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,columnWidths:widths,values});
  t.borders.assign({fill:'#D2D5D3',width:.7,style:'solid'});
  for(let i=0;i<values.length;i++)for(let j=0;j<values[i].length;j++){let c=t.getCell(i,j);c.fill=i===0?C.ink:C.paper;c.text.style={fontFamily:'Aptos',fontSize:size,color:i===0?C.paper:C.ink,bold:i===0};}
  return t;
 }
 let s=p.slides.add();s.background.fill=C.ink;
 s.images.add({blob:cover,contentType:'image/png',alt:'Kavramsal bir IoT cihaz ağı illüstrasyonu',fit:'cover',position:{left:0,top:0,width:1280,height:720}});
 text(s,'IoT cihazlarında\nsaldırı tespiti',65,190,690,205,70,C.paper,true);
 text(s,'Deneyler ve sonuçlar',69,410,650,55,31,C.mint);
 text(s,'Süleyman Sarıtaş\nBahçeşehir Üniversitesi\n29 Ekim 2026',70,565,650,112,24,C.paper);
 notes.push({s,note:'Bu sunum, tamamlanan ana deney ve ayrı ikincil deneylerin sonuçlarını açıklar. Araştırma sorumuz, modelin başka bir cihaz veya trafik ortamına ne kadar taşınabildiğidir. Kapak görseli kavramsal IoT ağ illüstrasyonudur, gerçek deney düzeneği veya elde edilmiş veri görüntüsü değildir.',refs:[1,3],source:'docs/MAIN_EXPERIMENT_RESULT.md; docs/MIXED_EXPERIMENT_V1_RESULTS.md'});

 s=slide('Çalışmanın kapsamı',{foot:'Koşul kayıtları, bağımsız ağ veya yeni eğitim sayısı olarak toplanamaz',note:'Mevcut kaynak verinin tamamı işlendi. İlk üç ana çalışma aileleri kaynak veriyi, diğer üçü eşlenmiş dış yakalamaları inceler. Deney kayıtları aynı modeli başka eşik veya paydada yeniden değerlendirebilir. Bu nedenle sayıları toplayarak bağımsız bilimsel tekrar sayısı üretmiyoruz.',source:'reports/data_inventory.json; reports/*/verification.json'});
 text(s,'7,06 milyon',65,178,660,115,91,C.green,true);text(s,'işlenmiş kaynak kayıt',71,292,570,43,30);
 text(s,'115 özellik\n9 kaynak cihaz',71,382,520,115,42,C.ink,true);
 text(s,'01   Ana CPU değerlendirmesi\n02   GPU ve eğitim bütçesi\n03   Sağlamlık ve açıklamalar\n04   Bağımsız ortam testi\n05   Normal trafikle yeni eşik\n06   Ayrı karma veri eğitimi',710,188,515,405,28);

 s=slide('Eğitim, eşik ve test için ayrı cihazlar',{foot:'9 dış tur, 3 seed. Ayar seçimi yalnız eğitim cihazlarının içinde',note:'Her dış turda yedi cihaz eğitim ve iç grup doğrulamasını sağlar, bir cihaz yalnız normal trafikle eşiği belirler, bir cihaz geliştirme dışında test olur. LR ve RF aynı normal+saldırı örneklerini, IF yalnız normal örnekleri görür. Test etiketleri model ya da eşik seçmez. Tam vektör hijyeni test özelliklerinin hash bilgisini kullanır; bu erişim ayrıca açıklanır.',refs:[1,3],source:'config/protocol_v1.json; reports/verification.json'});
 for(const [i,n,label,detail] of [[0,'7','Eğitim','Model ve ayar seçimi'],[1,'1','Kalibrasyon','Normal trafikle eşik'],[2,'1','Test','Geliştirme dışında cihaz']]){let x=72+i*397;text(s,n,x,161,300,145,121,[C.green,C.copper,C.ink][i],true);text(s,label,x,317,350,46,32,C.ink,true);text(s,detail,x,367,360,55,24,C.gray);}
 table(s,[['Model','Eğitimde gördüğü bilgi','Bütçe / model'],['LR ve RF','Aynı normal ve saldırı örnekleri','25.000 satır'],['Isolation Forest','Yalnız normal örnekler','25.000 satır']],[260,600,280],{y:467,h:145,size:23});

 const core=['lr','rf','if'].map(m=>r.core.find(a=>a.model===m));
 s=slide('İç testte yüksek tespit ve yanlış alarm',{foot:'Ana CPU. Dokuz cihaz eşit ağırlıklı. Kaynak kalibrasyon hedefi %1',note:'AP sıralamayı ölçer, sabit eşikteki hata davranışını garanti etmez. RF AP 0.9999937, recall yüzde99.9658 ve FPR yüzde2.5269. LR AP0.9999403 ile çok yakındır. RF–LR ortalama AP farkı0.00005345 ve dokuz cihazda pozitiftir, ancak büyük uygulama üstünlüğü veya yeni anlamlılık testi iddiası yok. IF farklı benign-only eğitim bilgisi kullanır.',refs:[9,10,11],source:'reports/core_summary.csv; reports/h1_paired_device_ap.csv'});
 text(s,'Saldırı yakalama (%)',77,178,560,40,26,C.green,true);text(s,'Yanlış alarm (%)',697,178,490,40,26,C.copper,true);
 chart(s,['LR','RF','IF'],[{name:'Recall %',values:core.map(a=>pct(a.recall)),fill:C.green}],{x:60,y:229,w:570,h:337});
 chart(s,['LR','RF','IF'],[{name:'FPR %',values:core.map(a=>pct(a.fpr)),fill:C.copper}],{x:680,y:229,w:535,h:337,max:6});
 text(s,'RF ortalama AP  0,999994',77,584,1000,45,27,C.ink,true);

 s=slide('Eğitim bütçesi yanlış alarmı azaltmadı',{foot:'GPU bütçe uzantısı. Süreler tek cihaz/seed ve farklı sklearn–cuML uygulamaları için',note:'162 etkin GPU koşulu25k/100k, dokuz cihaz, üç model ve üç seed kapsamındadır. RF recall yüzde99.9691’den99.9748’e değişirken FPR yüzde2.4940’dan3.7585’e çıktı. Sağdaki fit süreleri kaynak device1/seed17 ve iki CPU thread ile sınırlı. Kurulum ve veri aktarım süreleri dahil değil. Farklı uygulamalar nedeniyle saf GPU donanım etkisi ölçülmüş sayılmaz.',source:'reports/colab_gpu/gpu_summary.csv; docs/COLAB_GPU_RESULTS.md'});
 text(s,'RF yanlış alarmı (%)',74,171,590,43,27,C.copper,true);
 chart(s,['25 bin','100 bin'],[{name:'FPR %',values:[2.493994,3.758527],fill:C.copper}],{x:62,y:227,w:590,h:343,max:5});
 text(s,'100 bin satırda RF fit',770,200,440,45,28,C.gray);
 text(s,'41,25 sn',770,278,440,93,69,C.gray,true);text(s,'CPU',775,371,350,35,25,C.gray);
 text(s,'3,44 sn',770,439,440,91,69,C.green,true);text(s,'GPU',775,535,350,35,25,C.green);

 s=slide('Aile dışlaması sonucu değiştiriyor',{foot:'İkincil analiz. Aile panelleri ve seçilen ayarlar farklı. Tek nedensel etki ölçümü değil',note:'468 doğrulanmış sağlamlık koşulu kaynak eşik, alternatif kalibrasyon, aile dışlama, en uzun pencereyi kaldırma ve random-row referansını içerir. Burada kaynak ana GPU ile aile dışlama karşılaştırmaları var. Gafgyt dokuz cihaz, Mirai yedi cihaz panelidir. Aileler ve kaynak seçimi farklı olduğu için çubukları tek değişkenin nedensel etkisi olarak sunmuyoruz. Alternatif kalibrasyon RF FPR’yi yüzde5.24’e çıkardı; longest-decay çıkarıldığında3.05 oldu.',refs:[3,7],source:'reports/robustness/comparison.csv'});
 let rv=v=>pct(r.robust_rf.find(a=>a.variant===v).recall);
 chart(s,['RF ana GPU','RF Gafgyt dışarıda','RF Mirai dışarıda','LR Mirai dışarıda'],[{name:'Recall %',values:[rv('gpu_baseline'),rv('holdout_gafgyt'),rv('holdout_mirai'),55.05483],fill:C.green}],{x:74,y:197,w:1116,h:389,horizontal:true});
 text(s,'Ölçüt: bilinen saldırıların yakalanan payı (%)',78,592,1100,35,25,C.gray);

 s=slide('Ortaklık saldırı kayıtlarında yoğunlaşıyor',{dark:true,foot:'Tam vektör ortaklığı fiziksel cihaz benzerliğini veya tek başarı nedenini kanıtlamaz',note:'Kabul edilen kaynakta4,579,930 tekrar satırı var. Birden fazla cihazda görülen benzersiz normal vektör yalnız3; saldırı vektörü1,871,050. Ortaklık esas olarak saldırı örüntülerindedir. Testteki tekrarları benzersiz vektör ağırlığıyla ele almak RF recall’ı yaklaşık yüzde99.96 civarında tutar; sık tekrar tek başına bütün başarıyı açıklamaz. Yakın pencereler, ortak saldırı üretimi ve laboratuvar artefaktları yine kalabilir.',refs:[3],source:'docs/LOCAL_DATA_DIAGNOSTICS.md; reports/robustness/device_vector_overlap.csv; reports/robustness/unique_vector_metrics.csv'});
 text(s,'1.871.050',67,190,1110,135,113,C.mint,true);text(s,'birden fazla cihazda görülen saldırı vektörü',78,333,1100,55,32,C.paper);
 text(s,'3',78,435,170,110,91,C.paper,true);text(s,'paylaşılan normal vektör',270,469,890,62,33,C.paper);
 text(s,'Fiziksel donanımın benzerliği için ayrı kanıt gerekir',78,580,1100,40,25,C.pale);

 s=slide('Açıklamalar modelin hesabıyla tutarlı',{foot:'RF path-dependent TreeSHAP. Eşit olmayan aile büyüklükleri, nedensel yorum sınırı taşır',note:'81 eski CPU model açıklaması ve device/seed başına128 uniform hedef satırı kullanıldı. RF TreeSHAP saldırı olasılığını en fazla6.66e-16 hatayla yeniden kurdu. Aile sırası Spearman ortalaması0.747. Yüzde paylar mutlak üye katkılarının aileler içinde toplanmasıyla normalleştirildi; grup-koalisyon SHAP değildir. LR logit katkısı ve IF normalden sapması ayrı açıklamalardır; IF sapması SHAP diye sunulmuyor.',refs:[12,13],source:'reports/robustness/feature_family_contributions.csv; reports/robustness/explanation_stability.csv; reports/robustness/local_verification.json'});
 text(s,'0,747',70,189,430,115,88,C.green,true);text(s,'aile sırası kararlılığı\nortalama Spearman',79,315,420,100,28);
 text(s,'6,66 × 10⁻¹⁶',78,470,490,65,42,C.ink,true);text(s,'en büyük yeniden oluşturma hatası',78,540,475,57,23,C.gray);
 text(s,'RF özellik aileleri, katkı payı (%)',615,170,590,40,24,C.gray);
 chart(s,['H','Jitter','MI','HH','HpHp'],[{name:'Mutlak katkı payı %',values:[25.74,25.65,25.12,11.92,11.57],fill:C.green}],{x:600,y:210,w:610,h:357,max:30,major:10});

 s=slide('Dış veri için aynı ölçümü kurduk',{foot:'Fixture her protokolü kapsamaz. Torii ve Mirai sonuçları destek kontrollü bilinen etiketler içindir',note:'115 özelliğin sayısal sözleşmesi1,000 geliştirme ve sonraki20,000 held-out paketle denetlendi; rtol/atol1e-5 içinde uyumsuzluk yok. Özgün N-BaIoT PCAP’ı yeniden üretilmiş sayılmaz. Legacy jitter capture-epoch artefaktı kalabilir. IoT-23 akış etiketleri bidirectional tuple/zaman ve paket destek denetimiyle eşlendi. QA düzeltmesi ilk CPU inference sonrasıydı; skorlar değişmedi, CPU metrikleri yeniden hesaplandı ve GPU final etiketlerle başladı. Unknown paketler özellik ve skorda kaldı, metrik paydasından çıktı.',refs:[1,2,14],source:'reports/external_data/feature_fixture_probe.json; reports/external_data/alignment_independent_checks.json; reports/external_data/label_support_corrections.json'});
 text(s,'20.000 paket',68,177,590,82,61,C.green,true);text(s,'115 / 115 özellik eşleşti',720,191,500,63,37,C.ink,true);
 text(s,'Bilinen etiketli paketlerin payı (%)',76,297,1100,45,27,C.gray);
 chart(s,['Hue','Echo','Hakai','Torii','Mirai'],[{name:'Etiket kapsamı %',values:[77.30336,99.57973,70.59645,45.88883,68.76788],fill:C.gray}],{x:68,y:351,w:1124,h:248});

 s=slide('Yeni ortamda normal trafik de alarm üretiyor',{foot:'Seçili 4 yakalama. Donmuş RF, tek kaynak fold, 3 seed. Bilinen normal alt kümede FPR (%).',note:'126 koşul63 CPU ve63 GPU skorlamadan oluşur; kaynakta önceden seçilmiş fold1, üç model ve üç seed kullanıldı. RF Echo normalinde CPU yüzde96.47, GPU96.70 yanlış alarm var. Fuzzing/OS normal alt kümelerinde yaklaşık100. Mirai’de RF recall74.33/73.95 ve FPR86.19/86.30. Hakai GPU recall73.53 ve FPR0.98 ile farklı davranır. Bu nedenle tek ve evrensel bir başarısızlık nedeni iddia etmiyoruz. Tam yakalamalarda unknown etiketler skorda kalır, metrikler bilinen alt kümeye koşulludur.',refs:[5],source:'reports/external_eval/capture_means.csv; reports/external_eval/verification.json'});
 let caps=['iot23_CTU-Honeypot-Capture-5-1','iot23_CTU-IoT-Malware-Capture-34-1','kitsune_fuzzing','kitsune_os_scan'];
 chart(s,['Echo','Mirai','Fuzzing','OS Scan'],['cpu','gpu'].map((b,i)=>({name:b.toUpperCase()+' FPR %',values:caps.map(c=>pct(r.external_rf.find(a=>a.backend===b&&a.capture_id===c).fpr)),fill:[C.gray,C.copper][i]})),{x:66,y:200,w:1130,h:371});
 text(s,'Hakai GPU RF: recall %73,53, FPR %0,98',78,589,1110,39,25,C.green,true);

 s=slide('Yeni eşik saldırıları da bastırıyor',{dark:true,foot:'Echo ile ayrı kalibrasyon. Recall 5 saldırılı, FPR 6 test yakalamasının ortalaması',note:'36 eşik ve216 eşleştirilmiş koşul, yeniden fit veya inference olmadan hesaplandı. Kalibrasyon yakalaması kendi testinde yok. Gösterilen GPU RF Echo senaryosunda FPR yüzde51.08’den13.74’e inerken recall75.69’dan34.11’e indi. CPU’da FPR53.06’dan9.54’e, recall81.72’den30.30’a indi. Hakai/Torii RF recall her iki backend’de sıfıra düştü. AP/ROC sıralaması değişmez. Bu, önceden görülen ortamlarda ayrı normal etiket erişimi kullanan keşifsel uyarlamadır; yeni kör başarı değildir.',refs:[7,9],source:'reports/threshold_adaptation/descriptive_macro.csv; reports/threshold_adaptation/verification.json'});
 let ar=r.adapt_rf.find(a=>a.backend==='gpu'&&a.calibration_capture.endsWith('5-1'));
 chart(s,['Saldırı yakalama','Yanlış alarm'],[{name:'Eski RF %',values:[pct(ar.baseline_recall),pct(ar.baseline_fpr)],fill:C.gray},{name:'Yeni eşik %',values:[pct(ar.adapted_recall),pct(ar.adapted_fpr)],fill:C.mint}],{x:63,y:207,w:800,h:363,dark:true});
 text(s,'AP aynı',940,258,280,60,38,C.mint,true);text(s,'Sıralama sabit\nKarar noktası farklı',940,343,280,120,28,C.paper);
 text(s,'Daha düşük FPR tek başına daha iyi tespit demek değil',78,592,1115,38,26,C.paper);

 s=slide('Karma eğitimi bağımsız bir deneyde sınadık',{foot:'25 bin toplam eğitim kotası. Yeni test örnekleri en fazla 100 bin satır / yakalama',note:'18 yeni cuML fit iki capture-disjoint panelde, fold1, üç seed ve LR/RF/IF ile yapıldı. N-BaIoT cihaz3..9 fit, cihaz2 kalibrasyon, cihaz1 testtir. A paneli Hue/Hakai/Fuzzing ile fit, Echo ile kalibrasyon ve Torii/Mirai/OS ile test. B paneli Echo/Mirai/OS ile fit, Hue kalibrasyon ve Hakai/Torii/Fuzzing test. Aile kotaları8334/8333/8333. LR/RF aynı satırlar, IF benign-only. Ayarlar kaynak seçiminden sabit ve yeni estimator CPU fallback yok. Kullanılan dış ortamlar önceden görüldüğü için keşifsel; iki benign-only capture geliştirmede kullanılır, yeni görülmemiş normal test yok. Yeni kaynak kalibrasyonu10k, eski13113 olduğundan fark salt eğitim etkisi değildir.',refs:[8],source:'config/mixed_experiment_v1.json; reports/mixed_experiment_v1/preservation_verification.json'});
 text(s,'18',69,177,330,110,94,C.green,true);text(s,'yeni GPU modeli',80,292,450,45,29);
 text(s,'3.271',710,177,510,110,94,C.ink,true);text(s,'eski dosya aynı kaldı',719,292,480,45,29);
 table(s,[['Panel','Eğitim yakalamaları','Kalibrasyon','Dış test'],['A','Hue, Hakai, Fuzzing','Echo','Torii, Mirai, OS'],['B','Echo, Mirai, OS','Hue','Hakai, Torii, Fuzzing']],[110,405,220,405],{y:395,h:192,size:23});

 s=slide('Karma eğitimde alarm ve yakalama düştü',{foot:'RF. Birleşik eşik kaynak ve dış normal veriyi kullanır. Paneller ve kalibrasyon boyutları farklı.',note:'A dış panelinde RF referans recall/FPR68.35/65.77, mixed source-only59.04/47.37, pooled34.24/6.59. B68.19/37.30,29.46/4.63,16.01/3.52. AP A0.74448→0.63609 ve B0.71780→0.67596. LR AP artsa da sabit eşik faydası otomatik artmadı. Kaynak cihaz1 örneğinde karma RF source-only recall A99.99/B99.98 ve FPR0.47/0.86 korundu; bu tüm dokuz cihaz için korunum değildir.18reload ve216metrik kontrolü passed.25k toplam kota kaynak payını azaltır; kaynak ayarları tekrar kullanılır ve kalibrasyon boyutu değişir. Dengeli dış iyileşme gözlenmedi, fakat bütün karma öğrenme/yöntemlerini reddetmiyoruz.',refs:[5,8],source:'reports/mixed_experiment_v1/external_macro.csv; reports/mixed_experiment_v1/verification.json'});
 for(let i=0;i<2;i++){
  let scen=['A','B'][i], ref=r.mixed_rf.find(a=>a.scenario===scen&&a.condition==='reference'), src=r.mixed_rf.find(a=>a.scenario===scen&&a.calibration_policy==='source_only'),pool=r.mixed_rf.find(a=>a.scenario===scen&&a.calibration_policy==='pooled_benign');
  text(s,'Panel '+scen,76+i*600,173,530,48,31,C.ink,true);
  chart(s,['Recall','FPR'],[{name:'Eski %',values:[pct(ref.recall),pct(ref.fpr)],fill:C.gray},{name:'Kaynak eşik %',values:[pct(src.recall),pct(src.fpr)],fill:C.green},{name:'Birleşik eşik %',values:[pct(pool.recall),pct(pool.fpr)],fill:C.copper}],{x:58+i*600,y:237,w:565,h:348});
 }

 s=slide('Deneylerin akademik karşılığı',{foot:'Katkı: roller, ölçüm, karar eşiği ve açıklamayı izlenebilir kanıtta birleştirmek',note:'Cihazı dışarıda tutma group-disjoint değerlendirmedir; başka capture ortamı cross-dataset genellemedir; ayrı normal etiketle eşik ayarı labelled calibration adaptation; birden fazla veri ailesinden fit multi-source learning kapsamına girer. Literatürde bunlar ilk kez bu projede ortaya çıkmıyor. Meidan hedef-cihaz normaline erişir; Catillo shared AE tasarımı bizim tüm hedefi dışlayan koşulla eşit değildir. Yue fusion/kalibrasyon koşulları farklıdır. Saka VAE/MMD kullanır, bizim üç tabular baseline bunu uygulamıyor. Sayısal yayın üstünlüğü kurmuyoruz. Erişim tam metin, indeksli yöntem veya özet düzeyinde ayrı kayıtlı.',refs:[1,3,5,6,7,8,12,13,15],source:'docs/ACADEMIC_SYNTHESIS_2026-10-29.md; reports/research_delivery/source_register.json'});
 table(s,[['Bizdeki deney','Akademik kavram','Yakın literatür'],['Cihazı geliştirme dışında tutma','Group-disjoint evaluation','Meidan [1], Catillo [6]'],['Başka trafik ortamını sınama','Cross-dataset generalization','Cantone [5]'],['Ayrı normal veriyle eşik','Calibration adaptation','Yue [7]'],['Veri ailelerini birlikte eğitme','Multi-source learning','Saka [8]'],['Skor ve açıklamayı yeniden kurma','Reproducibility ve XAI','Arp [3], Lundberg [12,13]']],[430,420,290],{y:199,h:385,size:23});

 s=slide('Sonuç ve sonraki adım',{foot:'Laboratuvar sonuçları. Tam RQ5 ve temiz makine tekrarı açık. Kurumsal onay ayrı süreçtir',note:'İlk dört araştırma sorusu için kapsamı açıklanmış kanıt vardır. Beşinci için sınırlı fit/bütçe ölçümü var; tam ingestion/temsil/batch ölçek matrisi tamam değil. Sonraki bilimsel adım geliştirmede hiç kullanılmamış normal bir capture/domain ve kaynak içi grup-validasyon düzenidir. Mevcut görülmüş hedefleri tekrar kör test diye adlandıramayız. Negatif dış bulgu projenin araştırma katkısıdır; bankanın güvenliği veya sıfır-gün ürün başarısı değildir.',refs:[3,5,15],source:'docs/MODEL_LIMITATIONS.md; docs/DECISION_LOG.md'});
 text(s,'Yüksek iç skor, dış kullanım için\ntek başına yeterli kanıt sağlamadı',70,187,1135,145,46,C.green,true);
 text(s,'İlk adım',78,393,235,50,30,C.ink,true);text(s,'Kullanılmamış normal hedef\nve kaynak içi grup doğrulaması',370,390,810,95,31);
 text(s,'Tamamlanacak',78,531,275,50,28,C.gray,true);text(s,'Mühendislik ölçek matrisi\nve temiz ortamda tekrar üretim',370,523,810,95,29,C.gray);

 s=slide('Kaynaklar',{dark:true,note:'Buradaki numaralar sunum boyunca aynı kaynakları işaret eder. Tam bibliyografya ve DOI bağlantıları bu slaydın notlarındadır. Hedefli araştırma sistematik derleme değildir. Cantone yazar ön baskısı/final metadata, IoT-23 atıf sürümü/yerel v2 farkı ve kısmi yayıncı erişimleri araştırma kaydında açıklanmıştır.',refs:r.references.map(x=>x.id),source:'reports/research_delivery/source_register.json'});
 const labels=['[1] Meidan ve ark. 2018  N-BaIoT','[2] Mirsky ve ark. 2018  Kitsune','[3] Arp ve ark. 2022  Güvenlik ML değerlendirmesi','[4] Sommer, Paxson 2010  İşletim bağlamı','[5] Cantone ve ark. 2024  Veri setleri arası aktarım','[6] Catillo ve ark. 2023  Ortak IoT modeli','[7] Yue ve ark. 2026  Düşük FPR ve kalibrasyon','[8] Saka ve ark. 2025  AlignAD-VAE','[9] Saito, Rehmsmeier 2015  PR değerlendirmesi','[10] Breiman 2001  Random Forest','[11] Liu ve ark. 2008  Isolation Forest','[12] Lundberg, Lee 2017  SHAP','[13] Lundberg ve ark. 2020  TreeExplainer','[14] Garcia ve ark. 2020  IoT-23','[15] Tabassi 2023  NIST AI RMF'];
 for(let i=0;i<labels.length;i++)text(s,labels[i],74+(i>=8?610:0),192+(i>=8?i-8:i)*50,570,43,23,C.paper);
 for(const {s,note,refs,source} of notes){
  const bib=r.references.filter(a=>refs.includes(a.id)).map(a=>`[${a.id}] ${a.reference} ${a.url}\nErişim kapsamı: ${a.access_scope}`).join('\n\n');
  s.speakerNotes.text=note+'\n\nProje kanıtı: '+source+'\n\n'+bib;
 }
 return {slides:p.slides.items.length};
}


