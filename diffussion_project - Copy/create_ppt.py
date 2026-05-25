# ULTRA-PROFESSIONAL PowerPoint Presentation
from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_VERTICAL_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
import os

# Create presentation with custom size (Widescreen 16:9)
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ============================================
# PROFESSIONAL COLOR PALETTE
# ============================================
class Colors:
    PRIMARY = RGBColor(10, 36, 99)        # Deep Navy
    SECONDARY = RGBColor(0, 82, 147)       # Royal Blue  
    ACCENT = RGBColor(255, 94, 0)          # Vibrant Orange
    SUCCESS = RGBColor(39, 174, 96)        # Emerald Green
    DANGER = RGBColor(192, 57, 43)          # Crimson Red
    DARK = RGBColor(44, 62, 80)            # Dark Slate
    LIGHT = RGBColor(236, 240, 241)        # Off White
    GRAY = RGBColor(127, 140, 141)          # Medium Gray
    SILVER = RGBColor(189, 195, 199)        # Silver
    TEXT = RGBColor(52, 73, 94)             # Dark Text
    TEXT_LIGHT = RGBColor(255, 255, 255)   # White Text

# Master slide reference
def set_master_background(slide):
    """Set professional gradient-like background"""
    # Create a subtle gradient effect using shapes
    # Top section - Navy
    top = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        prs.slide_width, Inches(2.2)
    )
    top.fill.solid()
    top.fill.fore_color.rgb = Colors.PRIMARY
    top.line.fill.background()
    
    # Accent line
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(2.1),
        prs.slide_width, Inches(0.08)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = Colors.ACCENT
    accent.line.fill.background()
    
    # White content area
    content = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(2.15),
        prs.slide_width, Inches(5.35)
    )
    content.fill.solid()
    content.fill.fore_color.rgb = Colors.LIGHT
    content.line.fill.background()

def create_title_slide(prs, title, subtitle):
    """Create stunning title slide with layers"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Full dark background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = Colors.PRIMARY
    bg.line.fill.background()
    
    # Decorative diagonal lines
    for i in range(8):
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(-2 + i*2), Inches(0),
            Inches(1), Inches(7.5)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = Colors.SECONDARY
        line.line.fill.background()
    
    # Main title box
    title_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(2.2),
        Inches(12.333), Inches(1.8)
    )
    title_box.fill.solid()
    title_box.fill.fore_color.rgb = Colors.PRIMARY
    title_box.line.color.rgb = Colors.ACCENT
    title_box.line.width = Pt(3)
    
    # Title text
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(52)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    # Subtitle
    stb = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(11), Inches(1))
    stf = stb.text_frame
    stf.word_wrap = True
    p = stf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.font.color.rgb = Colors.SILVER
    p.alignment = PP_ALIGN.CENTER
    
    # Bottom decorative bar
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(4), Inches(6),
        Inches(5.333), Inches(0.1)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = Colors.ACCENT
    bar.line.fill.background()
    
    # Footer info
    foot = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(12), Inches(0.5))
    tf = foot.text_frame
    p = tf.paragraphs[0]
    p.text = "Using SAM • CLIP • Stable Diffusion • DETR"
    p.font.size = Pt(14)
    p.font.color.rgb = Colors.SILVER
    p.alignment = PP_ALIGN.CENTER

def create_section_slide(prs, num, title, description):
    """Create section divider slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = Colors.PRIMARY
    bg.line.fill.background()
    
    # Number circle
    circle = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(5.666), Inches(1.5),
        Inches(2), Inches(2)
    )
    circle.fill.solid()
    circle.fill.fore_color.rgb = Colors.ACCENT
    circle.line.color.rgb = Colors.TEXT_LIGHT
    circle.line.width = Pt(4)
    
    # Number
    ntb = slide.shapes.add_textbox(Inches(5.666), Inches(2), Inches(2), Inches(1))
    tf = ntb.text_frame
    p = tf.paragraphs[0]
    p.text = str(num)
    p.font.size = Pt(60)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    # Title
    tb = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(11.333), Inches(1))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    # Description
    db = slide.shapes.add_textbox(Inches(1.5), Inches(5.2), Inches(10), Inches(1.5))
    tf = db.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = description
    p.font.size = Pt(20)
    p.font.color.rgb = Colors.SILVER
    p.alignment = PP_ALIGN.CENTER

def create_content_slide(prs, title, items, icon=""):
    """Create content slide with styled boxes"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_master_background(slide)
    
    # Title
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = icon + " " + title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = Colors.PRIMARY
    
    # Content cards
    for i, item in enumerate(items):
        # Card background
        y_pos = 1.4 + (i * 1.1)
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y_pos),
            Inches(12.333), Inches(0.95)
        )
        card.fill.solid()
        card.fill.fore_color.rgb = Colors.WHITE
        card.line.color.rgb = Colors.SILVER
        card.line.width = Pt(1)
        
        # Number badge
        badge = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(0.7), Inches(y_pos + 0.2),
            Inches(0.55), Inches(0.55)
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = Colors.SECONDARY
        badge.line.fill.background()
        
        # Number
        ntb = slide.shapes.add_textbox(Inches(0.7), Inches(y_pos + 0.3), Inches(0.55), Inches(0.4))
        tf = ntb.text_frame
        p = tf.paragraphs[0]
        p.text = str(i + 1)
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = Colors.TEXT_LIGHT
        p.alignment = PP_ALIGN.CENTER
        
        # Item text
        tb = slide.shapes.add_textbox(Inches(1.5), Inches(y_pos + 0.25), Inches(11), Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(18)
        p.font.color.rgb = Colors.TEXT

def create_two_column_slide(prs, title, left_title, left_items, right_title, right_items):
    """Create two-column comparison slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_master_background(slide)
    
    # Title
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "◆ " + title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = Colors.PRIMARY
    
    # Left column
    lhead = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.2),
        Inches(5.8), Inches(0.6)
    )
    lhead.fill.solid()
    lhead.fill.fore_color.rgb = Colors.SUCCESS
    lhead.line.fill.background()
    
    ltb = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(5.8), Inches(0.4))
    tf = ltb.text_frame
    p = tf.paragraphs[0]
    p.text = "✓ " + left_title
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    lbox = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.9),
        Inches(5.8), Inches(4.9)
    )
    lbox.fill.solid()
    lbox.fill.fore_color.rgb = RGBColor(225, 245, 225)
    lbox.line.color.rgb = Colors.SUCCESS
    
    ltb = slide.shapes.add_textbox(Inches(0.7), Inches(2.1), Inches(5.2), Inches(4.5))
    tf = ltb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(left_items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = "✓ " + item
        p.font.size = Pt(16)
        p.space_after = Pt(10)
    
    # Right column
    rhead = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(7), Inches(1.2),
        Inches(5.8), Inches(0.6)
    )
    rhead.fill.solid()
    rhead.fill.fore_color.rgb = Colors.DANGER
    rhead.line.fill.background()
    
    rtb = slide.shapes.add_textbox(Inches(7), Inches(1.3), Inches(5.8), Inches(0.4))
    tf = rtb.text_frame
    p = tf.paragraphs[0]
    p.text = "○ " + right_title
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    rbox = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(7), Inches(1.9),
        Inches(5.8), Inches(4.9)
    )
    rbox.fill.solid()
    rbox.fill.fore_color.rgb = RGBColor(255, 235, 235)
    rbox.line.color.rgb = Colors.DANGER
    
    rtb = slide.shapes.add_textbox(Inches(7.2), Inches(2.1), Inches(5.2), Inches(4.5))
    tf = rtb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(right_items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = "○ " + item
        p.font.size = Pt(16)
        p.space_after = Pt(10)

def create_diagram_slide(prs):
    """Create beautiful pipeline diagram"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_master_background(slide)
    
    # Title
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "◆ Pipeline Architecture"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = Colors.PRIMARY
    
    # Draw pipeline
    stages = [
        ("COCO\nImages", 0.5, Colors.DARK),
        ("SAM\nMasks", 2.2, Colors.SECONDARY),
        ("Filter\nMasks", 4.0, Colors.SECONDARY),
        ("CLIP\nLabels", 5.8, Colors.ACCENT),
        ("Diffusion\nAugment", 7.6, Colors.ACCENT),
        ("DETR\nTrain", 9.4, Colors.SUCCESS),
        ("Model\nOutput", 11.2, Colors.PRIMARY)
    ]
    
    for i, (text, x, color) in enumerate(stages):
        # Main box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(2.8),
            Inches(1.5), Inches(1.6)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.fill.background()
        
        # Text
        tb = slide.shapes.add_textbox(Inches(x + 0.1), Inches(3.3), Inches(1.3), Inches(1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = Colors.TEXT_LIGHT
        p.alignment = PP_ALIGN.CENTER
        
        # Arrow (except last)
        if i < len(stages) - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(x + 1.4), Inches(3.4),
                Inches(0.7), Inches(0.4)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = Colors.GRAY
            arrow.line.fill.background()
    
    # Bottom labels
    labels = [
        ("Input", 0.8),
        ("Processing", 4.5),
        ("Output", 11.0)
    ]
    for text, x in labels:
        tb = slide.shapes.add_textbox(Inches(x), Inches(5), Inches(2), Inches(0.5))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = Colors.GRAY
        p.alignment = PP_ALIGN.CENTER

def create_summary_slide(prs, title, items):
    """Create summary slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = Colors.PRIMARY
    bg.line.fill.background()
    
    # Title
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(12), Inches(1))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = Colors.TEXT_LIGHT
    p.alignment = PP_ALIGN.CENTER
    
    # Decorative line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(4.5), Inches(1.6),
        Inches(4.333), Inches(0.08)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = Colors.ACCENT
    line.line.fill.background()
    
    # Items
    for i, item in enumerate(items):
        tb = slide.shapes.add_textbox(Inches(1), Inches(2 + i*0.8), Inches(11), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = "• " + item
        p.font.size = Pt(24)
        p.font.color.rgb = Colors.TEXT_LIGHT
        p.alignment = PP_ALIGN.LEFT

# ============================================
# CREATE ALL SLIDES
# ============================================

# SLIDE 1: Title
create_title_slide(prs,
    "Auto-Labeling & Augmented Training Pipeline",
    "Automated Instance Segmentation Dataset Creation Using\nSAM, Vision Transformers, CLIP & Diffusion Models"
)

# SLIDE 2: Overview
create_section_slide(prs, 1, "Project Overview", 
    "Understanding the Automated Dataset Creation Pipeline")

# SLIDE 3: Problem
create_content_slide(prs, "Problem Statement", [
    "Manual annotation of segmentation datasets is expensive and time-consuming",
    "Requires pixel-precise masks and accurate semantic labels",
    "Large-scale datasets need class balance and diversity",
    "Rare categories are particularly difficult to annotate",
    "Solution: AI-powered automated pipeline"
], "⚠")

# SLIDE 4: Objectives
create_content_slide(prs, "Project Objectives", [
    "Automate object mask generation using SAM (Segment Anything Model)",
    "Generate semantic labels using CLIP zero-shot classification",
    "Augment dataset using Stable Diffusion for diversity",
    "Train Vision Transformer detector (DETR) for object detection",
    "Evaluate model robustness on augmented vs. original data"
], "🎯")

# SLIDE 5: SAM Section
create_section_slide(prs, 2, "SAM: Segment Anything Model",
    "Automatic Object Mask Generation")

# SLIDE 6: SAM Details
create_content_slide(prs, "SAM Implementation", [
    "Model: SAM ViT-H (Vision Transformer - Huge), 2.4GB",
    "Facebook AI Research - State-of-the-art segmentation",
    "Takes any image and generates multiple object masks",
    "Uses prompt-based architecture for flexible segmentation",
    "Masks filtered by: area threshold, stability score, IoU"
], "🔲")

# SLIDE 7: CLIP Section  
create_section_slide(prs, 3, "CLIP Labeling",
    "Zero-Shot Semantic Classification")

# SLIDE 8: CLIP Details
create_content_slide(prs, "CLIP Implementation", [
    "Model: OpenAI CLIP ViT-B/32 (Vision Transformer)",
    "80+ candidate object categories for classification",
    "Zero-shot learning - no training required",
    "Contrastive learning aligns images and text",
    "Outputs: Predicted label + confidence score"
], "🏷")

# SLIDE 9: Diffusion Section
create_section_slide(prs, 4, "Diffusion Augmentation",
    "Stable Diffusion for Data Diversity")

# SLIDE 10: Diffusion Details
create_content_slide(prs, "Stable Diffusion Implementation", [
    "Model: Stable Diffusion v1.5 (RunwayML)",
    "Generates variations of cropped object images",
    "Maintains semantic label from original image",
    "Parameters: strength=0.5, guidance_scale=7.5",
    "Increases dataset diversity without label noise"
], "✨")

# SLIDE 11: DETR Section
create_section_slide(prs, 5, "DETR Training",
    "Detection Transformer for Object Detection")

# SLIDE 12: DETR Details
create_content_slide(prs, "DETR Implementation", [
    "Model: DEtection TRansformer with ResNet-50 backbone",
    "End-to-end object detection without hand-crafted features",
    "Vision Transformer architecture for global context",
    "Training: 10 epochs with AdamW optimizer",
    "Checkpoints saved to Google Drive for persistence"
], "🤖")

# SLIDE 13: Pipeline Diagram
create_diagram_slide(prs)

# SLIDE 14: Data Summary
create_content_slide(prs, "Dataset Summary", [
    "Source Dataset: COCO Train2017 (118,287 images)",
    "Cropped Objects: ~8,679 unique instances",
    "Unique Labels: Multiple categories from CLIP",
    "Augmentation: Generated variations per object",
    "Storage: Google Drive for easy access"
], "📊")

# SLIDE 15: Status
create_two_column_slide(prs, "Project Status",
    "✓ COMPLETED", [
        "GPU environment setup",
        "All libraries installed",
        "SAM model downloaded (2.4GB)",
        "CLIP model loaded successfully",
        "Stable Diffusion pipeline ready",
        "Dataset labeled (~8,679 objects)",
        "Augmentation pipeline complete",
        "DETR training code ready"
    ],
    "⚠ PENDING", [
        "Execute full training",
        "Model evaluation",
        "Test on validation set",
        "Compute performance metrics"
    ]
)

# SLIDE 16: Technical Challenge
create_content_slide(prs, "Technical Challenge & Solution", [
    "Issue: Training showed 0 classes, 0 samples loaded",
    "Root Cause: Data loading path mismatch between sections",
    "Solution: Organized notebook with fixed direct paths",
    "All data now saves directly to Google Drive",
    "Proper data loading before training begins"
], "🔧")

# SLIDE 17: Storage
create_content_slide(prs, "Google Drive Storage Structure", [
    "/content/drive/MyDrive/AutoLabelingResearch/",
    "├── dataset/crops/      (8,679 cropped images)",
    "├── dataset/metadata.jsonl  (labels)",
    "├── augmented/          (diffusion augments)",
    "├── checkpoints/         (training saves)",
    "├── models/detr_model/  (final model)",
    "├── sam_vit_h.pth       (SAM model)",
    "└── lvis_v1_*.json     (annotations)"
], "💾")

# SLIDE 18: Implementation Guide
create_content_slide(prs, "Implementation Guide", [
    "Step 1: Use project_new1_organized.ipynb (clean 40 cells)",
    "Step 2: Run Sections 1-8 to create/verify dataset on Drive",
    "Step 3: Run Section 9 - Training (data loading fixed!)",
    "Step 4: Training auto-saves checkpoints every epoch",
    "Step 5: Resume anytime from checkpoint on Drive",
    "Step 6: Evaluate trained model on test set"
], "📋")

# SLIDE 19: Summary
create_summary_slide(prs, "Summary", [
    "Complete automated pipeline from COCO to trained DETR model",
    "All preprocessing steps (SAM, CLIP, Diffusion) working",
    "~8,679 labeled object instances ready for training",
    "Training code ready - needs execution on Google Colab",
    "All data persisted on Google Drive for easy access",
    "Use organized notebook for best results"
])

# SLIDE 20: Thank You
create_title_slide(prs,
    "Thank You!",
    "Questions?\nproject_new1_organized.ipynb"
)

# Save with high quality
prs.save('AutoLabeling_Project_Presentation.pptx')
print("ULTRA-PROFESSIONAL presentation saved as 'AutoLabeling_Project_Presentation.pptx'")
