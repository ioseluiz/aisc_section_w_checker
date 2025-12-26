import numpy as np

class AISCCalculator:
    def __init__(self):
        self.E = 29000.0  # ksi
        self.G = 11200.0  # ksi
        
        # Paleta de colores (Alto Contraste para reporte profesional)
        self.C_OK = "#27ae60"      # Verde
        self.C_WARN = "#d35400"    # Naranja Oscuro
        self.C_FAIL = "#c0392b"    # Rojo Ladrillo
        self.C_INFO = "#2980b9"    # Azul Oscuro
        self.C_SUBT = "#7f8c8d"    # Gris para subtítulos

    def _tag_val(self, label, value, unit=""):
        """Helper para mostrar variable = valor unidad"""
        return f"{label} = {value:.3f} {unit}"

    def check_design(self, section, params):
        report = []
        Fy = params['Fy']
        
        # --- 1. Extracción de Datos ---
        Ag = section.get('A', 0)
        d = section.get('d', 0)
        tw = section.get('tw', 0)
        bf = section.get('bf', 0)
        tf = section.get('tf', 0)
        rx = section.get('rx', 0)
        ry = section.get('ry', 0)
        Zx = section.get('Zx', 0)
        Sx = section.get('Sx', 0)
        Ix = section.get('Ix', 0)
        J = section.get('J', 0)
        rts = section.get('rts', 0)
        ho = section.get('ho', d - tf)
        
        # Cálculos auxiliares
        lambda_f = section.get('bf/2tf', bf / (2*tf) if tf > 0 else 0)
        lambda_w = section.get('h/tw', 0)
        if lambda_w == 0 and tw > 0:
            kdes = section.get('kdes', 0)
            lambda_w = (d - 2*kdes) / tw

        sqrt_E_Fy = np.sqrt(self.E / Fy)

        # ==============================================================================
        # SECCION 1: PROPIEDADES GEOMÉTRICAS (TABLA)
        # ==============================================================================
        report.append(f"<h3 style='color:{self.C_INFO}; border-bottom: 2px solid {self.C_INFO}'>1. Propiedades de la Sección: {section['AISC_Manual_Label']}</h3>")
        
        # Tabla HTML estilizada
        table_style = "width:100%; border-collapse: collapse; font-size: 13px;"
        td_style = "border: 1px solid #ddd; padding: 6px;"
        th_style = "border: 1px solid #ddd; padding: 6px; background-color: #f2f2f2; text-align: left;"
        
        table_html = f"""
        <table style='{table_style}'>
            <tr>
                <th style='{th_style}'>Propiedad</th> <th style='{th_style}'>Valor</th>
                <th style='{th_style}'>Propiedad</th> <th style='{th_style}'>Valor</th>
            </tr>
            <tr>
                <td style='{td_style}'><b>A</b> (Área)</td> <td style='{td_style}'>{Ag} in²</td>
                <td style='{td_style}'><b>d</b> (Peralte)</td> <td style='{td_style}'>{d} in</td>
            </tr>
            <tr>
                <td style='{td_style}'><b>bf</b> (Ancho ala)</td> <td style='{td_style}'>{bf} in</td>
                <td style='{td_style}'><b>tf</b> (Espesor ala)</td> <td style='{td_style}'>{tf} in</td>
            </tr>
            <tr>
                <td style='{td_style}'><b>tw</b> (Espesor alma)</td> <td style='{td_style}'>{tw} in</td>
                <td style='{td_style}'><b>rx</b> / <b>ry</b></td> <td style='{td_style}'>{rx} / {ry} in</td>
            </tr>
            <tr>
                <td style='{td_style}'><b>Ix</b> (Inercia X)</td> <td style='{td_style}'>{Ix} in⁴</td>
                <td style='{td_style}'><b>Zx</b> (Módulo Plástico)</td> <td style='{td_style}'>{Zx} in³</td>
            </tr>
            <tr>
                <td style='{td_style}'><b>Sx</b> (Módulo Elástico)</td> <td style='{td_style}'>{Sx} in³</td>
                <td style='{td_style}'><b>J</b> (Cte. Torsión)</td> <td style='{td_style}'>{J} in⁴</td>
            </tr>
            <tr>
                <td style='{td_style}'><b>rts</b></td> <td style='{td_style}'>{rts} in</td>
                <td style='{td_style}'><b>ho</b></td> <td style='{td_style}'>{ho} in</td>
            </tr>
        </table>
        <br>
        """
        report.append(table_html)

        # ==============================================================================
        # SECCION 2: CLASIFICACIÓN (PANDEO LOCAL)
        # ==============================================================================
        report.append(f"<h3 style='color:{self.C_INFO}; border-bottom: 2px solid {self.C_INFO}'>2. Clasificación de Sección (AISC B4.1)</h3>")
        
        # --- 2.1 Flexión (Alas) ---
        limit_p_f = 0.38 * sqrt_E_Fy
        limit_r_f = 1.0 * sqrt_E_Fy
        
        class_f = "Compacta"
        if lambda_f > limit_r_f: class_f = "Esbelta"
        elif lambda_f > limit_p_f: class_f = "No Compacta"
        
        col_f = self.C_OK if class_f == "Compacta" else self.C_WARN
        
        report.append(f"<b>2.1 Alas en Flexión (Caso 10):</b>")
        report.append(f"λ = bf/2tf = {lambda_f:.2f}")
        report.append(f"λp = 0.38√(E/Fy) = 0.38√({self.E:.0f}/{Fy:.0f}) = {limit_p_f:.2f}")
        report.append(f"λr = 1.0√(E/Fy) = {limit_r_f:.2f}")
        report.append(f"&rArr; Clasificación: <b style='color:{col_f}'>{class_f}</b>")
        
        # --- 2.2 Alma (Flexión) ---
        limit_p_w = 3.76 * sqrt_E_Fy
        limit_r_w = 5.70 * sqrt_E_Fy
        class_w = "Compacta"
        if lambda_w > limit_r_w: class_w = "Esbelta"
        elif lambda_w > limit_p_w: class_w = "No Compacta"
        
        col_w = self.C_OK if class_w == "Compacta" else self.C_WARN

        report.append(f"<br><b>2.2 Alma en Flexión (Caso 15):</b>")
        report.append(f"λ = h/tw = {lambda_w:.2f}")
        report.append(f"λp = 3.76√(E/Fy) = {limit_p_w:.2f}")
        report.append(f"λr = 5.70√(E/Fy) = {limit_r_w:.2f}")
        report.append(f"&rArr; Clasificación: <b style='color:{col_w}'>{class_w}</b>")
        report.append("<br>")

        # ==============================================================================
        # SECCION 3: COMPRESIÓN
        # ==============================================================================
        report.append(f"<h3 style='color:{self.C_INFO}; border-bottom: 2px solid {self.C_INFO}'>3. Diseño a Compresión (AISC Cap. E)</h3>")
        
        K = params['K']
        L_ft = params['L']
        L_in = L_ft * 12
        KL_r = (K * L_in) / ry
        
        report.append("<b>3.1 Esbeltez Global (Eje Y-Y Crítico)</b>")
        report.append(f"L = {L_ft} ft = {L_in:.1f} in")
        report.append(f"KL/r = ({K} * {L_in:.1f}) / {ry} = <b>{KL_r:.2f}</b>")
        
        Fe = (np.pi**2 * self.E) / (KL_r**2)
        report.append(f"<br><b>3.2 Tensión de Pandeo Elástico (Fe):</b>")
        report.append(f"Fe = π²E / (KL/r)² = π²*{self.E:.0f} / ({KL_r:.2f})²")
        report.append(f"Fe = <b>{Fe:.2f} ksi</b>")
        
        # Limite 4.71 sqrt(E/Fy)
        limit_KL_r = 4.71 * sqrt_E_Fy
        report.append(f"<br><b>3.3 Determinación de Fcr:</b>")
        report.append(f"Límite Transición = 4.71√(E/Fy) = {limit_KL_r:.2f}")
        
        Fcr = 0
        if KL_r <= limit_KL_r:
            term = Fy / Fe
            Fcr = (0.658**term) * Fy
            report.append(f"Como KL/r ({KL_r:.2f}) ≤ {limit_KL_r:.2f} &rarr; <b>Pandeo Inelástico (Ec. E3-2)</b>")
            report.append(f"Fcr = 0.658^(Fy/Fe) * Fy")
            report.append(f"Fcr = 0.658^({Fy}/{Fe:.2f}) * {Fy}")
        else:
            Fcr = 0.877 * Fe
            report.append(f"Como KL/r ({KL_r:.2f}) > {limit_KL_r:.2f} &rarr; <b>Pandeo Elástico (Ec. E3-3)</b>")
            report.append(f"Fcr = 0.877 * Fe")
            report.append(f"Fcr = 0.877 * {Fe:.2f}")
            
        report.append(f"Fcr = <b>{Fcr:.2f} ksi</b>")
        
        Pn = Fcr * Ag
        phi_c = 0.9
        phi_Pn = phi_c * Pn
        
        report.append(f"<br><b>3.4 Resistencia de Diseño (ϕc = 0.90):</b>")
        report.append(f"Pn = Fcr * Ag = {Fcr:.2f} * {Ag}")
        report.append(f"Pn = {Pn:.1f} kips")
        report.append(f"ϕPn = 0.9 * {Pn:.1f} = <b style='color:{self.C_INFO}; font-size:1.1em'>{phi_Pn:.1f} kips</b>")
        report.append("<br>")

        # ==============================================================================
        # SECCION 4: FLEXIÓN
        # ==============================================================================
        report.append(f"<h3 style='color:{self.C_INFO}; border-bottom: 2px solid {self.C_INFO}'>4. Diseño a Flexión (AISC Cap. F)</h3>")
        
        Lb_ft = params['Lb']
        Lb = Lb_ft * 12
        
        Lp = 1.76 * ry * sqrt_E_Fy
        
        # Calculo Lr
        c = 1.0
        rts_sq = rts**2
        try:
            term_lr_1 = (1.95 * rts) / (0.7 * Fy) * self.E
            term_lr_inner = (J * c) / (Sx * ho)
            term_lr_root = np.sqrt(1 + np.sqrt(1 + 6.76 * ((0.7 * Fy / self.E) * (Sx * ho) / (J * c))**2))
            Lr = term_lr_1 * term_lr_inner * term_lr_root
        except:
            Lr = 999999 # Fallback por si J=0
            
        report.append("<b>4.1 Longitudes de Arriostramiento:</b>")
        report.append(f"Lb (Usuario) = {Lb_ft:.2f} ft")
        report.append(f"Lp (Límite Plástico) = 1.76*ry*√(E/Fy) = {Lp/12:.2f} ft")
        report.append(f"Lr (Límite LTB Elástico) = {Lr/12:.2f} ft")
        
        Mp = Fy * Zx
        Mn = 0
        Cb = 1.0
        
        # Chequeo si aplica F2 o F3
        if class_f == "Compacta" and class_w == "Compacta":
            # --- CAPÍTULO F2 ---
            report.append(f"<br><b>4.2 Resistencia Nominal (Sección Compacta - Cap. F2):</b>")
            report.append(f"Mp = Fy * Zx = {Fy} * {Zx} = {Mp:.1f} kip-in")
            
            if Lb <= Lp:
                Mn = Mp
                report.append(f"Como Lb ≤ Lp &rarr; <b>Cedencia Plástica (Yielding)</b>")
                report.append("Mn = Mp")
                
            elif Lb <= Lr:
                report.append(f"Como Lp < Lb ≤ Lr &rarr; <b>LTB Inelástico (Ec. F2-2)</b>")
                factor = (Lb - Lp) / (Lr - Lp)
                Mn_calc = Cb * (Mp - (Mp - 0.7 * Fy * Sx) * factor)
                report.append(f"Mn = Cb * [Mp - (Mp - 0.7*Fy*Sx)*((Lb-Lp)/(Lr-Lp))]")
                report.append(f"Mn = {Cb} * [{Mp:.0f} - ({Mp:.0f} - 0.7*{Fy}*{Sx}) * ({factor:.3f})]")
                Mn = min(Mn_calc, Mp)
                if Mn_calc > Mp: report.append(f"Mn calc ({Mn_calc:.0f}) > Mp &rarr; Mn = Mp")

            else:
                report.append(f"Como Lb > Lr &rarr; <b>LTB Elástico (Ec. F2-3)</b>")
                Fcr_ltb = ((Cb * np.pi**2 * self.E) / ((Lb/rts)**2)) * np.sqrt(1 + 0.078 * (J * c)/(Sx * ho) * (Lb/rts)**2)
                Mn_calc = Fcr_ltb * Sx
                
                report.append(f"Fcr = (Cb*π²E / (Lb/rts)²) * √(1 + 0.078*(Jc/Sxho)*(Lb/rts)²)")
                report.append(f"Fcr = {Fcr_ltb:.2f} ksi")
                report.append(f"Mn = Fcr * Sx = {Fcr_ltb:.2f} * {Sx}")
                Mn = min(Mn_calc, Mp)
        
        else:
            # --- CAPÍTULO F3 (Alas no compactas/esbeltas) ---
            report.append(f"<br><b>4.2 Resistencia Nominal (Cap. F3 - Ala {class_f}):</b>")
            
            # Pandeo Local del Ala (FLB)
            Mn_flb = Mp
            if class_f == "No Compacta":
                report.append("Aplica Pandeo Local de Ala (No Compacta) - Ec. F3-1:")
                Mn_flb = Mp - (Mp - 0.7*Fy*Sx) * ((lambda_f - limit_p_f)/(limit_r_f - limit_p_f))
                report.append(f"Mn_flb = Mp - (Mp - 0.7FySx)((λ-λp)/(λr-λp))")
                report.append(f"Mn_flb = {Mn_flb:.1f} kip-in")
                
            elif class_f == "Esbelta":
                report.append("Aplica Pandeo Local de Ala (Esbelta) - Ec. F3-2:")
                k_c = 4 / np.sqrt(lambda_w) if lambda_w > 0 else 0.35
                k_c = max(0.35, min(0.76, k_c))
                Mn_flb = (0.9 * self.E * k_c * Sx) / (lambda_f**2)
                report.append(f"kc = {k_c:.3f}")
                report.append(f"Mn_flb = 0.9*E*kc*Sx / λ² = {Mn_flb:.1f} kip-in")
            
            # Simplificación: Tomamos el menor entre FLB y Mp (Ignorando LTB detallado F3 para este reporte)
            Mn = min(Mp, Mn_flb)
            report.append(f"Mn controlado = {Mn:.1f} kip-in")

        phi_b = 0.9
        phi_Mn = phi_b * Mn
        
        report.append(f"<br><b>4.3 Resistencia de Diseño (ϕb = 0.90):</b>")
        report.append(f"Mn = {Mn:.1f} kip-in = {Mn/12:.2f} kip-ft")
        report.append(f"ϕMn = 0.9 * {Mn/12:.2f} = <b style='color:{self.C_INFO}; font-size:1.1em'>{phi_Mn/12:.2f} kip-ft</b>")
        report.append("<br>")

        # ==============================================================================
        # SECCION 5: CORTANTE Y RESULTADOS
        # ==============================================================================
        report.append(f"<h3 style='color:{self.C_INFO}; border-bottom: 2px solid {self.C_INFO}'>5. Diseño a Cortante y Combinación</h3>")
        
        limit_shear = 2.24 * sqrt_E_Fy
        Cv = 1.0 if lambda_w <= limit_shear else 0.0 # Simplif.
        Aw = d * tw
        Vn = 0.6 * Fy * Aw * Cv
        phi_v = 1.0 # G2.1a
        phi_Vn = phi_v * Vn
        
        report.append(f"<b>5.1 Cortante (Alma):</b>")
        report.append(f"h/tw = {lambda_w:.2f} vs 2.24√(E/Fy) = {limit_shear:.2f}")
        report.append(f"Cv = {Cv} (AISC G2.1)")
        report.append(f"Aw = d*tw = {d}*{tw} = {Aw:.2f} in²")
        report.append(f"Vn = 0.6 * Fy * Aw * Cv = 0.6 * {Fy} * {Aw:.2f} * {Cv}")
        report.append(f"ϕVn = 1.0 * {Vn:.1f} = <b>{phi_Vn:.1f} kips</b>")
        
        # --- INTERACCION ---
        report.append(f"<br><b>5.2 Interacción Carga Axial + Flexión (H1):</b>")
        
        Pu = params['Pu']
        Mu_ft = params['Mu']
        Mu_in = Mu_ft * 12
        Vu = params['Vu']
        
        pr = Pu / phi_Pn if phi_Pn > 0 else 999
        mr = Mu_in / phi_Mn if phi_Mn > 0 else 999
        vr = Vu / phi_Vn if phi_Vn > 0 else 999
        
        # Chequeo Cortante
        status_shear = "OK" if vr <= 1.0 else "FALLA"
        col_shear = self.C_OK if vr <= 1.0 else self.C_FAIL
        report.append(f"Ratio Cortante Vu/ϕVn = {Vu}/{phi_Vn:.1f} = <b style='color:{col_shear}'>{vr:.3f} ({status_shear})</b>")
        
        # H1-1
        ratio = 0
        eq_label = ""
        calc_str = ""
        
        if pr >= 0.2:
            eq_label = "H1-1a"
            ratio = pr + (8/9) * mr
            calc_str = f"{pr:.3f} + (8/9)*({mr:.3f})"
            report.append(f"Como Pr/Pc = {pr:.3f} ≥ 0.2 &rarr; Usar Ec. {eq_label}")
        else:
            eq_label = "H1-1b"
            ratio = (pr/2) + mr
            calc_str = f"({pr:.3f}/2) + {mr:.3f}"
            report.append(f"Como Pr/Pc = {pr:.3f} < 0.2 &rarr; Usar Ec. {eq_label}")
            
        report.append(f"Ratio = {calc_str}")
        
        final_color = self.C_OK if ratio <= 1.0 else self.C_FAIL
        final_status = "CUMPLE" if ratio <= 1.0 else "NO CUMPLE"
        
        report.append(f"""
        <div style='background-color:#eee; padding:15px; border-left: 5px solid {final_color}; margin-top:10px'>
            <span style='font-size:14px; color:#555'>RESULTADO FINAL (D/C Ratio):</span><br>
            <span style='font-size:24px; font-weight:bold; color:{final_color}'>{ratio:.3f}</span>
            <span style='float:right; font-size:18px; font-weight:bold; color:{final_color}'>{final_status}</span>
        </div>
        """)

        return "\n".join(report), ratio