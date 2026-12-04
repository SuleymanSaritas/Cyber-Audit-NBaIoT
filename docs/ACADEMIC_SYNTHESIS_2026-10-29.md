# Akademik sentez ve kaynak erişim kaydı — 29 Ekim 2026

Bu hedefli araştırma, güncellenen proposal ve genel rapordaki [1]–[15] numaralandırmasını kullanır. Sistematik derleme ya da literatürde ilk çalışma iddiası değildir. Tam metin, indeksli yöntem metni ve özet/metadata erişimleri aşağıda ayrı açıklanır.

## Deneylerin akademik konumu

| Deney | Akademik karşılığı | İlgili kaynak ve yorum sınırı |
|---|---|---|
| E1 cihaz ayrımı | Group-disjoint evaluation, device transfer | [1,6]: tüm hedef cihazını dışlamak, hedef normal verisine erişen AE tasarımıyla eşdeğer değildir. |
| E2 GPU/bütçe | Computational experiment, implementation comparison | Farklı sklearn/cuML uygulamaları ve sınırlı tek fit süresi saf donanım hızlandırması değildir. Tam RQ5 açık. |
| E3 aile dışlama/açıklama | Unseen-family evaluation, XAI consistency | [3,7,12,13]: kaynak koşulları farklı; açıklama yeniden oluşumu nedensellik kanıtı değildir. |
| E4 dış test/eşleme | Cross-dataset generalization, measurement alignment | [2,5,14]: 115 sütun eşitliği tek başına semantik eşitlik değildir; fixture ve etiket desteği koşulları gerekir. |
| E5 normal etiketle eşik | Labelled calibration adaptation | [7,9]: AP sabitken recall/FPR değişir; kaymış dağılım için koşulsuz FPR garantisi yok. |
| E6 karma eğitim | Multi-source learning, domain generalization study | [8]: VAE/MMD uygulanmadı. Sabit bütçeli temel model negatif sonucu tüm uyarlama yöntemlerini reddetmez. |

Katkı yeni sınıflandırıcı değildir. Katkı; kaynak seçimi, ayrım, kalibrasyon, skor, metrik ve açıklamayı izlenebilir kanıtta birleştirmek ve yüksek iç sıralama başarısının işletim noktası/ortam aktarım sınırlarını deneylerle göstermektir. NIST [15] kavramsal izlenebilirlik çerçevesidir; uyum sertifikası değildir.

RF yüksek iç AP/recall yanında %2,5269 ortalama FPR verdi. Donmuş dış testte bazı normal trafikler neredeyse tamamen alarmlandı. Eşik uyarlaması ve karma eğitimde yanlış alarm azalması saldırı yakalama kaybıyla birlikte değerlendirildi. Sonraki keşifsel deneyler birincil deneyin yerine geçirilmedi; eski artifact korunum kanıtı ayrı tutuldu.

## Kaynak kayıtları

### [1] Meidan et al. (2018)

Meidan, Y., Bohadana, M., Mathov, Y., Mirsky, Y., Breitenbacher, D., Shabtai, A., & Elovici, Y. (2018). N-BaIoT: Network-based detection of IoT botnet attacks using deep autoencoders. IEEE Pervasive Computing, 17(3), 12–22.
Yayın bağlantısı: https://doi.org/10.1109/MPRV.2018.03367731
İncelenen erişim: https://arxiv.org/pdf/1805.03409
Erişim kapsamı: Author PDF; device-specific method and evaluation inspected.
Kontrol tarihi: 2026-10-29

### [2] Mirsky et al. (2018)

Mirsky, Y., Doitshman, T., Elovici, Y., & Shabtai, A. (2018). Kitsune: An ensemble of autoencoders for online network intrusion detection. NDSS.
Yayın bağlantısı: https://doi.org/10.14722/ndss.2018.23204
İncelenen erişim: https://arxiv.org/abs/1802.09089
Erişim kapsamı: Author abstract/metadata; extractor lineage, not a reproduced detector.
Kontrol tarihi: 2026-10-29

### [3] Arp et al. (2022)

Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Wressnegger, C., Cavallaro, L., & Rieck, K. (2022). Dos and don’ts of machine learning in computer security. USENIX Security 22, 3971–3988.
Yayın bağlantısı: https://www.usenix.org/conference/usenixsecurity22/presentation/arp
İncelenen erişim: https://www.usenix.org/system/files/sec22-arp.pdf
Erişim kapsamı: Publisher paper and evaluation-pitfall sections inspected.
Kontrol tarihi: 2026-10-29

### [4] Sommer and Paxson (2010)

Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. IEEE Symposium on Security and Privacy, 305–316.
Yayın bağlantısı: https://doi.org/10.1109/SP.2010.25
İncelenen erişim: https://doi.org/10.1109/SP.2010.25
Erişim kapsamı: Bibliographic/conceptual reference; no reproduced numerical claims.
Kontrol tarihi: 2026-10-29

### [5] Cantone et al. (2024)

Cantone, M., Marrocco, C., & Bria, A. (2024). Machine learning in network intrusion detection: A cross-dataset generalization study. IEEE Access, 12, 144489–144508.
Yayın bağlantısı: https://doi.org/10.1109/ACCESS.2024.3472907
İncelenen erişim: https://arxiv.org/html/2402.10974v1
Erişim kapsamı: Author preprint methods/results inspected; v1 has different title and is not assumed text-identical to final publication.
Kontrol tarihi: 2026-10-29

### [6] Catillo et al. (2023)

Catillo, M., Pecchia, A., & Villano, U. (2023). A deep learning method for lightweight and cross-device IoT botnet detection. Applied Sciences, 13(2), 837.
Yayın bağlantısı: https://doi.org/10.3390/app13020837
İncelenen erişim: https://www.mdpi.com/2076-3417/13/2/837
Erişim kapsamı: Publisher-indexed methods inspected; direct XML/HTML returned429. Access limitation retained.
Kontrol tarihi: 2026-10-29

### [7] Yue et al. (2026)

Yue, J., Lu, Y., & Xie, Y. (2026). Detecting unseen IoT attacks with calibrated dual evidence under low false-positive budget. Entropy, 28(9), 1026.
Yayın bağlantısı: https://doi.org/10.3390/e28091026
İncelenen erişim: https://pubmed.ncbi.nlm.nih.gov/42793938/
Erişim kapsamı: PubMed metadata/abstract and publisher-indexed design inspected; direct publisher429. No result reproduction.
Kontrol tarihi: 2026-10-29

### [8] Saka et al. (2025)

Saka, S., Selis, V., & Marshall, A. (2025). AlignAD-VAE: A variational autoencoder with MMD-based dataset alignment for network anomaly detection. IEEE TrustCom, 861–867.
Yayın bağlantısı: https://doi.org/10.1109/Trustcom66490.2025.00100
İncelenen erişim: https://livrepository.liverpool.ac.uk/3196920/
Erişim kapsamı: University metadata and indexed author-PDF abstract inspected; direct PDF406. No quantitative comparison to our models.
Kontrol tarihi: 2026-10-29

### [9] Saito and Rehmsmeier (2015)

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432.
Yayın bağlantısı: https://doi.org/10.1371/journal.pone.0118432
İncelenen erişim: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432
Erişim kapsamı: Publisher theoretical/evaluation text inspected.
Kontrol tarihi: 2026-10-29

### [10] Breiman (2001)

Breiman, L. (2001). Random forests. Machine Learning, 45, 5–32.
Yayın bağlantısı: https://doi.org/10.1023/A:1010933404324
İncelenen erişim: https://link.springer.com/article/10.1023/A:1010933404324
Erişim kapsamı: Publisher abstract and metadata inspected.
Kontrol tarihi: 2026-10-29

### [11] Liu et al. (2008)

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. IEEE ICDM, 413–422.
Yayın bağlantısı: https://doi.org/10.1109/ICDM.2008.17
İncelenen erişim: https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/icdm08b.pdf
Erişim kapsamı: Established algorithm citation; current author PDF timed out; detailed new claims avoided.
Kontrol tarihi: 2026-10-29

### [12] Lundberg and Lee (2017)

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30.
Yayın bağlantısı: https://papers.nips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html
İncelenen erişim: https://papers.nips.cc/paper/7062-a-unified-approach-to-interpreting-model-predictions.pdf
Erişim kapsamı: Primary proceedings abstract/additive explanation definition inspected.
Kontrol tarihi: 2026-10-29

### [13] Lundberg et al. (2020)

Lundberg, S. M., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2, 56–67.
Yayın bağlantısı: https://doi.org/10.1038/s42256-019-0138-9
İncelenen erişim: https://www.nature.com/articles/s42256-019-0138-9
Erişim kapsamı: Publisher abstract/metadata inspected; local numerical explanation checks are our evidence.
Kontrol tarihi: 2026-10-29

### [14] Garcia et al. (2020)

Garcia, S., Parmisano, A., & Erquiaga, M. J. (2020). IoT-23: A labeled dataset with malicious and benign IoT network traffic (Version1.0.0) [Dataset]. Zenodo.
Yayın bağlantısı: https://doi.org/10.5281/zenodo.4743746
İncelenen erişim: https://www.stratosphereips.org/datasets-iot23
Erişim kapsamı: Official citation/design/flow-label explanation inspected; our v2 pilot is separately file-hash pinned.
Kontrol tarihi: 2026-10-29

### [15] Tabassi (2023)

Tabassi, E. (2023). Artificial intelligence risk management framework AI RMF1.0 (NIST AI100-1). NIST.
Yayın bağlantısı: https://doi.org/10.6028/NIST.AI.100-1
İncelenen erişim: https://www.nist.gov/itl/ai-risk-management-framework
Erişim kapsamı: Official voluntary framework; conceptual audit vocabulary, no certification claim.
Kontrol tarihi: 2026-10-29

## Araştırma ve sonuç sınırı

Cantone [5] için yazar ön baskısı incelendi; final IEEE yayın metadata’sı ayrı doğrulandı, metin eşitliği varsayılmadı. Catillo [6] ve Yue [7] için indeksli yöntem/özet ve resmi metadata kullanıldı; doğrudan yayıncı erişimi 429. Saka [8] üniversite metadata ve indeksli yazar özetiyle sınırlandırıldı (PDF 406). Bu nedenle yayınlar arasında sayısal üstünlük tablosu kurulmadı.

Kitsune [2] DOI ve yazar sırası ayrıca resmi NDSS ilk sayfası ve Ben-Gurion yayın kaydıyla kontrol edildi: https://www.ndss-symposium.org/wp-content/uploads/2018/02/ndss2018_03A-3_Mirsky_paper.pdf ; https://cris.bgu.ac.il/en/publications/kitsune-an-ensemble-of-autoencoders-for-online-network-intrusion-/

IoT-23 [14] resmi atıf Version 1.0.0’a aittir; kullanılan yerel v2 pilot dosyaları ayrı SHA-256 manifestiyle sabittir. Kullanılan N-BaIoT yeniden indirilmedi veya dış kaynakla eşlenmedi. Önceki matristeki 2026 etiket harmonizasyonu adayı ayrıntılı kural incelemesi yapılmadığı için bu 15 kaynaklık temel kaynakçaya alınmadı.

Açık işler: kullanılmamış normal hedef yakalama/domain, kaynak içi karma model seçimi tasarımı, tam RQ5 mühendislik matrisi, temiz makine tekrar üretimi ve kurumsal biçim/danışman/onay kapanışı. Bu teslim mevcut deneyleri raporlar; bu açık işleri tamamlanmış saymaz.
