"""
Tekil Temel Hesabı - TS 500'e Göre
Single Footing Calculation According to TS 500
"""

import math

class TekilTemel:
    def __init__(self):
        # Material Properties
        self.fck = 25  # Concrete characteristic strength (MPa)
        self.fyk = 420  # Steel yield strength (MPa)
        self.fcd = self.fck / 1.5  # Design concrete strength
        self.fyd = self.fyk / 1.15  # Design steel strength
        
        # Safety factors
        self.gamma_c = 1.5  # Concrete safety factor
        self.gamma_s = 1.15  # Steel safety factor
        
        # Other parameters
        self.gamma_zemin = 18  # Soil unit weight (kN/m³)
        self.gamma_beton = 25  # Concrete unit weight (kN/m³)
        self.sigma_zemin = 200  # Allowable soil bearing capacity (kN/m²)
        
        # Cover thickness
        self.c = 40  # Cover thickness (mm)
        
        # Results storage
        self.results = {}
    
    def hesapla_temel(self, Nd, Md_x, Md_y, Vd_x, Vd_y, h_temel=600, kolon_boyutlari=(300, 400), otomatik_boyutlandir=True):
        """
        Tekil temel hesabı
        
        Parameters:
        Nd: Düşey yük (kN)
        Md_x: X ekseni etrafında moment (kNm)
        Md_y: Y ekseni etrafında moment (kNm)
        Vd_x: X yönünde kesme kuvveti (kN)
        Vd_y: Y yönünde kesme kuvveti (kN)
        h_temel: Temel yüksekliği (mm)
        kolon_boyutlari: (cx, cy) kolon boyutları (mm)
        otomatik_boyutlandir: Otomatik iteratif boyutlandırma
        """
        
        print("=" * 60)
        print("TEKİL TEMEL HESABI - TS 500")
        print("=" * 60)
        
        # Input values
        self.Nd = Nd
        self.Mdx = Md_x
        self.Mdy = Md_y
        self.Vdx = Vd_x
        self.Vdy = Vd_y
        self.h = h_temel
        self.cx, self.cy = kolon_boyutlari
        
        print(f"Giriş Değerleri:")
        print(f"Nd = {Nd} kN")
        print(f"Md_x = {Md_x} kNm")
        print(f"Md_y = {Md_y} kNm")
        print(f"Vd_x = {Vd_x} kN")
        print(f"Vd_y = {Vd_y} kN")
        print(f"Temel yüksekliği = {h_temel} mm")
        print(f"Kolon boyutları = {kolon_boyutlari[0]} x {kolon_boyutlari[1]} mm")
        print()
        
        if otomatik_boyutlandir:
            # Otomatik iteratif boyutlandırma
            self._otomatik_boyutlandir()
        else:
            # Tek seferlik hesap
            self._tek_hesap()
        
        return self.results
    
    def _hesapla_temel_boyutlari(self):
        """Temel boyutlarının ilk hesabı"""
        print("1. TEMEL BOYUTLARI HESABI")
        print("-" * 30)
        
        # Eğer boyutlar daha önce güncellenmiş ise, bunları kullan
        if hasattr(self, 'L') and hasattr(self, 'B') and self.L > 0 and self.B > 0:
            L_m = self.L / 1000
            B_m = self.B / 1000
            print(f"Mevcut temel boyutları kullanılıyor: {L_m:.2f} x {B_m:.2f} m")
        else:
            # İlk yaklaşım - temel ağırlığı ihmal edilerek
            A_gerekli = self.Nd / self.sigma_zemin
            print(f"Gerekli temel alanı (ilk yaklaşım) = {A_gerekli:.2f} m²")
            
            # Kare temel varsayımı
            L_ilk = math.sqrt(A_gerekli)
            print(f"Kare temel için kenar uzunluğu (ilk) = {L_ilk:.2f} m")
            
            # Temel ağırlığını dahil ederek yeniden hesap
            h_m = self.h / 1000  # mm'den m'ye çevir
            A_gerekli_son = self.Nd / (self.sigma_zemin - self.gamma_beton * h_m)
            L_son = math.sqrt(A_gerekli_son)
            
            # Güvenlik payı ile
            L = math.ceil(L_son * 1.1 / 0.1) * 0.1  # 10 cm'nin katlarına yuvarla
            B = L  # Kare temel
            
            self.L = L * 1000  # mm
            self.B = B * 1000  # mm
            
            print(f"Temel ağırlığı dahil gerekli alan = {A_gerekli_son:.2f} m²")
            print(f"Seçilen temel boyutları: {L:.1f} x {B:.1f} m")
            print(f"Gerçek temel alanı = {L*B:.2f} m²")
        print()
    
    def _kontrol_zemin_gerilmeleri(self):
        """Zemin gerilmelerinin kontrolü"""
        print("2. ZEMİN GERİLMELERİ KONTROLÜ")
        print("-" * 35)
        
        L_m = self.L / 1000
        B_m = self.B / 1000
        h_m = self.h / 1000
        
        # Temel ağırlığı
        G_temel = self.gamma_beton * L_m * B_m * h_m
        
        # Toplam düşey yük
        N_toplam = self.Nd + G_temel
        
        # Zemin gerilmeleri
        A = L_m * B_m
        Wx = L_m * B_m**2 / 6
        Wy = B_m * L_m**2 / 6
        
        sigma_ort = N_toplam / A
        sigma_max_x = N_toplam / A + self.Mdx / Wx
        sigma_max_y = N_toplam / A + self.Mdy / Wy
        sigma_max = max(sigma_max_x, sigma_max_y)
        
        print(f"Temel ağırlığı = {G_temel:.1f} kN")
        print(f"Toplam düşey yük = {N_toplam:.1f} kN")
        print(f"Ortalama zemin gerilmesi = {sigma_ort:.1f} kN/m²")
        print(f"Maksimum zemin gerilmesi = {sigma_max:.1f} kN/m²")
        print(f"İzin verilen zemin gerilmesi = {self.sigma_zemin} kN/m²")
        
        if sigma_max <= self.sigma_zemin:
            print("[OK] Zemin gerilmesi kontrolu SAGLANDI")
        else:
            print("[HATA] Zemin gerilmesi kontrolu SAGLANMADI - Temel boyutlari artirilmali!")
        
        # Değerleri objeye kaydet (PDF için)
        self.sigma_max = sigma_max
        self.sigma_ort = sigma_ort
        self.G_temel = G_temel
        self.N_toplam = N_toplam
        print()
    
    def _hesapla_egilme_donati(self):
        """Eğilme donatısı hesabı"""
        print("3. EĞILME DONATISI HESABI")
        print("-" * 30)
        
        # Kritik kesitler
        d_x = self.h - self.c - 10  # Etkili yukseklik (fi20 varsayimi)
        d_y = self.h - self.c - 20  # Üst katman için
        
        print(f"Etkili yükseklik d_x = {d_x} mm")
        print(f"Etkili yükseklik d_y = {d_y} mm")
        
        # X yönü için moment hesabı
        a_x = (self.L - self.cx) / 2 / 1000  # m
        q_x = self.sigma_max  # Basitleştirme
        M_x = q_x * self.B/1000 * a_x**2 / 2
        
        # Y yönü için moment hesabı  
        a_y = (self.B - self.cy) / 2 / 1000  # m
        q_y = self.sigma_max  # Basitleştirme
        M_y = q_y * self.L/1000 * a_y**2 / 2
        
        print(f"X yönü için tasarım momenti M_x = {M_x:.1f} kNm")
        print(f"Y yönü için tasarım momenti M_y = {M_y:.1f} kNm")
        
        # Donatı hesabı - X yönü
        As_x_gerekli = self._hesapla_donati_alani(M_x * 1000000, d_x, self.B)  # Nmm, mm, mm
        
        # Donatı hesabı - Y yönü
        As_y_gerekli = self._hesapla_donati_alani(M_y * 1000000, d_y, self.L)  # Nmm, mm, mm
        
        print(f"X yönü gerekli donatı alanı = {As_x_gerekli:.1f} mm²")
        print(f"Y yönü gerekli donatı alanı = {As_y_gerekli:.1f} mm²")
        
        # Donatı seçimi
        self._secim_donati(As_x_gerekli, As_y_gerekli)
        print()
    
    def _hesapla_donati_alani(self, M, d, b):
        """Donatı alanı hesabı"""
        # TS 500 formülleri
        k = M / (b * d**2 * self.fcd)
        
        if k <= 0.295:  # Tek donatılı kesit
            ksi = 1 - math.sqrt(1 - 2*k)
            As = (ksi * b * d * self.fcd) / self.fyd
        else:
            print("! Çift donatılı kesit gerekli")
            ksi = 0.295
            As = (ksi * b * d * self.fcd) / self.fyd
        
        return As
    
    def _secim_donati(self, As_x, As_y):
        """Donatı çapı ve aralık seçimi"""
        print("DONATI SEÇİMİ:")
        print("-" * 15)
        
        # Minimum donatı gereksinimini kontrol et
        ro_min = 0.0015
        As_min_x = ro_min * self.B * self.h
        As_min_y = ro_min * self.L * self.h
        
        # Değerleri objeye kaydet (PDF için)
        self.As_min_x = As_min_x
        self.As_min_y = As_min_y
        
        # Gerekli donatı alanını minimum ile karşılaştır
        As_x_gerekli = max(As_x, As_min_x)
        As_y_gerekli = max(As_y, As_min_y)
        
        print(f"X yönü hesaplanan donatı: {As_x:.1f} mm²")
        print(f"X yönü minimum donatı: {As_min_x:.1f} mm²")
        print(f"X yönü seçilecek donatı: {As_x_gerekli:.1f} mm²")
        print()
        print(f"Y yönü hesaplanan donatı: {As_y:.1f} mm²")
        print(f"Y yönü minimum donatı: {As_min_y:.1f} mm²")
        print(f"Y yönü seçilecek donatı: {As_y_gerekli:.1f} mm²")
        print()
        
        # Donatı seçenekleri [çap, alan]
        donati_listesi = [(12, 113), (14, 154), (16, 201), (18, 254), (20, 314), (22, 380), (25, 491)]
        
        # X yönü donatı seçimi
        self.donati_x = None
        for cap, alan in donati_listesi:
            n_x = math.ceil(As_x_gerekli / alan)
            aralik_x = self.B / (n_x + 1) if n_x > 0 else 1000
            
            # Maksimum 30 adet donatı sınırı
            if n_x <= 30 and aralik_x >= 150 and aralik_x <= 300:  # TS 500 sınırları
                print(f"X yonu: fi{cap} - {n_x} adet (s = {aralik_x:.0f} mm)")
                self.donati_x = (cap, n_x, aralik_x, n_x * alan)
                break
        
        if self.donati_x is None:
            # Eğer standart aralıklar çalışmazsa, çap artır
            for cap, alan in reversed(donati_listesi):
                n_x = math.ceil(As_x_gerekli / alan)
                aralik_x = self.B / (n_x + 1) if n_x > 0 else 1000
                if n_x <= 30:
                    print(f"X yonu (ozel): fi{cap} - {n_x} adet (s = {aralik_x:.0f} mm)")
                    self.donati_x = (cap, n_x, aralik_x, n_x * alan)
                    break
        
        # Y yönü donatı seçimi
        self.donati_y = None
        for cap, alan in donati_listesi:
            n_y = math.ceil(As_y_gerekli / alan)
            aralik_y = self.L / (n_y + 1) if n_y > 0 else 1000
            
            # Maksimum 30 adet donatı sınırı
            if n_y <= 30 and aralik_y >= 150 and aralik_y <= 300:  # TS 500 sınırları
                print(f"Y yonu: fi{cap} - {n_y} adet (s = {aralik_y:.0f} mm)")
                self.donati_y = (cap, n_y, aralik_y, n_y * alan)
                break
        
        if self.donati_y is None:
            # Eğer standart aralıklar çalışmazsa, çap artır
            for cap, alan in reversed(donati_listesi):
                n_y = math.ceil(As_y_gerekli / alan)
                aralik_y = self.L / (n_y + 1) if n_y > 0 else 1000
                if n_y <= 30:
                    print(f"Y yonu (ozel): fi{cap} - {n_y} adet (s = {aralik_y:.0f} mm)")
                    self.donati_y = (cap, n_y, aralik_y, n_y * alan)
                    break
        
        # PDF için ayrı değişkenler olarak kaydet
        if self.donati_x:
            self.donati_cap_x, self.donati_adet_x, self.donati_aralik_x, self.As_x = self.donati_x
        if self.donati_y:
            self.donati_cap_y, self.donati_adet_y, self.donati_aralik_y, self.As_y = self.donati_y
    
    def _kontrol_tek_yonlu_kesme(self):
        """Tek yönlü kesme kontrolü"""
        print("4. TEK YÖNLÜ KESME KONTROLÜ")
        print("-" * 35)
        
        # Kritik kesitlerde kesme kuvvetleri
        d_ort = (self.h - self.c - 15)  # Ortalama etkili yükseklik
        
        # X yönü kesme
        a_kx = (self.L - self.cx) / 2 - d_ort
        V_x = self.sigma_max * self.B/1000 * a_kx/1000
        
        # Y yönü kesme
        a_ky = (self.B - self.cy) / 2 - d_ort
        V_y = self.sigma_max * self.L/1000 * a_ky/1000
        
        print(f"X yönü kesme kuvveti V_x = {V_x:.1f} kN")
        print(f"Y yönü kesme kuvveti V_y = {V_y:.1f} kN")
        
        # Beton kesme dayanımı
        tau_c = 0.65 * math.sqrt(self.fck) / self.gamma_c  # N/mm²
        
        # Kesme gerilmesi kontrolü
        tau_x = V_x * 1000 / (self.B * d_ort)
        tau_y = V_y * 1000 / (self.L * d_ort)
        
        print(f"X yonu kesme gerilmesi tau_x = {tau_x:.2f} N/mm²")
        print(f"Y yonu kesme gerilmesi tau_y = {tau_y:.2f} N/mm²")
        print(f"Izin verilen kesme gerilmesi tau_c = {tau_c:.2f} N/mm²")
        
        # Değerleri objeye kaydet
        self.tau_x = tau_x
        self.tau_y = tau_y
        self.tau_izin = tau_c
        
        if tau_x <= tau_c and tau_y <= tau_c:
            print("[OK] Tek yonlu kesme kontrolu SAGLANDI")
            self.kesme_kontrol = True
        else:
            print("[HATA] Tek yonlu kesme kontrolu SAGLANMADI")
            self.kesme_kontrol = False
        print()
    
    def _kontrol_zimbalama(self):
        """Zımbalama kontrolü"""
        print("5. ZIMBALAMA KONTROLÜ")
        print("-" * 25)
        
        d_ort = self.h - self.c - 15  # Ortalama etkili yükseklik
        
        # Kritik çevre
        u = 2 * (self.cx + self.cy + 2 * d_ort)
        print(f"Kritik çevre u = {u:.0f} mm")
        
        # Zımbalama kuvveti
        V_punch = self.Nd * 1000  # N
        
        # Zımbalama gerilmesi
        tau_punch = V_punch / (u * d_ort)
        
        # İzin verilen zımbalama gerilmesi (TS 500)
        tau_punch_izin = 1.5 * math.sqrt(self.fck)  # N/mm²
        
        print(f"Zimbalama gerilmesi tau_punch = {tau_punch:.2f} N/mm²")
        print(f"İzin verilen zımbalama gerilmesi = {tau_punch_izin:.2f} N/mm²")
        
        # Değerleri objeye kaydet
        self.tau_punch = tau_punch
        self.tau_punch_izin = tau_punch_izin
        
        if tau_punch <= tau_punch_izin:
            print("[OK] Zimbalama kontrolu SAGLANDI")
            self.zimbalama_kontrol = True
        else:
            print("[HATA] Zimbalama kontrolu SAGLANMADI - Temel kalinligi artirilmali!")
            self.zimbalama_kontrol = False
        print()
    
    def _kontrol_minimum_donati(self):
        """Minimum donatı kontrolü"""
        print("6. MİNİMUM DONATI KONTROLÜ")
        print("-" * 30)
        
        # Minimum donatı oranı (TS 500)
        ro_min = 0.0015
        
        As_min_x = ro_min * self.B * self.h
        As_min_y = ro_min * self.L * self.h
        
        print(f"X yönü minimum donatı = {As_min_x:.0f} mm²")
        print(f"Y yönü minimum donatı = {As_min_y:.0f} mm²")
        
        if hasattr(self, 'donati_x'):
            print(f"X yönü seçilen donatı = {self.donati_x[3]:.0f} mm²")
            if self.donati_x[3] >= As_min_x:
                print("[OK] X yonu minimum donati SAGLANDI")
            else:
                print("[HATA] X yonu minimum donati SAGLANMADI")
        
        if hasattr(self, 'donati_y'):
            print(f"Y yönü seçilen donatı = {self.donati_y[3]:.0f} mm²")
            if self.donati_y[3] >= As_min_y:
                print("[OK] Y yonu minimum donati SAGLANDI")
            else:
                print("[HATA] Y yonu minimum donati SAGLANMADI")
        print()
    
    def _yazdir_sonuclar(self):
        """Final sonuçların yazdırılması"""
        print("=" * 60)
        print("HESAP SONUÇLARI")
        print("=" * 60)
        print(f"Temel boyutları: {self.L/1000:.1f} x {self.B/1000:.1f} x {self.h/1000:.1f} m")
        print(f"Maksimum zemin gerilmesi: {self.sigma_max:.1f} kN/m²")
        
        if hasattr(self, 'donati_x'):
            print(f"X yonu donati: fi{self.donati_x[0]} - {self.donati_x[1]} adet (s={self.donati_x[2]:.0f}mm)")
        
        if hasattr(self, 'donati_y'):
            print(f"Y yonu donati: fi{self.donati_y[0]} - {self.donati_y[1]} adet (s={self.donati_y[2]:.0f}mm)")
        
        print("=" * 60)


    def _otomatik_boyutlandir(self):
        """Otomatik iteratif boyutlandırma - tüm kontroller sağlanana kadar"""
        
        print("OTOMATIK ITERATIF BOYUTLANDIRMA BASLIYOR")
        print("=" * 50)
        
        max_iterasyon = 20
        iterasyon = 0
        tum_kontroller_ok = False
        
        # Başlangıç boyutları
        L_onceki = 0
        B_onceki = 0
        h_onceki = self.h
        onceki_kontroller = None
        
        while not tum_kontroller_ok and iterasyon < max_iterasyon:
            iterasyon += 1
            print(f"\n--- İTERASYON {iterasyon} ---")
            
            # Tek hesap yap
            self._tek_hesap()
            
            # Kontrolleri değerlendir
            kontrol_sonuclari = self._degerlendirme_kontrolleri()
            
            if kontrol_sonuclari['hepsi_ok']:
                tum_kontroller_ok = True
                print(f"✅ TÜM KONTROLLER SAĞLANDI! (İterasyon {iterasyon})")
                break
            else:
                # Boyutları güncelle
                yeni_boyutlar = self._boyutlari_guncelle(kontrol_sonuclari)
                
                # Sonsuz döngü kontrolü - boyutlar ve kontroller stabilize olduysa dur
                boyut_degisimi = (abs(self.L - L_onceki) < 50 and 
                                abs(self.B - B_onceki) < 50 and 
                                abs(self.h - h_onceki) < 50)
                
                kontrol_ayni = (onceki_kontroller is not None and 
                              kontrol_sonuclari['zemin_ok'] == onceki_kontroller['zemin_ok'] and
                              kontrol_sonuclari['min_donati_ok'] == onceki_kontroller['min_donati_ok'])
                
                if boyut_degisimi and kontrol_ayni and iterasyon > 2:
                    print(f"⚠️  Boyutlar ve kontroller stabilize oldu, iterasyon durduruluyor")
                    break
                    
                L_onceki = self.L
                B_onceki = self.B  
                h_onceki = self.h
                onceki_kontroller = kontrol_sonuclari.copy()
        
        if not tum_kontroller_ok:
            print(f"⚠️  UYARI: {max_iterasyon} iterasyon sonunda tüm kontroller sağlanamadı!")
            print("Manuel kontrol gerekebilir.")
        
        # Final sonuçlar
        print("\n" + "=" * 50)
        print("🎯 OTOMATİK BOYUTLANDIRMA TAMAMLANDI")
        self._yazdir_sonuclar()
        
    def _tek_hesap(self):
        """Tek seferlik hesap"""
        
        # 1. Temel boyutlarının hesaplanması
        self._hesapla_temel_boyutlari()
        
        # 2. Zemin gerilmelerinin kontrolü
        self._kontrol_zemin_gerilmeleri()
        
        # 3. Eğilme donatısı hesabı
        self._hesapla_egilme_donati()
        
        # 4. Kesme kontrolü (tek yönlü)
        self._kontrol_tek_yonlu_kesme()
        
        # 5. Zımbalama kontrolü
        self._kontrol_zimbalama()
        
        # 6. Minimum donatı kontrolü
        self._kontrol_minimum_donati()
        
    def _degerlendirme_kontrolleri(self):
        """Kontrol sonuçlarını değerlendir"""
        
        sonuclar = {
            'zemin_ok': False,
            'kesme_ok': False, 
            'zimbalama_ok': False,
            'min_donati_ok': False,
            'hepsi_ok': False,
            'sorunlar': []
        }
        
        # Zemin gerilmesi kontrolü
        if hasattr(self, 'sigma_max'):
            if self.sigma_max <= self.sigma_zemin:
                sonuclar['zemin_ok'] = True
            else:
                sonuclar['sorunlar'].append(f"Zemin gerilmesi: {self.sigma_max:.1f} > {self.sigma_zemin}")
        
        # Kesme kontrolü (basitleştirilmiş)
        d_ort = self.h - self.c - 15
        tau_c = 0.65 * math.sqrt(self.fck) / self.gamma_c
        
        # X yönü kesme
        a_kx = (self.L - self.cx) / 2 - d_ort
        if a_kx > 0:
            V_x = self.sigma_max * self.B/1000 * a_kx/1000 if hasattr(self, 'sigma_max') else 0
            tau_x = V_x * 1000 / (self.B * d_ort) if V_x > 0 else 0
            if tau_x <= tau_c:
                sonuclar['kesme_ok'] = True
            else:
                sonuclar['sorunlar'].append(f"X kesme: {tau_x:.2f} > {tau_c:.2f}")
        else:
            sonuclar['kesme_ok'] = True
        
        # Zımbalama kontrolü
        u = 2 * (self.cx + self.cy + 2 * d_ort)
        V_punch = self.Nd * 1000
        tau_punch = V_punch / (u * d_ort)
        tau_punch_izin = 1.5 * math.sqrt(self.fck)
        
        if tau_punch <= tau_punch_izin:
            sonuclar['zimbalama_ok'] = True
        else:
            sonuclar['sorunlar'].append(f"Zımbalama: {tau_punch:.2f} > {tau_punch_izin:.2f}")
        
        # Minimum donatı kontrolü
        if hasattr(self, 'donati_x') and hasattr(self, 'donati_y'):
            ro_min = 0.0015
            As_min_x = ro_min * self.B * self.h
            As_min_y = ro_min * self.L * self.h
            
            if (self.donati_x[3] >= As_min_x and self.donati_y[3] >= As_min_y):
                sonuclar['min_donati_ok'] = True
            else:
                sonuclar['sorunlar'].append("Minimum donatı yetersiz")
        
        # Genel değerlendirme
        sonuclar['hepsi_ok'] = (sonuclar['zemin_ok'] and 
                               sonuclar['kesme_ok'] and 
                               sonuclar['zimbalama_ok'] and 
                               sonuclar['min_donati_ok'])
        
        return sonuclar
        
    def _boyutlari_guncelle(self, kontrol_sonuclari):
        """Kontrol sonuçlarına göre boyutları güncelle"""
        
        print("🔧 Boyutlar güncelleniyor...")
        
        L_eski = self.L
        B_eski = self.B
        h_eski = self.h
        boyut_degisti = False
        
        # Zemin gerilmesi aşılmışsa alan artır
        if not kontrol_sonuclari['zemin_ok']:
            artis_katsayisi = 1.15  # %15 artış
            self.L = self.L * artis_katsayisi
            self.B = self.B * artis_katsayisi
            # 10 cm'nin katlarına yuvarla
            self.L = math.ceil(self.L / 100) * 100
            self.B = math.ceil(self.B / 100) * 100
            boyut_degisti = True
            print(f"   Zemin gerilmesi için boyutlar artırıldı: {L_eski/1000:.2f}x{B_eski/1000:.2f} → {self.L/1000:.2f}x{self.B/1000:.2f}m")
        
        # Minimum donatı yetersizse de boyutları artır
        if not kontrol_sonuclari['min_donati_ok']:
            # Donatı yetersizliği için daha küçük artış
            if not boyut_degisti:  # Zaten zemin için artırılmamışsa
                artis_katsayisi = 1.10  # %10 artış
                self.L = self.L * artis_katsayisi
                self.B = self.B * artis_katsayisi
                self.L = math.ceil(self.L / 100) * 100
                self.B = math.ceil(self.B / 100) * 100
                boyut_degisti = True
                print(f"   Minimum donatı için boyutlar artırıldı: {L_eski/1000:.2f}x{B_eski/1000:.2f} → {self.L/1000:.2f}x{self.B/1000:.2f}m")
        
        # Zımbalama problemi varsa kalınlık artır
        if not kontrol_sonuclari['zimbalama_ok']:
            self.h = self.h + 100  # 10 cm artır
            # 5 cm'nin katlarına yuvarla
            self.h = math.ceil(self.h / 50) * 50
            print(f"   Zımbalama için kalınlık artırıldı: {h_eski}mm → {self.h}mm")
        
        # Kesme problemi varsa kalınlık artır
        if not kontrol_sonuclari['kesme_ok']:
            self.h = self.h + 50  # 5 cm artır
            self.h = math.ceil(self.h / 50) * 50
            print(f"   Kesme için kalınlık artırıldı: {h_eski}mm → {self.h}mm")
        
        # Problemleri yazdır
        if kontrol_sonuclari['sorunlar']:
            print("   Tespit edilen sorunlar:")
            for sorun in kontrol_sonuclari['sorunlar']:
                print(f"   - {sorun}")
        
        return {'L': self.L, 'B': self.B, 'h': self.h}


# Kullanım örneği
def main():
    """Ana fonksiyon - örnek hesap"""
    temel = TekilTemel()
    
    # Örnek yük değerleri
    Nd = 800    # kN - Düşey yük
    Md_x = 120  # kNm - X ekseni etrafında moment
    Md_y = 80   # kNm - Y ekseni etrafında moment
    Vd_x = 15   # kN - X yönünde kesme
    Vd_y = 10   # kN - Y yönünde kesme
    
    # Temel hesabını çalıştır
    sonuclar = temel.hesapla_temel(
        Nd=Nd, 
        Md_x=Md_x, 
        Md_y=Md_y, 
        Vd_x=Vd_x, 
        Vd_y=Vd_y,
        h_temel=600,  # mm
        kolon_boyutlari=(300, 400)  # mm
    )

def interaktif_hesap():
    """Kullanıcıdan değer alan interaktif hesap fonksiyonu"""
    print("TEKİL TEMEL HESABI - İNTERAKTİF MOD")
    print("=" * 40)
    
    try:
        # Kullanıcıdan giriş değerleri al
        print("Yük değerlerini giriniz:")
        Nd = float(input("Düşey yük Nd (kN): "))
        Md_x = float(input("X ekseni momenti Md_x (kNm): "))
        Md_y = float(input("Y ekseni momenti Md_y (kNm): "))
        Vd_x = float(input("X yönü kesme Vd_x (kN): "))
        Vd_y = float(input("Y yönü kesme Vd_y (kN): "))
        
        print("\nGeometri değerlerini giriniz:")
        h_temel = float(input("Temel yüksekliği (mm) [varsayılan: 600]: ") or 600)
        cx = float(input("Kolon genişliği cx (mm) [varsayılan: 300]: ") or 300)
        cy = float(input("Kolon derinliği cy (mm) [varsayılan: 400]: ") or 400)
        
        print("\nMalzeme özelliklerini giriniz (Enter ile varsayılan değerleri kullanabilirsiniz):")
        fck_input = input("Beton dayanımı fck (MPa) [varsayılan: 25]: ")
        fyk_input = input("Çelik akma dayanımı fyk (MPa) [varsayılan: 420]: ")
        sigma_zemin_input = input("İzin verilen zemin gerilmesi (kN/m²) [varsayılan: 200]: ")
        
        # Temel objesi oluştur
        temel = TekilTemel()
        
        # Kullanıcı değerleri varsa güncelle
        if fck_input:
            temel.fck = float(fck_input)
            temel.fcd = temel.fck / 1.5
        if fyk_input:
            temel.fyk = float(fyk_input)
            temel.fyd = temel.fyk / 1.15
        if sigma_zemin_input:
            temel.sigma_zemin = float(sigma_zemin_input)
        
        # Hesaplamayı çalıştır
        sonuclar = temel.hesapla_temel(
            Nd=Nd, 
            Md_x=Md_x, 
            Md_y=Md_y, 
            Vd_x=Vd_x, 
            Vd_y=Vd_y,
            h_temel=h_temel,
            kolon_boyutlari=(cx, cy)
        )
        
        return sonuclar
        
    except ValueError:
        print("Hata: Lütfen sayısal değerler giriniz!")
        return None
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
        return None

def menu():
    """Ana menü fonksiyonu"""
    while True:
        print("\n" + "=" * 50)
        print("TEKİL TEMEL HESAP PROGRAMI - TS 500")
        print("=" * 50)
        print("1. Örnek hesap çalıştır")
        print("2. Kendi değerlerinizle hesap yapın")
        print("3. Çıkış")
        print("-" * 50)
        
        secim = input("Seçiminizi yapınız (1-3): ")
        
        if secim == "1":
            main()
        elif secim == "2":
            interaktif_hesap()
        elif secim == "3":
            print("Program sonlandırıldı.")
            break
        else:
            print("Geçersiz seçim! Lütfen 1-3 arası bir değer giriniz.")

if __name__ == "__main__":
    menu()