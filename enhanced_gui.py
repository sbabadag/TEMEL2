"""
Tekil Temel GUI - Enhanced Version with Save/Load and Export
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import os
from datetime import datetime
from temel_gui import TemelGUI

class EnhancedTemelGUI(TemelGUI):
    def __init__(self):
        super().__init__()
        self.add_menu_bar()
        self.add_export_features()
        
        # Parent class'taki DXF butonunu gizle (enhanced GUI'de kendi export paneli var)
        if hasattr(self, 'dxf_button'):
            self.dxf_button.pack_forget()
        
    def add_menu_bar(self):
        """Add menu bar with File and Help options"""
        
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Dosya", menu=file_menu)
        file_menu.add_command(label="Yeni Hesap", command=self.new_calculation)
        file_menu.add_separator()
        file_menu.add_command(label="Hesabı Kaydet", command=self.save_calculation)
        file_menu.add_command(label="Hesabı Aç", command=self.load_calculation)
        file_menu.add_separator()
        file_menu.add_command(label="Rapor Dışa Aktar", command=self.export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Çıkış", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Araçlar", menu=tools_menu)
        tools_menu.add_command(label="Birim Çevirici", command=self.show_unit_converter)
        tools_menu.add_command(label="Malzeme Tablosu", command=self.show_material_table)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Yardım", menu=help_menu)
        help_menu.add_command(label="Kullanım Kılavuzu", command=self.show_help)
        help_menu.add_command(label="TS 500 Referansları", command=self.show_ts500_info)
        help_menu.add_command(label="Hakkında", command=self.show_about)
        
    def add_export_features(self):
        """Add export buttons to the results panel"""
        
        # Create export frame at the bottom of results
        export_frame = ttk.Frame(self.root)
        export_frame.pack(side='bottom', fill='x', padx=10, pady=5)
        
        ttk.Label(export_frame, text="Dışa Aktarım:", 
                 style='Heading.TLabel').pack(side='left', padx=(0, 10))
        
        ttk.Button(export_frame, text="PDF Rapor", 
                  command=self.export_pdf).pack(side='left', padx=2)
        
        ttk.Button(export_frame, text="Excel", 
                  command=self.export_excel).pack(side='left', padx=2)
        
        ttk.Button(export_frame, text="Resim", 
                  command=self.export_image).pack(side='left', padx=2)
        
        # DXF butonu - başlangıçta pasif
        self.dxf_export_button = ttk.Button(export_frame, text="DXF Çizim", 
                                           command=self.export_dxf, 
                                           state='disabled')
        self.dxf_export_button.pack(side='left', padx=2)
        
    def new_calculation(self):
        """Start a new calculation by resetting all inputs"""
        
        # Reset load inputs
        self.load_vars["Nd"].set("800")
        self.load_vars["Md_x"].set("120")
        self.load_vars["Md_y"].set("80")
        self.load_vars["Vd_x"].set("15")
        self.load_vars["Vd_y"].set("10")
        
        # Reset geometry inputs
        self.geom_vars["h_temel"].set("600")
        self.geom_vars["cx"].set("300")
        self.geom_vars["cy"].set("400")
        
        # Reset material inputs to defaults
        self.mat_vars["fck"].set("25")
        self.mat_vars["fyk"].set("420")
        self.mat_vars["sigma_zemin"].set("200")
        self.mat_vars["gamma_zemin"].set("18")
        self.mat_vars["gamma_beton"].set("25")
        self.mat_vars["cover"].set("40")
        
        # Clear results
        self.summary_text.delete(1.0, tk.END)
        self.rebar_text.delete(1.0, tk.END)
        self.detail_text.delete(1.0, tk.END)
        
        # Clear check tree
        for item in self.check_tree.get_children():
            self.check_tree.delete(item)
            
        # Clear visualization
        self.visual_canvas.delete("all")
        
        # DXF butonunu deaktif et
        if hasattr(self, 'dxf_export_button'):
            self.dxf_export_button.config(state='disabled')
        
        # Temel objesini temizle
        self.current_temel = None
        
        messagebox.showinfo("Bilgi", "Yeni hesap başlatıldı. Tüm değerler sıfırlandı.")
        
    def save_calculation(self):
        """Save current calculation to JSON file"""
        
        try:
            # Collect all input data
            data = {
                "calculation_date": datetime.now().isoformat(),
                "loads": {var: val.get() for var, val in self.load_vars.items()},
                "geometry": {var: val.get() for var, val in self.geom_vars.items()},
                "materials": {var: val.get() for var, val in self.mat_vars.items()},
                "results": {
                    "summary": self.summary_text.get(1.0, tk.END),
                    "rebar": self.rebar_text.get(1.0, tk.END),
                    "details": self.detail_text.get(1.0, tk.END)
                }
            }
            
            # Ask for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Hesabı Kaydet"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Başarılı", "Hesap başarıyla kaydedildi!")
                
        except Exception as e:
            messagebox.showerror("Hata", f"Kaydetme hatası: {str(e)}")
            
    def load_calculation(self):
        """Load calculation from JSON file"""
        
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Hesabı Aç"
            )
            
            if filename:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Load input values
                for var, val in data["loads"].items():
                    if var in self.load_vars:
                        self.load_vars[var].set(val)
                        
                for var, val in data["geometry"].items():
                    if var in self.geom_vars:
                        self.geom_vars[var].set(val)
                        
                for var, val in data["materials"].items():
                    if var in self.mat_vars:
                        self.mat_vars[var].set(val)
                
                # Load results if available
                if "results" in data:
                    self.summary_text.delete(1.0, tk.END)
                    self.summary_text.insert(tk.END, data["results"]["summary"])
                    
                    self.rebar_text.delete(1.0, tk.END)
                    self.rebar_text.insert(tk.END, data["results"]["rebar"])
                    
                    self.detail_text.delete(1.0, tk.END)
                    self.detail_text.insert(tk.END, data["results"]["details"])
                
                # DXF butonunu deaktif et (sonuçlar varsa bile yeniden hesap gerekli)
                if hasattr(self, 'dxf_export_button'):
                    self.dxf_export_button.config(state='disabled')
                
                # Temel objesini temizle
                self.current_temel = None
                
                messagebox.showinfo("Başarılı", 
                                  f"Hesap başarıyla yüklendi!\n"
                                  f"Tarih: {data.get('calculation_date', 'Bilinmiyor')}\n"
                                  f"DXF çizimi için hesaplamayı yeniden çalıştırın.")
                
        except Exception as e:
            messagebox.showerror("Hata", f"Yükleme hatası: {str(e)}")
            
    def export_report(self):
        """Export calculation report to text file"""
        
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Raporu Dışa Aktar"
            )
            
            if filename:
                report = f"""TEKIL TEMEL HESAP RAPORU
{'='*60}
Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')}

GİRİŞ DEĞERLERİ:
{'-'*30}
Yükler:
• Nd = {self.load_vars['Nd'].get()} kN
• Md_x = {self.load_vars['Md_x'].get()} kNm  
• Md_y = {self.load_vars['Md_y'].get()} kNm
• Vd_x = {self.load_vars['Vd_x'].get()} kN
• Vd_y = {self.load_vars['Vd_y'].get()} kN

Geometri:
• Temel yüksekliği = {self.geom_vars['h_temel'].get()} mm
• Kolon boyutları = {self.geom_vars['cx'].get()} x {self.geom_vars['cy'].get()} mm

Malzemeler:
• fck = {self.mat_vars['fck'].get()} MPa
• fyk = {self.mat_vars['fyk'].get()} MPa
• Zemin emniyet gerilmesi = {self.mat_vars['sigma_zemin'].get()} kN/m²

HESAP SONUÇLARI:
{'-'*30}
{self.summary_text.get(1.0, tk.END)}

DONATI SONUÇLARI:
{'-'*30}
{self.rebar_text.get(1.0, tk.END)}

DETAYLI ANALİZ:
{'-'*30}
{self.detail_text.get(1.0, tk.END)}

Bu rapor TS 500 standardına göre hazırlanmıştır.
Program: Tekil Temel Hesabı v1.0
"""
                
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                    
                messagebox.showinfo("Başarılı", "Rapor başarıyla dışa aktarıldı!")
                
        except Exception as e:
            messagebox.showerror("Hata", f"Dışa aktarma hatası: {str(e)}")
            
    def export_pdf(self):
        """Export comprehensive PDF report"""
        
        # Önce hesaplama yapılmış mı kontrol et
        if not hasattr(self, 'current_temel') or self.current_temel is None:
            messagebox.showwarning("Uyarı", "Önce hesaplama yapınız!")
            return
            
        try:
            # Dosya adı sor
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                title="PDF Raporu Kaydet"
            )
            
            if filename:
                # ReportLab ile PDF oluştur
                self.create_pdf_report(filename)
                messagebox.showinfo("Başarılı", f"PDF raporu kaydedildi!\n{filename}")
                
        except ImportError:
            messagebox.showerror("Hata", 
                               "PDF oluşturma için 'reportlab' kütüphanesi gerekli!\n"
                               "Kurulum: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF oluşturma hatası: {str(e)}")
    
    def create_pdf_report(self, filename):
        """Create comprehensive PDF report using ReportLab"""
        
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
        from reportlab.lib import colors
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfbase import pdfmetrics
        from datetime import datetime
        
        # Türkçe font desteği için sistem fontunu kullan
        try:
            import os
            font_name = 'Helvetica'  # Varsayılan
            
            # Windows'da yaygın Türkçe destekli fontları dene
            font_paths = [
                ("Calibri", "C:/Windows/Fonts/calibri.ttf"),
                ("Arial", "C:/Windows/Fonts/arial.ttf"),  
                ("Times", "C:/Windows/Fonts/times.ttf"),
                ("Tahoma", "C:/Windows/Fonts/tahoma.ttf")
            ]
            
            for font_family, font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Turkish', font_path))
                        # Bold versiyonu için de aynı fontu kaydet
                        pdfmetrics.registerFont(TTFont('Turkish-Bold', font_path))
                        font_name = 'Turkish'
                        print(f"Türkçe font olarak {font_family} kullanılıyor: {font_path}")
                        break
                    except Exception as e:
                        print(f"{font_family} font kaydedilemedi: {e}")
                        continue
            
            if font_name == 'Helvetica':
                print("Sistem fontları bulunamadı, Helvetica kullanılıyor")
                
        except Exception as e:
            print(f"Font yüklenirken hata: {e}")
            font_name = 'Helvetica'
        
        # PDF dokümanını oluştur
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=2*cm, leftMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        
        # Stil tanımları
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('Title', parent=styles['Title'], 
                                    fontSize=16, spaceAfter=20, alignment=1,
                                    fontName=font_name)
        heading_style = ParagraphStyle('Heading', parent=styles['Heading1'], 
                                     fontSize=12, spaceAfter=10,
                                     fontName=font_name)
        normal_style = ParagraphStyle('Normal', parent=styles['Normal'],
                                    fontName=font_name)
        
        # İçerik listesi
        story = []
        
        # Başlık
        story.append(Paragraph("TEKİL TEMEL HESAP RAPORU", title_style))
        story.append(Paragraph("TS 500 Türk Standardına Göre", styles['Heading2']))
        story.append(Spacer(1, 20))
        
        # Proje bilgileri
        story.append(Paragraph("PROJE BİLGİLERİ", heading_style))
        proje_data = [
            ['Hesaplama Tarihi:', datetime.now().strftime("%d.%m.%Y %H:%M")],
            ['Standard:', 'TS 500-2000 Betonarme Yapıların Hesap ve Yapım Kuralları'],
            ['Hesaplama Yazılımı:', 'Tekil Temel Hesap Programı v1.0']
        ]
        proje_table = Table(proje_data, colWidths=[5*cm, 10*cm])
        proje_table.setStyle(TableStyle([
            ('FONTNAME', (0,0), (-1,-1), font_name),
            ('FONTSIZE', (0,0), (-1,-1), 10),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
        ]))
        story.append(proje_table)
        story.append(Spacer(1, 20))
        
        # Giriş değerleri
        story.append(Paragraph("GİRİŞ DEĞERLERİ", heading_style))
        
        # Yükler
        yuk_data = [
            ['YÜKLER', '', ''],
            ['Düşey Yük (Nd)', f"{self.current_temel.Nd:.1f}", 'kN'],
            ['X Yönü Moment (Md_x)', f"{self.current_temel.Mdx:.1f}", 'kNm'],
            ['Y Yönü Moment (Md_y)', f"{self.current_temel.Mdy:.1f}", 'kNm'],
            ['X Yönü Kesme (Vd_x)', f"{self.current_temel.Vdx:.1f}", 'kN'],
            ['Y Yönü Kesme (Vd_y)', f"{self.current_temel.Vdy:.1f}", 'kN'],
        ]
        
        # Geometri
        geometri_data = [
            ['GEOMETRİ', '', ''],
            ['Temel Yüksekliği', f"{self.current_temel.h:.0f}", 'mm'],
            ['Kolon Boyutları', f"{self.current_temel.cx:.0f} x {self.current_temel.cy:.0f}", 'mm'],
            ['Temel Boyutları', f"{self.current_temel.L/1000:.2f} x {self.current_temel.B/1000:.2f}", 'm'],
        ]
        
        # Malzemeler
        malzeme_data = [
            ['MALZEMELER', '', ''],
            ['Beton Sınıfı', f"C{self.current_temel.fck:.0f}", ''],
            ['Beton Basınç Dayanımı (fck)', f"{self.current_temel.fck:.0f}", 'N/mm²'],
            ['Donatı Sınıfı', f"S{self.current_temel.fyk:.0f}", ''],
            ['Donatı Akma Gerilmesi (fyk)', f"{self.current_temel.fyk:.0f}", 'N/mm²'],
            ['İzin Verilen Zemin Gerilmesi', f"{self.current_temel.sigma_zemin:.0f}", 'kN/m²'],
        ]
        
        # Tüm tabloları birleştir
        all_data = yuk_data + geometri_data + malzeme_data
        
        giris_table = Table(all_data, colWidths=[8*cm, 4*cm, 3*cm])
        giris_table.setStyle(TableStyle([
            ('FONTNAME', (0,0), (-1,-1), font_name),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('BACKGROUND', (0,0), (0,0), colors.darkgrey),
            ('BACKGROUND', (0,6), (0,6), colors.darkgrey),
            ('BACKGROUND', (0,10), (0,10), colors.darkgrey),
            ('TEXTCOLOR', (0,0), (0,0), colors.white),
            ('TEXTCOLOR', (0,6), (0,6), colors.white),
            ('TEXTCOLOR', (0,10), (0,10), colors.white),
            ('FONTNAME', (0,0), (0,0), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('FONTNAME', (0,6), (0,6), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('FONTNAME', (0,10), (0,10), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('SPAN', (0,0), (2,0)),
            ('SPAN', (0,6), (2,6)),
            ('SPAN', (0,10), (2,10)),
            ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ]))
        story.append(giris_table)
        story.append(Spacer(1, 20))
        
        # Hesap sonuçları
        story.append(Paragraph("HESAP SONUÇLARI", heading_style))
        
        sonuc_data = [
            ['TEMEL BOYUTLARI', '', ''],
            ['Optimum Temel Boyutları', f"{self.current_temel.L/1000:.2f} x {self.current_temel.B/1000:.2f} x {self.current_temel.h/1000:.2f}", 'm'],
            ['Temel Hacmi', f"{self.current_temel.L/1000 * self.current_temel.B/1000 * self.current_temel.h/1000:.2f}", 'm³'],
            ['Temel Ağırlığı', f"{self.current_temel.G_temel:.1f}", 'kN'],
            ['', '', ''],
            ['ZEMİN GERİLMELERİ', '', ''],
            ['Ortalama Zemin Gerilmesi', f"{self.current_temel.sigma_ort:.1f}", 'kN/m²'],
            ['Maksimum Zemin Gerilmesi', f"{self.current_temel.sigma_max:.1f}", 'kN/m²'],
            ['İzin Verilen Zemin Gerilmesi', f"{self.current_temel.sigma_zemin:.1f}", 'kN/m²'],
            ['Güvenlik Oranı', f"{self.current_temel.sigma_zemin/self.current_temel.sigma_max:.2f}", ''],
            ['', '', ''],
            ['DONATI HESABI', '', ''],
            ['X Yönü Donatı', 
             f"φ{self.current_temel.donati_x[0]} - {self.current_temel.donati_x[1]} adet" if self.current_temel.donati_x else "N/A", 
             f"s={self.current_temel.donati_x[2]:.0f}mm" if self.current_temel.donati_x else ""],
            ['X Yönü Donatı Alanı', 
             f"{self.current_temel.donati_x[3]:.0f}" if self.current_temel.donati_x else "N/A", 'mm²'],
            ['Y Yönü Donatı', 
             f"φ{self.current_temel.donati_y[0]} - {self.current_temel.donati_y[1]} adet" if self.current_temel.donati_y else "N/A", 
             f"s={self.current_temel.donati_y[2]:.0f}mm" if self.current_temel.donati_y else ""],
            ['Y Yönü Donatı Alanı', 
             f"{self.current_temel.donati_y[3]:.0f}" if self.current_temel.donati_y else "N/A", 'mm²'],
        ]
        
        sonuc_table = Table(sonuc_data, colWidths=[8*cm, 4*cm, 3*cm])
        sonuc_table.setStyle(TableStyle([
            ('FONTNAME', (0,0), (-1,-1), font_name),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('BACKGROUND', (0,0), (0,0), colors.darkgrey),
            ('BACKGROUND', (0,5), (0,5), colors.darkgrey),
            ('BACKGROUND', (0,11), (0,11), colors.darkgrey),
            ('TEXTCOLOR', (0,0), (0,0), colors.white),
            ('TEXTCOLOR', (0,5), (0,5), colors.white),
            ('TEXTCOLOR', (0,11), (0,11), colors.white),
            ('FONTNAME', (0,0), (0,0), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('FONTNAME', (0,5), (0,5), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('FONTNAME', (0,11), (0,11), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('SPAN', (0,0), (2,0)),
            ('SPAN', (0,5), (2,5)),
            ('SPAN', (0,11), (2,11)),
            ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ]))
        story.append(sonuc_table)
        story.append(Spacer(1, 20))
        
        # Kontrol sonuçları
        story.append(Paragraph("GÜVENLİK KONTROLLERİ", heading_style))
        
        kontrol_data = [
            ['Kontrol Türü', 'Sonuç', 'Durum'],
            ['Zemin Gerilmesi', 
             f"σmax = {self.current_temel.sigma_max:.1f} ≤ {self.current_temel.sigma_zemin:.1f} kN/m²", 
             '✓ SAĞLANDI' if self.current_temel.sigma_max <= self.current_temel.sigma_zemin else '✗ SAĞLANMADI'],
        ]
        
        # Kesme kontrolü varsa ekle
        if hasattr(self.current_temel, 'tau_x'):
            kontrol_data.append(['Tek Yönlü Kesme (X)', 
                               f"τx = {self.current_temel.tau_x:.2f} ≤ {self.current_temel.tau_izin:.2f} N/mm²", 
                               '✓ SAĞLANDI' if self.current_temel.kesme_kontrol else '✗ SAĞLANMADI'])
            kontrol_data.append(['Tek Yönlü Kesme (Y)', 
                               f"τy = {self.current_temel.tau_y:.2f} ≤ {self.current_temel.tau_izin:.2f} N/mm²", 
                               '✓ SAĞLANDI' if self.current_temel.kesme_kontrol else '✗ SAĞLANMADI'])
        
        # Zımbalama kontrolü varsa ekle
        if hasattr(self.current_temel, 'tau_punch'):
            kontrol_data.append(['Zımbalama', 
                               f"τpunch = {self.current_temel.tau_punch:.2f} ≤ {self.current_temel.tau_punch_izin:.2f} N/mm²", 
                               '✓ SAĞLANDI' if self.current_temel.zimbalama_kontrol else '✗ SAĞLANMADI'])
        
        # Minimum donatı kontrolü varsa ekle
        if hasattr(self.current_temel, 'As_min_x'):
            kontrol_data.append(['Minimum Donatı (X)', 
                               f"As,x = {self.current_temel.As_x:.0f} ≥ {self.current_temel.As_min_x:.0f} mm²", 
                               '✓ SAĞLANDI' if self.current_temel.As_x >= self.current_temel.As_min_x else '✗ SAĞLANMADI'])
            kontrol_data.append(['Minimum Donatı (Y)', 
                               f"As,y = {self.current_temel.As_y:.0f} ≥ {self.current_temel.As_min_y:.0f} mm²", 
                               '✓ SAĞLANDI' if self.current_temel.As_y >= self.current_temel.As_min_y else '✗ SAĞLANMADI'])
        
        kontrol_table = Table(kontrol_data, colWidths=[4*cm, 7*cm, 4*cm])
        kontrol_table.setStyle(TableStyle([
            ('FONTNAME', (0,0), (-1,-1), font_name),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.5, colors.black),
            ('BACKGROUND', (0,0), (-1,0), colors.darkgrey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Turkish-Bold' if font_name == 'Turkish' else 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ]))
        story.append(kontrol_table)
        story.append(Spacer(1, 20))
        
        # Otomatik boyutlandırma bilgisi
        if hasattr(self.current_temel, 'iterasyon_sayisi'):
            story.append(Paragraph("OTOMATİK BOYUTLANDIRMA", heading_style))
            oto_text = f"• Otomatik iteratif boyutlandırma kullanıldı\n"
            oto_text += f"• Toplam iterasyon sayısı: {getattr(self.current_temel, 'iterasyon_sayisi', 'N/A')}\n"
            oto_text += f"• Tüm TS 500 kontrolleri sağlanarak optimum boyutlar belirlendi"
            story.append(Paragraph(oto_text.replace('\n', '<br/>'), normal_style))
            story.append(Spacer(1, 20))
        
        # Alt bilgi
        story.append(Spacer(1, 40))
        alt_bilgi = "Bu rapor TS 500-2000 standardına uygun olarak hazırlanmıştır.<br/>"
        alt_bilgi += "Mühendislik kararları profesyonel bir mühendis tarafından kontrol edilmelidir."
        story.append(Paragraph(alt_bilgi, styles['Italic']))
        
        # Temel ve donatı planı çizimi ekle
        story.append(PageBreak())
        story.append(Paragraph("TEMEL VE DONATI PLANI", heading_style))
        
        # Plan çizimi oluştur
        plan_image = self.create_foundation_plan()
        if plan_image:
            story.append(plan_image)
            story.append(Spacer(1, 10))
        
        # PDF'i oluştur
        doc.build(story)
    
    def create_foundation_plan(self):
        """Temel ve donatı planı çizimi oluştur"""
        try:
            import matplotlib.pyplot as plt
            import matplotlib.patches as patches
            from io import BytesIO
            from reportlab.lib.units import cm
            
            # Matplotlib ile Türkçe font ayarı
            plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial Unicode MS', 'Tahoma']
            
            # Temel boyutları (m cinsinden)
            L = self.current_temel.L / 1000
            B = self.current_temel.B / 1000
            cx = self.current_temel.cx / 1000
            cy = self.current_temel.cy / 1000
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 8))
            
            # Plan görünüş (sol)
            ax1.set_aspect('equal')
            ax1.set_title('TEMEL PLANI', fontsize=14, fontweight='bold', pad=20)
            
            # Temel çizimi
            temel_rect = patches.Rectangle((0, 0), L, B, linewidth=2, 
                                         edgecolor='black', facecolor='lightgray', alpha=0.5)
            ax1.add_patch(temel_rect)
            
            # Kolon çizimi
            kolon_x = (L - cx) / 2
            kolon_y = (B - cy) / 2
            kolon_rect = patches.Rectangle((kolon_x, kolon_y), cx, cy, 
                                         linewidth=2, edgecolor='red', facecolor='red', alpha=0.3)
            ax1.add_patch(kolon_rect)
            
            # Donatı çizimi
            if self.current_temel.donati_x and self.current_temel.donati_y:
                # X yönü donatılar (yatay çizgiler)
                n_x = self.current_temel.donati_x[1]
                spacing_x = B / (n_x + 1)
                for i in range(1, n_x + 1):
                    y_pos = i * spacing_x
                    ax1.plot([0.1, L-0.1], [y_pos, y_pos], 'b-', linewidth=1.5, alpha=0.8)
                
                # Y yönü donatılar (dikey çizgiler)  
                n_y = self.current_temel.donati_y[1]
                spacing_y = L / (n_y + 1)
                for i in range(1, n_y + 1):
                    x_pos = i * spacing_y
                    ax1.plot([x_pos, x_pos], [0.1, B-0.1], 'g-', linewidth=1.5, alpha=0.8)
            
            # Ölçülendirme
            # Temel boyutları
            ax1.annotate('', xy=(0, -0.3), xytext=(L, -0.3),
                        arrowprops=dict(arrowstyle='<->', color='black'))
            ax1.text(L/2, -0.4, f'{L:.2f}m', ha='center', va='top', fontsize=10, fontweight='bold')
            
            ax1.annotate('', xy=(-0.3, 0), xytext=(-0.3, B),
                        arrowprops=dict(arrowstyle='<->', color='black'))
            ax1.text(-0.4, B/2, f'{B:.2f}m', ha='center', va='center', rotation=90, fontsize=10, fontweight='bold')
            
            # Kolon boyutları
            ax1.text(kolon_x + cx/2, kolon_y + cy/2, f'{cx*1000:.0f}x{cy*1000:.0f}mm\nKOLON', 
                    ha='center', va='center', fontsize=9, fontweight='bold', color='red')
            
            ax1.set_xlim(-0.6, L + 0.2)
            ax1.set_ylim(-0.6, B + 0.2)
            ax1.grid(True, alpha=0.3)
            ax1.set_xlabel('Uzunluk (m)', fontsize=10)
            ax1.set_ylabel('Genişlik (m)', fontsize=10)
            
            # Kesit görünüşü (sağ)
            ax2.set_aspect('equal')
            ax2.set_title('A-A KESİTİ', fontsize=14, fontweight='bold', pad=20)
            
            h = self.current_temel.h / 1000
            
            # Temel kesiti
            temel_kesit = patches.Rectangle((0, 0), L, h, linewidth=2,
                                          edgecolor='black', facecolor='lightgray', alpha=0.5)
            ax2.add_patch(temel_kesit)
            
            # Kolon kesiti
            kolon_kesit = patches.Rectangle((kolon_x, h), cx, 0.5, linewidth=2,
                                          edgecolor='red', facecolor='red', alpha=0.3)
            ax2.add_patch(kolon_kesit)
            
            # Donatı simgeleri
            if self.current_temel.donati_y:
                n_y = self.current_temel.donati_y[1]
                cap_y = self.current_temel.donati_y[0]
                spacing_y = L / (n_y + 1)
                for i in range(1, n_y + 1):
                    x_pos = i * spacing_y
                    # Alt donatı
                    circle = patches.Circle((x_pos, 0.04), 0.015, facecolor='blue', edgecolor='darkblue')
                    ax2.add_patch(circle)
                    # Üst donatı (eğer varsa)
                    circle_top = patches.Circle((x_pos, h-0.04), 0.015, facecolor='green', edgecolor='darkgreen')
                    ax2.add_patch(circle_top)
            
            # Ölçülendirme
            ax2.annotate('', xy=(0, -0.15), xytext=(L, -0.15),
                        arrowprops=dict(arrowstyle='<->', color='black'))
            ax2.text(L/2, -0.2, f'{L:.2f}m', ha='center', va='top', fontsize=10, fontweight='bold')
            
            ax2.annotate('', xy=(-0.15, 0), xytext=(-0.15, h),
                        arrowprops=dict(arrowstyle='<->', color='black'))
            ax2.text(-0.2, h/2, f'{h:.2f}m', ha='center', va='center', rotation=90, fontsize=10, fontweight='bold')
            
            ax2.set_xlim(-0.4, L + 0.2)
            ax2.set_ylim(-0.4, h + 0.6)
            ax2.grid(True, alpha=0.3)
            ax2.set_xlabel('Uzunluk (m)', fontsize=10)
            ax2.set_ylabel('Yükseklik (m)', fontsize=10)
            
            # Donatı tablosu
            if self.current_temel.donati_x and self.current_temel.donati_y:
                table_text = f"""DONATI TABLOSU
X Yönü: φ{self.current_temel.donati_x[0]} - {self.current_temel.donati_x[1]} adet (s={self.current_temel.donati_x[2]:.0f}mm)
Y Yönü: φ{self.current_temel.donati_y[0]} - {self.current_temel.donati_y[1]} adet (s={self.current_temel.donati_y[2]:.0f}mm)
Beton: C{self.current_temel.fck}
Donatı: S{self.current_temel.fyk}"""
                
                ax2.text(0.02, 0.98, table_text, transform=ax2.transAxes, fontsize=9,
                        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            
            plt.tight_layout()
            
            # BytesIO'ya kaydet
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
            
            # ReportLab Image objesi oluştur
            from reportlab.platypus import Image
            img = Image(img_buffer, width=18*cm, height=9*cm)
            
            return img
            
        except Exception as e:
            print(f"Plan çizimi hatası: {e}")
            return None
        
    def export_excel(self):
        """Export to Excel (placeholder)"""
        messagebox.showinfo("Bilgi", "Excel dışa aktarma özelliği geliştirilmektedir.")
        
    def export_image(self):
        """Export visualization as image (placeholder)"""
        messagebox.showinfo("Bilgi", "Resim dışa aktarma özelliği geliştirilmektedir.")
        
    def export_dxf(self):
        """Export reinforcement drawing as DXF"""
        
        # Önce hesaplama yapılmış mı kontrol et
        if not hasattr(self, 'current_temel') or self.current_temel is None:
            messagebox.showwarning("Uyarı", "Önce hesaplama yapınız!")
            return
            
        try:
            # DXF dosya adı sor
            filename = filedialog.asksaveasfilename(
                defaultextension=".dxf",
                filetypes=[("DXF files", "*.dxf"), ("All files", "*.*")],
                title="Donatı Planını DXF Olarak Kaydet"
            )
            
            if filename:
                # Basit DXF çizici modülünü dene
                try:
                    from basit_dxf_cizici import BasitDXFCizici
                    
                    # Çizim yap
                    cizici = BasitDXFCizici()
                    dosya = cizici.ciz_donati_plani(self.current_temel, filename)
                    
                    messagebox.showinfo("Başarılı", 
                                      f"Donatı planı DXF olarak kaydedildi!\n{dosya}")
                                      
                except ImportError:
                    # Advanced DXF çiziciyi dene
                    try:
                        from donati_cizici import DonatiPlaniCizici
                        cizici = DonatiPlaniCizici()
                        dosya = cizici.ciz_donati_plani(self.current_temel, filename)
                        messagebox.showinfo("Başarılı", f"Donatı planı DXF olarak kaydedildi!\n{dosya}")
                    except ImportError:
                        messagebox.showerror("Hata", "DXF çizim modülü bulunamadı!")
                
        except ImportError:
            messagebox.showerror("Hata", "DXF çizim modülü bulunamadı!")
        except Exception as e:
            messagebox.showerror("Hata", f"DXF dışa aktarma hatası: {str(e)}")
            
    def display_results(self, temel):
        """Sonuçları göster ve DXF butonunu aktif et"""
        
        # Temel objesini sakla (DXF export için)
        self.current_temel = temel
        
        # Parent class display_results çağır
        super().display_results(temel)
        
        # DXF export butonunu aktif et (enhanced GUI'deki buton)
        if hasattr(self, 'dxf_export_button'):
            self.dxf_export_button.config(state='normal')
        
    def show_unit_converter(self):
        """Show unit converter window"""
        
        converter_window = tk.Toplevel(self.root)
        converter_window.title("Birim Çevirici")
        converter_window.geometry("400x300")
        
        ttk.Label(converter_window, text="BİRİM ÇEVİRİCİ", 
                 style='Title.TLabel').pack(pady=10)
        
        # Common conversions
        conversions = [
            ("Uzunluk", "1 m = 1000 mm = 100 cm"),
            ("Alan", "1 m² = 1,000,000 mm² = 10,000 cm²"),
            ("Kuvvet", "1 kN = 1000 N"),
            ("Gerilme", "1 MPa = 1 N/mm² = 1000 kN/m²"),
            ("Moment", "1 kNm = 1,000,000 Nmm"),
        ]
        
        for title, conversion in conversions:
            frame = ttk.LabelFrame(converter_window, text=title)
            frame.pack(fill='x', padx=10, pady=5)
            ttk.Label(frame, text=conversion).pack(pady=5)
            
    def show_material_table(self):
        """Show material properties table"""
        
        material_window = tk.Toplevel(self.root)
        material_window.title("Malzeme Tablosu")
        material_window.geometry("500x400")
        
        ttk.Label(material_window, text="MALZEME ÖZELLİKLERİ - TS 500", 
                 style='Title.TLabel').pack(pady=10)
        
        # Concrete table
        concrete_frame = ttk.LabelFrame(material_window, text="Beton Sınıfları")
        concrete_frame.pack(fill='x', padx=10, pady=5)
        
        concrete_data = [
            ("C16", "16", "11"),
            ("C20", "20", "13"),
            ("C25", "25", "17"),
            ("C30", "30", "20"),
            ("C35", "35", "23"),
            ("C40", "40", "27")
        ]
        
        headers = ["Sınıf", "fck (MPa)", "fcd (MPa)"]
        
        # Create treeview for concrete
        concrete_tree = ttk.Treeview(concrete_frame, columns=headers, show='headings', height=6)
        for header in headers:
            concrete_tree.heading(header, text=header)
            concrete_tree.column(header, width=100)
            
        for row in concrete_data:
            concrete_tree.insert('', tk.END, values=row)
            
        concrete_tree.pack(padx=5, pady=5)
        
        # Steel table
        steel_frame = ttk.LabelFrame(material_window, text="Çelik Sınıfları")
        steel_frame.pack(fill='x', padx=10, pady=5)
        
        steel_info = """S220: fyk = 220 MPa, fyd = 191 MPa
S420: fyk = 420 MPa, fyd = 365 MPa
S500: fyk = 500 MPa, fyd = 435 MPa"""
        
        ttk.Label(steel_frame, text=steel_info, justify='left').pack(pady=5)
        
    def show_help(self):
        """Show help window"""
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Kullanım Kılavuzu")
        help_window.geometry("600x500")
        
        help_text = scrolledtext.ScrolledText(help_window, wrap=tk.WORD)
        help_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        help_content = """KULLANIM KILAVUZU

1. GİRİŞ DEĞERLERİ:
   • Yükler sekmesinde tasarım yüklerini girin
   • Geometri sekmesinde temel ve kolon boyutlarını belirtin
   • Malzemeler sekmesinde beton ve çelik özelliklerini ayarlayın

2. HESAPLAMA:
   • "HESAPLA" butonuna tıklayın
   • Sonuçlar otomatik olarak hesaplanır ve gösterilir

3. SONUÇLAR:
   • Özet sekmesinde temel boyutları ve donatı bilgileri
   • Detay sekmesinde kapsamlı hesap raporu
   • Kontroller sekmesinde güvenlik kontrolleri

4. KAYDET/YÜKLE:
   • Dosya > Hesabı Kaydet ile hesabı JSON formatında kaydedin
   • Dosya > Hesabı Aç ile önceki hesapları yükleyin

5. RAPOR ALMA:
   • Dosya > Rapor Dışa Aktar ile metin formatında rapor alın

6. ARAÇLAR:
   • Birim çevirici ile birimler arası dönüşüm yapın
   • Malzeme tablosunda TS 500 değerlerine bakın

Bu program TS 500 standardına göre hazırlanmıştır."""

        help_text.insert(tk.END, help_content)
        help_text.config(state='disabled')
        
    def show_ts500_info(self):
        """Show TS 500 information"""
        
        ts_window = tk.Toplevel(self.root)
        ts_window.title("TS 500 Referansları")
        ts_window.geometry("500x400")
        
        ts_text = scrolledtext.ScrolledText(ts_window, wrap=tk.WORD)
        ts_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        ts_content = """TS 500 - BETONARME YAPILARIN HESAP VE YAPIM KURALLARI

GÜVENCEL KATSAYILARI:
• Beton için γc = 1.5
• Çelik için γs = 1.15

MALZEME DAYANIMI:
• Tasarım beton basınç dayanımı: fcd = fck / γc
• Tasarım çelik akma dayanımı: fyd = fyk / γs

MİNİMUM DONATI:
• ρmin = 0.0015 (temeller için)
• Maximum aralık = 300 mm
• Minimum aralık = 150 mm

KESME DAYANIMLARI:
• Beton kesme dayanımı: τc = 0.65√fck / γc
• Zımbalama dayanımı kontrolü gerekli

YÜK KOMBİNASYONLARI:
• 1.4G + 1.6Q (Daimi + Hareketli)
• 1.0G + 1.0E (Deprem kombinasyonu)

PAS PAYI:
• Minimum 40 mm (zemine temas eden yüzeyler)
• Minimum 25 mm (iç ortam)"""

        ts_text.insert(tk.END, ts_content)
        ts_text.config(state='disabled')
        
    def show_about(self):
        """Show about dialog"""
        
        about_text = """Tekil Temel Hesabı v1.0

TS 500 standardına göre tekil temel hesabı yapan program.

Özellikler:
• Temel boyutlandırma
• Donatı hesabı
• Güvenlik kontrolleri
• Rapor alma
• Hesap kaydetme/yükleme

Geliştirici: AI Assistant
Tarih: 2025

Bu program eğitim amaçlıdır."""

        messagebox.showinfo("Hakkında", about_text)

def main():
    """Enhanced GUI main function"""
    app = EnhancedTemelGUI()
    app.run()

if __name__ == "__main__":
    main()