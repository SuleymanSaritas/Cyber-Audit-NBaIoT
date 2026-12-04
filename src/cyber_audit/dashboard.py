"""Read saved evidence only; viewing the dashboard never trains a model."""
import json
import pandas as pd
import streamlit as st
from cyber_audit.common import REPORTS, ARTIFACTS, CONFIG, read_json

st.set_page_config(page_title="Cyber Audit — N-BaIoT", layout="wide")
st.title("Cyber Audit · Görülmemiş cihaz değerlendirmesi")
st.caption("N-BaIoT laboratuvar verisi · Yerel Kaggle kopyası · Açık veri araştırma prototipi")
files = list((ARTIFACTS / "core").glob("device_*/seed_*/*/result.json"))
records = [read_json(f) for f in files]
st.metric("Tamamlanan ana değerlendirme", f"{len(records)} / 81")
if not records:
    st.info("Ana deney sonuçları hazırlanıyor.")
    st.stop()
data = pd.DataFrame(records)
tabs = st.tabs(["Sonuçlar", "Cihaz ve eşik", "Kanıt kaydı", "Veri ve yöntem", "Tamamlanma", "Colab GPU", "Sağlamlık ve açıklamalar", "Bağımsız dış test"])
with tabs[0]:
    st.write("Seed ortalaması cihaz içinde alınır; her cihaz eşit ağırlık taşır.")
    measures = ["ap", "recall", "fpr", "roc_auc", "pr_auc"]
    device = data.groupby(["device_name", "model"])[measures].mean().reset_index()
    st.dataframe(device.groupby("model")[measures].mean(), width="stretch")
    metric = st.selectbox("Ölçüt", measures)
    st.bar_chart(device.pivot(index="device_name", columns="model", values=metric))
    st.caption("AP ve trapezoidal PR-AUC farklı ölçütlerdir. IF yalnız benign eğitim bilgisi kullanır.")
with tabs[7]:
    external = REPORTS / "external_eval"
    if (external / "verification.json").exists():
        st.write("7 dış yakalama · 63 CPU + 63 GPU değerlendirmesi · yeni eğitim yok")
        st.warning("Yüksek recall, yüksek FPR ile birlikte başarı sayılmaz. Torii ve Mirai etiket kapsamı sınırlıdır; sonuçlar yalnız doğrulanmış etiket alt kümesi içindir.")
        st.dataframe(pd.read_csv(external / "capture_means.csv"), width="stretch")
        st.json(read_json(external / "verification.json"))
        figure=external / "external_operating_points.png"
        if figure.exists(): st.image(str(figure), width="stretch")
        st.caption("115 özellik paket fixture ile eşlendi. Tek kaynak fold ve üç seed; CPU/GPU farklı donmuş uygulamalardır. Hedef eşikleri yeniden ayarlanmadı.")
        adaptation=REPORTS / "threshold_adaptation"
        if (adaptation / "verification.json").exists():
            st.subheader("Ayrı normal trafikle keşifsel eşik uyarlaması")
            st.dataframe(pd.read_csv(adaptation / "descriptive_macro.csv"), width="stretch")
            st.json(read_json(adaptation / "verification.json"))
            st.caption("Bu ayrı koşulda Hue veya Echo normal etiketleriyle yeni eşik belirlendi; kalibrasyon yakalaması kendi testine girmedi. Model ve skorlar değişmedi. FPR düşüşünü recall ile birlikte okuyun.")
    else:
        st.info("Dış veri eşleme ve CPU/Colab çıktılarının son doğrulaması sürüyor.")
with tabs[1]:
    name = st.selectbox("Test cihazı", sorted(data.device_name.unique()))
    selected = data[data.device_name == name]
    st.dataframe(selected[["model", "seed", "ap", "recall", "fpr", "threshold",
                           "calibration_fpr", "calibration_rows", "n"]], width="stretch")
    st.caption("Kalibrasyon hedefi %1; test cihazının eşiği yeniden ayarlanmaz.")
with tabs[2]:
    run_id = st.selectbox("Koşu", sorted(data.run_id))
    record = next(r for r in records if r["run_id"] == run_id)
    st.json(record)
    st.download_button("Kanıt kaydını indir", json.dumps(record, indent=2, ensure_ascii=False),
                       file_name=f"{run_id}.json", mime="application/json")
    folder = ARTIFACTS / "core" / f"device_{record['device_id']}" / f"seed_{record['seed']}" / record["model"]
    prediction_file = folder / "predictions.parquet"
    if prediction_file.exists():
        import pyarrow.parquet as pq
        preview = pq.ParquetFile(prediction_file).read_row_group(
            0, columns=["source_id", "source_row", "binary_target", "score", "prediction"]).slice(0, 20)
        st.dataframe(preview.to_pandas(), width="stretch")
    else:
        st.info("Bu kopya sonuç özetlerini içeriyor. Satır düzeyinde inceleme için CYBER_AUDIT_ARTIFACTS_DIR değişkenini tam yerel artifacts klasörüne ayarlayın.")
    st.caption("source_id, veri envanterindeki dosya checksum'una; source_row özgün CSV veri satırına bağlanır.")
with tabs[3]:
    inventory = read_json(REPORTS / "data_inventory.json")
    st.dataframe(pd.DataFrame(inventory["devices"]), width="stretch")
    st.write(f"Toplam satır: {inventory['total_rows']:,}")
    st.write(f"Tam vektör tekrarları: {inventory['duplicate_rows']:,}")
    st.json(read_json(CONFIG))
    st.info("Bulgular bu laboratuvar benchmark'ıyla sınırlıdır. Banka güvenliği, canlı izleme veya sıfırıncı gün tespiti ölçülmez.")
with tabs[4]:
    failures = list((ARTIFACTS / "core").glob("device_*/seed_*/*/failure.json"))
    unresolved = [str(p.parent) for p in failures if not (p.parent / "result.json").exists()]
    st.write("Çözümlenmemiş başarısız koşular:", unresolved or "Yok")
    check = REPORTS / "verification.json"
    if check.exists():
        st.json(read_json(check))
    else:
        st.warning("Tüm kayıtlar için son yeniden doğrulama henüz tamamlanmadı.")
    st.caption("Ek analizlerin doğrulama durumu Sağlamlık ve açıklamalar sekmesindedir.")
with tabs[5]:
    gpu_folder = REPORTS / "colab_gpu"
    if (gpu_folder / "verification.json").exists():
        st.subheader("Tesla T4 üzerinde GPU uzantısı")
        st.write("25.000 ve 100.000 eğitim satırı; dokuz cihaz, üç seed ve üç GPU modeli.")
        st.dataframe(pd.read_csv(gpu_folder / "gpu_summary.csv"), width="stretch")
        st.json(read_json(gpu_folder / "verification.json"))
        st.caption("cuML ve scikit-learn uygulamaları farklıdır. Süre oranları bu donanım ve iş akışlarını karşılaştırır.")
        for figure in ["cpu_gpu_fit.png", "gpu_activity.png"]:
            path = gpu_folder / "figures" / figure
            if path.exists():
                st.image(str(path), width="stretch")
    else:
        st.info("GPU sonuçlarının indirilmesi ve yerel doğrulaması bekleniyor.")
with tabs[6]:
    folder = REPORTS / "robustness"
    if (folder / "gpu_verification.json").exists():
        st.dataframe(pd.read_csv(folder / "comparison.csv"), width="stretch")
        st.json(read_json(folder / "gpu_verification.json"))
        st.caption("Aile dışlama ve random-row farklı test kapsamları kullanır. Bunlar nedensel sızıntı veya saha başarısı ölçümü değildir.")
    else:
        st.info("GPU ek deneyleri henüz yerelde doğrulanmadı.")
    if (folder / "local_verification.json").exists():
        st.write("Kayıtlı CPU modellerinin açıklamaları doğrulandı; yeni CPU eğitimi yapılmadı.")
        st.json(read_json(folder / "duplicate_audit.json"))
        st.dataframe(pd.read_csv(folder / "explanation_stability.csv"), width="stretch")
        st.caption("RF: eğitim yaprak sayımlarına dayanan TreeSHAP. LR: logit katkıları. IF: benign referans sapması, SHAP değildir.")
