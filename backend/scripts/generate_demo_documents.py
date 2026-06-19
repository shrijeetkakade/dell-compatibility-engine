import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def generate_pdf(filename, title, content):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    Story = []

    Story.append(Paragraph(title, styles["Heading1"]))
    Story.append(Spacer(1, 12))

    for line in content:
        if isinstance(line, list):
            # It's a table
            t = Table(line)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 12),
                ('BACKGROUND', (0,1), (-1,-1), colors.beige),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            Story.append(t)
        else:
            Story.append(Paragraph(line, styles["Normal"]))
        Story.append(Spacer(1, 12))

    doc.build(Story)

if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(__file__), "demo_docs"), exist_ok=True)
    
    docs = [
        {
            "file": "Latitude_BIOS_Compatibility.pdf",
            "title": "Dell Latitude 7440/5540 BIOS Compatibility Guide",
            "content": [
                "This document outlines the compatibility requirements for the latest BIOS releases for Latitude 7440 and 5540 systems.",
                "CRITICAL: BIOS version 1.18.0 has a known issue with Windows 11 24H2 where TPM attestation fails during Secure Boot.",
                "It is highly recommended to upgrade to BIOS 1.20.0 before deploying Windows 11 24H2.",
                "Dependency Requirement: Intel Management Engine (ME) firmware must be updated to version 16.50.0 prior to flashing BIOS 1.20.0.",
                [["Device", "BIOS Version", "Status"], ["Latitude 7440", "1.18.0", "Conflict w/ 24H2"], ["Latitude 7440", "1.20.0", "Supported"]]
            ]
        },
        {
            "file": "Windows11_Upgrade_Matrix.pdf",
            "title": "Windows 11 24H2 Enterprise Upgrade Matrix",
            "content": [
                "Upgrading to Windows 11 24H2 requires several driver and firmware prerequisites.",
                "Ensure Intel Iris Xe graphics driver is updated to version 31.0 to prevent display flickering post-upgrade.",
                "CrowdStrike Falcon Sensor versions below 7.20 may experience kernel panics with the new Virtualization Based Security features in 24H2.",
                [["Component", "Minimum Required Version", "Impact"], ["Intel ME", "16.50.0", "Security Feature Bypass"], ["CrowdStrike", "7.20", "BSOD"]]
            ]
        }
    ]

    for d in docs:
        filepath = os.path.join(os.path.dirname(__file__), "demo_docs", d["file"])
        print(f"Generating {filepath}...")
        generate_pdf(filepath, d["title"], d["content"])
    print("Demo documents generated!")
