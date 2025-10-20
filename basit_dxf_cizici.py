"""
Basit DXF Donatı Planı Çizici - Sadece Python Standart Kütüphaneleri
Simple DXF Reinforcement Drawing - Python Standard Libraries Only
"""

import math
import os
from datetime import datetime

class BasitDXFCizici:
    def __init__(self):
        """Basit DXF çizici başlatıcısı"""
        self.entities = []
        self.layers = {
            'TEMEL_KONTURU': {'color': 7, 'linetype': 'CONTINUOUS'},
            'KOLON': {'color': 5, 'linetype': 'CONTINUOUS'},
            'DONATI_X': {'color': 1, 'linetype': 'CONTINUOUS'},
            'DONATI_Y': {'color': 3, 'linetype': 'CONTINUOUS'},
            'OLCULER': {'color': 2, 'linetype': 'CONTINUOUS'},
            'YAZILAR': {'color': 4, 'linetype': 'CONTINUOUS'},
            'KESIT': {'color': 6, 'linetype': 'DASHED'},
            'CERCEVE': {'color': 7, 'linetype': 'CONTINUOUS'}
        }
        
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
        
        # Çizim entitilerini temizle
        self.entities = []
        
        # Ana çizim bölümleri
        self._ciz_plan_gorunum(L, B, cx, cy, cap_x, n_x, s_x, cap_y, n_y, s_y)
        self._ciz_kesit_gorunum(L, B, h, cx, cy, cap_x, cap_y)
        self._ciz_donati_detaylari(cap_x, n_x, s_x, cap_y, n_y, s_y, L, B)
        self._ciz_olculer(L, B, cx, cy, h)
        self._ciz_baslik_blogu(temel_obj, dosya_adi)
        
        # DXF dosyasını yaz
        self._yaz_dxf_dosyasi(dosya_adi)
        print(f"Donatı planı kaydedildi: {dosya_adi}")
        
        return dosya_adi
        
    def _add_line(self, x1, y1, x2, y2, layer='0'):
        """Çizgi ekle"""
        self.entities.append({
            'type': 'LINE',
            'layer': layer,
            'start': (x1, y1),
            'end': (x2, y2)
        })
        
    def _add_circle(self, cx, cy, radius, layer='0'):
        """Daire ekle"""
        self.entities.append({
            'type': 'CIRCLE',
            'layer': layer,
            'center': (cx, cy),
            'radius': radius
        })
        
    def _add_text(self, x, y, text, height=100, layer='0', rotation=0):
        """Metin ekle"""
        self.entities.append({
            'type': 'TEXT',
            'layer': layer,
            'position': (x, y),
            'text': str(text),
            'height': height,
            'rotation': rotation
        })
        
    def _add_polyline(self, points, layer='0', closed=True):
        """Polyline ekle"""
        self.entities.append({
            'type': 'POLYLINE',
            'layer': layer,
            'points': points,
            'closed': closed
        })
        
    def _ciz_plan_gorunum(self, L, B, cx, cy, cap_x, n_x, s_x, cap_y, n_y, s_y):
        """Plan görünümü çiz"""
        
        # Temel kontur
        temel_points = [(0, 0), (L, 0), (L, B), (0, B)]
        self._add_polyline(temel_points, 'TEMEL_KONTURU')
        
        # Kolon
        kolon_x = (L - cx) / 2
        kolon_y = (B - cy) / 2
        kolon_points = [
            (kolon_x, kolon_y),
            (kolon_x + cx, kolon_y),
            (kolon_x + cx, kolon_y + cy),
            (kolon_x, kolon_y + cy)
        ]
        self._add_polyline(kolon_points, 'KOLON')
        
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
                self._add_line(x_pos, pas_payi, x_pos, B - pas_payi, 'DONATI_X')
                
                # Donatı sembolü (daire)
                self._add_circle(x_pos, pas_payi + 30, cap_x / 2, 'DONATI_X')
                
                # Donatı etiketi
                if i == 0:  # Sadece ilk donatıya etiket
                    self._add_text(x_pos - 50, pas_payi - 150, f"φ{cap_x}", 80, 'YAZILAR')
                    
    def _ciz_y_donati(self, L, B, n_y, s_y, cap_y):
        """Y yönü donatıları çiz"""
        
        pas_payi = 50  # mm
        
        # Y yönü donatı çizgileri (X eksenine paralel)
        for i in range(n_y):
            y_pos = pas_payi + i * s_y
            if y_pos <= B - pas_payi:
                # Ana donatı çizgisi
                self._add_line(pas_payi, y_pos, L - pas_payi, y_pos, 'DONATI_Y')
                
                # Donatı sembolü (daire)
                self._add_circle(pas_payi + 30, y_pos, cap_y / 2, 'DONATI_Y')
                
                # Donatı etiketi
                if i == 0:  # Sadece ilk donatıya etiket
                    self._add_text(pas_payi - 150, y_pos - 50, f"φ{cap_y}", 80, 'YAZILAR')
                    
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
        kesit_points = [(0, y_offset), (L, y_offset), (L, y_offset - h), (0, y_offset - h)]
        self._add_polyline(kesit_points, 'KESIT')
        
        # Kolon kesiti
        kolon_x = (L - cx) / 2
        kolon_points = [
            (kolon_x, y_offset),
            (kolon_x + cx, y_offset),
            (kolon_x + cx, y_offset + 200),
            (kolon_x, y_offset + 200)
        ]
        self._add_polyline(kolon_points, 'KOLON')
        
        # Alt donatı
        pas_payi = 50
        n_donati = 8  # Örnek donatı sayısı
        for i in range(n_donati):
            x_pos = pas_payi + i * (L - 2 * pas_payi) / (n_donati - 1)
            self._add_circle(x_pos, y_offset - h + pas_payi, cap_x / 2, 'DONATI_X')
            
        # Kesit etiketi
        self._add_text(L/2, y_offset + 200, "A-A KESİTİ", 120, 'YAZILAR')
        
    def _ciz_bb_kesiti(self, B, h, cy, cap_y, y_offset):
        """B-B kesiti çiz"""
        
        # Kesit kontur
        kesit_points = [(0, y_offset), (B, y_offset), (B, y_offset - h), (0, y_offset - h)]
        self._add_polyline(kesit_points, 'KESIT')
        
        # Kolon kesiti
        kolon_y = (B - cy) / 2
        kolon_points = [
            (kolon_y, y_offset),
            (kolon_y + cy, y_offset),
            (kolon_y + cy, y_offset + 200),
            (kolon_y, y_offset + 200)
        ]
        self._add_polyline(kolon_points, 'KOLON')
        
        # Alt donatı
        pas_payi = 50
        n_donati = 8  # Örnek donatı sayısı
        for i in range(n_donati):
            y_pos = pas_payi + i * (B - 2 * pas_payi) / (n_donati - 1)
            self._add_circle(y_pos, y_offset - h + pas_payi, cap_y / 2, 'DONATI_Y')
            
        # Kesit etiketi
        self._add_text(B/2, y_offset + 200, "B-B KESİTİ", 120, 'YAZILAR')
        
    def _ciz_donati_detaylari(self, cap_x, n_x, s_x, cap_y, n_y, s_y, L, B):
        """Donatı detay tablosu çiz"""
        
        # Tablo konumu
        tablo_x = L + 500
        tablo_y = B
        
        # Tablo çerçevesi
        tablo_width = 1500
        tablo_height = 800
        
        tablo_points = [
            (tablo_x, tablo_y),
            (tablo_x + tablo_width, tablo_y),
            (tablo_x + tablo_width, tablo_y - tablo_height),
            (tablo_x, tablo_y - tablo_height)
        ]
        self._add_polyline(tablo_points, 'CERCEVE')
        
        # Tablo başlığı
        self._add_text(tablo_x + tablo_width/2, tablo_y - 100, "DONATI LİSTESİ", 100, 'YAZILAR')
        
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
                self._add_line(tablo_x + 50, y_pos + 60, tablo_x + tablo_width - 50, y_pos + 60, 'CERCEVE')
            
            for j, cell in enumerate(row):
                x_pos = tablo_x + 100 + j * 250
                font_size = 80 if i == 0 else 70
                self._add_text(x_pos, y_pos, str(cell), font_size, 'YAZILAR')
                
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
        self._add_line(x1, y1, x2, y2, 'OLCULER')
        
        # Ok uçları
        ok_uzunluk = 50
        if yon == 'horizontal':
            # Sol ok
            self._add_line(x1, y1, x1 + ok_uzunluk, y1 - ok_uzunluk/2, 'OLCULER')
            self._add_line(x1, y1, x1 + ok_uzunluk, y1 + ok_uzunluk/2, 'OLCULER')
            # Sağ ok
            self._add_line(x2, y2, x2 - ok_uzunluk, y2 - ok_uzunluk/2, 'OLCULER')
            self._add_line(x2, y2, x2 - ok_uzunluk, y2 + ok_uzunluk/2, 'OLCULER')
            
            # Ölçü metni
            orta_x = (x1 + x2) / 2
            self._add_text(orta_x, y1 + 50, metin, 80, 'OLCULER')
            
        else:  # vertical
            # Alt ok
            self._add_line(x1, y1, x1 - ok_uzunluk/2, y1 + ok_uzunluk, 'OLCULER')
            self._add_line(x1, y1, x1 + ok_uzunluk/2, y1 + ok_uzunluk, 'OLCULER')
            # Üst ok
            self._add_line(x2, y2, x2 - ok_uzunluk/2, y2 - ok_uzunluk, 'OLCULER')
            self._add_line(x2, y2, x2 + ok_uzunluk/2, y2 - ok_uzunluk, 'OLCULER')
            
            # Ölçü metni (döndürülmüş)
            orta_y = (y1 + y2) / 2
            self._add_text(x1 - 100, orta_y, metin, 80, 'OLCULER', 90)
            
    def _ciz_baslik_blogu(self, temel_obj, dosya_adi):
        """Başlık bloğu çiz"""
        
        # Başlık bloğu konumu (sağ üst)
        baslik_x = temel_obj.L + 500
        baslik_y = temel_obj.B + 1000
        
        # Başlık çerçevesi
        baslik_width = 1500
        baslik_height = 600
        
        baslik_points = [
            (baslik_x, baslik_y),
            (baslik_x + baslik_width, baslik_y),
            (baslik_x + baslik_width, baslik_y - baslik_height),
            (baslik_x, baslik_y - baslik_height)
        ]
        self._add_polyline(baslik_points, 'CERCEVE')
        
        # Başlık bilgileri
        baslik_bilgileri = [
            ("TEKİL TEMEL DONATI PLANI", 140),
            (f"Temel Boyutları: {temel_obj.L/1000:.2f}x{temel_obj.B/1000:.2f}x{temel_obj.h/1000:.2f}m", 80),
            (f"Kolon: {temel_obj.cx}x{temel_obj.cy}mm", 80),
            (f"Beton: C{int(temel_obj.fck)}", 80),
            (f"Çelik: S{int(temel_obj.fyk)}", 80),
            (f"Tarih: {datetime.now().strftime('%d.%m.%Y')}", 70),
            (f"Dosya: {os.path.basename(dosya_adi)}", 70)
        ]
        
        y_pos = baslik_y - 100
        for bilgi, font_size in baslik_bilgileri:
            self._add_text(baslik_x + 100, y_pos, bilgi, font_size, 'YAZILAR')
            y_pos -= font_size + 20
            
        # TS 500 uyumluluk notu
        self._add_text(baslik_x + baslik_width - 100, baslik_y - baslik_height + 50, 
                      "TS 500'e göre hesaplanmıştır", 60, 'YAZILAR')
        
    def _yaz_dxf_dosyasi(self, dosya_adi):
        """DXF dosyasını yaz"""
        
        with open(dosya_adi, 'w', encoding='utf-8') as f:
            # DXF header
            f.write("0\nSECTION\n2\nHEADER\n")
            f.write("9\n$ACADVER\n1\nAC1015\n")
            f.write("0\nENDSEC\n")
            
            # Tables section
            f.write("0\nSECTION\n2\nTABLES\n")
            
            # Layer table
            f.write("0\nTABLE\n2\nLAYER\n70\n8\n")
            for layer_name, props in self.layers.items():
                f.write(f"0\nLAYER\n2\n{layer_name}\n70\n0\n62\n{props['color']}\n6\n{props['linetype']}\n")
            f.write("0\nENDTAB\n")
            
            f.write("0\nENDSEC\n")
            
            # Entities section
            f.write("0\nSECTION\n2\nENTITIES\n")
            
            for entity in self.entities:
                if entity['type'] == 'LINE':
                    f.write("0\nLINE\n")
                    f.write(f"8\n{entity['layer']}\n")
                    f.write(f"10\n{entity['start'][0]}\n20\n{entity['start'][1]}\n30\n0.0\n")
                    f.write(f"11\n{entity['end'][0]}\n21\n{entity['end'][1]}\n31\n0.0\n")
                    
                elif entity['type'] == 'CIRCLE':
                    f.write("0\nCIRCLE\n")
                    f.write(f"8\n{entity['layer']}\n")
                    f.write(f"10\n{entity['center'][0]}\n20\n{entity['center'][1]}\n30\n0.0\n")
                    f.write(f"40\n{entity['radius']}\n")
                    
                elif entity['type'] == 'TEXT':
                    f.write("0\nTEXT\n")
                    f.write(f"8\n{entity['layer']}\n")
                    f.write(f"10\n{entity['position'][0]}\n20\n{entity['position'][1]}\n30\n0.0\n")
                    f.write(f"40\n{entity['height']}\n")
                    f.write(f"1\n{entity['text']}\n")
                    if entity['rotation'] != 0:
                        f.write(f"50\n{entity['rotation']}\n")
                        
                elif entity['type'] == 'POLYLINE':
                    f.write("0\nLWPOLYLINE\n")
                    f.write(f"8\n{entity['layer']}\n")
                    f.write(f"90\n{len(entity['points'])}\n")
                    f.write(f"70\n{'1' if entity['closed'] else '0'}\n")
                    for point in entity['points']:
                        f.write(f"10\n{point[0]}\n20\n{point[1]}\n")
            
            f.write("0\nENDSEC\n")
            f.write("0\nEOF\n")

def test_basit_cizici():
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
    cizici = BasitDXFCizici()
    dosya = cizici.ciz_donati_plani(temel, "test_donati_plani.dxf")
    print(f"Test dosyası oluşturuldu: {dosya}")

if __name__ == "__main__":
    test_basit_cizici()