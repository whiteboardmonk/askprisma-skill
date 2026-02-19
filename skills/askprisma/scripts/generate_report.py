#!/usr/bin/env python3
"""
AskPrisma PDF Report Generator — Standalone CLI

Generates professional PDF reports from JSON structure files.
Supports three styles: summary (executive), comprehensive, and slides.

Usage:
    python generate_report.py --input report.json --output report.pdf --charts-dir ./askprisma-outputs/

Extracted from the AskPrisma multi-agent system for standalone use with Claude Code skills.
"""

import os
import sys
import json
import argparse
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas

try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None

logger = logging.getLogger(__name__)

# Color scheme — neutral professional grays
COLORS = {
    'primary': HexColor('#1F2937'),
    'secondary': HexColor('#4B5563'),
    'accent': HexColor('#6B7280'),
    'dark': HexColor('#111827'),
    'medium': HexColor('#6B7280'),
    'light': HexColor('#F3F4F6'),
    'background': HexColor('#FFFFFF'),
    'success': HexColor('#10B981'),
    'warning': HexColor('#9CA3AF'),
    'danger': HexColor('#EF4444'),
    'border': HexColor('#E5E7EB'),
}

# 16:9 slide dimensions
SLIDE_16_9 = (11 * inch, 6.1875 * inch)


class NumberedCanvas(canvas.Canvas):
    """Custom canvas for page numbers and headers."""

    def __init__(self, *args, **kwargs):
        self._report_title = kwargs.pop('report_title', 'Analysis Report')
        self._report_style = kwargs.pop('report_style', 'report')
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.page_num = 0

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_page_header()
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_page_header(self):
        self.page_num += 1
        if self._report_style == 'slides' and self.page_num == 1:
            return
        page_width, page_height = (
            SLIDE_16_9 if self._report_style == 'slides' else letter
        )
        self.setStrokeColor(COLORS['border'])
        self.setLineWidth(0.5)
        self.line(30, page_height - 40, page_width - 30, page_height - 40)
        self.line(30, 40, page_width - 30, 40)
        self.setFont("Helvetica", 9)
        self.setFillColor(COLORS['medium'])
        self.drawRightString(page_width - 30, 25, f"Page {self.page_num}")
        if self._report_style != 'slides':
            self.drawString(30, page_height - 35, self._report_title)


class PDFReportGenerator:
    """PDF report generator supporting summary, comprehensive, and slides styles."""

    def __init__(self, charts_dir: str = '.'):
        self.charts_dir = charts_dir
        self.styles = self._create_styles()

    # ── HTML sanitization ───────────────────────────────────────────

    def _sanitize_html(self, text: str) -> str:
        if not isinstance(text, str):
            return str(text)
        import re
        text = text.replace('<br>', '<br/>')
        text = text.replace('<BR>', '<br/>')
        text = text.replace('<br/><br/>', '</para><para>')
        text = text.replace('<hr>', '<hr/>')
        text = re.sub(
            r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)',
            '&amp;', text
        )
        valid_tags = ['b', 'i', 'u', 'strong', 'em', 'br/', 'hr/', 'para']
        placeholders = {}
        for i, tag in enumerate(valid_tags):
            ph_open = f"__PH_OPEN_{i}__"
            text = re.sub(f'<{tag}>', ph_open, text, flags=re.IGNORECASE)
            placeholders[ph_open] = f'<{tag}>'
            if not tag.endswith('/'):
                ph_close = f"__PH_CLOSE_{i}__"
                text = re.sub(f'</{tag}>', ph_close, text, flags=re.IGNORECASE)
                placeholders[ph_close] = f'</{tag}>'
        text = text.replace('<', '&lt;').replace('>', '&gt;')
        for ph, tag in placeholders.items():
            text = text.replace(ph, tag)
        text = text.replace('\x00', '')
        text = ''.join(c for c in text if ord(c) >= 32 or c in '\n\r\t')
        for tag in ['b', 'i', 'u', 'strong', 'em']:
            opens = len(re.findall(f'<{tag}>', text, re.IGNORECASE))
            closes = len(re.findall(f'</{tag}>', text, re.IGNORECASE))
            if opens > closes:
                text += f'</{tag}>' * (opens - closes)
        return text

    def _safe_paragraph(self, text: str, style: ParagraphStyle) -> Paragraph:
        if not text:
            return Paragraph("", style)
        try:
            return Paragraph(self._sanitize_html(text), style)
        except Exception:
            import re
            plain = re.sub(r'<[^>]+>', '', text)
            plain = plain.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            try:
                return Paragraph(plain, style)
            except Exception:
                return Paragraph("Error: Content could not be rendered", style)

    # ── Styles ──────────────────────────────────────────────────────

    def _create_styles(self) -> Dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()
        s = {}
        s['Title'] = ParagraphStyle(
            'CustomTitle', parent=base['Title'],
            fontSize=24, leading=32, textColor=COLORS['primary'],
            spaceAfter=30, alignment=TA_CENTER)
        s['Heading1'] = ParagraphStyle(
            'CustomH1', parent=base['Heading1'],
            fontSize=18, leading=24, textColor=COLORS['primary'],
            spaceAfter=12, spaceBefore=12)
        s['Heading2'] = ParagraphStyle(
            'CustomH2', parent=base['Heading2'],
            fontSize=14, leading=20, textColor=COLORS['dark'],
            spaceAfter=10, spaceBefore=10)
        s['Body'] = ParagraphStyle(
            'CustomBody', parent=base['BodyText'],
            fontSize=11, leading=16, textColor=COLORS['dark'],
            alignment=TA_JUSTIFY)
        s['Caption'] = ParagraphStyle(
            'Caption', parent=base['Normal'],
            fontSize=9, textColor=COLORS['medium'],
            alignment=TA_CENTER, spaceAfter=12)
        s['WhiteText'] = ParagraphStyle(
            'WhiteText', parent=base['Normal'],
            fontSize=11, textColor=COLORS['background'],
            alignment=TA_CENTER, fontName='Helvetica-Bold')
        s['Observation'] = ParagraphStyle(
            'Observation', parent=base['Normal'],
            fontSize=10, textColor=COLORS['dark'],
            leftIndent=20, rightIndent=20, spaceAfter=12,
            backColor=COLORS['light'], borderPadding=10)
        s['Bullet'] = ParagraphStyle(
            'BulletStyle', parent=base['Normal'],
            fontSize=11, leftIndent=20, spaceAfter=6)
        s['SlideTitle'] = ParagraphStyle(
            'SlideTitle', parent=base['Title'],
            fontSize=24, leading=28, textColor=COLORS['primary'],
            alignment=TA_CENTER, spaceAfter=10)
        s['SlideHeadline'] = ParagraphStyle(
            'SlideHeadline', parent=base['Title'],
            fontSize=28, leading=34, textColor=COLORS['primary'],
            alignment=TA_CENTER, spaceAfter=12)
        s['SlideBullet'] = ParagraphStyle(
            'SlideBullet', parent=base['Normal'],
            fontSize=14, leading=20, leftIndent=30,
            spaceAfter=12, textColor=COLORS['dark'])
        s['SlideTagline'] = ParagraphStyle(
            'SlideTagline', parent=base['Normal'],
            fontSize=18, leading=24, textColor=COLORS['secondary'],
            alignment=TA_CENTER, spaceAfter=30)
        s['MetricLabel'] = ParagraphStyle(
            'MetricLabel', parent=base['Normal'],
            fontSize=12, textColor=COLORS['secondary'],
            alignment=TA_CENTER, fontName='Helvetica')
        s['MetricValue'] = ParagraphStyle(
            'MetricValue', parent=base['Normal'],
            fontSize=24, leading=28, textColor=COLORS['primary'],
            alignment=TA_CENTER, fontName='Helvetica-Bold')
        return s

    # ── Chart resolution ────────────────────────────────────────────

    def _resolve_chart_path(self, filename: str) -> Optional[str]:
        """Resolve chart filename to full path using charts_dir."""
        if not filename:
            return None
        # Already absolute and exists
        if os.path.isabs(filename) and os.path.exists(filename):
            return filename
        # Try charts_dir
        path = os.path.join(self.charts_dir, os.path.basename(filename))
        if os.path.exists(path):
            return path
        # Try as-is
        if os.path.exists(filename):
            return filename
        return None

    # ── Chart + observation ─────────────────────────────────────────

    def _add_chart_with_observation(
        self, filename: str, observation: str,
        width: Optional[float] = None, is_slide: bool = False
    ) -> List:
        story = []
        chart_path = self._resolve_chart_path(filename)
        if chart_path and os.path.exists(chart_path):
            try:
                img = Image(chart_path)
                max_width = width or 4.5 * inch
                max_height = 3.5 * inch if is_slide else 4 * inch
                w_scale = max_width / img.drawWidth
                h_scale = max_height / img.drawHeight
                scale = min(w_scale, h_scale, 1.0)
                img.drawWidth *= scale
                img.drawHeight *= scale
                story.append(img)
                if observation:
                    story.append(Spacer(1, 0.1 * inch))
                    story.append(self._safe_paragraph(
                        observation, self.styles['Observation']))
            except Exception as e:
                logger.error(f"Error loading chart {filename}: {e}")
                story.append(Paragraph(
                    f"[Chart: {filename} - Error loading]",
                    self.styles['Caption']))
        else:
            story.append(Paragraph(
                f"[Chart: {filename} - Not found]",
                self.styles['Caption']))
        return story

    def _add_figure(self, figure: Dict[str, Any]) -> List:
        story = []
        story.extend(self._add_chart_with_observation(figure['filename'], ''))
        caption = f"<b>{figure['ref']}</b>: {figure['caption']}"
        story.append(Paragraph(caption, self.styles['Caption']))
        story.append(Spacer(1, 0.2 * inch))
        return story

    # ── Tables ──────────────────────────────────────────────────────

    def _create_metrics_table(self, metrics: List[Dict[str, str]]) -> Table:
        data = []
        for m in metrics:
            data.append([
                Paragraph(f"<b>{m['label']}</b>", self.styles['Body']),
                Paragraph(m['value'], self.styles['Body']),
                Paragraph(m.get('insight', ''), self.styles['Caption'])
            ])
        table = Table(data, colWidths=[2 * inch, 1.5 * inch, 3 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), COLORS['light']),
            ('TEXTCOLOR', (0, 0), (-1, -1), COLORS['dark']),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, COLORS['background']),
        ]))
        return table

    def _create_data_table(
        self, table_data: Dict[str, Any], compact: bool = False
    ) -> List:
        story = []
        if 'ref' in table_data:
            title = f"<b>{table_data['ref']}</b>: {table_data.get('title', '')}"
        else:
            title = table_data.get('title', 'Table')
        story.append(Paragraph(title, self.styles['Caption']))
        story.append(Spacer(1, 0.1 * inch))

        data = []
        headers = table_data['headers']
        data.append([
            Paragraph(f"{h}", self.styles['WhiteText']) for h in headers
        ])
        for row in table_data['rows']:
            data.append([Paragraph(str(c), self.styles['Body']) for c in row])

        num_cols = len(headers)
        total_width = 6.5 * inch
        col_widths = [total_width / num_cols] * num_cols
        table = Table(data, colWidths=col_widths)

        cmds = [
            ('BACKGROUND', (0, 0), (-1, 0), COLORS['dark']),
            ('TEXTCOLOR', (0, 0), (-1, 0), COLORS['background']),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11 if not compact else 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), COLORS['background']),
            ('TEXTCOLOR', (0, 1), (-1, -1), COLORS['dark']),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10 if not compact else 8),
            ('PADDING', (0, 0), (-1, -1), 6 if not compact else 4),
            ('LINEBELOW', (0, 0), (-1, 0), 1, COLORS['dark']),
            ('LINEBELOW', (0, 1), (-1, -2), 0.5, COLORS['border']),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]
        for i in range(1, len(data)):
            if i % 2 == 0:
                cmds.append(
                    ('BACKGROUND', (0, i), (-1, i), HexColor('#FAFAFA')))
        table.setStyle(TableStyle(cmds))
        story.append(table)

        if 'observation' in table_data:
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(
                table_data['observation'], self.styles['Observation']))
        return story

    # ── Content splitting ───────────────────────────────────────────

    def _split_content_by_references(self, content: str) -> List[Dict]:
        import re
        parts = []
        last_end = 0
        pattern = r'<<(Figure|Table|refer:Figure|refer:Table)\s+(\d+\.\d+)>>'
        for m in re.finditer(pattern, content):
            if m.start() > last_end:
                parts.append({'type': 'text', 'content': content[last_end:m.start()]})
            ref_type = 'figure_ref' if 'Figure' in m.group(1) else 'table_ref'
            ref_id = f"{m.group(1).replace('refer:', '')} {m.group(2)}"
            parts.append({'type': ref_type, 'ref': ref_id})
            last_end = m.end()
        if last_end < len(content):
            parts.append({'type': 'text', 'content': content[last_end:]})
        return parts

    # ── Trend color ─────────────────────────────────────────────────

    @staticmethod
    def _get_trend_color(trend: str) -> str:
        if trend == 'up':
            return str(COLORS['success'])
        elif trend == 'down':
            return str(COLORS['danger'])
        return str(COLORS['medium'])

    # ── Main generation ─────────────────────────────────────────────

    def generate(self, structure: Dict[str, Any], output_path: str) -> str:
        style = structure.get('style', 'comprehensive')
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        if style == 'slides':
            doc = SimpleDocTemplate(
                output_path, pagesize=SLIDE_16_9,
                rightMargin=36, leftMargin=36,
                topMargin=36, bottomMargin=36)
        else:
            doc = SimpleDocTemplate(
                output_path, pagesize=letter,
                rightMargin=72, leftMargin=72,
                topMargin=72, bottomMargin=72)

        if style == 'summary':
            story = self._build_summary(structure)
        elif style == 'comprehensive':
            story = self._build_report(structure)
        elif style == 'slides':
            story = self._build_slides(structure)
        else:
            raise ValueError(f"Unknown report style: {style}")

        title = structure.get('title', 'Report')
        doc.build(
            story,
            canvasmaker=lambda *args, **kw: NumberedCanvas(
                *args, report_title=title, report_style=style, **kw))

        return output_path

    # ── Summary style ───────────────────────────────────────────────

    def _build_summary(self, s: Dict) -> List:
        story = []
        story.append(Paragraph(s['title'], self.styles['Title']))
        story.append(Spacer(1, 0.3 * inch))
        if 'key_metrics' in s:
            story.append(self._create_metrics_table(s['key_metrics']))
            story.append(Spacer(1, 0.3 * inch))
        if 'executive_summary' in s:
            story.append(Paragraph("Executive Summary", self.styles['Heading1']))
            story.append(Paragraph(
                self._sanitize_html(s['executive_summary']), self.styles['Body']))
            story.append(Spacer(1, 0.2 * inch))
        if 'key_findings' in s:
            story.append(Paragraph("Key Findings", self.styles['Heading1']))
            for f in s['key_findings']:
                if isinstance(f, dict):
                    txt = f"• <b>{f['finding']}</b>"
                    if 'support' in f:
                        txt += f" - {f['support']}"
                    story.append(Paragraph(txt, self.styles['Bullet']))
                else:
                    story.append(Paragraph(f"• {f}", self.styles['Bullet']))
            story.append(Spacer(1, 0.2 * inch))
        if 'primary_chart' in s:
            c = s['primary_chart']
            if isinstance(c, dict):
                story.extend(self._add_chart_with_observation(
                    c['filename'], c.get('observation', ''), width=5 * inch))
            story.append(Spacer(1, 0.2 * inch))
        if 'tables' in s:
            for t in s['tables']:
                story.extend(self._create_data_table(t, compact=True))
                story.append(Spacer(1, 0.2 * inch))
        if 'recommendations' in s:
            story.append(Paragraph("Recommendations", self.styles['Heading1']))
            for r in s['recommendations']:
                story.append(Paragraph(f"• {r}", self.styles['Bullet']))
        return story

    # ── Comprehensive style ─────────────────────────────────────────

    def _build_report(self, s: Dict) -> List:
        story = []
        story.append(Spacer(1, 2 * inch))
        story.append(Paragraph(s['title'], self.styles['Title']))
        if 'subtitle' in s:
            sub_style = ParagraphStyle(
                'Sub', parent=self.styles['Heading2'], alignment=TA_CENTER)
            story.append(Paragraph(s['subtitle'], sub_style))
        story.append(Spacer(1, 1 * inch))
        story.append(Paragraph(
            f"Generated: {datetime.now().strftime('%B %d, %Y')}",
            self.styles['Caption']))
        story.append(PageBreak())
        if 'abstract' in s:
            story.append(Paragraph("Abstract", self.styles['Heading1']))
            story.append(Paragraph(
                self._sanitize_html(s['abstract']), self.styles['Body']))
            story.append(PageBreak())
        for section in s.get('sections', []):
            story.extend(self._build_section(section))
        return story

    def _build_section(self, section: Dict) -> List:
        story = []
        story.append(Paragraph(section['title'], self.styles['Heading1']))
        content = section.get('content', '')
        figures = {f['ref']: f for f in section.get('figures', [])}
        tables = {t['ref']: t for t in section.get('tables', [])}
        parts = self._split_content_by_references(content)
        for part in parts:
            if part['type'] == 'text':
                story.append(Paragraph(
                    self._sanitize_html(part['content']), self.styles['Body']))
            elif part['type'] == 'figure_ref' and part['ref'] in figures:
                story.extend(self._add_figure(figures[part['ref']]))
            elif part['type'] == 'table_ref' and part['ref'] in tables:
                story.extend(self._create_data_table(tables[part['ref']]))
        if 'bullet_list' in section:
            story.append(Spacer(1, 0.2 * inch))
            for b in section['bullet_list']:
                story.append(Paragraph(
                    f"• {self._sanitize_html(b)}", self.styles['Bullet']))
                story.append(Spacer(1, 0.1 * inch))
        for fig in section.get('figures', []):
            if fig.get('placement') == 'after_section':
                story.append(Spacer(1, 0.2 * inch))
                story.extend(self._add_figure(fig))
        for tbl in section.get('tables', []):
            if tbl.get('placement') == 'after_section':
                story.append(Spacer(1, 0.2 * inch))
                story.extend(self._create_data_table(tbl))
        for sub in section.get('subsections', []):
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(sub['title'], self.styles['Heading2']))
            story.append(Paragraph(
                self._sanitize_html(sub['content']), self.styles['Body']))
            for chart in sub.get('charts', []):
                if isinstance(chart, dict):
                    story.extend(self._add_chart_with_observation(
                        chart['filename'], chart.get('observation', '')))
                else:
                    story.extend(self._add_chart_with_observation(chart, ''))
        story.append(Spacer(1, 0.3 * inch))
        return story

    # ── Slides style ────────────────────────────────────────────────

    def _build_slides(self, s: Dict) -> List:
        story = []
        for i, slide in enumerate(s.get('slides', [])):
            if i > 0:
                story.append(PageBreak())
            t = slide.get('type', 'title_bullets')
            builder = {
                'title_slide': self._slide_title,
                'title_bullets': self._slide_bullets,
                'chart_observation': self._slide_chart,
                'chart_narrative': self._slide_chart_narrative,
                'metrics_cards': self._slide_metrics,
                'table_slide': self._slide_table,
                'agenda': self._slide_agenda,
                'insight': self._slide_insight,
                'comparison': self._slide_comparison,
                'recommendations': self._slide_recommendations,
            }.get(t, self._slide_bullets)
            story.extend(builder(slide))
        return story

    def _slide_title(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 1.5 * inch))
        story.append(Paragraph(slide['headline'], self.styles['SlideHeadline']))
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(slide['tagline'], self.styles['SlideTagline']))
        return story

    def _slide_bullets(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.2 * inch))
        for b in slide.get('bullets', []):
            story.append(Paragraph(
                f"• {self._sanitize_html(b)}", self.styles['SlideBullet']))
            story.append(Spacer(1, 0.15 * inch))
        return story

    def _slide_chart(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.1 * inch))
        c = slide['chart']
        story.extend(self._add_chart_with_observation(
            c['filename'], c['observation'], width=6.5 * inch, is_slide=True))
        return story

    def _slide_chart_narrative(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.2 * inch))
        c = slide['chart']
        story.extend(self._add_chart_with_observation(
            c['filename'], c['observation'], width=5 * inch))
        if 'narrative' in slide:
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(slide['narrative'], self.styles['Body']))
        return story

    def _slide_metrics(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(
            slide.get('title', 'Metrics'), self.styles['SlideTitle']))
        story.append(Spacer(1, 0.2 * inch))
        try:
            rows_data = []
            row = []
            cards = slide.get('cards', [])
            for i, card in enumerate(cards):
                cell = [
                    Paragraph(card.get('label', ''), self.styles['MetricLabel']),
                    Spacer(1, 0.05 * inch),
                    Paragraph(str(card.get('value', '')), self.styles['MetricValue'])
                ]
                change = card.get('change')
                trend = card.get('trend')
                if change is not None and trend is not None:
                    cell.append(Paragraph(
                        f"<font color='{self._get_trend_color(trend)}'>"
                        f"{change}</font>",
                        self.styles['Caption']))
                row.append(cell)
                if len(row) == 2 or i == len(cards) - 1:
                    rows_data.append(row)
                    row = []
            n = len(rows_data)
            heights = (
                [2.5 * inch] if n == 1
                else [1.8 * inch] * n if n == 2
                else None)
            table = Table(
                rows_data, colWidths=[4.5 * inch, 4.5 * inch],
                rowHeights=heights)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), COLORS['light']),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 30),
                ('GRID', (0, 0), (-1, -1), 2, COLORS['background']),
            ]))
            story.append(table)
        except Exception as e:
            logger.error(f"Error building metrics slide: {e}")
            story.append(Paragraph("Error displaying metrics", self.styles['Body']))
        return story

    def _slide_table(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.3 * inch))
        if 'table' in slide:
            story.extend(self._create_data_table(slide['table']))
        return story

    def _slide_agenda(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.4 * inch))
        for i, item in enumerate(slide['items'], 1):
            story.append(Paragraph(
                f"{i}. {item}", self.styles['SlideBullet']))
            story.append(Spacer(1, 0.15 * inch))
        return story

    def _slide_insight(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        if 'highlight' in slide:
            story.append(Spacer(1, 0.2 * inch))
            hl_style = ParagraphStyle(
                'HL', parent=self.styles['Body'],
                fontSize=14, textColor=COLORS['accent'],
                alignment=TA_CENTER)
            story.append(Paragraph(slide['highlight'], hl_style))
        story.append(Spacer(1, 0.3 * inch))
        if 'bullets' in slide and 'chart' in slide:
            bcell = []
            for b in slide['bullets']:
                bcell.append(Paragraph(
                    f"• {b}", self.styles['SlideBullet']))
                bcell.append(Spacer(1, 0.1 * inch))
            ccell = self._add_chart_with_observation(
                slide['chart']['filename'],
                slide['chart']['observation'], width=4 * inch)
            layout = Table(
                [[bcell, ccell]], colWidths=[5 * inch, 5.5 * inch])
            layout.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('PADDING', (0, 0), (-1, -1), 10)]))
            story.append(layout)
        return story

    def _slide_comparison(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.3 * inch))
        if 'chart' in slide:
            fn = slide['chart'] if isinstance(slide['chart'], str) else slide['chart'].get('filename', '')
            story.extend(self._add_chart_with_observation(
                fn, '', width=6 * inch))
        if 'insights' in slide:
            story.append(Spacer(1, 0.3 * inch))
            for ins in slide['insights']:
                story.append(Paragraph(
                    f"• {ins}", self.styles['SlideBullet']))
                story.append(Spacer(1, 0.1 * inch))
        return story

    def _slide_recommendations(self, slide: Dict) -> List:
        story = []
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(slide['title'], self.styles['SlideTitle']))
        story.append(Spacer(1, 0.4 * inch))
        for b in slide.get('bullets', []):
            story.append(Paragraph(
                f"• {self._sanitize_html(b)}", self.styles['SlideBullet']))
            story.append(Spacer(1, 0.15 * inch))
        return story


# ── CLI entry point ─────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='AskPrisma PDF Report Generator')
    parser.add_argument(
        '--input', required=True,
        help='Path to report JSON structure file')
    parser.add_argument(
        '--output', required=True,
        help='Path for output PDF file')
    parser.add_argument(
        '--charts-dir', default='.',
        help='Directory containing chart images (default: current dir)')
    args = parser.parse_args()

    # Load report structure
    with open(args.input, 'r') as f:
        structure = json.load(f)

    # Generate report
    generator = PDFReportGenerator(charts_dir=args.charts_dir)
    output = generator.generate(structure, args.output)
    print(f"Report generated: {output}")


if __name__ == '__main__':
    main()
