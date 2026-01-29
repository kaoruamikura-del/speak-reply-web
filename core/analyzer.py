"""
Email analyzer module - Parses incoming emails and extracts structured information.
"""

import re
from typing import Optional, Tuple
from .rules import (
    Phase, PHASE_KEYWORDS, SPECIFIC_INQUIRY_KEYWORDS,
    AnalysisResult, NEGOTIATION_ITEMS
)


def extract_names(email_text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract recipient name and sender name from email text.
    
    Returns:
        Tuple of (recipient_name, sender_name)
    """
    recipient_name = None
    sender_name = None
    
    lines = email_text.strip().split('\n')
    
    # Look for recipient name (usually at the beginning)
    # Patterns: 「〇〇様」「〇〇さん」「〇〇御中」
    recipient_patterns = [
        r'^(.{1,20}?)様\s*$',
        r'^(.{1,20}?)さま\s*$',
        r'^(.{1,20}?)さん\s*$',
        r'^(.{1,20}?)御中\s*$',
        r'^(.{1,20}?)様\n',
        r'^(.{1,20}?)さま\n',
    ]
    
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        for pattern in recipient_patterns:
            match = re.match(pattern, line)
            if match:
                recipient_name = match.group(1).strip()
                break
        if recipient_name:
            break
    
    # Look for sender name (usually at the end)
    # Patterns: 「〇〇より」「署名」「〇〇」at the end
    for line in reversed(lines[-10:]):  # Check last 10 lines
        line = line.strip()
        if not line:
            continue
        # Skip common closing phrases
        if any(phrase in line for phrase in ['よろしくお願い', 'お手数', '失礼', '敬具']):
            continue
        # Check if it looks like a name (short line at the end)
        if len(line) <= 20 and not any(c in line for c in ['。', '、', '！', '？']):
            sender_name = line
            break
    
    return recipient_name, sender_name


def extract_dates(email_text: str) -> list:
    """Extract mentioned dates from email text."""
    dates = []
    
    # Date patterns
    patterns = [
        r'(\d{1,2})月(\d{1,2})日',
        r'(\d{4})/(\d{1,2})/(\d{1,2})',
        r'(\d{1,2})/(\d{1,2})',
        r'(来週|再来週|今週)',
        r'(月曜|火曜|水曜|木曜|金曜|土曜|日曜)',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, email_text)
        for match in matches:
            if isinstance(match, tuple):
                dates.append(''.join(match))
            else:
                dates.append(match)
    
    return list(set(dates))


def detect_specific_inquiries(email_text: str) -> list:
    """Detect specific inquiries in the email."""
    inquiries = []
    
    for inquiry_type, keywords in SPECIFIC_INQUIRY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in email_text:
                inquiries.append(inquiry_type)
                break
    
    return list(set(inquiries))


def classify_phase(email_text: str) -> Tuple[Phase, float]:
    """
    Classify email into a phase (P0-P9).
    
    Returns:
        Tuple of (Phase, confidence score 0.0-1.0)
    """
    email_lower = email_text.lower()
    scores = {}
    
    for phase, keywords in PHASE_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword in email_text:
                score += 1
        if keywords:
            # Normalize by a fixed number (e.g., 2 matches = 100% confidence)
            scores[phase] = min(score / 2.0, 1.0)
        else:
            scores[phase] = 0.0
            
    # Boost P1 if numerical price is detected (e.g., "25万円", "10,000円")
    price_pattern = r'\d+(?:,\d+)*(?:万|千)?円'
    if re.search(price_pattern, email_text):
        scores[Phase.P1_NEGOTIATION] = max(scores.get(Phase.P1_NEGOTIATION, 0), 0.9)
    
    # Special handling for P0 (initial response)
    # Check if this looks like a first response to an offer
    p0_indicators = [
        "ご連絡ありがとう", "ご依頼ありがとう", "お声がけいただき",
        "興味", "前向き", "やってみたい", "検討",
    ]
    p0_score = sum(1 for ind in p0_indicators if ind in email_text)
    
    # If it looks like P0 but doesn't mention specific later-phase items
    late_phase_keywords = ["構成案", "初稿", "公開", "Musubime", "QR"]
    has_late_phase = any(kw in email_text for kw in late_phase_keywords)
    
    if p0_score >= 2 and not has_late_phase:
        scores[Phase.P0_INITIAL_RESPONSE] = 0.8
    
    # Find the highest scoring phase
    if not scores:
        return Phase.UNKNOWN, 0.0
    
    best_phase = max(scores, key=scores.get)
    best_score = scores[best_phase]
    
    # If confidence is too low, mark as unknown
    if best_score < 0.1:
        return Phase.UNKNOWN, best_score
    
    return best_phase, min(best_score, 1.0)


def check_negotiation_items(email_text: str) -> list:
    """Check which negotiation confirmation items are already addressed in the email."""
    addressed_items = []
    
    for item in NEGOTIATION_ITEMS:
        for keyword in item["keywords"]:
            if keyword in email_text:
                addressed_items.append(item["key"])
                break
    
    return addressed_items


def extract_reward_info(email_text: str) -> Optional[str]:
    """Extract reward/payment information from email."""
    patterns = [
        r'(\d{1,3}(?:,\d{3})*円)',
        r'(¥\d{1,3}(?:,\d{3})*)',
        r'(\d+万円)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, email_text)
        if match:
            return match.group(1)
    
    return None


def extract_media_type(email_text: str) -> Optional[str]:
    """Extract media type from email."""
    media_keywords = {
        "YouTube": ["YouTube", "youtube", "ユーチューブ", "動画"],
        "Instagram": ["Instagram", "インスタ", "IG"],
        "TikTok": ["TikTok", "ティックトック"],
        "Twitter": ["Twitter", "X", "ツイッター"],
    }
    
    for media, keywords in media_keywords.items():
        for keyword in keywords:
            if keyword in email_text:
                return media
    
    return None


def analyze_email(email_text: str) -> AnalysisResult:
    """
    Main analysis function - parses email and returns structured result.
    """
    # Extract basic information
    recipient_name, sender_name = extract_names(email_text)
    dates = extract_dates(email_text)
    specific_inquiries = detect_specific_inquiries(email_text)
    
    # Classify phase
    phase, confidence = classify_phase(email_text)
    
    # Initialize confirmation variables
    needs_confirmation = False
    confirmation_questions = []
    
    # If phase is P0 or P1, check which items still need confirmation
    negotiation_status = {}
    addressed = check_negotiation_items(email_text)
    
    for item in NEGOTIATION_ITEMS:
        is_addressed = item["key"] in addressed
        # Invert logic: True means "Suggest to include/ask" (because it's missing)
        negotiation_status[item["key"]] = not is_addressed
        
        # Add to confirmation questions ONLY for P0 and P1
        if phase in [Phase.P0_INITIAL_RESPONSE, Phase.P1_NEGOTIATION]:
            if not is_addressed:
                confirmation_questions.append(item["question"])
    
    # If confidence is low, ask for confirmation
    if confidence < 0.3:
        needs_confirmation = True
        confirmation_questions.append(
            f"メールのフェーズが判断しづらい状況です。{phase.value}として処理してよろしいでしょうか？"
        )
    
    # If phase is unknown, definitely need confirmation
    if phase == Phase.UNKNOWN:
        needs_confirmation = True
        confirmation_questions.append("メールの内容からフェーズを判定できませんでした。どのような返信が必要でしょうか？")
    
    return AnalysisResult(
        phase=phase,
        phase_confidence=confidence,
        recipient_name=recipient_name,
        sender_name=sender_name,
        requirements=[],
        dates_mentioned=dates,
        submission_status=None,
        reward_info=extract_reward_info(email_text),
        media_type=extract_media_type(email_text),
        secondary_usage=None,
        specific_inquiries=specific_inquiries,
        needs_user_confirmation=needs_confirmation,
        confirmation_questions=confirmation_questions,
        negotiation_status=negotiation_status,
        raw_email=email_text,
    )
