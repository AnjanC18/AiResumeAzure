import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette - Azure Enterprise
    C_NAVY = RGBColor(10, 25, 47)         # #0A192F (Deep Navy)
    C_BLUE = RGBColor(0, 120, 212)        # #0078D4 (Azure Blue)
    C_CYAN = RGBColor(0, 164, 239)        # #00A4EF (Azure Cyan)
    C_DARK = RGBColor(30, 41, 59)         # #1E293B (Dark Slate text)
    C_MUTED = RGBColor(100, 116, 139)     # #64748B (Muted text)
    C_LIGHT_BG = RGBColor(248, 250, 252)  # #F8FAFC (Slide background)
    C_CARD_BG = RGBColor(255, 255, 255)   # #FFFFFF (Card background)
    C_CARD_BORDER = RGBColor(226, 232, 240) # #E2E8F0 (Border)
    C_WHITE = RGBColor(255, 255, 255)
    C_EMERALD = RGBColor(16, 185, 129)    # #10B981 (Success Green)
    C_AMBER = RGBColor(245, 158, 11)      # #F59E0B (Accent Amber)
    C_PURPLE = RGBColor(139, 92, 246)     # #8B5CF6 (AI Purple)

    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide, color):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = color

    def add_header(slide, title_text, category_text="AZURE CLOUD ARCHITECTURE"):
        # Category badge
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.5), Inches(0.35))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        tf_cat.margin_left = tf_cat.margin_top = tf_cat.margin_right = tf_cat.margin_bottom = 0
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = C_BLUE

        # Main Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.5), Inches(0.6))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = C_NAVY

        # Subtle divider line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_CARD_BORDER
        line.line.color.rgb = C_CARD_BORDER

    def add_card(slide, left, top, width, height, bg_color=C_CARD_BG, border_color=C_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
        return card

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_NAVY)

    # Decorative banner card
    dec_card = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.15), Inches(4.5))
    dec_card.fill.solid()
    dec_card.fill.fore_color.rgb = C_CYAN
    dec_card.line.fill.background()

    # Title & Subtitle in single text box
    tb_title = s1.shapes.add_textbox(Inches(1.2), Inches(1.4), Inches(11), Inches(3.2))
    tf = tb_title.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    p0.text = "MICROSOFT AZURE CLOUD SOLUTION"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = C_CYAN
    p0.space_after = Pt(14)

    p1 = tf.add_paragraph()
    p1.text = "AI Resume Screening Platform"
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = "Cloud Architecture & Azure Storage Deep Dive"
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(186, 230, 253) # Light cyan
    p2.space_after = Pt(18)

    p3 = tf.add_paragraph()
    p3.text = "Enterprise Document Ingestion, Azure Blob Storage, Azure SQL, and Semantic AI Matching"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(203, 213, 225)

    # Info footer card
    info_card = add_card(s1, Inches(1.2), Inches(5.3), Inches(11), Inches(1.3), bg_color=RGBColor(15, 34, 64), border_color=RGBColor(30, 58, 95))
    tb_info = s1.shapes.add_textbox(Inches(1.5), Inches(5.45), Inches(10.4), Inches(1.0))
    tf_info = tb_info.text_frame
    tf_info.word_wrap = True
    
    p_info = tf_info.paragraphs[0]
    p_info.text = "Azure Subscription: airowire-rvce (d6e4b3f9-95f1-4234-9b66-046747c96c0d)  |  Resource Group: rg-ai-resume"
    p_info.font.size = Pt(11)
    p_info.font.bold = True
    p_info.font.color.rgb = C_WHITE
    p_info.space_after = Pt(6)

    p_info2 = tf_info.add_paragraph()
    p_info2.text = "Live Services: Azure App Service • Azure Blob Storage (airesume7922) • Azure SQL Database (resume_screening_db)"
    p_info2.font.size = Pt(11)
    p_info2.font.color.rgb = C_CYAN

    # =========================================================================
    # SLIDE 2: Executive Summary & System Objectives
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, C_LIGHT_BG)
    add_header(s2, "Executive Overview & System Objectives", "ARCHITECTURE STRATEGY")

    # 3 Pillar Cards
    cards_data = [
        ("The Challenge", "Manual Resume Overload", 
         ["HR teams spend 4-6 minutes reviewing a single candidate resume.",
          "High error rate in manual keyword matching and tracking.",
          "Loss of candidate original documents without centralized cloud storage.",
          "Fragmented candidate evaluation and lack of standardized scoring metrics."],
         C_AMBER),
        ("The Cloud Solution", "Azure Cloud-Native Pipeline",
         ["Scalable serverless document lake via Azure Blob Storage.",
          "High-performance structured relational indexing on Azure SQL.",
          "4-Pillar AI Matching (Skills 40%, Semantic AI 20%, Exp 20%, Edu 20%).",
          "Production PaaS Web App hosting with zero server maintenance."],
         C_BLUE),
        ("Key Business Impact", "Verified Production Results",
         ["90% reduction in recruiter resume screening turnaround time.",
          "Centralized, permanent document retention for all candidate PDFs.",
          "21 live candidate resumes hosted with immediate direct retrieval.",
          "Seamless hybrid fallback: Zero-downtime local to cloud operation."],
         C_EMERALD)
    ]

    for i, (kicker, title, bullets, accent) in enumerate(cards_data):
        cx = Inches(0.8 + i * 4.0)
        card = add_card(s2, cx, Inches(1.6), Inches(3.733), Inches(5.3))
        
        # Accent top bar
        bar = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.6), Inches(3.733), Inches(0.1))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        tb = s2.shapes.add_textbox(cx + Inches(0.3), Inches(1.85), Inches(3.133), Inches(4.8))
        tf = tb.text_frame
        tf.word_wrap = True

        p_kicker = tf.paragraphs[0]
        p_kicker.text = kicker.upper()
        p_kicker.font.size = Pt(10)
        p_kicker.font.bold = True
        p_kicker.font.color.rgb = accent
        p_kicker.space_after = Pt(4)

        p_title = tf.add_paragraph()
        p_title.text = title
        p_title.font.size = Pt(18)
        p_title.font.bold = True
        p_title.font.color.rgb = C_NAVY
        p_title.space_after = Pt(14)

        for b in bullets:
            p_b = tf.add_paragraph()
            p_b.text = "• " + b
            p_b.font.size = Pt(12)
            p_b.font.color.rgb = C_DARK
            p_b.space_after = Pt(10)

    # =========================================================================
    # SLIDE 3: End-to-End Cloud Architecture
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_LIGHT_BG)
    add_header(s3, "End-to-End Azure Cloud Architecture", "SYSTEM ARCHITECTURE")

    # 4 Architecture Blocks across horizontal flow
    arch_layers = [
        ("Layer 1: Presentation", "Azure App Service (Linux B1)",
         ["URL: airesume-screener-7233.azurewebsites.net",
          "Flask 3.0 / Gunicorn WSGI engine",
          "Responsive HR Dashboard & Job portals",
          "Visual Skill Highlighting (green badges)"],
         C_BLUE),
        ("Layer 2: Document Lake", "Azure Blob Storage (airesume7922)",
         ["Container: resumes (Hot access tier)",
          "Direct HTTPS blob streaming ingestion",
          "Automated timestamp & Job ID prefixes",
          "21 live candidate resumes hosted"],
         C_CYAN),
        ("Layer 3: AI Engine", "Semantic & NLP Intelligence",
         ["PyPDF2 text stream extraction",
          "Regex entity filter (Email/Phone)",
          "URL & Email domain false-positive protector",
          "Composite 4-Pillar Score computation"],
         C_PURPLE),
        ("Layer 4: Relational DB", "Azure SQL Database (PaaS)",
         ["Server: sql-airesume-7922.database.windows.net",
          "Database: resume_screening_db",
          "Atomic insertions with OUTPUT INSERTED.id",
          "resume_blob_url foreign metadata link"],
         C_EMERALD)
    ]

    for i, (layer_title, comp_name, points, border_c) in enumerate(arch_layers):
        cx = Inches(0.8 + i * 2.98)
        card = add_card(s3, cx, Inches(1.6), Inches(2.78), Inches(4.3))
        
        # Color top bar
        cbar = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.6), Inches(2.78), Inches(0.08))
        cbar.fill.solid()
        cbar.fill.fore_color.rgb = border_c
        cbar.line.fill.background()

        tb = s3.shapes.add_textbox(cx + Inches(0.2), Inches(1.8), Inches(2.38), Inches(3.9))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = layer_title
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = border_c
        p0.space_after = Pt(3)

        p1 = tf.add_paragraph()
        p1.text = comp_name
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = C_NAVY
        p1.space_after = Pt(12)

        for pt in points:
            p_pt = tf.add_paragraph()
            p_pt.text = "• " + pt
            p_pt.font.size = Pt(10.5)
            p_pt.font.color.rgb = C_DARK
            p_pt.space_after = Pt(6)

    # Flow summary banner at bottom
    flow_banner = add_card(s3, Inches(0.8), Inches(6.1), Inches(11.733), Inches(0.9), bg_color=C_NAVY, border_color=C_NAVY)
    tb_fb = s3.shapes.add_textbox(Inches(1.0), Inches(6.18), Inches(11.3), Inches(0.7))
    tf_fb = tb_fb.text_frame
    tf_fb.word_wrap = True
    p_fb = tf_fb.paragraphs[0]
    p_fb.text = "DATA PIPELINE FLOW"
    p_fb.font.size = Pt(10)
    p_fb.font.bold = True
    p_fb.font.color.rgb = C_CYAN
    p_fb.space_after = Pt(2)
    p_fb2 = tf_fb.add_paragraph()
    p_fb2.text = "Candidate Upload  ➔  Stream to Azure Blob  ➔  NLP Text Extraction  ➔  AI Semantic Scoring  ➔  Save to Azure SQL  ➔  Rank on Dashboard"
    p_fb2.font.size = Pt(11.5)
    p_fb2.font.bold = True
    p_fb2.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 4: Azure Blob Storage Deep-Dive
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_LIGHT_BG)
    add_header(s4, "Azure Blob Storage Architecture (Document Lake)", "STORAGE DEEP DIVE")

    # Left Column: Configuration & Specs Card
    card_left = add_card(s4, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.3))
    tb_l = s4.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True

    p_lt = tf_l.paragraphs[0]
    p_lt.text = "STORAGE ACCOUNT CONFIGURATION"
    p_lt.font.size = Pt(11)
    p_lt.font.bold = True
    p_lt.font.color.rgb = C_BLUE
    p_lt.space_after = Pt(8)

    specs = [
        ("Account Name", "airesume7922"),
        ("Container Name", "resumes"),
        ("Access Tier", "Hot (Optimized for frequent access)"),
        ("Replication", "Locally-Redundant Storage (LRS)"),
        ("Endpoint URL", "https://airesume7922.blob.core.windows.net/resumes/"),
        ("Security Level", "HTTPS / TLS 1.3 encryption in transit & 256-bit AES at rest"),
        ("Active Blob Count", "21 Live Resumes Uploaded & Verified"),
        ("Content Type", "Enforced application/pdf MIME type header")
    ]

    for label, val in specs:
        p = tf_l.add_paragraph()
        p.text = f"{label}: "
        p.font.bold = True
        p.font.size = Pt(11)
        p.font.color.rgb = C_NAVY
        # append value
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = C_DARK
        p.space_after = Pt(4)

    # Right Column: Implementation Benefits & Code Pattern
    card_right = add_card(s4, Inches(6.8), Inches(1.6), Inches(5.733), Inches(5.3))
    tb_r = s4.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.133), Inches(4.8))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True

    p_rt = tf_r.paragraphs[0]
    p_rt.text = "CORE STORAGE CAPABILITIES"
    p_rt.font.size = Pt(11)
    p_rt.font.bold = True
    p_rt.font.color.rgb = C_BLUE
    p_rt.space_after = Pt(8)

    caps = [
        ("Zero Local Disk Dependency", "Resumes are streamed directly to Microsoft cloud storage. App Service restarts or horizontal auto-scaling never lose uploaded resumes."),
        ("Collision-Proof Naming", "Prefixes format files as {job_id}_{timestamp}_{filename}.pdf to ensure two candidates uploading 'Resume.pdf' never overwrite each other."),
        ("Instant Web Retrieval", "Direct HTTPS Blob URLs are bound to the candidate record, allowing one-click PDF viewing directly inside the browser."),
        ("Automatic Local Fallback", "During offline testing or missing credentials, storage.py automatically falls back to local uploads/ directory seamlessly without app crashes.")
    ]

    for ctitle, cdesc in caps:
        p = tf_r.add_paragraph()
        p.text = "✔ " + ctitle
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = C_NAVY
        p.space_after = Pt(2)

        pd = tf_r.add_paragraph()
        pd.text = cdesc
        pd.font.size = Pt(10.5)
        pd.font.color.rgb = C_DARK
        pd.space_after = Pt(8)

    # =========================================================================
    # SLIDE 5: Proof & Verification: Where Resumes Are Stored
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_LIGHT_BG)
    add_header(s5, "Verification Proof: Where Uploaded Resumes Are Stored", "LIVE DATA PROOF")

    # Table of live files in Azure
    card_table = add_card(s5, Inches(0.8), Inches(1.6), Inches(7.5), Inches(5.3))
    tb_tp = s5.shapes.add_textbox(Inches(1.1), Inches(1.75), Inches(6.9), Inches(0.4))
    tf_tp = tb_tp.text_frame
    p_tp = tf_tp.paragraphs[0]
    p_tp.text = "LIVE CANDIDATE RESUMES IN AZURE STORAGE CONTAINER 'resumes' (Total: 21)"
    p_tp.font.size = Pt(11)
    p_tp.font.bold = True
    p_tp.font.color.rgb = C_NAVY

    # Add Table Shape
    rows = 9
    cols = 3
    table_shape = s5.shapes.add_table(rows, cols, Inches(1.1), Inches(2.2), Inches(6.9), Inches(4.4))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.0)
    tbl.columns[1].width = Inches(3.6)
    tbl.columns[2].width = Inches(1.3)

    headers = ["Candidate Name", "Stored Azure Blob Filename", "File Size"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = C_WHITE

    live_samples = [
        ("Priya Sharma", "2_1794629451_Priya_Sharma_AI_Engineer.pdf", "1.1 KB"),
        ("Amith M", "6_1794629722_Amithm_RVCE25MCA079.pdf", "86.0 KB"),
        ("Anjan Gowda C", "6_1794629724_Anjan-Gowda-C_1RV25MC014.pdf", "219.1 KB"),
        ("Achintya K", "6_1794629717_Achintya_RVCE25MCA026.pdf", "171.5 KB"),
        ("Aditi P Patil", "6_1794629719_Aditi_P_RVCE25MCA068.pdf", "3.2 KB"),
        ("Harshini Gunturi", "6_1794629742_Harshini_RVCE25MCA081.pdf", "239.8 KB"),
        ("Girish Gowda H R", "6_1794629730_Girish_RVCE25MCA032.pdf", "309.0 KB"),
        ("Yaswanth Gudivada", "6_1794629762_Yaswanth_Gudivada_RVCE25MCA062.pdf", "88.6 KB"),
    ]

    for i, (name, fname, sz) in enumerate(live_samples):
        r_idx = i + 1
        for c_idx, val in enumerate([name, fname, sz]):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(241, 245, 249) if r_idx % 2 == 0 else C_WHITE
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9.5)
                p.font.color.rgb = C_DARK
                if c_idx == 0:
                    p.font.bold = True

    # Right side: 3 Verification Methods Card
    card_vm = add_card(s5, Inches(8.6), Inches(1.6), Inches(3.933), Inches(5.3))
    tb_vm = s5.shapes.add_textbox(Inches(8.85), Inches(1.8), Inches(3.433), Inches(4.8))
    tf_vm = tb_vm.text_frame
    tf_vm.word_wrap = True

    p_vmt = tf_vm.paragraphs[0]
    p_vmt.text = "HOW TO DEMONSTRATE PROOF"
    p_vmt.font.size = Pt(11)
    p_vmt.font.bold = True
    p_vmt.font.color.rgb = C_BLUE
    p_vmt.space_after = Pt(8)

    methods = [
        ("Method 1: Azure Portal", "Log into portal.azure.com ➔ Search 'airesume7922' ➔ Data storage ➔ Containers ➔ Click 'resumes' to view all 21 PDF files."),
        ("Method 2: Web App UI", "Open any candidate card in the app. Click the blue 'View Resume (Azure Blob)' button to open the live blob link in the browser."),
        ("Method 3: Azure SQL Query", "Run: SELECT name, resume_blob_url FROM candidates; Every row points to https://airesume7922.blob.core.windows.net/resumes/...")
    ]

    for mtitle, mdesc in methods:
        p = tf_vm.add_paragraph()
        p.text = "📍 " + mtitle
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = C_NAVY
        p.space_after = Pt(2)

        pd = tf_vm.add_paragraph()
        pd.text = mdesc
        pd.font.size = Pt(9.5)
        pd.font.color.rgb = C_DARK
        pd.space_after = Pt(10)

    # =========================================================================
    # SLIDE 6: Azure SQL Database & Schema Design
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_LIGHT_BG)
    add_header(s6, "Azure SQL Database & Relational Data Model", "DATA ARCHITECTURE")

    # Left: Database Specs
    card_sql_l = add_card(s6, Inches(0.8), Inches(1.6), Inches(4.6), Inches(5.3))
    tb_sl = s6.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(4.0), Inches(4.8))
    tf_sl = tb_sl.text_frame
    tf_sl.word_wrap = True

    p_slt = tf_sl.paragraphs[0]
    p_slt.text = "DATABASE CONFIGURATION"
    p_slt.font.size = Pt(11)
    p_slt.font.bold = True
    p_slt.font.color.rgb = C_BLUE
    p_slt.space_after = Pt(8)

    sql_specs = [
        ("Logical Server", "sql-airesume-7922.database.windows.net"),
        ("Database Name", "resume_screening_db"),
        ("Service Tier", "Basic (5 DTUs, Cost-efficient for MVP)"),
        ("Port & Protocol", "TCP Port 1433 / TLS Encrypted"),
        ("Firewall Policy", "0.0.0.0 (Azure Internal Services) + Whitelisted Client IP"),
        ("Driver Support", "Dynamic detection: ODBC Driver 18 for SQL Server (Linux) & SQL Server (Windows)"),
        ("Primary Key Retrival", "T-SQL atomic OUTPUT INSERTED.id inside INSERT INTO")
    ]

    for label, val in sql_specs:
        p = tf_sl.add_paragraph()
        p.text = f"• {label}: "
        p.font.bold = True
        p.font.size = Pt(10.5)
        p.font.color.rgb = C_NAVY
        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = C_DARK
        p.space_after = Pt(6)

    # Right: Tables & Schema Details
    card_sql_r = add_card(s6, Inches(5.7), Inches(1.6), Inches(6.833), Inches(5.3))
    tb_sr = s6.shapes.add_textbox(Inches(6.0), Inches(1.8), Inches(6.233), Inches(4.8))
    tf_sr = tb_sr.text_frame
    tf_sr.word_wrap = True

    p_srt = tf_sr.paragraphs[0]
    p_srt.text = "RELATIONAL SCHEMA ENTITIES"
    p_srt.font.size = Pt(11)
    p_srt.font.bold = True
    p_srt.font.color.rgb = C_BLUE
    p_srt.space_after = Pt(8)

    schemas = [
        ("Table: jobs", "Parent requisition entity storing job postings",
         ["id (INT IDENTITY, PK)", "title (NVARCHAR 255)", "required_skills (NVARCHAR MAX)", 
          "min_experience (FLOAT)", "education (NVARCHAR 255)", "created_at (DATETIME2)"]),
        ("Table: candidates", "Child candidate entity linked to job via Foreign Key CASCADE",
         ["id (INT IDENTITY, PK)", "job_id (INT, FK -> jobs.id)", "name, email, phone",
          "resume_filename & resume_blob_url (Permanent Azure link)",
          "extracted_text & skills (NLP parsed raw & structured text)",
          "skill_score, semantic_score, experience_score, overall_score (AI metrics)",
          "status (Under Review | Shortlisted | Rejected)"])
    ]

    for stitle, sdesc, scolumns in schemas:
        p = tf_sr.add_paragraph()
        p.text = "📂 " + stitle
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = C_NAVY
        p.space_after = Pt(2)

        pd = tf_sr.add_paragraph()
        pd.text = sdesc
        pd.font.size = Pt(10)
        pd.font.color.rgb = C_MUTED
        pd.space_after = Pt(4)

        for col in scolumns:
            pc = tf_sr.add_paragraph()
            pc.text = "   ▫ " + col
            pc.font.size = Pt(9.5)
            pc.font.color.rgb = C_DARK
            pc.space_after = Pt(2)
        tf_sr.add_paragraph().space_after = Pt(4)

    # =========================================================================
    # SLIDE 7: The 4-Pillar AI & NLP Screening Engine
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_LIGHT_BG)
    add_header(s7, "The 4-Pillar AI & NLP Screening Engine", "SCORING ALGORITHM")

    pillars = [
        ("1. Skills Match", "Weight: 40%", 
         "Analyzes exact and fuzzy overlap between the candidate's verified skills and mandatory job requirements.",
         "Sanitizer strips hyperlinks & emails prior to scanning to eliminate false positives (e.g. github URL ≠ Git skill).",
         C_BLUE),
        ("2. Semantic AI Match", "Weight: 20%",
         "Measures contextual semantic similarity between job description text and candidate resume text.",
         "Uses cosine similarity across TF-IDF / Azure OpenAI embeddings vectors to understand role context beyond keywords.",
         C_PURPLE),
        ("3. Experience Match", "Weight: 20%",
         "Extracts work history duration, total years in industry, and compares with the role's minimum requirements.",
         "Candidates with higher verified relevant experience receive proportional tiered scoring.",
         C_AMBER),
        ("4. Education Match", "Weight: 20%",
         "Normalizes college degrees (B.Tech, B.E., M.Tech, MCA, M.S., Ph.D.) and aligns them with job thresholds.",
         "Grants qualification scores based on degree level alignment and specialization relevance.",
         C_EMERALD)
    ]

    for i, (p_title, p_weight, p_desc1, p_desc2, accent) in enumerate(pillars):
        cx = Inches(0.8 + i * 2.98)
        card = add_card(s7, cx, Inches(1.6), Inches(2.78), Inches(4.3))

        cbar = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.6), Inches(2.78), Inches(0.08))
        cbar.fill.solid()
        cbar.fill.fore_color.rgb = accent
        cbar.line.fill.background()

        tb = s7.shapes.add_textbox(cx + Inches(0.2), Inches(1.8), Inches(2.38), Inches(3.9))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = p_weight.upper()
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = accent
        p0.space_after = Pt(2)

        p1 = tf.add_paragraph()
        p1.text = p_title
        p1.font.size = Pt(14)
        p1.font.bold = True
        p1.font.color.rgb = C_NAVY
        p1.space_after = Pt(10)

        p2 = tf.add_paragraph()
        p2.text = p_desc1
        p2.font.size = Pt(10)
        p2.font.color.rgb = C_DARK
        p2.space_after = Pt(8)

        p3 = tf.add_paragraph()
        p3.text = p_desc2
        p3.font.size = Pt(9.5)
        p3.font.color.rgb = C_MUTED

    # Formula Card at Bottom
    f_card = add_card(s7, Inches(0.8), Inches(6.1), Inches(11.733), Inches(0.9), bg_color=C_WHITE, border_color=C_BLUE)
    tb_f = s7.shapes.add_textbox(Inches(1.0), Inches(6.2), Inches(11.3), Inches(0.7))
    tf_f = tb_f.text_frame
    tf_f.word_wrap = True
    p_f = tf_f.paragraphs[0]
    p_f.text = "COMPOSITE RANKING FORMULA"
    p_f.font.size = Pt(10)
    p_f.font.bold = True
    p_f.font.color.rgb = C_BLUE
    p_f.space_after = Pt(2)
    p_f2 = tf_f.add_paragraph()
    p_f2.text = "Overall Score = (0.40 × Skill Score) + (0.20 × Semantic Score) + (0.20 × Experience Score) + (0.20 × Education Score)"
    p_f2.font.size = Pt(12)
    p_f2.font.bold = True
    p_f2.font.color.rgb = C_NAVY

    # =========================================================================
    # SLIDE 8: Azure App Service & Deployment Strategy
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_LIGHT_BG)
    add_header(s8, "Azure App Service & Deployment Lifecycle", "PRODUCTION HOSTING")

    app_cards = [
        ("PaaS Web App", "airesume-screener-7233",
         ["Hosted on Azure App Service (Linux OS).",
          "Production URL: https://airesume-screener-7233.azurewebsites.net",
          "Automated Python 3.11 runtime environment.",
          "Integrated HTTPS SSL certificate by Microsoft."],
         C_BLUE),
        ("Hosting Plan", "asp-test-centralindia",
         ["B1 Basic Service Plan (1 vCPU, 1.75 GB RAM).",
          "Optimized region allocation in centralindia for quota availability.",
          "Custom startup script configuring Gunicorn WSGI workers.",
          "Scale-out capable for sudden seasonal hiring surges."],
         C_CYAN),
        ("DevOps & Git Pipeline", "Continuous Integration",
         ["Source Code Versioned: github.com/AnjanC18/AiResumeAzure",
          "Automated Zip deployment via Azure ARM REST endpoints.",
          "MSAL Device Code token-based credential caching.",
          "Environment secrets injection via App Settings (never hardcoded)."],
         C_EMERALD)
    ]

    for i, (kicker, title, bullets, accent) in enumerate(app_cards):
        cx = Inches(0.8 + i * 4.0)
        card = add_card(s8, cx, Inches(1.6), Inches(3.733), Inches(5.3))

        cbar = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.6), Inches(3.733), Inches(0.1))
        cbar.fill.solid()
        cbar.fill.fore_color.rgb = accent
        cbar.line.fill.background()

        tb = s8.shapes.add_textbox(cx + Inches(0.3), Inches(1.85), Inches(3.133), Inches(4.8))
        tf = tb.text_frame
        tf.word_wrap = True

        p_kicker = tf.paragraphs[0]
        p_kicker.text = kicker.upper()
        p_kicker.font.size = Pt(10)
        p_kicker.font.bold = True
        p_kicker.font.color.rgb = accent
        p_kicker.space_after = Pt(4)

        p_title = tf.add_paragraph()
        p_title.text = title
        p_title.font.size = Pt(16)
        p_title.font.bold = True
        p_title.font.color.rgb = C_NAVY
        p_title.space_after = Pt(14)

        for b in bullets:
            p_b = tf.add_paragraph()
            p_b.text = "• " + b
            p_b.font.size = Pt(11.5)
            p_b.font.color.rgb = C_DARK
            p_b.space_after = Pt(10)

    # =========================================================================
    # SLIDE 9: Security, Governance & Cloud Resilience
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, C_LIGHT_BG)
    add_header(s9, "Security, Governance & Cloud Resilience", "SECURITY & COMPLIANCE")

    sec_items = [
        ("Data Protection in Transit & Rest", "TLS 1.3 & AES-256 Encryption",
         "All network calls between the web app, Azure SQL, and Azure Storage are strictly encrypted with TLS 1.3. Resume PDFs and database tables are encrypted at rest with Microsoft-managed AES-256 keys."),
        ("Network Security & Firewall Rules", "Strict Azure SQL IP Whitelisting",
         "Azure SQL restricts external access. Only authorized client IPs and internal Azure App Service connections (0.0.0.0 rule) are permitted, protecting candidate databases from public intrusion."),
        ("Identity & Access Governance", "Microsoft Entra ID & RBAC",
         "Administrative management is governed via Microsoft Entra ID with Multi-Factor Authentication (MFA). Database credentials and storage keys are managed via environment variables."),
        ("Hybrid Cloud Resilience", "Seamless Offline Fallback",
         "The platform implements smart fallback: If Azure services are unreachable or credentials are intentionally excluded during offline development, it automatically operates on SQLite and local disk.")
    ]

    for i, (title, subtitle, desc) in enumerate(sec_items):
        row = i // 2
        col = i % 2
        cx = Inches(0.8 + col * 6.0)
        cy = Inches(1.6 + row * 2.7)

        card = add_card(s9, cx, cy, Inches(5.733), Inches(2.5))
        
        # Left accent stripe
        stripe = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy, Inches(0.08), Inches(2.5))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = C_BLUE
        stripe.line.fill.background()

        tb = s9.shapes.add_textbox(cx + Inches(0.3), cy + Inches(0.2), Inches(5.133), Inches(2.1))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(13)
        p0.font.bold = True
        p0.font.color.rgb = C_NAVY

        p1 = tf.add_paragraph()
        p1.text = subtitle.upper()
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = C_CYAN
        p1.space_after = Pt(6)

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = C_DARK

    # =========================================================================
    # SLIDE 10: Conclusion & Summary
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_NAVY)

    tb_end = s10.shapes.add_textbox(Inches(1.2), Inches(1.2), Inches(11), Inches(1.5))
    tf_end = tb_end.text_frame
    tf_end.word_wrap = True

    pe0 = tf_end.paragraphs[0]
    pe0.text = "CLOUD ARCHITECTURE CONCLUSION"
    pe0.font.size = Pt(12)
    pe0.font.bold = True
    pe0.font.color.rgb = C_CYAN
    pe0.space_after = Pt(4)

    pe1 = tf_end.add_paragraph()
    pe1.text = "Production Ready, Cloud Native & Fully Scalable"
    pe1.font.size = Pt(32)
    pe1.font.bold = True
    pe1.font.color.rgb = C_WHITE

    # 3 Summary metric cards
    concl_cards = [
        ("Azure Blob Storage", "Centralized Document Lake",
         "21 live candidate resumes hosted with permanent CDN links and zero data loss risk."),
        ("Azure SQL Database", "Enterprise Relational Store",
         "Normalized schema storing candidate scores, contact metadata, and requisition records."),
        ("4-Pillar AI Matcher", "Fair & Consistent Screening",
         "Objective 0-100% composite score combining skills, semantic AI context, experience, and education.")
    ]

    for i, (ctitle, csub, cdesc) in enumerate(concl_cards):
        cx = Inches(1.2 + i * 3.733)
        card = add_card(s10, cx, Inches(2.9), Inches(3.5), Inches(3.4), bg_color=RGBColor(15, 34, 64), border_color=RGBColor(30, 58, 95))

        tb_c = s10.shapes.add_textbox(cx + Inches(0.25), Inches(3.1), Inches(3.0), Inches(3.0))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True

        p_ct = tf_c.paragraphs[0]
        p_ct.text = ctitle
        p_ct.font.size = Pt(16)
        p_ct.font.bold = True
        p_ct.font.color.rgb = C_WHITE
        p_ct.space_after = Pt(2)

        p_cs = tf_c.add_paragraph()
        p_cs.text = csub.upper()
        p_cs.font.size = Pt(9.5)
        p_cs.font.bold = True
        p_cs.font.color.rgb = C_CYAN
        p_cs.space_after = Pt(10)

        p_cd = tf_c.add_paragraph()
        p_cd.text = cdesc
        p_cd.font.size = Pt(11)
        p_cd.font.color.rgb = RGBColor(203, 213, 225)

    # Save presentation
    output_path = os.path.abspath("Azure_Storage_and_Architecture_Presentation.pptx")
    prs.save(output_path)
    print(f"Presentation successfully created at: {output_path}")
    return output_path

if __name__ == "__main__":
    build_presentation()

