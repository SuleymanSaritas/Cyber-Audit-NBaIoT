# Source inventory

## 28 October 2026 — authorised external pilot and academic update

New independent-data acquisition is authorised by the user. The accepted local N-BaIoT copy is neither redownloaded nor source-matched. Exact new download URLs, byte counts and SHA-256 hashes are in workspace `archive/external_datasets/iot23_v2/manifest.json` and `kitsune/manifest.json`.

- IoT-23 official v2: https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/ ; publisher documentation https://www.stratosphereips.org/datasets-iot23 . Five complete pilot captures and their annotation rules are retained; v2 work-in-progress caveat preserved.
- Kitsune: https://archive.ics.uci.edu/dataset/516/kitsune+network+attack+dataset ; DOI 10.24432/C5D90Q; author-published files https://www.kaggle.com/datasets/ymirsky/network-attack-dataset-kitsune . Complete OS Scan/Fuzzing features and labels; no external model evaluation yet.
- CICIoT2023: https://www.unb.ca/cic/datasets/iotdataset-2023.html . Candidate only; official download form/server error prevented normal acquisition in this session. No user contact details submitted.
- Closest studies newly inspected: Catillo et al. 2023 (10.3390/app13020837), Cantone et al. 2024 author preprint (https://arxiv.org/html/2402.10974v1), Yue et al. 2026 (10.3390/e28091026), label harmonisation 2026 (10.1016/j.iot.2026.102030), and Saito/Rehmsmeier 2015 (10.1371/journal.pone.0118432). Access limits and exact protocol differences are in docs/LITERATURE_MATRIX.md. Some publisher direct pages returned 429/403; indexed primary sections or abstracts were inspected instead, explicitly distinguished from full-text review.

Earlier inventory statements below remain historical context; they do not supersede the current pilot manifests or DEVAM.md.

## Included original project documents
- docs/BAU_English_Project_Proposal-2.docx: original accessible final proposal, version 2.
- docs/Claude_Project_Handoff_EN.md: original handoff from 22 October 2026, version 0.

## Dataset (links only; raw bytes NOT included)
- UCI dataset DOI: https://doi.org/10.24432/C5RC8J
- Catalogue: https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot
- Official archive: https://archive.ics.uci.edu/static/public/442/detection+of+iot+botnet+attacks+n+baiot.zip
- Historical sample: https://archive.ics.uci.edu/ml/machine-learning-databases/00442/Danmini_Doorbell/benign_traffic.csv
- Proposal records CC BY 4.0; retain actual licence and attribution during acquisition.
- Catalogue count: 7,062,606 rows; nine devices; 115 features; not independently reproduced in this package.

## Bibliographic sources in proposal (links only; PDFs NOT included)
- Meidan et al. (2018), N-BaIoT: https://doi.org/10.1109/MPRV.2018.03367731
- Sommer & Paxson (2010): https://doi.org/10.1109/SP.2010.25
- Arp et al. (2022): https://www.usenix.org/conference/usenixsecurity22/presentation/arp
- Cantone et al. (2024): https://doi.org/10.1109/ACCESS.2024.3472907
- Saka et al. (2025), AlignAD-VAE: https://doi.org/10.1109/Trustcom66490.2025.00100
- Liu et al. (2008), Isolation Forest: https://doi.org/10.1109/ICDM.2008.17
- Lundberg & Lee (2017): https://papers.nips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html
- Saito & Rehmsmeier (2015): https://doi.org/10.1371/journal.pone.0118432
- Tabassi (2023), NIST AI RMF: https://doi.org/10.6028/NIST.AI.100-1
- LOF documentation: https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.LocalOutlierFactor.html

These links are transcribed from the proposal, not newly verified on 28 October 2026. Full bibliographic text remains in the original proposal and its extraction. Historical limited access checks are described in Appendix A. No downloaded paper PDF or full dataset was available to include. Do not infer that linked material has been read or validated during packaging.
