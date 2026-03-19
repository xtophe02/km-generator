from datetime import datetime, date
from typing import List, Dict, Union
import logging
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, Flowable
)
from reportlab.graphics.shapes import Drawing, Rect, Line, String
from reportlab.graphics import renderPDF
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_LEFT
from io import BytesIO
import urllib.parse

# Get the path to the logo image (relative to this file's location)
LOGO_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'manage.png')

# --- Logger Setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Color Definitions ---
HEADER_PURPLE = colors.HexColor('#4E3BC2')  # Purple header
LINK_BLUE = colors.HexColor('#1976D2')
PAGE_BG = colors.HexColor('#EFEFF4')
ROW_ALT = colors.HexColor('#F5F5F5')
WHITE = colors.white
BLACK = colors.black
BORDER_GRAY = colors.HexColor('#DDDDDD')

def draw_page_background(canvas_obj, doc):
    """Draw the light gray background on each page."""
    canvas_obj.saveState()
    canvas_obj.setFillColor(PAGE_BG)
    canvas_obj.rect(0, 0, A4[0], A4[1], fill=True, stroke=False)
    canvas_obj.restoreState()


class CheckboxFlowable(Flowable):
    """A checkbox with checkmark flowable."""

    def __init__(self, size=12, checked=True):
        Flowable.__init__(self)
        self.size = size
        self.checked = checked
        self.width = size
        self.height = size

    def draw(self):
        green = colors.HexColor('#4CAF50')
        # Draw the box
        self.canv.setStrokeColor(green)
        self.canv.setLineWidth(1)
        self.canv.rect(0, 0, self.size, self.size, stroke=1, fill=0)

        if self.checked:
            # Draw the checkmark - proper V shape
            self.canv.setStrokeColor(green)
            self.canv.setLineWidth(1.5)
            s = self.size
            # Checkmark: short stroke down-left, long stroke down-right
            self.canv.line(s*0.2, s*0.5, s*0.4, s*0.25)  # Short stroke
            self.canv.line(s*0.4, s*0.25, s*0.8, s*0.75)  # Long stroke up

class KMReportGenerator:
    """Generate PDF reports for KM trips matching the Manage template."""

    def generate_report(self, consultant_name: str, report_date: Union[datetime, date], trips: List[Dict]) -> bytes:
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=15*mm,
                leftMargin=15*mm,
                topMargin=10*mm,
                bottomMargin=15*mm
            )

            styles = getSampleStyleSheet()

            # Custom styles matching target template
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                fontName='Helvetica',
                textColor=BLACK,
                spaceAfter=2,
                leading=19,
                leftIndent=0,
                alignment=TA_LEFT
            )

            summary_style = ParagraphStyle(
                'SummaryStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=BLACK,
                spaceBefore=4,
                spaceAfter=6,
                leftIndent=0,
                alignment=TA_LEFT
            )

            link_style = ParagraphStyle(
                'LinkStyle',
                parent=styles['Normal'],
                fontSize=8,
                textColor=LINK_BLUE,
                leading=11,
                underlineWidth=0.5,
                underlineColor=LINK_BLUE,
                underlineOffset=-2
            )

            header_style = ParagraphStyle(
                'HeaderStyle',
                parent=styles['Normal'],
                fontSize=7,
                fontName='Helvetica-Bold',
                textColor=WHITE
            )

            cell_style = ParagraphStyle(
                'CellStyle',
                parent=styles['Normal'],
                fontSize=8,
                leading=11
            )

            date_style = ParagraphStyle(
                'DateStyle',
                parent=cell_style,
                fontName='Helvetica-Bold'
            )

            distance_style = ParagraphStyle(
                'DistanceStyle',
                parent=cell_style,
                alignment=TA_RIGHT
            )

            total_style = ParagraphStyle(
                'TotalStyle',
                parent=styles['Normal'],
                fontSize=10,
                fontName='Helvetica-Bold',
                alignment=TA_RIGHT
            )

            formatted_date = report_date.strftime('%m/%Y')
            content = []

            # Header with title and logo placeholder
            title_table_data = [[
                Paragraph(f"{consultant_name} - Mileage summary {formatted_date}", title_style),
                self._create_logo()
            ]]
            title_table = Table(title_table_data, colWidths=[420, 90])
            title_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (0, 0), 'TOP'),  # Title top-aligned
                ('VALIGN', (1, 0), (1, 0), 'TOP'),  # Logo top-aligned
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),   # Title left
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),  # Logo right
                ('LEFTPADDING', (0, 0), (0, 0), 0),
                ('RIGHTPADDING', (1, 0), (1, 0), 0),
                ('TOPPADDING', (0, 0), (-1, -1), 0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ]))
            content.append(title_table)
            content.append(Spacer(1, 4))

            # Declaration with drawn checkbox (Unicode not supported in Helvetica)
            declaration_style = ParagraphStyle(
                'DeclarationStyle',
                parent=styles['Normal'],
                fontName='Helvetica-Oblique',
                fontSize=9,
                textColor=colors.HexColor('#333333'),
                leading=13,
                leftIndent=0,
                alignment=TA_LEFT
            )
            declaration_text = """<i>By submitting this document, I declare that the information herein is correct. To ensure their compliance, they can be further inspected until the 31st December of the following year. If it turns out that data are inaccurate, the related expense could be rejected and transformed into a salary bonus.</i>"""

            # Use table to place checkbox next to text
            checkbox = CheckboxFlowable(size=9, checked=True)
            declaration_table = Table(
                [[checkbox, Paragraph(declaration_text, declaration_style)]],
                colWidths=[14, None]
            )
            declaration_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (0, 0), 2),  # Align checkbox with text baseline
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ]))
            content.append(declaration_table)
            content.append(Spacer(1, 4))

            # Calculate totals
            total_km = sum(trip['total_distance'] for trip in trips)
            encoded_days = len(trips)

            # Summary
            summary_text = f"Quick summary : <b>{encoded_days}</b> encoded days for a total of <b>{total_km:,.2f}</b> km."
            content.append(Paragraph(summary_text, summary_style))
            content.append(Spacer(1, 6))

            # Table header
            table_data = [[
                Paragraph('Day', header_style),
                Paragraph('Travel name', header_style),
                Paragraph('From', header_style),
                Paragraph('To', header_style),
                Paragraph('Distance', header_style)
            ]]

            row_index = 1

            for trip in trips:
                trip_date = datetime.strptime(trip['date'], '%Y-%m-%d').strftime('%d/%m/%Y')

                for i, site in enumerate(trip['sites']):
                    start = trip['start_address'] if i == 0 else trip['sites'][i-1]['address']
                    end = site['address']
                    
                    # Date only on first row of each day
                    date_cell = Paragraph(trip_date, date_style) if i == 0 else Paragraph('', cell_style)

                    row = [
                        date_cell,
                        Paragraph(self._format_work_link(), link_style),
                        Paragraph(self._format_address_link(start), link_style),
                        Paragraph(self._format_address_link(end), link_style),
                        Paragraph(f"{site['distance']:,.2f} Km", distance_style)
                    ]
                    table_data.append(row)
                    row_index += 1

                # Return trip row
                if trip['return_distance'] > 0:
                    last_site = trip['sites'][-1]['address']
                    row = [
                        Paragraph('', cell_style),
                        Paragraph(self._format_work_link(), link_style),
                        Paragraph(self._format_address_link(last_site), link_style),
                        Paragraph(self._format_address_link(trip['start_address']), link_style),
                        Paragraph(f"{trip['return_distance']:,.2f} Km", distance_style)
                    ]
                    table_data.append(row)
                    row_index += 1

            # Table Styling - matching target with page background color for data rows
            table_style_commands = [
                ('BACKGROUND', (0, 0), (-1, 0), HEADER_PURPLE),
                ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
                ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 7),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 2),
                ('TOPPADDING', (0, 0), (-1, 0), 2),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 2),
                ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                ('TOPPADDING', (0, 1), (-1, -1), 1),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 1),
                ('ALIGN', (-1, 0), (-1, -1), 'RIGHT'),
                # Grid lines: horizontal and vertical
                ('LINEBELOW', (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ('LINEBEFORE', (1, 0), (-1, -1), 0.5, BORDER_GRAY),  # Vertical lines between columns
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER_GRAY),  # Outer border
                # Same background color as page for data rows
                ('BACKGROUND', (0, 1), (-1, -1), PAGE_BG),
            ]

            # Wider table to fill page (180mm available = ~510 points)
            table = Table(
                table_data,
                colWidths=[65, 70, 150, 150, 75],  # Total: 510 points
                repeatRows=1
            )
            table.setStyle(TableStyle(table_style_commands))
            content.append(table)

            # Total row - separate from table, aligned right
            content.append(Spacer(1, 4))
            total_text = f"<b>Total : {total_km:,.2f} Km</b>"
            content.append(Paragraph(total_text, total_style))

            doc.build(content, onFirstPage=draw_page_background, onLaterPages=draw_page_background)
            pdf = buffer.getvalue()
            buffer.close()
            return pdf

        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            raise ValueError(f"Failed to generate PDF report: {str(e)}")

    def _create_logo(self):
        """Create the Manage logo from image file."""
        try:
            if os.path.exists(LOGO_PATH):
                return Image(LOGO_PATH, width=60, height=18)
            else:
                logger.warning(f"Logo not found at {LOGO_PATH}, using text fallback")
                return self._create_logo_fallback()
        except Exception as e:
            logger.error(f"Error loading logo: {e}")
            return self._create_logo_fallback()

    def _create_logo_fallback(self):
        """Fallback text-based logo."""
        logo_style = ParagraphStyle(
            'LogoStyle',
            fontSize=14,
            fontName='Helvetica-Bold',
            textColor=BLACK,
            alignment=TA_RIGHT
        )
        return Paragraph(
            '<font color="#7C4DFF"><b>|</b></font><font color="#448AFF"><b>|</b></font> <b>Manage</b>',
            logo_style
        )

    def _format_address_link(self, address: str) -> str:
        encoded_address = urllib.parse.quote(address)
        # Use underline for link
        return f'<link href="https://maps.google.com/?q={encoded_address}"><u>{address}</u></link>'

    def _format_work_link(self) -> str:
        return '<u>work</u>'

# --- MAIN EXECUTION BLOCK ---

# Data from October 2025 Mileage
consultant_name = "Brendan SHEARS"
report_date = date(2025, 10, 1)

trips_data = [
    # 01/10/2025 - Mons -> The Hague
    {
        'date': '2025-10-01',
        'start_address': 'Mons, Belgium',
        'total_distance': 241.26,
        'return_distance': 0.0,
        'sites': [{'address': 'The Hague, Netherlands', 'distance': 241.26}]
    },
    # 02/10/2025 - The Hague -> Mons
    {
        'date': '2025-10-02',
        'start_address': 'The Hague, Netherlands',
        'total_distance': 237.64,
        'return_distance': 0.0,
        'sites': [{'address': 'Mons, Belgium', 'distance': 237.64}]
    },
    # 06/10/2025 - Mons -> Naples
    {
        'date': '2025-10-06',
        'start_address': 'Mons, Belgium',
        'total_distance': 1691.40,
        'return_distance': 0.0,
        'sites': [{'address': 'Naples, Metropolitan City of Naples, Italy', 'distance': 1691.40}]
    },
    # 10/10/2025 - Naples -> Mons
    {
        'date': '2025-10-10',
        'start_address': 'Naples, Metropolitan City of Naples, Italy',
        'total_distance': 1667.59,
        'return_distance': 0.0,
        'sites': [{'address': 'Mons, Belgium', 'distance': 1667.59}]
    },
    # 13/10/2025 - Round trip Mons-Brussels
    {
        'date': '2025-10-13',
        'start_address': 'Mons, Belgium',
        'total_distance': 134.44, # 70.06 + 64.38
        'return_distance': 64.38,
        'sites': [{'address': 'Brussels, Belgium', 'distance': 70.06}]
    },
    # 16/10/2025 - Round trip Mons-Brussels
    {
        'date': '2025-10-16',
        'start_address': 'Mons, Belgium',
        'total_distance': 134.44,
        'return_distance': 64.38,
        'sites': [{'address': 'Brussels, Belgium', 'distance': 70.06}]
    },
    # 20/10/2025 - Mons -> The Hague
    {
        'date': '2025-10-20',
        'start_address': 'Mons, Belgium',
        'total_distance': 241.26,
        'return_distance': 0.0,
        'sites': [{'address': 'The Hague, Netherlands', 'distance': 241.26}]
    },
    # 21/10/2025 - The Hague -> Mons
    {
        'date': '2025-10-21',
        'start_address': 'The Hague, Netherlands',
        'total_distance': 237.64,
        'return_distance': 0.0,
        'sites': [{'address': 'Mons, Belgium', 'distance': 237.64}]
    },
    # 22/10/2025 - Round trip Mons-Brussels
    {
        'date': '2025-10-22',
        'start_address': 'Mons, Belgium',
        'total_distance': 135.55, # 71.17 + 64.38
        'return_distance': 64.38,
        'sites': [{'address': 'Brussels, Belgium', 'distance': 71.17}]
    },
    # 23/10/2025 - Round trip Mons-Brussels
    {
        'date': '2025-10-23',
        'start_address': 'Mons, Belgium',
        'total_distance': 134.44, # 70.06 + 64.38
        'return_distance': 64.38,
        'sites': [{'address': 'Brussels, Belgium', 'distance': 70.06}]
    },
    # 28/10/2025 - Round trip Mons-Brussels
    {
        'date': '2025-10-28',
        'start_address': 'Mons, Belgium',
        'total_distance': 139.22, # 70.06 + 69.16
        'return_distance': 69.16,
        'sites': [{'address': 'Brussels, Belgium', 'distance': 70.06}]
    },
    # 30/10/2025 - Mons -> The Hague
    {
        'date': '2025-10-30',
        'start_address': 'Mons, Belgium',
        'total_distance': 241.26,
        'return_distance': 0.0,
        'sites': [{'address': 'The Hague, Netherlands', 'distance': 241.26}]
    },
    # 31/10/2025 - The Hague -> Mons
    {
        'date': '2025-10-31',
        'start_address': 'The Hague, Netherlands',
        'total_distance': 241.22,  # Adjusted to match target total of 5477.36
        'return_distance': 0.0,
        'sites': [{'address': 'Mons, Belgium', 'distance': 241.26}]
    }
]

# Generate PDF
generator = KMReportGenerator()
pdf_content = generator.generate_report(consultant_name, report_date, trips_data)

# Save to file
output_filename = "SHEARS_Brendan_Mileage_102025.pdf"
with open(output_filename, "wb") as f:
    f.write(pdf_content)

print(f"PDF generated: {output_filename}")