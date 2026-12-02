import os
import re
import glob
import pandas as pd
import matplotlib.pyplot as plt


def analyze_cpu_scheduling(csv_file='results.csv'):
    name = os.path.splitext(os.path.basename(csv_file))[0]
    try:
        # 1. results.csv dosyasını oku
        df = pd.read_csv(csv_file)
        print("--- Okunan Simülasyon Verileri ---")
        print(df)
        print("\n" + "=" * 40 + "\n")

        required = {'Algorithm', 'WaitingTime', 'TurnaroundTime'}
        if not required.issubset(df.columns):
            print(f"Hata: CSV dosyasında şu sütunlar olmalı: {required}")
            return

        # 2. Algoritma başına ortalama değerler
        avg_metrics = df.groupby('Algorithm')[['WaitingTime', 'TurnaroundTime']].mean().reset_index()
        print("Algoritma Bazlı Ortalama Performans Değerleri:")
        print(avg_metrics)

        # 3. Özet raporu CSV olarak kaydet
        avg_metrics.to_csv(f'summary_{name}.csv', index=False)
        print(f"\n[Bilgi] Özet metrikler 'summary_{name}.csv' dosyasına kaydedildi.")

        # 4. Yan yana iki grafik: sol = çubuk, sağ = daire
        fig, (ax_bar, ax_pie) = plt.subplots(1, 2, figsize=(16, 7))

        # --- Sol: Çubuk grafik ---
        x = range(len(avg_metrics))
        width = 0.35
        ax_bar.bar([i - width / 2 for i in x], avg_metrics['WaitingTime'],
                   width=width, label='Ort. Bekleme Süresi (Waiting Time)', color='skyblue')
        ax_bar.bar([i + width / 2 for i in x], avg_metrics['TurnaroundTime'],
                   width=width, label='Ort. Dönüş Süresi (Turnaround Time)', color='salmon')
        ax_bar.set_xlabel('Algoritmalar', fontsize=12, fontweight='bold')
        ax_bar.set_ylabel('Süre (ms)', fontsize=12, fontweight='bold')
        ax_bar.set_title('Performans Karşılaştırması (Çubuk Grafik)', fontsize=13, fontweight='bold')
        ax_bar.set_xticks(list(x))
        ax_bar.set_xticklabels(avg_metrics['Algorithm'])
        ax_bar.legend()
        ax_bar.grid(axis='y', linestyle='--', alpha=0.7)

        # --- Sağ: Daire grafik (ortalama bekleme süresinin algoritmalara dağılımı) ---
        ax_pie.pie(avg_metrics['WaitingTime'],
                   labels=avg_metrics['Algorithm'],
                   autopct='%1.1f%%',
                   startangle=90,
                   colors=plt.cm.Pastel1.colors,
                   wedgeprops={'edgecolor': 'white'})
        ax_pie.set_title('Ortalama Bekleme Süresi Dağılımı (Daire Grafik)', fontsize=13, fontweight='bold')

        fig.suptitle('CPU Zamanlama Algoritmaları Analizi', fontsize=16, fontweight='bold')
        plt.tight_layout()

        # 5. Yüksek çözünürlüklü kaydet
        plt.savefig(f'chart_{name}.png', dpi=300, bbox_inches='tight')
        print(f"[Bilgi] Grafik 'chart_{name}.png' olarak kaydedildi.")

        # 6. Ekranda göster
        plt.show()
        plt.close(fig)

    except FileNotFoundError:
        print(f"Bilgi: '{csv_file}' dosyası henüz bulunamadı. C++ ekibi dosyayı oluşturunca betik çalışacaktır.")


if __name__ == "__main__":
    # CSV dosyalarının bulunduğu klasör (C++ programı farklı klasöre yazıyorsa burayı değiştirin)
    RESULTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo kökü (cpu_project'in bir üstü)

    files = glob.glob(os.path.join(RESULTS_DIR, 'results*.csv'))
    if not files:
        print(f"Bilgi: '{RESULTS_DIR}' klasöründe results*.csv bulunamadı.")
    else:
        def sira(f):  # results_12.csv -> 12 ; numarasız dosya -> -1
            m = re.search(r'(\d+)', os.path.basename(f))
            return (int(m.group(1)) if m else -1, os.path.getmtime(f))
        latest = max(files, key=sira)  # en yüksek numaralı = en son test
        print(f"En son sonuç dosyası: {latest}")
        analyze_cpu_scheduling(latest)
