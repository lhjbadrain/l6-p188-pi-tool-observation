from pathlib import Path
import re
from html import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'output' / 'pdf'
OUT.mkdir(parents=True, exist_ok=True)
FONT = 'ReportChinese'
pdfmetrics.registerFont(TTFont(FONT, 'C:/Windows/Fonts/simsun.ttc', subfontIndex=0))
NAVY = colors.HexColor('#183A57')
GRAY = colors.HexColor('#526170')
styles = {
    'body': ParagraphStyle('body', fontName=FONT, fontSize=10.5, leading=16, wordWrap='CJK', spaceAfter=8),
    'h1': ParagraphStyle('h1', fontName=FONT, fontSize=21, leading=28, textColor=NAVY, spaceAfter=15),
    'h2': ParagraphStyle('h2', fontName=FONT, fontSize=15, leading=21, textColor=NAVY, spaceBefore=7, spaceAfter=11),
    'h3': ParagraphStyle('h3', fontName=FONT, fontSize=11.5, leading=18, textColor=NAVY, spaceBefore=8, spaceAfter=7),
    'cell': ParagraphStyle('cell', fontName=FONT, fontSize=9.2, leading=13.5, wordWrap='CJK'),
}
links = {
    'S1': 'https://github.com/openclaw/openclaw/blob/e31bbf056de321127988ec5c1a36ff1b59297de0/packages/agent-core/src/tool-call-outcome.ts',
    'S2': 'https://github.com/deepseek-ai/deepseek-harness/blob/4b399c39a6d1479cd84ca591b4d7c88e24d38a96/packages/core/tools/src/pipeline.ts',
    'S3': 'https://github.com/catyans/claude-code-source-analysis/blob/80caeac20d00885688cda5b953310da579ac37cb/03%20%E5%B7%A5%E5%85%B7%E7%B3%BB%E7%BB%9F.md',
    'S4': 'https://arxiv.org/html/2604.14228v1#S16',
    'S5': 'https://code.claude.com/docs/en/hooks#posttoolusefailure',
}

class CallGraph(Flowable):
    def __init__(self):
        super().__init__()
        self.width, self.height = 499, 225

    def draw(self):
        canvas = self.canv
        def node(x, y, width, label, second=''):
            canvas.setFillColor(colors.HexColor('#F0F4F7'))
            canvas.setStrokeColor(colors.HexColor('#9EB3C5'))
            canvas.roundRect(x, y, width, 31, 3, fill=1, stroke=1)
            canvas.setFillColor(NAVY)
            canvas.setFont(FONT, 9)
            canvas.drawCentredString(x+width/2, y+(18 if second else 12), label)
            if second:
                canvas.setFont(FONT, 8.3)
                canvas.drawCentredString(x+width/2, y+6, second)
        def arrow(x1, y1, x2, y2):
            import math
            canvas.setStrokeColor(GRAY)
            canvas.line(x1, y1, x2, y2)
            angle = math.atan2(y2-y1, x2-x1)
            for offset in [-.45, .45]:
                canvas.line(x2, y2, x2-5*math.cos(angle+offset), y2-5*math.sin(angle+offset))
        node(60, 188, 379, 'tests/harness.ts → agentLoop → runAgentLoop', 'loop:47 / 111')
        node(85, 144, 329, 'runLoop / streamAssistantResponse', 'loop:172，取得模型工具请求')
        node(110, 101, 279, 'prepareToolCall', 'loop:708，工具查找与参数校验')
        node(7, 55, 222, 'immediate：执行前拒绝', '不进入工具 execute')
        node(270, 55, 222, 'executePreparedToolCall', 'loop:824，工具结果或执行异常')
        node(50, 8, 399, 'tool_execution_end → toolResult → 下一轮输入', 'loop:922 / 933，保留原 toolCallId')
        arrow(249,188,249,175); arrow(249,144,249,132)
        arrow(200,101,118,86); arrow(300,101,381,86)
        arrow(118,55,195,39); arrow(381,55,305,39)

def inline(text):
    text = escape(text)
    for label, url in links.items():
        text = text.replace(f'[{label}]', f'<link href="{url}" color="#146393">[{label}]</link>')
    return text

def content(block):
    lines = block.strip().splitlines()
    result = []
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if line == '[CALL_GRAPH]':
            result.extend([CallGraph(), Spacer(1, 7)])
            index += 1
            continue
        if line.startswith('|'):
            rows = []
            while index < len(lines) and lines[index].strip().startswith('|'):
                raw = lines[index].strip()
                if not re.fullmatch(r'[| :\-]+', raw):
                    rows.append([Paragraph(inline(cell.strip()), styles['cell']) for cell in raw.strip('|').split('|')])
                index += 1
            count = len(rows[0])
            widths = {2: [120, 379], 3: [136, 167, 196], 4: [157, 104, 119, 119], 5: [183, 79, 79, 79, 79]}.get(count, [499 / count] * count)
            if count == 3 and rows[0][1].getPlainText() == '分数':
                widths = [132, 68, 299]
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E7EEF5')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F7F9')]),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
                ('LINEBELOW', (0, 0), (-1, 0), .6, colors.HexColor('#AFC3D5')),
            ]))
            result.extend([table, Spacer(1, 11)])
            continue
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            result.append(Paragraph(inline(line.lstrip('#').strip()), styles[f'h{min(level, 3)}']))
            index += 1
            continue
        paragraph = [line]
        index += 1
        while index < len(lines) and lines[index].strip() and not lines[index].strip().startswith(('#', '|')):
            paragraph.append(lines[index].strip())
            index += 1
        result.append(Paragraph(inline(' '.join(paragraph)), styles['body']))
    return result

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8.2)
    canvas.setFillColor(GRAY)
    canvas.drawString(48, 814, '大语言模型与应用实践  /  L6工程研读')
    canvas.setStrokeColor(colors.HexColor('#D5DEE6'))
    canvas.line(48, 803, 547, 803)
    canvas.drawString(48, 27, '固定版本 · 真实迹线 · 个人自评见末页')
    canvas.drawRightString(547, 27, f'{doc.page} / 8')
    canvas.restoreState()

text = (ROOT / 'report' / 'report.md').read_text(encoding='utf-8-sig')
blocks = text.split('<!-- pagebreak -->')
assert len(blocks) == 8
story = []
for index, block in enumerate(blocks):
    if index:
        story.append(PageBreak())
    story.extend(content(block))
target = OUT / '2601210357_李侯君_L6报告_提交版.pdf'
document = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=51, bottomMargin=46,
                            title='L6 智能体代码研读与观测改造', author='李侯君（2601210357）')
document.build(story, onFirstPage=footer, onLaterPages=footer)
reader = PdfReader(str(target))
texts = [page.extract_text() for page in reader.pages]
assert len(texts) == 8, f'Expected 8 pages, got {len(texts)}'
assert all(len(text.strip()) > 180 for text in texts), 'Unexpected sparse page'
assert '11/20' in texts[-1] and '78/100' in texts[-1]
summary = '\n'.join(f'page {index+1}: {len(text)} extracted characters' for index, text in enumerate(texts))
(ROOT / 'evidence' / 'report-validation.txt').write_text(summary + '\npages=8\n', encoding='utf-8')
print(summary)
print(target)
