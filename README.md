# Tekil Temel Hesabı - TS 500

Bu proje, TS 500 (Türk Standardı - Betonarme Yapıların Hesap ve Yapım Kuralları) standardına göre tekil temel hesabı yapan kapsamlı bir Python uygulamasıdır.

## 🏗️ Özellikler

### Teknik Hesaplamalar
- ✅ **Otomatik iteratif boyutlandırma** (tüm kontroller sağlanana kadar)
- ✅ **Minimum donatı optimizasyonu** (ρmin = 0.0015 otomatik kontrolü)
- ✅ **Temel boyutlandırma** (temel ağırlığı ile iteratif hesap)
- ✅ **Zemin gerilme kontrolü** (yük kombinasyonları ile)
- ✅ **Eğilme donatısı tasarımı** (iki yön için)
- ✅ **Tek yönlü kesme kontrolü**
- ✅ **Zımbalama kontrolü** (kritik çevre yöntemi)
- ✅ **Minimum donatı kontrolleri**
- ✅ **TS 500 uyumlu güvenlik katsayıları**

### Kullanıcı Arayüzleri
- 🖥️ **Komut satırı versiyonu** (`temel.py`)
- 🎨 **Grafik arayüz** (`temel_gui.py`) - Otomatik boyutlandırma seçeneği
- 🚀 **Gelişmiş GUI** (`enhanced_gui.py`) - Tam özellikli profesyonel arayüz

### Ek Özellikler
- 💾 **Hesap kaydetme/yükleme** (JSON formatı)
- 📄 **Rapor dışa aktarım** (Metin formatı)
- 🎯 **DXF Donatı Planı** (CAD uyumlu teknik çizim)
- 🔧 **Birim çevirici**
- 📊 **Malzeme tabloları**
- 📚 **TS 500 referans bilgileri**

## 📁 Dosya Yapısı

```
TEKIL TEMEL/
├── temel.py                  # Ana hesap motoru (konsol)
├── temel_gui.py              # Grafik kullanıcı arayüzü
├── enhanced_gui.py           # Gelişmiş GUI (kaydet/yükle özellikli)
├── launch_gui.py             # GUI başlatıcı (hata yönetimi ile)
├── donati_cizici.py          # Gelişmiş DXF çizim modülü (ezdxf gerekli)
├── basit_dxf_cizici.py       # Basit DXF çizim modülü (sadece Python std lib)
└── README.md                # Bu dosya
```

## 🚀 Kullanım

### 1. Komut Satırı Versiyonu

```bash
python temel.py
```

**Özellikler:**
- Örnek hesap çalıştırma
- İnteraktif değer girişi
- Menü sistemli navigasyon

### 2. Basit GUI Versiyonu

```bash
python temel_gui.py
```

**Özellikler:**
- Sekme tabanlı giriş paneli
- Görsel sonuç sunumu
- 3D temel görselleştirmesi
- Kontrol tablosu

### 3. Gelişmiş GUI Versiyonu

```bash
python enhanced_gui.py
```

**Ek özellikler:**
- Hesap kaydetme/yükleme
- Rapor dışa aktarım
- Birim çevirici
- Malzeme tabloları
- Yardım sistemi

### 4. Güvenli Başlatma

```bash
python launch_gui.py
```

Hata yönetimi ve bağımlılık kontrolü ile güvenli başlatma.

## 📊 Giriş Parametreleri

### Yükler
- **Nd**: Düşey yük (kN)
- **Md_x**: X ekseni etrafında moment (kNm)
- **Md_y**: Y ekseni etrafında moment (kNm)
- **Vd_x**: X yönünde kesme kuvveti (kN)
- **Vd_y**: Y yönünde kesme kuvveti (kN)

### Geometri
- **h_temel**: Temel yüksekliği (mm)
- **cx, cy**: Kolon boyutları (mm)

### Malzeme Özellikleri
- **fck**: Beton karakteristik basınç dayanımı (MPa)
- **fyk**: Çelik akma dayanımı (MPa)
- **sigma_zemin**: İzin verilen zemin gerilmesi (kN/m²)

**Ek özellikler:**
- Hesap kaydetme/yükleme
- Rapor dışa aktarım
- **DXF Donatı Planı Export**
- Birim çevirici
- Malzeme tabloları
- Yardım sistemi

## 🎯 DXF Donatı Planı Özelliği

Program, hesaplanan donatıları şekildeki gibi teknik çizim formatında DXF dosyası olarak kaydetme özelliğine sahiptir.

### DXF Çizim İçeriği:
- ✅ **Plan Görünümü**: Temel konturu, kolon ve donatı yerleşimi
- ✅ **Kesit Görünümleri**: A-A ve B-B kesitleri
- ✅ **Donatı Detayları**: Pozisyon tablosu ve donatı bilgileri
- ✅ **Ölçülendirme**: Tüm boyutlar ve ölçü çizgileri
- ✅ **Başlık Bloğu**: Proje bilgileri ve TS 500 referansı

### DXF Katmanları:
- `TEMEL_KONTURU`: Temel dış hatları
- `KOLON`: Kolon geometrisi  
- `DONATI_X`: X yönü donatıları
- `DONATI_Y`: Y yönü donatıları
- `OLCULER`: Ölçü çizgileri
- `YAZILAR`: Tüm yazılar ve etiketler
- `KESIT`: Kesit görünümleri
- `CERCEVE`: Çerçeveler ve tablolar

### Kullanım:
1. Temel hesabını tamamlayın
2. "DXF Çizim Kaydet" butonuna tıklayın
3. Dosya konumunu seçin ve kaydedin
4. AutoCAD, LibreCAD veya benzer CAD programlarında açın

## 📋 Çıktı Sonuçları

### Temel Boyutları
- Optimum temel boyutları (L x B x h)
- Temel hacmi ve ağırlığı
- Zemin gerilme kontrolü

### Donatı Tasarımı
- X ve Y yönü donatı çapları
- Donatı sayısı ve aralıkları
- Toplam donatı alanları

### Güvenlik Kontrolleri
- ✅/❌ Zemin gerilme kontrolü
- ✅/❌ Tek yönlü kesme kontrolü
- ✅/❌ Zımbalama kontrolü
- ✅/❌ Minimum donatı kontrolü

## 📐 TS 500 Uyumluluğu

Program aşağıdaki TS 500 gerekliliklerine uygun olarak geliştirilmiştir:

### Güvenlik Katsayıları
- **γc = 1.5** (Beton için)
- **γs = 1.15** (Çelik için)

### Tasarım Dayanımları
- **fcd = fck / γc** (Tasarım beton dayanımı)
- **fyd = fyk / γs** (Tasarım çelik dayanımı)

### Donatı Gereklilikleri
- **ρmin = 0.0015** (Minimum donatı oranı)
- **s_max = 300 mm** (Maksimum aralık)
- **s_min = 150 mm** (Minimum aralık)

### Kesme Dayanımları
- **τc = 0.65√fck / γc** (Beton kesme dayanımı)
- Zımbalama kontrolü (kritik çevre yöntemi)

## 🔧 Sistem Gereksinimleri

### Python Versiyonu
- Python 3.6 veya üzeri

### Gerekli Kütüphaneler
- `tkinter` (GUI için - Python ile birlikte gelir)
- `math` (Matematiksel hesaplar)
- `json` (Hesap kaydetme/yükleme)
- `datetime` (Tarih bilgileri)

### İsteğe Bağlı
- `matplotlib` (Gelişmiş görselleştirme - gelecek sürümler için)
- `reportlab` (PDF rapor - gelecek sürümler için)

## 💡 Kullanım Örnekleri

### Örnek 1: Konut Binası Temeli
```
Nd = 800 kN
Md_x = 120 kNm
Md_y = 80 kNm
Kolon: 300x400 mm
Sonuç: 2.3x2.3x0.6 m temel
```

### Örnek 2: Ofis Binası Temeli
```
Nd = 1500 kN
Md_x = 200 kNm
Md_y = 150 kNm
Kolon: 400x500 mm
Sonuç: 3.0x3.0x0.8 m temel
```

## 📚 Referanslar

- **TS 500**: Betonarme Yapıların Hesap ve Yapım Kuralları
- **TS EN 1992-1-1**: Eurocode 2
- Temel tasarımı ile ilgili mühendislik literatürü

## ⚠️ Önemli Notlar

1. **Eğitim Amaçlı**: Bu program eğitim ve ön tasarım amaçlıdır
2. **Mühendis Kontrolü**: Nihai tasarım mutlaka yetkin bir yapı mühendisi tarafından kontrol edilmelidir
3. **Lokal Düzenlemeler**: Yerel yönetmelik farklılıkları dikkate alınmalıdır
4. **Özel Durumlar**: Deprem, zemin sıvılaşması gibi özel durumlar ayrıca analiz edilmelidir

## 🤝 Katkıda Bulunma

Bu projeyi geliştirmek için:
1. Hata raporları ve önerileri paylaşın
2. Yeni özellik talepleri iletin
3. Kod geliştirmelerine katkıda bulunun

## 📞 İletişim

Sorular, öneriler ve hata raporları için GitHub issues kullanabilirsiniz.

---

**Tekil Temel Hesabı v1.0** - TS 500 Uyumlu Temel Tasarım Programı