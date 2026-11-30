import io
from pathlib import Path

import qrcode
from fpdf import FPDF

from App.Modulo_Cursos.config.config import settings
from App.Modulo_Cursos.models.certificado_model import Certificado

_ASSETS_DIR = Path(__file__).parent / "assets"
_FONDO = str(_ASSETS_DIR / "certificado_fondo.jpg")
_FIRMA_REPRESENTANTE_LEGAL = str(_ASSETS_DIR / "firma_representante_legal.png")

# Tamaño real de la plantilla de la empresa (720x540pt), para que el fondo no
# se deforme al incrustarlo.
_ANCHO_MM = 254.0
_ALTO_MM = 190.5


def _generar_qr_buffer(url: str) -> io.BytesIO:
    imagen = qrcode.make(url)
    buffer = io.BytesIO()
    imagen.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def generar_pdf_certificado(
    certificado: Certificado,
    empresa_nombre: str | None = None,
    empresa_nit: str | None = None,
    instructor_nombre: str | None = None,
) -> bytes:
    nombre_completo = " ".join(
        parte for parte in [certificado.usuario.nombre, certificado.usuario.apellido] if parte
    ) if certificado.usuario else ""
    numero_documento = certificado.usuario.numero_identificacion if certificado.usuario else None
    nombre_curso = certificado.curso.nombre_curso if certificado.curso else ""
    intensidad = certificado.curso.intensidad_horaria if certificado.curso else None
    codigo = certificado.codigo or str(certificado.id_certificado)
    url_verificacion = f"{settings.FRONTEND_URL}/certificados/verificar/{codigo}"

    pdf = FPDF(unit="mm", format=(_ANCHO_MM, _ALTO_MM))
    pdf.add_page()
    # Certificado de una sola página con todas las posiciones fijas hasta el
    # borde inferior: sin esto, fpdf2 mete una segunda página en blanco en
    # cuanto el contenido se acerca al margen inferior por defecto (~2cm).
    pdf.set_auto_page_break(auto=False)
    ancho, alto = pdf.w, pdf.h

    # Plantilla real de la empresa (logo, marco, marca de agua y texto
    # regulatorio ya incluidos en la imagen), recortada de un certificado
    # físico ya emitido y con el nombre/firma originales borrados.
    pdf.image(_FONDO, x=0, y=0, w=ancho, h=alto)

    pdf.set_text_color(20, 20, 20)

    # El título "CERTIFICACIÓN DE CAPACITACIÓN Y ENTRENAMIENTO" y el texto
    # regulatorio ya vienen dibujados en el fondo (_FONDO): son iguales en
    # todos los certificados, así que no se repiten aquí.

    pdf.set_font("Times", "", 12)
    pdf.set_xy(0, 58)
    pdf.cell(ancho, 7, "CERTIFICA QUE:", align="C")

    pdf.set_font("Times", "B", 17)
    pdf.set_xy(0, 67)
    pdf.cell(ancho, 9, nombre_completo, align="C")

    if numero_documento:
        pdf.set_font("Times", "", 11)
        pdf.set_xy(0, 76)
        pdf.cell(ancho, 6, f"C.C. {numero_documento}", align="C")

    pdf.set_font("Times", "", 11)
    pdf.set_xy(0, 87)
    pdf.cell(ancho, 6, "Ha cumplido y aprobado satisfactoriamente el curso de:", align="C")

    pdf.set_font("Times", "B", 12)
    texto_curso = nombre_curso.upper()
    if intensidad:
        texto_curso += f" CON UNA INTENSIDAD DE {intensidad} HORAS"
    pdf.set_xy(35, 94)
    pdf.multi_cell(ancho - 70, 6, texto_curso, align="C")

    if empresa_nombre:
        pdf.set_font("Times", "B", 9)
        pdf.set_xy(0, 109)
        pdf.cell(ancho, 5, f"EMPRESA Y/O CONTRATISTA: {empresa_nombre}", align="C")
        if empresa_nit:
            pdf.set_xy(0, 113.5)
            pdf.cell(ancho, 5, f"NIT: {empresa_nit}", align="C")

    # Firmas: la del representante legal es real (siempre la misma persona
    # en todos los certificados); la del instructor varía según el curso, así
    # que no hay una imagen fija que ponerle y se deja solo el renglón.
    y_linea = 146
    ancho_firma = 65

    pdf.set_draw_color(120, 120, 120)
    pdf.set_line_width(0.3)

    x_izq = 25
    pdf.image(_FIRMA_REPRESENTANTE_LEGAL, x=x_izq + 7, y=y_linea - 15, w=ancho_firma - 14)
    pdf.line(x_izq, y_linea, x_izq + ancho_firma, y_linea)
    pdf.set_font("Times", "B", 9)
    pdf.set_xy(x_izq, y_linea + 1)
    pdf.cell(ancho_firma, 5, "JUVER BAUTISTA GUEVARA", align="C")
    pdf.set_font("Times", "", 8)
    pdf.set_xy(x_izq, y_linea + 5.5)
    pdf.cell(ancho_firma, 4, "Representante Legal", align="C")
    pdf.set_xy(x_izq, y_linea + 9.5)
    pdf.cell(ancho_firma, 4, "TITAN-ES SEGURIDAD EN ALTURAS", align="C")

    x_der = ancho - 25 - ancho_firma
    pdf.line(x_der, y_linea, x_der + ancho_firma, y_linea)
    pdf.set_font("Times", "B", 9)
    pdf.set_xy(x_der, y_linea + 1)
    pdf.cell(ancho_firma, 5, (instructor_nombre or "Instructor").upper(), align="C")
    pdf.set_font("Times", "", 8)
    pdf.set_xy(x_der, y_linea + 5.5)
    pdf.cell(ancho_firma, 4, "Instructor Trabajo en Alturas", align="C")

    # Pie: fechas, código y QR de verificación
    fecha_emision = certificado.fecha_emision.strftime("%d/%m/%Y") if certificado.fecha_emision else "-"
    fecha_vencimiento = certificado.fecha_vencimiento.strftime("%d/%m/%Y") if certificado.fecha_vencimiento else "-"

    # El QR ocupa la esquina inferior derecha (x=210-230, y=158-178); el
    # texto del pie se mantiene a la izquierda de esa zona para no cruzarse
    # con él.
    ancho_texto_pie = 185

    pdf.set_font("Times", "", 9)
    pdf.set_xy(20, 160)
    pdf.cell(
        ancho_texto_pie, 5,
        f"Fecha de emisión: {fecha_emision}    |    Vigente hasta: {fecha_vencimiento}",
        align="L",
    )

    pdf.set_xy(20, 167)
    pdf.cell(ancho_texto_pie, 5, f"Código de verificación: {codigo}", align="L")

    tamano_qr = 20
    x_qr = 210
    y_qr = 158
    pdf.image(_generar_qr_buffer(url_verificacion), x=x_qr, y=y_qr, w=tamano_qr, h=tamano_qr)

    pdf.set_font("Times", "", 7)
    pdf.set_text_color(90, 90, 90)
    pdf.set_xy(20, 174)
    pdf.cell(150, 4, "Verifica este certificado escaneando el código QR.", align="L")

    salida = pdf.output()
    return bytes(salida)
