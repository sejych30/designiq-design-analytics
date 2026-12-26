# Original user-supplied local prototype; HTML escaping and CSV safeguards added in portfolio refresh.
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
import numpy as np
from datetime import datetime
import pytesseract
import cv2
import re
import os
import pandas as pd
from html import escape

st.set_page_config(
    page_title="DesignIQ | AI Design Analyst",
    page_icon="✨",
    layout="wide"
)

# -----------------------------
# Image analysis helper functions
# -----------------------------
def extract_text_from_image(image):
    """
    Extract readable text from uploaded design image using fast OCR.
    OCR may not be perfect for decorative Canva-style designs, so users can edit the detected text later.
    """
    image_rgb = image.convert("RGB")

    max_width = 1000
    width, height = image_rgb.size

    if width > max_width:
        new_height = int((max_width / width) * height)
        image_rgb = image_rgb.resize((max_width, new_height))

    image_array = np.array(image_rgb)

    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    gray = cv2.equalizeHist(gray)

    custom_config = r"--oem 3 --psm 6"

    try:
        extracted_text = pytesseract.image_to_string(gray, config=custom_config)
    except Exception:
        return ""

    extracted_text = re.sub(r"[^A-Za-z0-9\s'&!-]", " ", extracted_text)
    extracted_text = re.sub(r"\s+", " ", extracted_text).strip()

    return extracted_text


def analyse_extracted_text(text):
    """
    Analyse extracted or edited text for readability and communication quality.
    """
    if not text or len(text.strip()) < 3:
        return {
            "detected_text": "No clear readable text detected",
            "word_count": 0,
            "character_count": 0,
            "has_cta": False,
            "text_feedback": "No clear readable text was detected. If this design contains text, increase contrast, use a clearer font, or make the text larger.",
            "ocr_readability_score": 50
        }

    allowed_short_words = {
        "my", "me", "we", "go", "up", "to", "it", "is",
        "on", "in", "of", "at", "by", "us"
    }

    words = []

    for word in text.split():
        clean_word = re.sub(r"[^A-Za-z0-9'&!-]", "", word)

        if not re.search(r"[A-Za-z]", clean_word):
            continue

        if len(clean_word) >= 3:
            words.append(clean_word)
        elif clean_word.lower() in allowed_short_words:
            words.append(clean_word)

    cleaned_text = " ".join(words)

    if not cleaned_text:
        return {
            "detected_text": "No clear readable text detected",
            "word_count": 0,
            "character_count": 0,
            "has_cta": False,
            "text_feedback": "No clear readable text was detected. If this design contains text, increase contrast, use a clearer font, or make the text larger.",
            "ocr_readability_score": 50
        }

    word_count = len(words)
    character_count = len(cleaned_text)

    cta_keywords = [
        "buy", "shop", "join", "register", "book", "learn",
        "sign", "click", "order", "visit", "download",
        "subscribe", "apply", "get", "start", "reserve",
        "sale", "offer", "now", "today", "rsvp"
    ]

    lower_text = cleaned_text.lower()
    has_cta = any(keyword in lower_text for keyword in cta_keywords)

    if word_count <= 8:
        text_feedback = "The detected text is short and easy to scan."
        ocr_readability_score = 90
    elif word_count <= 25:
        text_feedback = "The detected text length is manageable, but the main message should remain visually clear."
        ocr_readability_score = 75
    elif word_count <= 45:
        text_feedback = "The design appears text-heavy. Consider shortening the message or splitting content into clear sections."
        ocr_readability_score = 60
    else:
        text_feedback = "The design is very text-heavy. Reduce text and highlight only the most important message."
        ocr_readability_score = 45

    if has_cta:
        ocr_readability_score += 5
    else:
        ocr_readability_score -= 5

    ocr_readability_score = int(np.clip(ocr_readability_score, 20, 100))

    return {
        "detected_text": cleaned_text,
        "word_count": word_count,
        "character_count": character_count,
        "has_cta": has_cta,
        "text_feedback": text_feedback,
        "ocr_readability_score": ocr_readability_score
    }


def resize_for_analysis(image, max_size=900):
    image = image.convert("RGB")
    image.thumbnail((max_size, max_size))
    return image


def calculate_contrast_score(image_array):
    grayscale = np.mean(image_array, axis=2)
    contrast = float(np.std(grayscale))
    score = int(np.clip((contrast / 75) * 100, 20, 100))
    return score


def calculate_visual_clutter_score(image_array):
    grayscale = np.mean(image_array, axis=2)

    diff_x = np.abs(np.diff(grayscale, axis=1))
    diff_y = np.abs(np.diff(grayscale, axis=0))

    edge_strength = (np.mean(diff_x) + np.mean(diff_y)) / 2

    clutter_level = np.clip((edge_strength / 35) * 100, 0, 100)
    cleanliness_score = int(100 - clutter_level)
    cleanliness_score = int(np.clip(cleanliness_score, 15, 100))

    return cleanliness_score, float(edge_strength)


def calculate_colour_variety_score(image_array):
    small = image_array[::8, ::8, :]
    quantised = (small // 32) * 32
    unique_colours = len(np.unique(quantised.reshape(-1, 3), axis=0))

    if unique_colours < 15:
        score = 60
    elif 15 <= unique_colours <= 80:
        score = 90
    elif 80 < unique_colours <= 140:
        score = 75
    else:
        score = 55

    return int(score), int(unique_colours)


def estimate_text_density_score(image_array):
    grayscale = np.mean(image_array, axis=2)

    dark_pixels = grayscale < 90
    dark_ratio = np.mean(dark_pixels)

    diff_x = np.abs(np.diff(grayscale, axis=1))
    diff_y = np.abs(np.diff(grayscale, axis=0))
    edge_strength = (np.mean(diff_x) + np.mean(diff_y)) / 2

    estimated_density = (dark_ratio * 70) + (edge_strength / 35 * 30)
    estimated_density = np.clip(estimated_density, 0, 100)

    score = int(100 - estimated_density)
    score = int(np.clip(score, 20, 100))

    return score, float(estimated_density)


def calculate_platform_fit_score(image, platform):
    width, height = image.size
    actual_ratio = width / height

    platform_ratios = {
        "Instagram Feed (4:5)": 4 / 5,
        "Instagram Story (9:16)": 9 / 16,
        "LinkedIn Post": 1.91 / 1,
        "Poster": 0.707,
        "Flyer": 0.707,
        "Presentation Slide": 16 / 9,
        "Resume": 0.707,
        "Email Newsletter": 0.75
    }

    target_ratio = platform_ratios.get(platform, 1)
    difference = abs(actual_ratio - target_ratio)

    score = int(100 - (difference / target_ratio) * 100)
    score = int(np.clip(score, 20, 100))

    return score, round(actual_ratio, 2), round(target_ratio, 2)


def calculate_readability_score(text_density_score, contrast_score, clutter_score):
    score = (text_density_score * 0.35) + (contrast_score * 0.35) + (clutter_score * 0.30)
    return int(np.clip(score, 20, 100))


def calculate_overall_score(text_density, readability, contrast, clutter, platform_fit, colour_score):
    score = (
        text_density * 0.18
        + readability * 0.22
        + contrast * 0.20
        + clutter * 0.18
        + platform_fit * 0.14
        + colour_score * 0.08
    )
    return int(np.clip(score, 20, 100))


def label_for_score(score):
    if score >= 85:
        return "Excellent", "purple"
    elif score >= 70:
        return "Good", "good"
    elif score >= 55:
        return "Needs Work", "warning"
    else:
        return "Poor", "danger"


def generate_goal_specific_recommendations(design_goal, scores):
    """
    Add recommendations based on the selected design goal.
    """
    working = []
    improve = []
    actions = []

    word_count = scores.get("word_count", 0)
    has_cta = scores.get("has_cta", False)
    readability = scores.get("readability", 0)
    contrast = scores.get("contrast", 0)

    if design_goal == "Promote Product":
        working.append("The analysis is focused on whether the design can support product promotion.")
        improve.append("The product benefit should be immediately clear to the viewer.")
        actions.append("Add a clear product value statement, such as what problem it solves or why someone should care.")

        if not has_cta:
            actions.append("Use a product-focused CTA such as 'Shop Now', 'Buy Now', 'Order Today', or 'View Collection'.")

        if word_count > 25:
            improve.append("For product promotion, too much copy can distract from the product itself.")
            actions.append("Keep the product name, main benefit, and CTA as the most visible text.")

    elif design_goal == "Increase Engagement":
        working.append("The design is being assessed for interaction and audience response.")
        improve.append("Engagement-focused designs should invite people to react, comment, share, or save.")
        actions.append("Add a question, emotional hook, poll-style phrase, or relatable line to encourage interaction.")

        if not has_cta:
            actions.append("Use an engagement CTA such as 'Comment below', 'Save this', 'Share with a friend', or 'What do you think?'.")

        if readability < 70:
            improve.append("If the message is hard to read, viewers may scroll past before engaging.")
            actions.append("Make the main hook larger and easier to read within the first few seconds.")

    elif design_goal == "Event Announcement":
        working.append("The analysis is focused on how clearly the event details are communicated.")
        improve.append("Event designs need the date, time, location, and action step to be instantly visible.")
        actions.append("Make the event name, date, time, and location visually separate from decorative elements.")

        if not has_cta:
            actions.append("Add an event CTA such as 'RSVP Now', 'Register Today', 'Book Your Spot', or 'Join Us'.")

        if word_count > 30:
            improve.append("Too much text can make event details harder to find.")
            actions.append("Prioritise only the essential event details and move extra information to the caption or description.")

    elif design_goal == "Personal Branding":
        working.append("The design is being assessed for clarity, consistency, and personal identity.")
        improve.append("Personal branding designs should clearly communicate personality, expertise, or point of view.")
        actions.append("Make sure the design has one clear message that reflects your personal style or professional niche.")

        if contrast < 70:
            improve.append("Low contrast can reduce the polished, professional feel of a personal brand design.")
            actions.append("Use stronger contrast so your name, title, or main message stands out clearly.")

        if word_count > 25:
            actions.append("Keep personal branding copy concise and memorable, like a strong headline or positioning statement.")

    elif design_goal == "Inform/Educate":
        working.append("The analysis is focused on whether the design explains information clearly.")
        improve.append("Educational designs need strong hierarchy so viewers know what to read first.")
        actions.append("Use a clear title, short supporting points, and visual grouping to make the information easier to absorb.")

        if word_count > 35:
            improve.append("The design may contain too much information for quick reading.")
            actions.append("Split dense information into numbered points, sections, or multiple slides/posts.")

        if readability < 75:
            actions.append("Increase font size and spacing so the educational content feels easier to follow.")

    elif design_goal == "Drive Clicks":
        working.append("The design is being assessed for conversion and click intent.")
        improve.append("Click-focused designs need a strong CTA and a clear reason to act now.")
        actions.append("Use a direct CTA such as 'Click to Learn More', 'Download Now', 'Start Today', or 'Get Access'.")

        if not has_cta:
            improve.append("No clear CTA was detected, which may reduce click-through performance.")
            actions.append("Add one strong CTA and place it where the viewer can easily notice it.")

        if contrast < 75:
            actions.append("Make the CTA area visually stronger using contrast, spacing, or a button-like layout.")

    return working, improve, actions


def generate_platform_specific_recommendations(platform, scores):
    """
    Add recommendations based on the selected platform.
    This makes feedback more contextual and product-like.
    """
    working = []
    improve = []
    actions = []

    platform_fit = scores.get("platform_fit", 0)
    word_count = scores.get("word_count", 0)
    readability = scores.get("readability", 0)
    contrast = scores.get("contrast", 0)
    clutter = scores.get("clutter", 0)
    has_cta = scores.get("has_cta", False)

    if platform == "Instagram Feed (4:5)":
        working.append("This is being reviewed for Instagram Feed, where quick visual impact matters.")
        improve.append("Instagram feed designs need a strong hook because users scroll quickly.")
        actions.append("Make the main headline readable on mobile and keep the most important message near the centre.")

        if platform_fit < 75:
            improve.append("The image may not fully match the ideal Instagram Feed portrait ratio.")
            actions.append("Use a 4:5 portrait layout so the post takes more space on the mobile feed.")

        if word_count > 25:
            actions.append("Move extra text into the caption and keep the post itself visually clean.")

    elif platform == "Instagram Story (9:16)":
        working.append("This is being reviewed for Instagram Story, where full-screen vertical viewing is important.")
        improve.append("Stories need large, readable text because viewers only look for a few seconds.")
        actions.append("Use a 9:16 vertical layout with a clear top-to-bottom visual flow.")

        if platform_fit < 75:
            improve.append("The design does not strongly match a vertical story format.")
            actions.append("Resize the design to 9:16 so it fills the story screen properly.")

        if not has_cta:
            actions.append("Add a story-friendly CTA such as 'Tap Here', 'DM Us', 'Swipe', or 'Link in Bio'.")

    elif platform == "LinkedIn Post":
        working.append("This is being reviewed for LinkedIn, where clarity and credibility matter.")
        improve.append("LinkedIn posts usually perform better when they look professional and easy to scan.")
        actions.append("Use a clean layout, professional tone, and a clear headline that communicates the main insight.")

        if clutter < 70:
            actions.append("Reduce decorative elements and make the design feel more polished and business-friendly.")

        if readability < 75:
            improve.append("The design may need stronger hierarchy for a professional audience.")
            actions.append("Make the headline, supporting text, and CTA visually distinct.")

    elif platform == "Poster":
        working.append("This is being reviewed as a poster, where distance readability matters.")
        improve.append("Posters need a clear main title that can be understood from far away.")
        actions.append("Make the title the largest element and ensure date, location, or key information is easy to find.")

        if word_count > 35:
            improve.append("The poster may contain too much text for quick viewing.")
            actions.append("Use fewer words and separate information into clear blocks.")

        if contrast < 75:
            actions.append("Increase contrast so the poster remains readable in physical or large-screen settings.")

    elif platform == "Flyer":
        working.append("This is being reviewed as a flyer, where people should understand the offer quickly.")
        improve.append("Flyers should have a clear headline, short details, and a visible action step.")
        actions.append("Use a bold title, short supporting copy, and one clear CTA.")

        if word_count > 40:
            improve.append("The flyer may feel too information-heavy.")
            actions.append("Move detailed information into smaller sections and keep the main message simple.")

        if not has_cta:
            actions.append("Add a CTA such as 'Call Now', 'Register', 'Visit Us', or 'Book Today'.")

    elif platform == "Presentation Slide":
        working.append("This is being reviewed as a presentation slide, where one clear idea per slide works best.")
        improve.append("Presentation slides should not feel like documents; they need simple hierarchy.")
        actions.append("Keep one main idea on the slide and move detailed explanation into speaker notes.")

        if word_count > 25:
            improve.append("This slide may have too much text for live presentation viewing.")
            actions.append("Reduce text and use short phrases, icons, or visual grouping.")

        if readability < 75:
            actions.append("Increase font size and spacing so the slide is readable from a distance.")

    elif platform == "Resume":
        working.append("This is being reviewed as a resume-style design, where professionalism and readability matter most.")
        improve.append("Resume designs need clean structure, consistent spacing, and easy scanning.")
        actions.append("Use clear section headings, consistent alignment, and avoid decorative clutter.")

        if clutter < 75:
            improve.append("The layout may feel too busy for a resume.")
            actions.append("Simplify the layout so experience, skills, and achievements are easy to read.")

        if contrast < 75:
            actions.append("Use stronger contrast between text and background to improve professional readability.")

    elif platform == "Email Newsletter":
        working.append("This is being reviewed as an email newsletter, where scannability and CTA placement matter.")
        improve.append("Newsletter designs should be easy to skim with clear sections and one main action.")
        actions.append("Use a clear header, short sections, and a visible CTA button-style area.")

        if not has_cta:
            improve.append("No CTA was detected, which is important for email engagement.")
            actions.append("Add a clear CTA such as 'Read More', 'Shop Now', 'Register', or 'Get Started'.")

        if word_count > 45:
            actions.append("Break long email content into sections with headings and spacing.")

    return working, improve, actions


def generate_recommendations(scores, design_goal, platform):
    working = []
    improve = []
    actions = []

    if scores["contrast"] >= 75:
        working.append("Strong contrast between visual elements")
    else:
        improve.append("Contrast may be too low")
        actions.append("Use stronger contrast between text and background")

    if scores["platform_fit"] >= 75:
        working.append("Good platform size fit")
    else:
        improve.append("Design size may not fit the selected platform well")
        actions.append("Resize the design closer to the platform’s recommended ratio")

    if scores["text_density"] >= 70:
        working.append("Text density is balanced")
    else:
        improve.append("Text density appears high")
        actions.append("Reduce unnecessary text and keep only the key message")

    if scores["clutter"] >= 70:
        working.append("Layout looks clean and not too cluttered")
    else:
        improve.append("The design may feel visually busy")
        actions.append("Add more whitespace and remove secondary elements")

    if scores["readability"] >= 75:
        working.append("Design appears readable overall")
    else:
        improve.append("Readability could be improved")
        actions.append("Use clearer hierarchy, larger headings, and simpler text blocks")

    if scores["colour"] >= 75:
        working.append("Colour palette looks visually balanced")
    else:
        improve.append("Colour usage may feel too flat or too busy")
        actions.append("Use a more consistent colour palette")

    if scores.get("word_count", 0) > 35:
        improve.append("The design contains too much text")
        actions.append("Shorten the copy and highlight only the most important message")

    if scores.get("word_count", 0) > 0 and not scores.get("has_cta", False):
        improve.append("No clear call-to-action was detected")
        actions.append("Add a clear CTA such as 'Shop Now', 'Register', or 'Learn More'")

    if scores.get("has_cta", False):
        working.append("A call-to-action was detected")

    goal_working, goal_improve, goal_actions = generate_goal_specific_recommendations(design_goal, scores)
    platform_working, platform_improve, platform_actions = generate_platform_specific_recommendations(platform, scores)

    working.extend(goal_working)
    working.extend(platform_working)

    improve.extend(goal_improve)
    improve.extend(platform_improve)

    actions.extend(goal_actions)
    actions.extend(platform_actions)

    if not working:
        working.append("The design has a clear starting structure")
    if not improve:
        improve.append("Only minor refinements are needed")
    if not actions:
        actions.append("Keep the current structure and test small improvements")

    return working[:6], improve[:6], actions[:6]


def save_analysis_to_csv(file_name, platform, design_goal, scores, working, improve, actions):
    """
    Save each completed design analysis to a CSV file.
    """
    output_folder = "data/processed"
    output_file = os.path.join(output_folder, "designiq_uploaded_analyses.csv")

    os.makedirs(output_folder, exist_ok=True)

    row = {
        "analysis_datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "file_name": file_name,
        "platform": platform,
        "design_goal": design_goal,
        "overall_score": scores["overall"],
        "text_balance_score": scores["text_density"],
        "readability_score": scores["readability"],
        "contrast_score": scores["contrast"],
        "layout_cleanliness_score": scores["clutter"],
        "platform_fit_score": scores["platform_fit"],
        "colour_score": scores["colour"],
        "visual_text_density_estimate": round(scores["estimated_density"], 2),
        "colour_variety": scores["unique_colours"],
        "actual_image_ratio": scores["actual_ratio"],
        "target_platform_ratio": scores["target_ratio"],
        "word_count": scores["word_count"],
        "character_count": scores["character_count"],
        "cta_detected": "Yes" if scores["has_cta"] else "No",
        "final_text_used": scores["detected_text"],
        "text_feedback": scores["text_feedback"],
        "whats_working_well": " | ".join(working),
        "what_to_improve": " | ".join(improve),
        "action_steps": " | ".join(actions)
    }

    # Escape user-influenced strings that spreadsheet software could treat as formulas.
    row = {
        key: ("'" + value if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")) else value)
        for key, value in row.items()
    }
    new_row_df = pd.DataFrame([row])

    if os.path.exists(output_file):
        existing_df = pd.read_csv(output_file)
        updated_df = pd.concat([existing_df, new_row_df], ignore_index=True)
    else:
        updated_df = new_row_df

    updated_df.to_csv(output_file, index=False)

    return output_file


def generate_html_report(file_name, platform, design_goal, scores, working, improve, actions):
    """
    Create a beautifully styled downloadable HTML report for the analysed design.
    """
    generated_time = datetime.now().strftime("%d %B %Y, %I:%M %p")

    working_html = "".join([f"<li>{escape(str(item))}</li>" for item in working])
    improve_html = "".join([f"<li>{escape(str(item))}</li>" for item in improve])
    actions_html = "".join([f"<li>{escape(str(item))}</li>" for item in actions])

    cta_status = "Yes ✅" if scores["has_cta"] else "No ⚠️"

    html_report = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>DesignIQ Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #fbf9ff 0%, #f8f2ff 50%, #ffffff 100%);
            color: #17142a;
            margin: 0;
            padding: 40px;
        }}

        .report-container {{
            max-width: 1000px;
            margin: auto;
            background: white;
            border-radius: 28px;
            padding: 42px;
            box-shadow: 0 18px 50px rgba(111, 66, 193, 0.15);
            border: 1px solid #eee4ff;
        }}

        .header {{
            text-align: center;
            margin-bottom: 35px;
        }}

        .logo {{
            font-size: 34px;
            font-weight: 900;
            color: #7c3aed;
            margin-bottom: 8px;
        }}

        .subtitle {{
            color: #6b6478;
            font-size: 16px;
        }}

        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
            margin-bottom: 30px;
        }}

        .meta-card {{
            background: #faf5ff;
            border: 1px solid #e9d5ff;
            border-radius: 18px;
            padding: 18px;
        }}

        .meta-label {{
            font-size: 12px;
            color: #6b6478;
            font-weight: 700;
            text-transform: uppercase;
            margin-bottom: 6px;
        }}

        .meta-value {{
            font-size: 16px;
            font-weight: 800;
            color: #24183f;
        }}

        .score-card {{
            text-align: center;
            background: linear-gradient(135deg, #7c3aed, #9333ea);
            color: white;
            border-radius: 26px;
            padding: 35px;
            margin-bottom: 32px;
        }}

        .score-number {{
            font-size: 72px;
            font-weight: 900;
            line-height: 1;
        }}

        .score-label {{
            font-size: 18px;
            font-weight: 700;
            margin-top: 10px;
        }}

        .section-title {{
            font-size: 24px;
            font-weight: 900;
            margin-top: 34px;
            margin-bottom: 16px;
            color: #17142a;
        }}

        .score-grid {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 14px;
        }}

        .mini-score {{
            background: #fbf9ff;
            border: 1px solid #eee4ff;
            border-radius: 18px;
            padding: 18px;
            text-align: center;
        }}

        .mini-score-title {{
            font-size: 13px;
            color: #6b6478;
            font-weight: 800;
            margin-bottom: 8px;
        }}

        .mini-score-value {{
            font-size: 28px;
            font-weight: 900;
            color: #7c3aed;
        }}

        .text-card {{
            background: #f6f0ff;
            border: 1px solid #e5d5ff;
            border-radius: 20px;
            padding: 22px;
            margin-bottom: 20px;
        }}

        .text-used {{
            background: white;
            border-radius: 14px;
            padding: 16px;
            border: 1px solid #eee4ff;
            font-size: 16px;
            font-weight: 700;
        }}

        .recommendation-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 18px;
            margin-top: 18px;
        }}

        .rec-card {{
            border-radius: 20px;
            padding: 22px;
            min-height: 270px;
        }}

        .green {{
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
        }}

        .orange {{
            background: #fff7ed;
            border: 1px solid #fed7aa;
        }}

        .report-purple {{
            background: #faf5ff;
            border: 1px solid #e9d5ff;
        }}

        .rec-card h3 {{
            margin-top: 0;
            font-size: 19px;
        }}

        li {{
            margin-bottom: 10px;
            line-height: 1.45;
        }}

        .insight {{
            background: #faf5ff;
            border: 1px solid #e9d5ff;
            border-radius: 20px;
            padding: 22px;
            line-height: 1.7;
        }}

        .footer {{
            text-align: center;
            margin-top: 42px;
            color: #6b6478;
            font-size: 13px;
        }}

        @media print {{
            body {{
                background: white;
                padding: 0;
            }}

            .report-container {{
                box-shadow: none;
                border: none;
            }}
        }}
    </style>
</head>

<body>
    <div class="report-container">

        <div class="header">
            <div class="logo">✨ DesignIQ</div>
            <div class="subtitle">AI-powered design feedback and recommendation report</div>
        </div>

        <div class="meta-grid">
            <div class="meta-card">
                <div class="meta-label">Generated On</div>
                <div class="meta-value">{generated_time}</div>
            </div>

            <div class="meta-card">
                <div class="meta-label">Design File</div>
                <div class="meta-value">{escape(str(file_name))}</div>
            </div>

            <div class="meta-card">
                <div class="meta-label">Platform</div>
                <div class="meta-value">{escape(str(platform))}</div>
            </div>

            <div class="meta-card">
                <div class="meta-label">Design Goal</div>
                <div class="meta-value">{escape(str(design_goal))}</div>
            </div>
        </div>

        <div class="score-card">
            <div class="score-number">{scores["overall"]}/100</div>
            <div class="score-label">Overall DesignIQ Score</div>
        </div>

        <div class="section-title">Score Breakdown</div>

        <div class="score-grid">
            <div class="mini-score">
                <div class="mini-score-title">Text Balance</div>
                <div class="mini-score-value">{scores["text_density"]}</div>
            </div>

            <div class="mini-score">
                <div class="mini-score-title">Readability</div>
                <div class="mini-score-value">{scores["readability"]}</div>
            </div>

            <div class="mini-score">
                <div class="mini-score-title">Contrast</div>
                <div class="mini-score-value">{scores["contrast"]}</div>
            </div>

            <div class="mini-score">
                <div class="mini-score-title">Layout Cleanliness</div>
                <div class="mini-score-value">{scores["clutter"]}</div>
            </div>

            <div class="mini-score">
                <div class="mini-score-title">Platform Fit</div>
                <div class="mini-score-value">{scores["platform_fit"]}</div>
            </div>
        </div>

        <div class="section-title">Text Analysis</div>

        <div class="text-card">
            <p><b>Final text used for analysis:</b></p>
            <div class="text-used">{escape(str(scores["detected_text"]))}</div>

            <p><b>Word Count:</b> {scores["word_count"]}</p>
            <p><b>CTA Detected:</b> {cta_status}</p>
            <p><b>Text Feedback:</b> {escape(str(scores["text_feedback"]))}</p>
        </div>

        <div class="section-title">AI Recommendations</div>

        <div class="recommendation-grid">
            <div class="rec-card green">
                <h3>What's Working Well ✅</h3>
                <ul>{working_html}</ul>
            </div>

            <div class="rec-card orange">
                <h3>What to Improve ⚠️</h3>
                <ul>{improve_html}</ul>
            </div>

            <div class="rec-card report-purple">
                <h3>Action Steps 💡</h3>
                <ul>{actions_html}</ul>
            </div>
        </div>

        <div class="section-title">DesignIQ Insight</div>

        <div class="insight">
            This design has a visual text-density estimate of <b>{scores["estimated_density"]:.1f}</b>,
            colour variety of <b>{scores["unique_colours"]}</b>, and image ratio of 
            <b>{scores["actual_ratio"]}</b> compared with the selected platform target ratio of 
            <b>{scores["target_ratio"]}</b>.
        </div>

        <div class="footer">
            Generated by DesignIQ · AI-powered design feedback and recommendation system
        </div>

    </div>
</body>
</html>
"""
    return html_report.strip()


def analyse_design(image, platform):
    analysis_image = resize_for_analysis(image.copy())
    image_array = np.array(analysis_image)

    contrast_score = calculate_contrast_score(image_array)
    clutter_score, edge_strength = calculate_visual_clutter_score(image_array)
    colour_score, unique_colours = calculate_colour_variety_score(image_array)
    text_density_score, estimated_density = estimate_text_density_score(image_array)
    platform_fit_score, actual_ratio, target_ratio = calculate_platform_fit_score(analysis_image, platform)

    visual_readability_score = calculate_readability_score(
        text_density_score,
        contrast_score,
        clutter_score
    )

    ocr_text = extract_text_from_image(image)
    text_analysis = analyse_extracted_text(ocr_text)

    readability_score = int(
        (visual_readability_score * 0.65) + (text_analysis["ocr_readability_score"] * 0.35)
    )

    overall_score = calculate_overall_score(
        text_density_score,
        readability_score,
        contrast_score,
        clutter_score,
        platform_fit_score,
        colour_score
    )

    scores = {
        "overall": overall_score,
        "text_density": text_density_score,
        "readability": readability_score,
        "visual_readability": visual_readability_score,
        "contrast": contrast_score,
        "clutter": clutter_score,
        "platform_fit": platform_fit_score,
        "colour": colour_score,
        "edge_strength": edge_strength,
        "unique_colours": unique_colours,
        "estimated_density": estimated_density,
        "actual_ratio": actual_ratio,
        "target_ratio": target_ratio,
        "detected_text": text_analysis["detected_text"],
        "word_count": text_analysis["word_count"],
        "character_count": text_analysis["character_count"],
        "has_cta": text_analysis["has_cta"],
        "text_feedback": text_analysis["text_feedback"],
        "ocr_readability_score": text_analysis["ocr_readability_score"]
    }

    return scores


# -----------------------------
# Custom CSS
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #fbf9ff 0%, #f8f2ff 45%, #ffffff 100%);
        color: #17142a;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-left: 3.5rem;
        padding-right: 3.5rem;
        max-width: 1450px;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f4ecff 100%);
        border-right: 1px solid #eadcff;
    }

    section[data-testid="stSidebar"] * {
        color: #24183f !important;
    }

    section[data-testid="stSidebar"] h2 {
        font-size: 28px !important;
        font-weight: 900 !important;
        margin-bottom: 0px !important;
    }

    section[data-testid="stSidebar"] h3 {
        font-size: 16px !important;
        font-weight: 750 !important;
        padding: 10px 12px;
        border-radius: 14px;
        margin-bottom: 4px;
    }

    section[data-testid="stSidebar"] h3:hover {
        background: #efe2ff;
    }

    .main-title {
        font-size: 38px;
        font-weight: 900;
        margin-bottom: 6px;
        color: #17142a;
        letter-spacing: -0.6px;
    }

    .subtitle {
        font-size: 17px;
        color: #6b6478;
        margin-bottom: 28px;
    }

    .section-title {
        font-size: 25px;
        font-weight: 900;
        margin-top: 14px;
        margin-bottom: 18px;
        color: #17142a;
    }

    .upload-card {
        background: rgba(255,255,255,0.94);
        padding: 26px;
        border-radius: 24px;
        border: 1px solid #eee4ff;
        box-shadow: 0 14px 40px rgba(111, 66, 193, 0.09);
        margin-bottom: 24px;
    }

    .metric-card {
        background: rgba(255,255,255,0.98);
        padding: 22px;
        border-radius: 22px;
        border: 1px solid #eee4ff;
        box-shadow: 0 8px 24px rgba(111, 66, 193, 0.08);
        text-align: center;
        min-height: 165px;
    }

    .metric-title {
        color: #5e5870;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .metric-value {
        font-size: 36px;
        font-weight: 900;
        color: #1f1f2e;
    }

    .metric-label {
        font-size: 14px;
        font-weight: 800;
        margin-top: 10px;
    }

    .good {
        color: #16a34a;
    }

    .warning {
        color: #f97316;
    }

    .danger {
        color: #e11d48;
    }

    .purple {
        color: #7c3aed;
    }

    .recommendation-card-green {
        background: #f0fdf4;
        padding: 22px;
        border-radius: 20px;
        border: 1px solid #bbf7d0;
        min-height: 270px;
        box-shadow: 0 8px 22px rgba(34, 197, 94, 0.06);
    }

    .recommendation-card-orange {
        background: #fff7ed;
        padding: 22px;
        border-radius: 20px;
        border: 1px solid #fed7aa;
        min-height: 270px;
        box-shadow: 0 8px 22px rgba(249, 115, 22, 0.06);
    }

    .recommendation-card-purple {
        background: #faf5ff;
        padding: 22px;
        border-radius: 20px;
        border: 1px solid #e9d5ff;
        min-height: 270px;
        box-shadow: 0 8px 22px rgba(124, 58, 237, 0.06);
    }

    .tip-card {
        background: #f6f0ff;
        padding: 18px 22px;
        border-radius: 18px;
        border: 1px solid #e5d5ff;
        margin-top: 14px;
        color: #3b2864;
    }

    .empty-card {
        background: rgba(255,255,255,0.95);
        padding: 32px;
        border-radius: 24px;
        border: 1px solid #eee4ff;
        box-shadow: 0 14px 40px rgba(111, 66, 193, 0.07);
        margin-top: 20px;
    }

    .recent-card {
        background: rgba(255,255,255,0.95);
        padding: 18px;
        border-radius: 18px;
        border: 1px solid #eee4ff;
        box-shadow: 0 8px 22px rgba(111, 66, 193, 0.05);
    }

    .small-note {
        color: #746b86;
        font-size: 13px;
    }

    div[data-testid="stFileUploader"] {
        background: rgba(255,255,255,0.85);
        border: 2px dashed #c9a8ff;
        border-radius: 22px;
        padding: 22px;
    }

    div[data-testid="stFileUploader"] section {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }

    div[data-testid="stFileUploader"] button {
        background: linear-gradient(90deg, #7c3aed, #9333ea) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 800 !important;
        padding: 0.6rem 1.2rem !important;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #7c3aed, #9333ea);
        color: white;
        border: none;
        padding: 0.8rem 1.5rem;
        border-radius: 14px;
        font-weight: 800;
        width: 100%;
        box-shadow: 0 10px 20px rgba(124, 58, 237, 0.25);
    }

    div.stButton > button:hover {
        background: linear-gradient(90deg, #6d28d9, #7e22ce);
        color: white;
        border: none;
        transform: translateY(-1px);
    }

    div[data-testid="stAlert"] {
        border-radius: 16px;
    }

    img {
        border-radius: 18px;
    }

    .stImage {
        display: flex;
        justify-content: center;
    }

    .sidebar-pro-card {
        background: rgba(255,255,255,0.85);
        padding: 18px;
        border-radius: 18px;
        border: 1px solid #e8d9ff;
        margin-top: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Session state
# -----------------------------
if "recent_analyses" not in st.session_state:
    st.session_state.recent_analyses = []

if "current_scores" not in st.session_state:
    st.session_state.current_scores = None

if "current_file_name" not in st.session_state:
    st.session_state.current_file_name = None

if "current_platform" not in st.session_state:
    st.session_state.current_platform = None

if "save_message" not in st.session_state:
    st.session_state.save_message = ""

# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.markdown("## ✨ DesignIQ")
    st.markdown("**AI Design Analyst**")
    st.markdown("---")
    st.markdown("### 🏠 Dashboard")
    st.markdown("### ➕ New Analysis")
    st.markdown("### 🕘 History")
    st.markdown("### 🔖 Saved Reports")
    st.markdown("### 🎨 Brand Kit")
    st.markdown("### ❔ How It Works")
    st.markdown("---")
    st.markdown(
        """
        <div class="sidebar-pro-card">
            <h4>Upgrade to Pro ✨</h4>
            <p class="small-note">Advanced insights, export reports, and priority support.</p>
            <p>✓ More AI credits</p>
            <p>✓ Export in high quality</p>
            <p>✓ Priority support</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# -----------------------------
# Header
# -----------------------------
st.markdown('<div class="main-title">Welcome back, Sejal 👋</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Upload a design and get AI-powered insights to make it more effective.</div>',
    unsafe_allow_html=True
)

# -----------------------------
# Upload + controls
# -----------------------------
st.markdown('<div class="upload-card">', unsafe_allow_html=True)

col_upload, col_preview, col_controls = st.columns([1.15, 1.05, 0.95])

with col_upload:
    st.markdown("### Upload your design")
    uploaded_file = st.file_uploader(
        "Drag and drop your design here",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )
    st.markdown('<p class="small-note">Supported formats: PNG, JPG, JPEG up to 10MB</p>', unsafe_allow_html=True)

with col_preview:
    st.markdown("### Design Preview")
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, width=320)
    else:
        st.info("Your uploaded design preview will appear here.")

with col_controls:
    st.markdown("### Analysis Settings")

    platform = st.selectbox(
        "Platform",
        [
            "Instagram Feed (4:5)",
            "Instagram Story (9:16)",
            "LinkedIn Post",
            "Poster",
            "Flyer",
            "Presentation Slide",
            "Resume",
            "Email Newsletter"
        ]
    )

    design_goal = st.selectbox(
        "Design Goal",
        [
            "Promote Product",
            "Increase Engagement",
            "Event Announcement",
            "Personal Branding",
            "Inform/Educate",
            "Drive Clicks"
        ]
    )

    analyse_clicked = st.button("✨ Analyse Design")

st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# Analysis output
# -----------------------------
if uploaded_file is not None and analyse_clicked:
    image = Image.open(uploaded_file)
    scores = analyse_design(image, platform)

    st.session_state.current_scores = scores
    st.session_state.current_file_name = uploaded_file.name
    st.session_state.current_platform = platform
    st.session_state.save_message = ""

    st.session_state.recent_analyses.insert(
        0,
        {
            "name": uploaded_file.name,
            "platform": platform,
            "score": scores["overall"],
            "time": datetime.now().strftime("%I:%M %p")
        }
    )

    st.session_state.recent_analyses = st.session_state.recent_analyses[:3]


if st.session_state.current_scores is not None:
    scores = st.session_state.current_scores

    st.markdown('<div class="section-title">Detected Text</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="tip-card">
            <b>Why this is editable:</b> OCR can struggle with stylised Canva-style designs, decorative fonts, and low-resolution screenshots. 
            Edit the detected text below if needed, and DesignIQ will use your corrected version for the final text analysis.
        </div>
        """,
        unsafe_allow_html=True
    )

    edited_text = st.text_area(
        "Edit detected text if needed",
        value="" if scores["detected_text"] == "No clear readable text detected" else scores["detected_text"],
        height=110,
        key="edited_detected_text"
    )

    final_text_analysis = analyse_extracted_text(edited_text)

    scores["detected_text"] = final_text_analysis["detected_text"]
    scores["word_count"] = final_text_analysis["word_count"]
    scores["character_count"] = final_text_analysis["character_count"]
    scores["has_cta"] = final_text_analysis["has_cta"]
    scores["text_feedback"] = final_text_analysis["text_feedback"]
    scores["ocr_readability_score"] = final_text_analysis["ocr_readability_score"]

    scores["readability"] = int(
        (scores["visual_readability"] * 0.65) + (scores["ocr_readability_score"] * 0.35)
    )

    scores["overall"] = calculate_overall_score(
        scores["text_density"],
        scores["readability"],
        scores["contrast"],
        scores["clutter"],
        scores["platform_fit"],
        scores["colour"]
    )

    working, improve, actions = generate_recommendations(scores, design_goal, platform)

    st.markdown('<div class="section-title">Your DesignIQ Score</div>', unsafe_allow_html=True)

    score_col, m1, m2, m3, m4, m5 = st.columns([1.1, 1, 1, 1, 1, 1])

    metric_data = [
        ("Text Balance", scores["text_density"]),
        ("Readability", scores["readability"]),
        ("Contrast", scores["contrast"]),
        ("Layout Cleanliness", scores["clutter"]),
        ("Platform Fit", scores["platform_fit"]),
    ]

    overall_label, overall_class = label_for_score(scores["overall"])

    with score_col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">Overall Score</div>
                <div class="metric-value {overall_class}">{scores["overall"]}</div>
                <div class="small-note">/100</div>
                <div class="metric-label {overall_class}">{overall_label} Design ✨</div>
                <p class="small-note">Based on image quality, platform fit, contrast, layout cleanliness, corrected text, design goal, and platform context.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    metric_columns = [m1, m2, m3, m4, m5]

    for col, (title, value) in zip(metric_columns, metric_data):
        label, label_class = label_for_score(value)
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">{title}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-label {label_class}">{label}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown('<div class="section-title">AI Recommendations</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="tip-card">
            <b>Design Goal Selected:</b> {escape(str(design_goal))}<br>
            <b>Platform Selected:</b> {escape(str(platform))}<br>
            Recommendations below are customised for both the design goal and platform.
        </div>
        """,
        unsafe_allow_html=True
    )

    rec1, rec2, rec3 = st.columns(3)

    with rec1:
        st.markdown(
            f"""
            <div class="recommendation-card-green">
                <h4>What's Working Well ✅</h4>
                {''.join([f'<p>• {escape(str(item))}</p>' for item in working])}
            </div>
            """,
            unsafe_allow_html=True
        )

    with rec2:
        st.markdown(
            f"""
            <div class="recommendation-card-orange">
                <h4>What to Improve ⚠️</h4>
                {''.join([f'<p>• {escape(str(item))}</p>' for item in improve])}
            </div>
            """,
            unsafe_allow_html=True
        )

    with rec3:
        st.markdown(
            f"""
            <div class="recommendation-card-purple">
                <h4>Action Steps 💡</h4>
                {''.join([f'<p>• {escape(str(item))}</p>' for item in actions])}
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        f"""
        <div class="tip-card">
            ✨ <b>DesignIQ insight:</b> This design has a visual text-density estimate of 
            <b>{scores["estimated_density"]:.1f}</b>, colour variety of 
            <b>{scores["unique_colours"]}</b>, and image ratio of 
            <b>{scores["actual_ratio"]}</b> compared with the selected platform target ratio of 
            <b>{scores["target_ratio"]}</b>.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="tip-card">
            <b>Final text used for analysis:</b> {escape(str(scores["detected_text"]))}<br><br>
            <b>Word count:</b> {scores["word_count"]}<br>
            <b>CTA detected:</b> {"Yes ✅" if scores["has_cta"] else "No ⚠️"}<br><br>
            <b>Text feedback:</b> {escape(str(scores["text_feedback"]))}
        </div>
        """,
        unsafe_allow_html=True
    )

    html_report = generate_html_report(
        st.session_state.current_file_name,
        st.session_state.current_platform,
        design_goal,
        scores,
        working,
        improve,
        actions
    )

    with st.expander("Preview Beautiful DesignIQ Report"):
        components.html(html_report, height=700, scrolling=True)

    download_file_name = f"designiq_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

    st.download_button(
        label="📄 Download Beautiful DesignIQ Report",
        data=html_report.encode("utf-8"),
        file_name=download_file_name,
        mime="text/html"
    )

    st.markdown('<div class="section-title">Save Analysis</div>', unsafe_allow_html=True)

    save_col_1, save_col_2 = st.columns([1, 2])

    with save_col_1:
        save_clicked = st.button("💾 Save Analysis to CSV")

    with save_col_2:
        st.markdown(
            """
            <div class="tip-card">
                Saves this completed audit into <b>data/processed/designiq_uploaded_analyses.csv</b> 
                so DesignIQ can build a dataset of uploaded design analyses.
            </div>
            """,
            unsafe_allow_html=True
        )

    if save_clicked:
        saved_file_path = save_analysis_to_csv(
            st.session_state.current_file_name,
            st.session_state.current_platform,
            design_goal,
            scores,
            working,
            improve,
            actions
        )

        st.session_state.save_message = f"✅ Analysis saved successfully to {saved_file_path}"

    if st.session_state.save_message:
        st.success(st.session_state.save_message)

    st.markdown('<div class="section-title">Recent Analyses</div>', unsafe_allow_html=True)

    recent_cols = st.columns(3)

    for col, item in zip(recent_cols, st.session_state.recent_analyses):
        with col:
            st.markdown(
                f"""
                <div class="recent-card">
                    <h4>{escape(str(item["name"]))}</h4>
                    <p class="small-note">{escape(str(item["platform"]))}</p>
                    <p><b>Score:</b> {item["score"]}/100</p>
                    <p class="small-note">Analysed at {escape(str(item["time"]))}</p>
                </div>
                """,
                unsafe_allow_html=True
            )


elif uploaded_file is None:
    st.session_state.current_scores = None
    st.session_state.current_file_name = None
    st.session_state.current_platform = None
    st.session_state.save_message = ""

    st.markdown(
        """
        <div class="empty-card">
            <h3>Start a new design analysis ✨</h3>
            <p>Upload a design image to generate your DesignIQ score and recommendations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )