from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter
import markdown2
import os

md_path = 'D:/virtual-office/marketing/ebook_ai_realestate.md'
pdf_path = 'D:/virtual-office/marketing/ebook_ai_realestate.pdf'

if not os.path.exists(md_path):
    print(f'Error: Markdown file not found at {md_path}')
else:
    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Convert markdown to HTML (using markdown2 for better compatibility)
        # ReportLab's HTML parser is very basic, so we'll convert markdown to HTML first
        html_content = markdown2.markdown(md_content)
        
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Basic parsing of HTML to ReportLab elements
        # This is a rudimentary conversion. For complex HTML/CSS, a dedicated library might be needed.
        lines = html_content.split('\n')
        current_paragraph = []

        for line in lines:
            stripped_line = line.strip()
            if not stripped_line: # Handle empty lines as paragraph breaks
                if current_paragraph:
                    story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    current_paragraph = []
                continue

            if stripped_line.startswith('<h1'):
                if current_paragraph: # Close previous paragraph if any
                    story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    current_paragraph = []
                title = stripped_line.replace('<h1>', '').replace('</h1>', '')
                story.append(Paragraph(title, styles['h1']))
                story.append(Spacer(1, 0.2 * inch))
            elif stripped_line.startswith('<h2'):
                if current_paragraph:
                    story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    current_paragraph = []
                title = stripped_line.replace('<h2>', '').replace('</h2>', '')
                story.append(Paragraph(title, styles['h2']))
                story.append(Spacer(1, 0.2 * inch))
            elif stripped_line.startswith('<h3'):
                if current_paragraph:
                    story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    current_paragraph = []
                title = stripped_line.replace('<h3>', '').replace('</h3>', '')
                story.append(Paragraph(title, styles['h3']))
                story.append(Spacer(1, 0.2 * inch))
            elif stripped_line.startswith('<ul>') or stripped_line.startswith('<ol>'):
                if current_paragraph:
                    story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    current_paragraph = []
                # Basic list item parsing
                list_items = [item.replace('<li>', '').replace('</li>', '').strip() for item in stripped_line.split('<li>') if '<li>' in item]
                for item in list_items:
                    if item: 
                        # For bullet points, manually add a bullet and indent
                        story.append(Paragraph(f'  • {item}', styles['Normal']))
                story.append(Spacer(1, 0.1 * inch))
            elif stripped_line.startswith('<p>'):
                # Append to current paragraph or start a new one
                current_paragraph.append(line.replace('<p>', '').replace('</p>', '').strip())
            else:
                # Assume it's part of the current paragraph
                current_paragraph.append(line.strip())
        
        # Add any remaining paragraph
        if current_paragraph:
            story.append(Paragraph(' '.join(current_paragraph), styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))

        doc.build(story)
        print(f'Ebook converted to PDF: {pdf_path}')

    except Exception as e:
        print(f'An error occurred: {e}')
