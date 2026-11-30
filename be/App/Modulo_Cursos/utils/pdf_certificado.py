import io

import qrcode
from fpdf import FPDF

from App.Modulo_Cursos.config.config import settings
from App.Modulo_Cursos.models.certificado_model import Certificado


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

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    # Certificado de una sola página con todas las posiciones fijas hasta el
    # borde inferior: sin esto, fpdf2 mete una segunda página en blanco en
    # cuanto el contenido se acerca al margen inferior por defecto (~2cm).
    pdf.set_auto_page_break(auto=False)
    ancho, alto = pdf.w, pdf.h

    # Marco exterior
    pdf.set_draw_color(27, 58, 107)  # azul TITAN
    pdf.set_line_width(1.5)
    pdf.rect(8, 8, ancho - 16, alto - 16)

    # Encabezado
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(192, 22, 28)  # rojo TITAN
    pdf.set_xy(0, 16)
    pdf.cell(ancho, 10, "TITAN-ES SEGURIDAD EN ALTURAS", align="C")

    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(27, 58, 107)
    pdf.set_xy(0, 27)
    pdf.cell(ancho, 8, "CERTIFICACIÓN DE CAPACITACIÓN Y ENTRENAMIENTO", align="C")

    # Texto regulatorio
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(70, 70, 70)
    pdf.set_xy(40, 37)
    pdf.multi_cell(
        ancho - 80, 4,
        "En cumplimiento a la Resolución 4272 de Diciembre 27 del 2021 y las facultades conferidas en la "
        "Resolución 1178 de 2017, autorizado por el Ministerio de Trabajo, y la certificación NTC 6072:2014.",
        align="C",
    )

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(0, 50)
    pdf.cell(ancho, 7, "CERTIFICA QUE:", align="C")

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_xy(0, 61)
    pdf.cell(ancho, 10, nombre_completo, align="C")

    if numero_documento:
        pdf.set_font("Helvetica", "", 11)
        pdf.set_xy(0, 71)
        pdf.cell(ancho, 6, f"C.C. {numero_documento}", align="C")

    pdf.set_font("Helvetica", "", 12)
    pdf.set_xy(0, 83)
    pdf.cell(ancho, 7, "Ha cumplido y aprobado satisfactoriamente el curso de:", align="C")

    pdf.set_font("Helvetica", "B", 13)
    texto_curso = nombre_curso.upper()
    if intensidad:
        texto_curso += f" CON UNA INTENSIDAD DE {intensidad} HORAS"
    pdf.set_xy(40, 91)
    pdf.multi_cell(ancho - 80, 6, texto_curso, align="C")

    if empresa_nombre:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(50, 50, 50)
        pdf.set_xy(0, 106)
        pdf.cell(ancho, 5, f"EMPRESA Y/O CONTRATISTA: {empresa_nombre}", align="C")
        if empresa_nit:
            pdf.set_xy(0, 111)
            pdf.cell(ancho, 5, f"NIT: {empresa_nit}", align="C")

    # Firmas
    y_firma = 148
    ancho_firma = 75

    pdf.set_draw_color(100, 100, 100)
    pdf.set_line_width(0.3)

    x_izq = 40
    pdf.line(x_izq, y_firma, x_izq + ancho_firma, y_firma)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(x_izq, y_firma + 1)
    pdf.cell(ancho_firma, 5, "JUVER BAUTISTA GUEVARA", align="C")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_xy(x_izq, y_firma + 5.5)
    pdf.cell(ancho_firma, 4, "Representante Legal", align="C")
    pdf.set_xy(x_izq, y_firma + 9.5)
    pdf.cell(ancho_firma, 4, "TITAN-ES SEGURIDAD EN ALTURAS", align="C")

    x_der = ancho - 40 - ancho_firma
    pdf.line(x_der, y_firma, x_der + ancho_firma, y_firma)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_xy(x_der, y_firma + 1)
    pdf.cell(ancho_firma, 5, (instructor_nombre or "Instructor").upper(), align="C")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_xy(x_der, y_firma + 5.5)
    pdf.cell(ancho_firma, 4, "Instructor Trabajo en Alturas", align="C")

    # Pie: código, fechas y QR de verificación
    fecha_emision = certificado.fecha_emision.strftime("%d/%m/%Y") if certificado.fecha_emision else "-"
    fecha_vencimiento = certificado.fecha_vencimiento.strftime("%d/%m/%Y") if certificado.fecha_vencimiento else "-"

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(0, 168)
    pdf.cell(
        ancho, 5,
        f"Código: {codigo}    |    Fecha de emisión: {fecha_emision}    |    Vigente hasta: {fecha_vencimiento}",
        align="C",
    )

    tamano_qr = 20
    x_qr = ancho - 16 - tamano_qr
    y_qr = alto - 16 - tamano_qr
    pdf.image(_generar_qr_buffer(url_verificacion), x=x_qr, y=y_qr, w=tamano_qr, h=tamano_qr)

    # Línea de verificación en su propia fila, a la izquierda y por debajo del
    # QR, para que nunca se cruce ni con el código/fechas ni con el QR.
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(90, 90, 90)
    pdf.set_xy(16, alto - 13)
    pdf.cell(
        150, 4,
        "Verifica este certificado escaneando el código QR.",
        align="L",
    )

    salida = pdf.output()
    return bytes(salida)
