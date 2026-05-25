from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
OUTPUT_PPTX = ROOT / "Breast_Cancer_Defence_Presentation.pptx"
OUTPUT_PPTX_FALLBACK = ROOT / "Breast_Cancer_Defence_Presentation_v2.pptx"
OUTPUT_NOTES = ROOT / "Breast_Cancer_Defence_Notes.txt"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


class C:
    NAVY = RGBColor(11, 31, 58)
    BLUE = RGBColor(29, 78, 137)
    TEAL = RGBColor(18, 124, 126)
    GREEN = RGBColor(31, 157, 85)
    RED = RGBColor(192, 57, 43)
    GOLD = RGBColor(212, 160, 23)
    TEXT = RGBColor(31, 41, 55)
    MUTED = RGBColor(100, 116, 139)
    WHITE = RGBColor(255, 255, 255)
    LIGHT = RGBColor(246, 248, 251)
    LINE = RGBColor(215, 223, 234)
    SOFT_BLUE = RGBColor(234, 242, 255)
    SOFT_GREEN = RGBColor(234, 249, 241)
    SOFT_RED = RGBColor(253, 237, 236)
    SOFT_GOLD = RGBColor(255, 247, 224)


ASSETS = {
    "logo": ROOT / "wzu_logo.png",
    "fna": ROOT / "notebook_plots" / "fna_cell_illustration.png",
    "class_dist": ROOT / "notebook_plots" / "class_distribution.png",
    "cv_scores": ROOT / "notebook_plots" / "cross_validation_scores.png",
    "roc_curves": ROOT / "notebook_plots" / "roc_curves.png",
    "shap": ROOT / "notebook_plots" / "shap_summary_beeswarm.png",
    "learning_curves": ROOT / "notebook_plots" / "learning_curves.png",
    "admin": ROOT / "screenshots" / "04_admin_overview.png",
    "patient": ROOT / "screenshots" / "16_patient_reading_expanded.png",
}


def require_assets() -> None:
    for name, path in ASSETS.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing asset '{name}': {path}")


def crop_image(src: Path, dest: Path, top_frac: float = 0.0) -> Path:
    with Image.open(src) as img:
        width, height = img.size
        top = int(height * top_frac)
        cropped = img.crop((0, top, width, height))
        cropped.save(dest)
    return dest


def set_slide_size(prs: Presentation) -> None:
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H


def add_bg(slide, color: RGBColor) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def add_header(slide, title: str, subtitle: str, slide_no: int, total: int) -> None:
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(0.82))
    band.fill.solid()
    band.fill.fore_color.rgb = C.NAVY
    band.line.fill.background()

    add_textbox(
        slide,
        0.55,
        0.17,
        8.0,
        0.3,
        [title],
        font_size=24,
        bold=True,
        color=C.WHITE,
    )
    add_textbox(
        slide,
        9.25,
        0.2,
        3.45,
        0.22,
        [subtitle],
        font_size=11,
        color=RGBColor(215, 228, 243),
        align=PP_ALIGN.RIGHT,
    )
    add_footer(slide, slide_no, total)


def add_footer(slide, slide_no: int, total: int) -> None:
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.05), Inches(12.43), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = C.LINE
    line.line.fill.background()
    add_textbox(
        slide,
        0.5,
        7.08,
        4.2,
        0.15,
        ["Breast Cancer Detection System"],
        font_size=9,
        color=C.MUTED,
    )
    add_textbox(
        slide,
        11.75,
        7.08,
        1.0,
        0.15,
        [f"{slide_no}/{total}"],
        font_size=9,
        color=C.MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_card(slide, x: float, y: float, w: float, h: float, fill: RGBColor, line: RGBColor | None = None) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.2)


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[str],
    font_size: int = 14,
    color: RGBColor = C.TEXT,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    italic: bool = False,
) -> None:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(1)
        run = p.runs[0]
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color


def fit_picture(slide, path: Path, x: float, y: float, w: float, h: float) -> None:
    with Image.open(path) as img:
        img_w, img_h = img.size
    box_w = Inches(w)
    box_h = Inches(h)
    img_ratio = img_w / img_h
    box_ratio = box_w / box_h
    if img_ratio > box_ratio:
        pic_w = box_w
        pic_h = box_w / img_ratio
    else:
        pic_h = box_h
        pic_w = box_h * img_ratio
    left = Inches(x) + (box_w - pic_w) / 2
    top = Inches(y) + (box_h - pic_h) / 2
    slide.shapes.add_picture(str(path), left, top, width=int(pic_w), height=int(pic_h))


def build_presentation() -> Presentation:
    prs = Presentation()
    set_slide_size(prs)
    prs.core_properties.title = "Breast Cancer Detection System Defence Presentation"
    prs.core_properties.subject = "Breast cancer ML defence"
    prs.core_properties.author = "OpenAI Codex"
    return prs


def slide_title(prs: Presentation, admin_crop: Path, patient_crop: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.NAVY)

    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(0.55), Inches(0.13), Inches(5.9)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = C.GOLD
    accent.line.fill.background()

    add_textbox(
        slide,
        0.8,
        0.95,
        5.9,
        0.7,
        ["Breast Cancer Detection System"],
        font_size=30,
        color=C.WHITE,
        bold=True,
    )
    add_textbox(
        slide,
        0.8,
        1.9,
        5.9,
        0.9,
        [
            "Machine Learning Based Defence Presentation",
            "WDBC dataset | 30 FNA biopsy features | end-to-end web system",
        ],
        font_size=17,
        color=RGBColor(215, 228, 243),
    )

    add_card(slide, 0.8, 3.1, 5.6, 1.7, RGBColor(22, 48, 78), RGBColor(53, 92, 125))
    add_textbox(
        slide,
        1.05,
        3.35,
        5.1,
        1.1,
        [
            "Student: ENES DAGTASOGLU (22511160023)",
            "Advisor: Yi Chen",
            "Wenzhou University | School of CS & AI | April 2026",
        ],
        font_size=15,
        color=C.WHITE,
        bold=False,
    )
    add_textbox(
        slide,
        0.82,
        5.45,
        5.7,
        0.35,
        ["Key result: 98.84% test accuracy, 100% malignant recall, ROC-AUC 0.9954"],
        font_size=13,
        color=C.GOLD,
        bold=True,
    )

    add_card(slide, 7.55, 0.82, 5.25, 5.55, C.WHITE, None)
    fit_picture(slide, ASSETS["fna"], 7.8, 1.05, 4.75, 4.95)
    fit_picture(slide, ASSETS["logo"], 11.62, 0.42, 0.82, 0.82)


def slide_overview(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Presentation Outline", "10 minute defence flow", 2, total)
    cards = [
        (0.7, 1.35, "1. Problem and objectives", ["- Clinical motivation", "- Research goal and contribution"], C.SOFT_BLUE, C.BLUE),
        (6.7, 1.35, "2. Dataset and method", ["- WDBC features and split", "- ML pipeline and evaluation"], C.SOFT_GREEN, C.GREEN),
        (0.7, 4.0, "3. Results and explanation", ["- Best model selection", "- SHAP and Z-score interpretation"], C.SOFT_GOLD, C.GOLD),
        (6.7, 4.0, "4. Validation and closing", ["- Robustness checks and testing", "- Limitations and future work"], C.SOFT_RED, C.RED),
    ]
    for x, y, title, lines, fill, accent in cards:
        add_card(slide, x, y, 5.2, 2.0, fill, accent)
        add_textbox(slide, x + 0.25, y + 0.2, 4.7, 0.35, [title], font_size=18, bold=True)
        add_textbox(slide, x + 0.25, y + 0.72, 4.5, 0.8, lines, font_size=13)


def slide_background(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Background and Problem", "Why this thesis matters", 3, total)
    add_card(slide, 0.65, 1.2, 5.2, 5.35, C.WHITE, C.LINE)
    add_textbox(
        slide,
        0.95,
        1.45,
        4.7,
        4.5,
        [
            "Breast cancer is a high-impact disease where early detection directly improves treatment outcomes.",
            "- Diagnostic support systems should minimise missed malignant cases, not only maximise overall accuracy.",
            "- The WDBC dataset uses numerical features extracted from Fine Needle Aspirate microscopy images.",
            "- Many benchmark studies stop at algorithm scores and do not build a usable workflow.",
            "- This thesis combines machine learning, deployment, and interpretability in one system.",
        ],
        font_size=14,
    )
    add_card(slide, 0.95, 5.88, 4.65, 0.42, C.SOFT_RED, C.RED)
    add_textbox(
        slide,
        1.08,
        5.96,
        4.35,
        0.18,
        ["Primary priority: maximise malignant recall and reduce false negatives."],
        font_size=11,
        color=C.RED,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_card(slide, 6.15, 1.2, 6.5, 5.35, C.WHITE, None)
    fit_picture(slide, ASSETS["fna"], 6.35, 1.45, 6.1, 4.95)


def slide_dataset(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Dataset and Feature Space", "WDBC benchmark used throughout the thesis", 4, total)
    add_card(slide, 0.7, 1.25, 4.25, 5.0, C.WHITE, C.LINE)
    add_textbox(
        slide,
        1.0,
        1.55,
        3.65,
        3.95,
        [
            "Wisconsin Diagnostic Breast Cancer (WDBC)",
            "- 569 total samples",
            "- 212 malignant and 357 benign",
            "- 0 missing values in the notebook check",
            "- 30 numerical features",
            "- Features summarise 10 nucleus properties using mean, standard error, and worst values",
            "- Public dataset available from scikit-learn",
        ],
        font_size=14,
    )
    add_card(slide, 0.95, 5.35, 3.75, 0.52, C.SOFT_BLUE, C.BLUE)
    add_textbox(
        slide,
        1.1,
        5.49,
        3.45,
        0.2,
        ["Stratified split: Train 398 | Validation 85 | Test 86"],
        font_size=11,
        color=C.BLUE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_card(slide, 5.2, 1.25, 7.4, 5.0, C.WHITE, None)
    fit_picture(slide, ASSETS["class_dist"], 5.35, 1.42, 7.1, 4.7)


def slide_method(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Methodology and Experimental Design", "Pipeline used to select the final model", 5, total)
    stages = [
        ("WDBC data", 0.75, C.BLUE),
        ("70/15/15 split", 2.45, C.TEAL),
        ("Scale train only", 4.3, C.GREEN),
        ("Train 5 models", 6.25, C.BLUE),
        ("10-fold CV", 8.05, C.TEAL),
        ("Tune SVM and RF", 9.9, C.GREEN),
    ]
    for idx, (label, x, color) in enumerate(stages):
        add_card(slide, x, 1.95, 1.45, 0.95, color, None)
        add_textbox(
            slide,
            x + 0.08,
            2.18,
            1.28,
            0.42,
            [label],
            font_size=11,
            color=C.WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        if idx < len(stages) - 1:
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(x + 1.45), Inches(2.42), Inches(0.22), Inches(0.05)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = C.MUTED
            bar.line.fill.background()

    add_card(slide, 1.0, 4.0, 5.0, 1.85, C.SOFT_BLUE, C.BLUE)
    add_textbox(
        slide,
        1.28,
        4.28,
        4.45,
        1.18,
        [
            "Evaluation logic",
            "- Accuracy, precision, recall, F1-score, and ROC-AUC are all compared.",
            "- The notebook emphasises recall because missing a malignant tumour is clinically costly.",
            "- Every model uses the same split and preprocessing logic.",
        ],
        font_size=13,
    )

    add_card(slide, 6.35, 4.0, 5.45, 1.85, C.SOFT_RED, C.RED)
    add_textbox(
        slide,
        6.62,
        4.28,
        4.85,
        1.18,
        [
            "Experimental discipline",
            "- StandardScaler is fitted only on training data to avoid leakage.",
            "- This is especially important for SVM and KNN and also helps stable LR training.",
            "- Validation and test sets stay unseen during fitting.",
        ],
        font_size=13,
    )


def slide_architecture(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "System Architecture and Roles", "From browser UI to model inference", 6, total)
    tiers = [
        ("Frontend", "React + TypeScript\nrole-based pages and forms", 0.9, C.BLUE),
        ("Backend API", "Flask REST endpoints\nauthentication and validation", 4.65, C.TEAL),
        ("Data + Model", "SQLite + saved scaler/model\nreal-time prediction and Z-scores", 8.4, C.GREEN),
    ]
    for title, desc, x, color in tiers:
        add_card(slide, x, 1.75, 2.85, 2.05, color, None)
        add_textbox(slide, x + 0.18, 2.08, 2.45, 0.35, [title], font_size=18, color=C.WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + 0.18, 2.55, 2.45, 0.75, [desc.replace("\n", " ")], font_size=12, color=C.WHITE, align=PP_ALIGN.CENTER)
    for x in (3.82, 7.57):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(2.67), Inches(0.55), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C.MUTED
        bar.line.fill.background()

    roles = [
        ("Administrator", "Monitors models, datasets, users, and prediction history", 0.95, C.SOFT_BLUE, C.BLUE),
        ("Doctor", "Submits 30 FNA features and assigns results to patients", 4.35, C.SOFT_GREEN, C.GREEN),
        ("Patient", "Views assigned readings, probabilities, and feature Z-scores", 7.75, C.SOFT_GOLD, C.GOLD),
    ]
    for title, desc, x, fill, accent in roles:
        add_card(slide, x, 4.45, 3.05, 1.55, fill, accent)
        add_textbox(slide, x + 0.18, 4.66, 2.7, 0.3, [title], font_size=16, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + 0.18, 5.05, 2.7, 0.52, [desc], font_size=12, align=PP_ALIGN.CENTER)


def slide_interfaces(prs: Presentation, total: int, admin_crop: Path, patient_crop: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Implemented Interfaces", "Three-role workflow in the deployed application", 7, total)
    add_textbox(
        slide,
        0.8,
        1.0,
        11.7,
        0.25,
        ["The thesis includes a working web system where administrators monitor, doctors enter biopsy features, and patients receive readable results."],
        font_size=13,
        color=C.MUTED,
        align=PP_ALIGN.CENTER,
    )
    add_card(slide, 0.75, 1.45, 5.95, 4.85, C.WHITE, None)
    add_card(slide, 6.95, 1.45, 5.6, 4.85, C.WHITE, None)
    fit_picture(slide, admin_crop, 0.95, 1.62, 5.55, 4.2)
    fit_picture(slide, patient_crop, 7.15, 1.62, 5.2, 4.2)
    add_textbox(slide, 1.1, 5.92, 5.2, 0.18, ["Administrator dashboard overview"], font_size=11, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, 7.28, 5.92, 4.8, 0.18, ["Patient reading view with probabilities and Z-scores"], font_size=11, bold=True, align=PP_ALIGN.CENTER)


def slide_model_comparison(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Model Comparison", "Cross-validation and validation-set behaviour", 8, total)
    add_card(slide, 0.65, 1.25, 7.7, 5.15, C.WHITE, None)
    fit_picture(slide, ASSETS["cv_scores"], 0.85, 1.45, 7.3, 4.72)
    add_card(slide, 8.7, 1.35, 3.8, 4.95, C.SOFT_BLUE, C.BLUE)
    add_textbox(
        slide,
        9.0,
        1.62,
        3.2,
        4.1,
        [
            "Key takeaways",
            "- Logistic Regression leads CV accuracy (0.9772), recall (0.9960), and F1 (0.9826).",
            "- SVM reaches the highest CV AUC (0.9946), but the margin over LR is very small.",
            "- Decision Tree is the weakest model on this dataset.",
            "- Validation ROC-AUC reaches 1.000 for both LR and SVM.",
            "- The notebook uses 10-fold CV to show this ranking is stable, not a one-split accident.",
        ],
        font_size=13,
    )


def slide_final_results(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Final Model Performance", "Held-out test set result and medical meaning", 9, total)
    metrics = [
        ("Accuracy", "98.84%", C.SOFT_BLUE, C.BLUE, 0.75, 1.45),
        ("Recall", "100%", C.SOFT_RED, C.RED, 3.55, 1.45),
        ("F1-score", "99.08%", C.SOFT_GREEN, C.GREEN, 0.75, 3.3),
        ("API round-trip", "~12 ms", C.SOFT_GOLD, C.GOLD, 3.55, 3.3),
    ]
    for label, value, fill, accent, x, y in metrics:
        add_card(slide, x, y, 2.45, 1.45, fill, accent)
        add_textbox(slide, x + 0.12, y + 0.16, 2.2, 0.2, [label], font_size=13, color=C.MUTED, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + 0.1, y + 0.56, 2.2, 0.32, [value], font_size=24, color=accent, bold=True, align=PP_ALIGN.CENTER)

    add_card(slide, 0.75, 5.02, 5.25, 1.15, C.WHITE, C.LINE)
    add_textbox(
        slide,
        1.0,
        5.22,
        4.8,
        0.7,
        [
            "Why Logistic Regression?",
            "The notebook explains that Precision-Recall behaviour matters in screening because a missed malignant tumour is worse than a false alarm.",
            "LR was kept because it matched top-tier AUC while giving the best recall and the simplest deployment story.",
        ],
        font_size=12,
    )

    add_card(slide, 6.35, 1.35, 6.15, 4.85, C.WHITE, None)
    fit_picture(slide, ASSETS["roc_curves"], 6.55, 1.55, 5.75, 4.45)


def slide_explainability(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Explainability and Clinical Interpretability", "Why the prediction can be trusted and discussed", 10, total)
    add_card(slide, 0.65, 1.25, 6.3, 5.15, C.WHITE, None)
    fit_picture(slide, ASSETS["shap"], 0.9, 1.45, 5.8, 4.7)
    add_card(slide, 7.2, 1.35, 5.25, 5.0, C.SOFT_BLUE, C.BLUE)
    add_textbox(
        slide,
        7.5,
        1.6,
        4.65,
        4.45,
        [
            "Notebook interpretation",
            "- SHAP is treated as the gold standard because it explains per-sample feature contributions.",
            "- Positive SHAP impact pushes a case toward malignant; negative impact supports benign classification.",
            "Most important features",
            "- worst concave points: 15.90%",
            "- worst area: 14.70%",
            "- worst perimeter: 8.58%",
            "- mean concave points and mean concavity also rank highly",
            "- Patient-facing Z-scores turn these patterns into an individual report for doctors and patients.",
        ],
        font_size=12,
    )


def slide_robustness(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Robustness Checks and Validation", "Notebook analyses plus system testing", 11, total)
    add_card(slide, 0.65, 1.25, 6.45, 4.95, C.WHITE, None)
    fit_picture(slide, ASSETS["learning_curves"], 0.85, 1.45, 6.05, 4.45)
    add_textbox(
        slide,
        1.1,
        5.82,
        5.55,
        0.2,
        ["Learning curves show the main models converge with a small train/validation gap, so the selected solution generalises well."],
        font_size=11,
        align=PP_ALIGN.CENTER,
    )

    cards = [
        ("Threshold tuning", "The notebook states that threshold 0.5 is not always ideal in medicine. Higher-recall settings can be chosen when false negatives are especially dangerous.", C.SOFT_GOLD, C.GOLD, 7.35, 1.4),
        ("Calibration and significance", "Calibration curves test whether predicted probabilities are reliable. McNemar's test checks whether score differences are statistically real rather than luck.", C.SOFT_BLUE, C.BLUE, 7.35, 3.1),
        ("System tests", "10 API tests, security checks, 7 end-to-end scenarios, and 7 acceptance criteria all passed.", C.SOFT_GREEN, C.GREEN, 7.35, 4.82),
    ]
    for title, desc, fill, accent, x, y in cards:
        height = 1.45 if title != "System tests" else 1.0
        add_card(slide, x, y, 5.0, height, fill, accent)
        add_textbox(slide, x + 0.2, y + 0.18, 4.55, 0.25, [title], font_size=15, bold=True)
        add_textbox(slide, x + 0.2, y + 0.52, 4.55, height - 0.38, [desc], font_size=11)

    add_card(slide, 0.85, 6.12, 11.6, 0.28, C.NAVY, None)
    add_textbox(
        slide,
        1.0,
        6.16,
        11.2,
        0.12,
        ["Runtime from the report: StandardScaler <1 ms | Logistic Regression inference <1 ms | Z-score calculation <1 ms | Database insert ~3 ms | Full /api/predict ~12 ms"],
        font_size=10,
        color=C.WHITE,
        align=PP_ALIGN.CENTER,
    )


def slide_conclusion(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.LIGHT)
    add_header(slide, "Conclusion and Future Work", "Main message of the defence", 12, total)
    add_card(slide, 0.75, 1.35, 5.2, 4.9, C.WHITE, C.LINE)
    add_textbox(
        slide,
        1.0,
        1.65,
        4.65,
        4.0,
        [
            "Conclusion",
            "- Classical ML is highly effective on the WDBC tabular dataset.",
            "- Logistic Regression produced the best balance of recall, simplicity, and deployment readiness.",
            "- The thesis goes beyond modelling by delivering a working, role-based diagnostic support system.",
            "- SHAP and Z-scores make the output easier to review and communicate.",
        ],
        font_size=13,
    )
    add_card(slide, 6.35, 1.35, 2.85, 4.9, C.SOFT_RED, C.RED)
    add_textbox(
        slide,
        6.58,
        1.65,
        2.42,
        4.0,
        [
            "Limitations",
            "- Single benchmark dataset",
            "- Binary classification only",
            "- FNA features are pre-extracted",
            "- Prototype security still needs production hardening",
        ],
        font_size=12,
    )
    add_card(slide, 9.45, 1.35, 3.1, 4.9, C.SOFT_GREEN, C.GREEN)
    add_textbox(
        slide,
        9.7,
        1.65,
        2.55,
        4.0,
        [
            "Future work",
            "- Deep learning on FNA images",
            "- Multi-dataset validation",
            "- FHIR and EHR integration",
            "- PostgreSQL, TLS, bcrypt",
            "- Longitudinal patient tracking",
        ],
        font_size=12,
    )


def slide_thanks(prs: Presentation, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, C.NAVY)
    add_card(slide, 7.2, 1.05, 5.0, 4.9, C.WHITE, None)
    fit_picture(slide, ASSETS["fna"], 7.45, 1.32, 4.5, 4.3)
    fit_picture(slide, ASSETS["logo"], 10.96, 5.96, 0.8, 0.8)

    add_textbox(slide, 0.95, 1.55, 5.1, 0.62, ["Thank You"], font_size=34, color=C.WHITE, bold=True)
    add_textbox(slide, 0.98, 2.42, 4.9, 0.55, ["Questions and Discussion"], font_size=20, color=RGBColor(215, 228, 243))
    add_card(slide, 0.95, 3.42, 5.35, 1.35, RGBColor(23, 59, 99), RGBColor(53, 92, 125))
    add_textbox(
        slide,
        1.2,
        3.72,
        4.8,
        0.72,
        [
            "ENES DAGTASOGLU | Advisor: Yi Chen",
            "Wenzhou University | School of CS & AI",
            "Breast Cancer Detection System",
        ],
        font_size=15,
        color=C.WHITE,
    )
    add_footer(slide, 13, total)


def build_notes() -> str:
    sections = [
        ("Slide 1 - Title", "Open with the thesis title and immediately state the result: Logistic Regression reached 98.84% test accuracy and 100% recall for malignant cases."),
        ("Slide 2 - Overview", "Tell the panel you will move from motivation, to data and method, then results, validation, and future work."),
        ("Slide 3 - Background and Problem", "Emphasise that in cancer screening false negatives are the most dangerous error, so recall is central."),
        ("Slide 4 - Dataset and Feature Space", "Explain WDBC, the 569 cases, the 30 numerical features, and the meaning of mean, standard error, and worst-value descriptors."),
        ("Slide 5 - Methodology", "Describe the train/validation/test split, scaling, five models, 10-fold cross-validation, and tuning for SVM and Random Forest."),
        ("Slide 6 - Architecture", "Walk through the frontend, backend, and saved model, then explain the Admin, Doctor, and Patient roles."),
        ("Slide 7 - Interfaces", "Use the screenshots to show that the thesis is implemented as a real system, not just a notebook experiment."),
        ("Slide 8 - Model Comparison", "Point out that Logistic Regression leads on recall and F1 while SVM is only marginally ahead on AUC."),
        ("Slide 9 - Final Results", "State the held-out test metrics and explain why recall and Precision-Recall interpretation matter more than raw accuracy alone."),
        ("Slide 10 - Explainability", "Explain SHAP, feature importance, and patient-facing Z-scores as three layers of interpretability."),
        ("Slide 11 - Robustness and Testing", "Use the learning curves to argue good generalisation, then mention threshold tuning, calibration, McNemar's test, and system tests."),
        ("Slide 12 - Conclusion", "Summarise the thesis contribution, then acknowledge the main limitations and future work."),
        ("Slide 13 - Thank You", "Close and invite questions from the defence panel."),
    ]
    lines = ["Breast Cancer Defence Speaking Notes", "=" * 38, ""]
    for title, note in sections:
        lines.append(title)
        lines.append(note)
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    require_assets()
    with TemporaryDirectory(dir=ROOT) as tmp_dir:
        tmp = Path(tmp_dir)
        admin_crop = crop_image(ASSETS["admin"], tmp / "admin_crop.png", top_frac=0.18)
        patient_crop = crop_image(ASSETS["patient"], tmp / "patient_crop.png", top_frac=0.18)

        prs = build_presentation()
        total = 13
        slide_title(prs, admin_crop, patient_crop)
        slide_overview(prs, total)
        slide_background(prs, total)
        slide_dataset(prs, total)
        slide_method(prs, total)
        slide_architecture(prs, total)
        slide_interfaces(prs, total, admin_crop, patient_crop)
        slide_model_comparison(prs, total)
        slide_final_results(prs, total)
        slide_explainability(prs, total)
        slide_robustness(prs, total)
        slide_conclusion(prs, total)
        slide_thanks(prs, total)
        try:
            prs.save(str(OUTPUT_PPTX))
            saved_path = OUTPUT_PPTX
        except PermissionError:
            prs.save(str(OUTPUT_PPTX_FALLBACK))
            saved_path = OUTPUT_PPTX_FALLBACK

    OUTPUT_NOTES.write_text(build_notes(), encoding="utf-8")
    print(f"Created: {saved_path.name}")
    print(f"Created: {OUTPUT_NOTES.name}")


if __name__ == "__main__":
    main()
