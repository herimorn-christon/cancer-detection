# Ultra-Professional PowerPoint Presentation - Detailed Pipeline
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Create presentation
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Colors
PRIMARY = RGBColor(10, 36, 99)
SECONDARY = RGBColor(0, 82, 147)
ACCENT = RGBColor(255, 94, 0)
SUCCESS = RGBColor(39, 174, 96)
DARK = RGBColor(44, 62, 80)
GRAY = RGBColor(127, 140, 141)
SILVER = RGBColor(189, 195, 199)
TEXT = RGBColor(52, 73, 94)
WHITE = RGBColor(255, 255, 255)

def add_title_slide(title, subtitle, note=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PRIMARY
    bg.line.fill.background()
    
    for i in range(8):
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(-2 + i*2), 0, Inches(1), Inches(7.5))
        line.fill.solid()
        line.fill.fore_color.rgb = SECONDARY
        line.line.fill.background()
    
    title_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(2.2), Inches(12.333), Inches(1.8))
    title_box.fill.solid()
    title_box.fill.fore_color.rgb = PRIMARY
    title_box.line.color.rgb = ACCENT
    title_box.line.width = Pt(3)
    
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(52)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    stb = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(11), Inches(1))
    tf = stb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.font.color.rgb = SILVER
    p.alignment = PP_ALIGN.CENTER
    
    if note:
        nb = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(11), Inches(0.5))
        tf = nb.text_frame
        p = tf.paragraphs[0]
        p.text = note
        p.font.size = Pt(14)
        p.font.color.rgb = ACCENT
        p.alignment = PP_ALIGN.CENTER

def add_step_slide(num, title, what_it_does, importance, status, details):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY
    header.line.fill.background()
    
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.4), Inches(0.3), Inches(0.6), Inches(0.6))
    circle.fill.solid()
    circle.fill.fore_color.rgb = ACCENT
    circle.line.fill.background()
    
    ntb = slide.shapes.add_textbox(Inches(0.4), Inches(0.45), Inches(0.6), Inches(0.5))
    tf = ntb.text_frame
    p = tf.paragraphs[0]
    p.text = str(num)
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    tb = slide.shapes.add_textbox(Inches(1.2), Inches(0.35), Inches(10), Inches(0.6))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    status_color = SUCCESS if status == "COMPLETE" else ACCENT
    status_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.5), Inches(0.35), Inches(1.6), Inches(0.5))
    status_box.fill.solid()
    status_box.fill.fore_color.rgb = status_color
    status_box.line.fill.background()
    
    stb = slide.shapes.add_textbox(Inches(11.5), Inches(0.42), Inches(1.6), Inches(0.4))
    tf = stb.text_frame
    p = tf.paragraphs[0]
    p.text = "✓ " + status
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # What It Does
    wh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.3), Inches(1.4), Inches(4.1), Inches(0.4))
    wh.fill.solid()
    wh.fill.fore_color.rgb = SECONDARY
    wh.line.fill.background()
    
    wbt = slide.shapes.add_textbox(Inches(0.3), Inches(1.45), Inches(4.1), Inches(0.35))
    tf = wbt.text_frame
    p = tf.paragraphs[0]
    p.text = "▸ WHAT IT DOES"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    wb = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.3), Inches(1.85), Inches(4.1), Inches(2.3))
    wb.fill.solid()
    wb.fill.fore_color.rgb = RGBColor(240, 245, 250)
    wb.line.color.rgb = SECONDARY
    
    wbt = slide.shapes.add_textbox(Inches(0.5), Inches(2.0), Inches(3.7), Inches(2))
    tf = wbt.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = what_it_does
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT
    
    # Importance
    imp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.6), Inches(1.4), Inches(4.1), Inches(0.4))
    imp.fill.solid()
    imp.fill.fore_color.rgb = ACCENT
    imp.line.fill.background()
    
    ibt = slide.shapes.add_textbox(Inches(4.6), Inches(1.45), Inches(4.1), Inches(0.35))
    tf = ibt.text_frame
    p = tf.paragraphs[0]
    p.text = "▸ WHY IMPORTANT"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    ib = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.6), Inches(1.85), Inches(4.1), Inches(2.3))
    ib.fill.solid()
    ib.fill.fore_color.rgb = RGBColor(255, 250, 240)
    ib.line.color.rgb = ACCENT
    
    ibt = slide.shapes.add_textbox(Inches(4.8), Inches(2.0), Inches(3.7), Inches(2))
    tf = ibt.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = importance
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT
    
    # Details
    det = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.9), Inches(1.4), Inches(4.1), Inches(0.4))
    det.fill.solid()
    det.fill.fore_color.rgb = DARK
    det.line.fill.background()
    
    dtb = slide.shapes.add_textbox(Inches(8.9), Inches(1.45), Inches(4.1), Inches(0.35))
    tf = dtb.text_frame
    p = tf.paragraphs[0]
    p.text = "▸ TECHNICAL DETAILS"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    db = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.9), Inches(1.85), Inches(4.1), Inches(2.3))
    db.fill.solid()
    db.fill.fore_color.rgb = RGBColor(250, 250, 250)
    db.line.color.rgb = DARK
    
    dbt = slide.shapes.add_textbox(Inches(9.1), Inches(2.0), Inches(3.7), Inches(2))
    tf = dbt.text_frame
    tf.word_wrap = True
    for i, detail in enumerate(details):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + detail
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT
        p.space_after = Pt(4)

def add_diagram():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.0))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY
    header.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(12), Inches(0.6))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Complete Pipeline Architecture"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    stages = [
        ("1. COCO", 0.3, PRIMARY),
        ("2. SAM", 2.0, SECONDARY),
        ("3. Filter", 3.7, SECONDARY),
        ("4. Crop", 5.4, SECONDARY),
        ("5. CLIP", 7.1, ACCENT),
        ("6. Diffusion", 8.8, ACCENT),
        ("7. DETR", 10.5, SUCCESS)
    ]
    
    for i, (text, x, color) in enumerate(stages):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.5), Inches(1.5), Inches(1.4))
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.fill.background()
        
        tb = slide.shapes.add_textbox(Inches(x + 0.1), Inches(2.9), Inches(1.3), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
        
        if i < len(stages) - 1:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 1.4), Inches(3.0), Inches(0.4), Inches(0.4))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = GRAY
            arrow.line.fill.background()

def add_status_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PRIMARY
    bg.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(12), Inches(1))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Current Status"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.5), Inches(1.6), Inches(4.333), Inches(0.08))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    
    stats = [
        ("~8,679", "Objects Labeled", Inches(1.5)),
        ("80+", "COCO Classes", Inches(5.0)),
        ("7/7", "Pipeline Ready", Inches(8.5))
    ]
    
    for i, (num, label, x) in enumerate(stats):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.2), Inches(3.5), Inches(2.2))
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = ACCENT
        box.line.width = Pt(3)
        
        tb = slide.shapes.add_textbox(x + Inches(0.2), Inches(2.6), Inches(3.1), Inches(1))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = SECONDARY
        p.alignment = PP_ALIGN.CENTER
        
        tb = slide.shapes.add_textbox(x + Inches(0.2), Inches(3.7), Inches(3.1), Inches(0.5))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(18)
        p.font.color.rgb = TEXT
        p.alignment = PP_ALIGN.CENTER
    
    focus = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2), Inches(5.0), Inches(9.333), Inches(1.5))
    focus.fill.solid()
    focus.fill.fore_color.rgb = ACCENT
    focus.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(2), Inches(5.2), Inches(9.333), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "NEXT STEP: Run Training in Section 9"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER

def add_thanks():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PRIMARY
    bg.line.fill.background()
    
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(12), Inches(2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Thank You!"
    p.font.size = Pt(60)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    tb = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11), Inches(1))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Use project_new1_organized.ipynb to complete training"
    p.font.size = Pt(24)
    p.font.color.rgb = SILVER
    p.alignment = PP_ALIGN.CENTER

# ===== CREATE ALL SLIDES =====
# 1. Title
add_title_slide(
    "Auto-Labeling & Augmented Training Pipeline",
    "Automated Instance Segmentation Dataset Creation Using\nSAM, Vision Transformers, CLIP & Diffusion Models",
    "Using SAM • CLIP • Stable Diffusion • DETR"
)

# 2. Problem Statement
add_step_slide(
    0, "Problem Statement",
    "Manual annotation of datasets is expensive, time-consuming, and requires pixel-precise masks with accurate semantic labels",
    "Large-scale datasets need class balance and diversity. Rare categories are particularly difficult to annotate. Manual labeling costs $6-12 per image for instance segmentation",
    "Background", [
        "Manual annotation: $6-12 per image",
        "COCO has 118K training images",
        "Instance segmentation requires pixel-perfect masks",
        "80 object categories to label accurately"
    ]
)

# 3. Step 1: Setup
add_step_slide(
    1, "Step 1: Environment Setup",
    "Install all required libraries and connect to Google Drive for persistent storage of models, datasets, and checkpoints",
    "Ensures all dependencies are available and data persists between sessions. Google Drive storage prevents data loss",
    "COMPLETE", [
        "GPU environment check (T4/V100)",
        "Libraries: ultralytics, diffusers, transformers",
        "SAM, CLIP, Stable Diffusion installed",
        "Google Drive mounted for persistence",
        "Project folder structure created"
    ]
)

# 4. Step 2: Dataset
add_step_slide(
    2, "Step 2: Dataset Download",
    "Download COCO Train2017 (118K images) and LVIS annotations. Use COCO as source of unlabeled images for SAM to segment",
    "COCO provides diverse real-world images. LVIS provides rich annotations for reference. SAM will segment these images automatically",
    "COMPLETE", [
        "COCO Train2017: 118,287 images",
        "LVIS v1 annotations downloaded",
        "Local folder: train2017/",
        "Drive folder: /dataset/"
    ]
)

# 5. Step 3: SAM
add_step_slide(
    3, "Step 3: SAM Mask Generation",
    "Segment Anything Model (SAM) generates automatic object masks for every image without any user prompts or prior knowledge",
    "SAM uses Vision Transformer (ViT-H) to find all objects in an image. This replaces manual polygon annotation - the most time-consuming part",
    "COMPLETE", [
        "Model: sam_vit_h.pth (2.4GB)",
        "ViT-H: largest and most accurate SAM variant",
        "Automatic mask generation for entire image",
        "Returns segmentation, bbox, area, IoU predictions",
        "Example: 118K images × ~8 objects each = ~1M masks"
    ]
)

# 6. Step 4: Filtering
add_step_slide(
    4, "Step 4: Mask Quality Filtering",
    "Filter generated masks based on quality thresholds: minimum area, stability score, and predicted IoU",
    "Not all SAM masks are good quality. Filtering removes noisy, too-small, or unstable masks to ensure training data quality",
    "COMPLETE", [
        "min_area: 100 pixels (remove tiny fragments)",
        "min_stability: 0.5 (stable under noise)",
        "min_pred_iou: 0.85 (high quality prediction)",
        "Typically keeps 60-70% of generated masks",
        "Saves only high-quality masks to Drive"
    ]
)

# 7. Step 5: Cropping
add_step_slide(
    5, "Step 5: Object Cropping",
    "Crop individual objects from original images using mask bounding boxes. Each object becomes a separate training image",
    "Creates clean training samples. Each cropped object is saved as a separate image with unique ID for labeling",
    "COMPLETE", [
        "Extract bounding box from mask",
        "Crop object from original image",
        "Save to: /dataset/crops/{id}_{idx}.jpg",
        "~8,679 unique cropped objects",
        "Metadata tracks original image and mask"
    ]
)

# 8. Step 6: CLIP
add_step_slide(
    6, "Step 6: CLIP Zero-Shot Labeling",
    "CLIP (Contrastive Language-Image Pre-Training) classifies each cropped object by comparing image features to text descriptions",
    "CLIP enables zero-shot classification - no training needed! It understands images and text together, so we can classify objects without any labeled examples",
    "COMPLETE", [
        "Model: ViT-B/32 (150MB)",
        "80 COCO candidate labels",
        "Text prompt: 'a photo of a {label}'",
        "Returns label + confidence score",
        "Example: 80% confident this is 'dog'",
        "Labels saved to metadata.jsonl"
    ]
)

# 9. Step 7: Diffusion
add_step_slide(
    7, "Step 7: Data Augmentation",
    "Stable Diffusion generates augmented variations of cropped objects for data augmentation and class balancing",
    "Diffusion models can create diverse variations (different poses, colors, lighting) to increase dataset size and improve model robustness",
    "COMPLETE", [
        "Model: runwayml/stable-diffusion-v1.5",
        "Pipeline: Img2Img for variations",
        "Prompt: 'high quality, detailed, clean background'",
        "Strength: 0.5 (moderate transformation)",
        "Guidance scale: 7.5",
        "Saves augmented images to Drive"
    ]
)

# 10. Step 8: Training
add_step_slide(
    8, "Step 8: DETR Training",
    "DETR (Detection Transformer) trains a Vision Transformer for object detection using the labeled dataset",
    "DETR uses transformer architecture instead of CNNs. End-to-end detection with set loss. No NMS needed!",
    "READY (Not Run)", [
        "Model: ResNet-50 + Transformer decoder",
        "Architecture: Facebook AI detr_resnet50",
        "Loss: Hungarian matching + classification",
        "Optimizer: AdamW with lr=1e-4",
        "Epochs: 100+ (with early stopping)",
        "Checkpoints save to Drive every epoch"
    ]
)

# 11. Pipeline Diagram
add_diagram()

# 12. Status
add_status_slide()

# 13. Thank You
add_thanks()

# Save
prs.save('AutoLabeling_Presentation_v2.pptx')
print("Professional presentation saved: AutoLabeling_Presentation_v2.pptx")
