"""
Donatı Planı Çizim Modülü - DXF Export
Reinforcement Drawing Module with DXF Export
"""

import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment
import math
import os
from datetime import datetime

class DonatiPlaniCizici:
    def __init__(self):
        """DXF çizim modülü başlatıcısı"""
        self.doc = None
        self.mspace = None
        self.setup_layers()
        
    def setup_layers(self):
        """DXF katmanlarını oluştur"""
        self.doc = ezdxf.new('R2010', setup=True)
        self.mspace = self.doc.modelspace()
        
        # Katmanları tanımla
        layers = [
            ('TEMEL_KONTURU', colors.WHITE, 0.5, 'CONTINUOUS'),
            ('KOLON', colors.BLUE, 0.7, 'CONTINUOUS'),
            ('DONATI_X', colors.RED, 0.3, 'CONTINUOUS'),
            ('DONATI_Y', colors.GREEN, 0.3, 'CONTINUOUS'),
            ('OLCULER', colors.YELLOW, 0.2, 'CONTINUOUS'),
            ('YAZILAR', colors.CYAN, 0.1, 'CONTINUOUS'),
            ('KESIT', colors.MAGENTA, 0.4, 'DASHED'),
            ('CERCEVE', colors.WHITE, 0.8, 'CONTINUOUS')
        ]
        
        for layer_name, color, lineweight, linetype in layers:
            layer = self.doc.layers.add(layer_name)
            layer.color = color
            layer.lineweight = int(lineweight * 100)  # mm to 1/100 mm
            
    def ciz_donati_plani(self, temel_obj, dosya_adi="donati_plani.dxf"):
        """Ana donatı planı çizim fonksiyonu"""
        
        print("Donatı planı çiziliyor...")
        
        # Boyutları al (mm cinsinden)
        L = temel_obj.L  # mm
        B = temel_obj.B  # mm
        h = temel_obj.h  # mm
        cx = temel_obj.cx  # mm
        cy = temel_obj.cy  # mm
        
        # Donatı bilgileri
        if hasattr(temel_obj, 'donati_x'):
            cap_x, n_x, s_x, area_x = temel_obj.donati_x
        else:
            cap_x, n_x, s_x = 16, 10, 200
            
        if hasattr(temel_obj, 'donati_y'):
            cap_y, n_y, s_y, area_y = temel_obj.donati_y
        else:
            cap_y, n_y, s_y = 16, 10, 200
        
        # Ana çizim bölümleri
        self._ciz_plan_gorunum(L, B, cx, cy, cap_x, n_x, s_x, cap_y, n_y, s_y)
        self._ciz_kesit_gorunum(L, B, h, cx, cy, cap_x, cap_y)
        self._ciz_donati_detaylari(cap_x, n_x, s_x, cap_y, n_y, s_y, L, B)
        self._ciz_olculer(L, B, cx, cy, h)
        self._ciz_baslik_blogu(temel_obj, dosya_adi)
        
        # DXF dosyasını kaydet
        self.doc.saveas(dosya_adi)
        print(f"Donatı planı kaydedildi: {dosya_adi}")
        
        return dosya_adi
        
    def _ciz_plan_gorunum(self, L, B, cx, cy, cap_x, n_x, s_x, cap_y, n_y, s_y):
        """Plan görünümü çiz"""
        
        # Temel kontur
        temel_kose = [
            (0, 0),
            (L, 0),
            (L, B),
            (0, B),
            (0, 0)
        ]
        
        self.mspace.add_lwpolyline(
            temel_kose,
            dxfattribs={'layer': 'TEMEL_KONTURU', 'lineweight': 70}
        )
        
        # Kolon
        kolon_x = (L - cx) / 2
        kolon_y = (B - cy) / 2
        
        kolon_kose = [
            (kolon_x, kolon_y),
            (kolon_x + cx, kolon_y),
            (kolon_x + cx, kolon_y + cy),
            (kolon_x, kolon_y + cy),
            (kolon_x, kolon_y)
        ]
        
        self.mspace.add_lwpolyline(
            kolon_kose,
            dxfattribs={'layer': 'KOLON', 'lineweight': 50}
        )
        
        # X yönü donatılar
        self._ciz_x_donati(L, B, n_x, s_x, cap_x)
        
        # Y yönü donatılar
        self._ciz_y_donati(L, B, n_y, s_y, cap_y)
        
    def _ciz_x_donati(self, L, B, n_x, s_x, cap_x):
        """X yönü donatıları çiz"""
        
        pas_payi = 50  # mm
        
        # X yönü donatı çizgileri (Y eksenine paralel)
        for i in range(n_x):
            x_pos = pas_payi + i * s_x
            if x_pos <= L - pas_payi:
                # Ana donatı çizgisi
                self.mspace.add_line(
                    (x_pos, pas_payi),
                    (x_pos, B - pas_payi),
                    dxfattribs={'layer': 'DONATI_X', 'lineweight': 30}
                )
                
                # Donatı sembolü (daire)
                self.mspace.add_circle(
                    (x_pos, pas_payi + 30),
                    cap_x / 2,
                    dxfattribs={'layer': 'DONATI_X'}
                )
                
                # Donatı etiketi
                if i == 0:  # Sadece ilk donatıya etiket
                    self.mspace.add_text(
                        f"φ{cap_x}",
                        height=80,
                        dxfattribs={'layer': 'YAZILAR'}
                    ).set_placement((x_pos - 50, pas_payi - 150), align=TextEntityAlignment.MIDDLE_CENTER)
                    
    def _ciz_y_donati(self, L, B, n_y, s_y, cap_y):
        """Y yönü donatıları çiz"""
        
        pas_payi = 50  # mm
        
        # Y yönü donatı çizgileri (X eksenine paralel)
        for i in range(n_y):
            y_pos = pas_payi + i * s_y
            if y_pos <= B - pas_payi:
                # Ana donatı çizgisi
                self.mspace.add_line(
                    (pas_payi, y_pos),
                    (L - pas_payi, y_pos),
                    dxfattribs={'layer': 'DONATI_Y', 'lineweight': 30}
                )
                
                # Donatı sembolü (daire)
                self.mspace.add_circle(
                    (pas_payi + 30, y_pos),
                    cap_y / 2,
                    dxfattribs={'layer': 'DONATI_Y'}
                )
                
                # Donatı etiketi
                if i == 0:  # Sadece ilk donatıya etiket
                    self.mspace.add_text(
                        f"φ{cap_y}",
                        height=80,
                        dxfattribs={'layer': 'YAZILAR'}
                    ).set_placement((pas_payi - 150, y_pos - 50), align=TextEntityAlignment.MIDDLE_CENTER)
                    
    def _ciz_kesit_gorunum(self, L, B, h, cx, cy, cap_x, cap_y):
        """Kesit görünümü çiz"""
        
        # Kesit konumu (plan görünümün altında)
        kesit_y_offset = -h - 500
        
        # A-A Kesiti (X yönü)
        self._ciz_aa_kesiti(L, h, cx, cap_x, kesit_y_offset)
        
        # B-B Kesiti (Y yönü) 
        self._ciz_bb_kesiti(B, h, cy, cap_y, kesit_y_offset - h - 300)
        
    def _ciz_aa_kesiti(self, L, h, cx, cap_x, y_offset):
        """A-A kesiti çiz"""
        
        # Kesit kontur
        kesit_kose = [
            (0, y_offset),
            (L, y_offset),
            (L, y_offset - h),
            (0, y_offset - h),
            (0, y_offset)
        ]
        
        self.mspace.add_lwpolyline(
            kesit_kose,
            dxfattribs={'layer': 'KESIT', 'lineweight': 50}
        )
        
        # Kolon kesiti
        kolon_x = (L - cx) / 2
        kolon_kose = [
            (kolon_x, y_offset),
            (kolon_x + cx, y_offset),
            (kolon_x + cx, y_offset + 200),  # Kolon yüksekliği gösterimi
            (kolon_x, y_offset + 200),
            (kolon_x, y_offset)
        ]
        
        self.mspace.add_lwpolyline(
            kolon_kose,
            dxfattribs={'layer': 'KOLON', 'lineweight': 50}
        )
        
        # Alt donatı
        pas_payi = 50
        n_donati = 8  # Örnek donatı sayısı
        for i in range(n_donati):
            x_pos = pas_payi + i * (L - 2 * pas_payi) / (n_donati - 1)
            self.mspace.add_circle(
                (x_pos, y_offset - h + pas_payi),
                cap_x / 2,
                dxfattribs={'layer': 'DONATI_X'}
            )
            
        # Kesit etiketi
        self.mspace.add_text(
            "A-A KESİTİ",
            height=120,
            dxfattribs={'layer': 'YAZILAR'}
        ).set_placement((L/2, y_offset + 200), align=TextEntityAlignment.MIDDLE_CENTER)
        
    def _ciz_bb_kesiti(self, B, h, cy, cap_y, y_offset):
        """B-B kesiti çiz"""
        
        # Kesit kontur
        kesit_kose = [
            (0, y_offset),
            (B, y_offset),
            (B, y_offset - h),
            (0, y_offset - h),
            (0, y_offset)
        ]
        
        self.mspace.add_lwpolyline(
            kesit_kose,
            dxfattribs={'layer': 'KESIT', 'lineweight': 50}
        )
        
        # Kolon kesiti
        kolon_y = (B - cy) / 2
        kolon_kose = [
            (kolon_y, y_offset),
            (kolon_y + cy, y_offset),
            (kolon_y + cy, y_offset + 200),
            (kolon_y, y_offset + 200),
            (kolon_y, y_offset)
        ]
        
        self.mspace.add_lwpolyline(
            kolon_kose,
            dxfattribs={'layer': 'KOLON', 'lineweight': 50}
        )
        
        # Alt donatı
        pas_payi = 50
        n_donati = 8  # Örnek donatı sayısı
        for i in range(n_donati):
            y_pos = pas_payi + i * (B - 2 * pas_payi) / (n_donati - 1)
            self.mspace.add_circle(
                (y_pos, y_offset - h + pas_payi),
                cap_y / 2,
                dxfattribs={'layer': 'DONATI_Y'}
            )
            
        # Kesit etiketi
        self.mspace.add_text(
            "B-B KESİTİ",
            height=120,
            dxfattribs={'layer': 'YAZILAR'}
        ).set_placement((B/2, y_offset + 200), align=TextEntityAlignment.MIDDLE_CENTER)
        
    def _ciz_donati_detaylari(self, cap_x, n_x, s_x, cap_y, n_y, s_y, L, B):
        """Donatı detay tablosu çiz"""
        
        # Tablo konumu
        tablo_x = L + 500
        tablo_y = B
        
        # Tablo çerçevesi
        tablo_width = 1500
        tablo_height = 800
        
        self.mspace.add_lwpolyline([
            (tablo_x, tablo_y),
            (tablo_x + tablo_width, tablo_y),
            (tablo_x + tablo_width, tablo_y - tablo_height),
            (tablo_x, tablo_y - tablo_height),
            (tablo_x, tablo_y)
        ], dxfattribs={'layer': 'CERCEVE', 'lineweight': 50})
        
        # Tablo başlığı
        self.mspace.add_text(
            "DONATI LİSTESİ",
            height=100,
            dxfattribs={'layer': 'YAZILAR'}
        ).set_placement((tablo_x + tablo_width/2, tablo_y - 100), align=TextEntityAlignment.MIDDLE_CENTER)
        
        # Tablo içeriği
        detaylar = [
            ("Pozisyon", "Çap", "Adet", "Aralık", "Uzunluk"),
            ("S1 (X yönü)", f"φ{cap_x}", f"{n_x}", f"{s_x:.0f}mm", f"{B:.0f}mm"),
            ("S2 (Y yönü)", f"φ{cap_y}", f"{n_y}", f"{s_y:.0f}mm", f"{L:.0f}mm")
        ]
        
        row_height = 120
        for i, row in enumerate(detaylar):
            y_pos = tablo_y - 250 - i * row_height
            
            # Satır ayırıcı
            if i == 1:  # Başlık altına çizgi
                self.mspace.add_line(
                    (tablo_x + 50, y_pos + 60),
                    (tablo_x + tablo_width - 50, y_pos + 60),
                    dxfattribs={'layer': 'CERCEVE'}
                )
            
            for j, cell in enumerate(row):
                x_pos = tablo_x + 100 + j * 250
                font_size = 80 if i == 0 else 70
                
                self.mspace.add_text(
                    str(cell),
                    height=font_size,
                    dxfattribs={'layer': 'YAZILAR'}
                ).set_placement((x_pos, y_pos), align=TextEntityAlignment.MIDDLE_LEFT)
                
    def _ciz_olculer(self, L, B, cx, cy, h):
        """Ölçü çizgilerini çiz"""
        
        # Dış ölçüler
        self._ciz_olcu_cizgisi((0, B + 200), (L, B + 200), f"L={L:.0f}", 'horizontal')
        self._ciz_olcu_cizgisi((-200, 0), (-200, B), f"B={B:.0f}", 'vertical')
        
        # Kolon ölçüleri
        kolon_x = (L - cx) / 2
        kolon_y = (B - cy) / 2
        
        self._ciz_olcu_cizgisi((kolon_x, B + 100), (kolon_x + cx, B + 100), f"cx={cx:.0f}", 'horizontal')
        self._ciz_olcu_cizgisi((-100, kolon_y), (-100, kolon_y + cy), f"cy={cy:.0f}", 'vertical')
        
    def _ciz_olcu_cizgisi(self, baslangic, bitis, metin, yon):
        """Ölçü çizgisi çiz"""
        
        x1, y1 = baslangic
        x2, y2 = bitis
        
        # Ana ölçü çizgisi
        self.mspace.add_line(
            (x1, y1), (x2, y2),
            dxfattribs={'layer': 'OLCULER', 'lineweight': 20}
        )
        
        # Ok uçları
        ok_uzunluk = 50
        if yon == 'horizontal':
            # Sol ok
            self.mspace.add_line((x1, y1), (x1 + ok_uzunluk, y1 - ok_uzunluk/2), 
                               dxfattribs={'layer': 'OLCULER'})
            self.mspace.add_line((x1, y1), (x1 + ok_uzunluk, y1 + ok_uzunluk/2), 
                               dxfattribs={'layer': 'OLCULER'})
            # Sağ ok
            self.mspace.add_line((x2, y2), (x2 - ok_uzunluk, y2 - ok_uzunluk/2), 
                               dxfattribs={'layer': 'OLCULER'})
            self.mspace.add_line((x2, y2), (x2 - ok_uzunluk, y2 + ok_uzunluk/2), 
                               dxfattribs={'layer': 'OLCULER'})
            
            # Ölçü metni
            orta_x = (x1 + x2) / 2
            self.mspace.add_text(
                metin, height=80,
                dxfattribs={'layer': 'OLCULER'}
            ).set_placement((orta_x, y1 + 50), align=TextEntityAlignment.MIDDLE_CENTER)
            
        else:  # vertical
            # Alt ok
            self.mspace.add_line((x1, y1), (x1 - ok_uzunluk/2, y1 + ok_uzunluk), 
                               dxfattribs={'layer': 'OLCULER'})
            self.mspace.add_line((x1, y1), (x1 + ok_uzunluk/2, y1 + ok_uzunluk), 
                               dxfattribs={'layer': 'OLCULER'})
            # Üst ok
            self.mspace.add_line((x2, y2), (x2 - ok_uzunluk/2, y2 - ok_uzunluk), 
                               dxfattribs={'layer': 'OLCULER'})
            self.mspace.add_line((x2, y2), (x2 + ok_uzunluk/2, y2 - ok_uzunluk), 
                               dxfattribs={'layer': 'OLCULER'})
            
            # Ölçü metni (döndürülmüş)
            orta_y = (y1 + y2) / 2
            text = self.mspace.add_text(
                metin, height=80,
                dxfattribs={'layer': 'OLCULER'}
            )
            text.set_placement((x1 - 100, orta_y), align=TextEntityAlignment.MIDDLE_CENTER)
            text.dxf.rotation = 90  # 90 derece döndür
            
    def _ciz_baslik_blogu(self, temel_obj, dosya_adi):
        """Başlık bloğu çiz"""
        
        # Başlık bloğu konumu (sağ üst)
        baslik_x = temel_obj.L + 500
        baslik_y = temel_obj.B + 1000
        
        # Başlık çerçevesi
        baslik_width = 1500
        baslik_height = 600
        
        self.mspace.add_lwpolyline([
            (baslik_x, baslik_y),
            (baslik_x + baslik_width, baslik_y),
            (baslik_x + baslik_width, baslik_y - baslik_height),
            (baslik_x, baslik_y - baslik_height),
            (baslik_x, baslik_y)
        ], dxfattribs={'layer': 'CERCEVE', 'lineweight': 70})
        
        # Başlık bilgileri
        baslik_bilgileri = [
            ("TEKİL TEMEL DONATI PLANI", 140, True),
            (f"Temel Boyutları: {temel_obj.L/1000:.2f}x{temel_obj.B/1000:.2f}x{temel_obj.h/1000:.2f}m", 80, False),
            (f"Kolon: {temel_obj.cx}x{temel_obj.cy}mm", 80, False),
            (f"Beton: C{int(temel_obj.fck)}", 80, False),
            (f"Çelik: S{int(temel_obj.fyk)}", 80, False),
            (f"Tarih: {datetime.now().strftime('%d.%m.%Y')}", 70, False),
            (f"Dosya: {os.path.basename(dosya_adi)}", 70, False)
        ]
        
        y_pos = baslik_y - 100
        for bilgi, font_size, bold in baslik_bilgileri:
            self.mspace.add_text(
                bilgi,
                height=font_size,
                dxfattribs={'layer': 'YAZILAR'}
            ).set_placement((baslik_x + 100, y_pos), align=TextEntityAlignment.MIDDLE_LEFT)
            y_pos -= font_size + 20
            
        # TS 500 uyumluluk notu
        self.mspace.add_text(
            "TS 500'e göre hesaplanmıştır",
            height=60,
            dxfattribs={'layer': 'YAZILAR'}
        ).set_placement((baslik_x + baslik_width - 100, baslik_y - baslik_height + 50), 
                       align=TextEntityAlignment.MIDDLE_RIGHT)

def test_donati_cizici():
    """Test fonksiyonu"""
    from temel import TekilTemel
    
    # Test temeli oluştur
    temel = TekilTemel()
    temel.L = 2300
    temel.B = 2300
    temel.h = 600
    temel.cx = 300
    temel.cy = 400
    temel.fck = 25
    temel.fyk = 420
    temel.donati_x = (16, 12, 200, 2412)  # cap, adet, aralık, alan
    temel.donati_y = (16, 12, 200, 2412)
    
    # Çizici oluştur ve çiz
    cizici = DonatiPlaniCizici()
    dosya = cizici.ciz_donati_plani(temel, "test_donati_plani.dxf")
    print(f"Test dosyası oluşturuldu: {dosya}")

if __name__ == "__main__":
    test_donati_cizici()