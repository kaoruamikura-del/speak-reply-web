"""
Reply generator module - Generates appropriate email replies based on analysis.
"""

import re
from typing import Optional
from .rules import (
    Phase, PHASE_DESCRIPTIONS, AnalysisResult, STANDARD_PHRASES,
    FORMAT_RULES, NEGOTIATION_ITEMS
)


def format_reply(text: str) -> str:
    """Apply formatting rules to the reply text."""
    # Remove asterisks
    if FORMAT_RULES.get("no_asterisk"):
        text = text.replace("*", "")
    
    # Remove spaces before punctuation
    if FORMAT_RULES.get("no_space_before_punctuation"):
        text = re.sub(r'\s+([。、！？])', r'\1', text)
    
    # Ensure proper newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def generate_subject(analysis: AnalysisResult, our_sender_name: Optional[str] = None) -> str:
    """Generate reply subject line."""
    phase = analysis.phase
    
    subject_templates = {
        Phase.P0_INITIAL_RESPONSE: "Re: PR案件のご依頼について",
        Phase.P1_NEGOTIATION: "Re: PR案件条件のご確認",
        Phase.P2_CONTENT_ALIGNMENT: "Re: コンテンツ内容のすり合わせ",
        Phase.P3_MUSUBIME_LOGIN: "Re: Musubimeご利用について",
        Phase.P4_ZOOM_SCHEDULING: "Re: Zoom打ち合わせ日程のご連絡",
        Phase.P5_DRAFT_SUBMISSION: "Re: 構成案について",
        Phase.P6_FIRST_DRAFT: "Re: 初稿のご確認",
        Phase.P7_PUBLICATION: "Re: 公開について",
        Phase.P8_DELAY: "Re: スケジュールにつきまして",
        Phase.P9_QR_URL_INQUIRY: "Re: QRコード/URLについて",
        Phase.P10_REMINDER: "Re: ご確認のお願い",
        Phase.C1_PREMIUM_ACCOUNT: "Re: プレミアムアカウントのログイン情報について",
        Phase.UNKNOWN: "Re: ご連絡について",
    }
    
    return subject_templates.get(phase, "Re: ご連絡について")


def generate_greeting(analysis: AnalysisResult, our_sender_name: Optional[str] = None) -> str:
    """Generate greeting line."""
    recipient_in_reply = analysis.sender_name  # The person who sent us the email
    sender_intro = f"スピークの{our_sender_name or '【差出人名】'}です。"
    
    if recipient_in_reply:
        return f"{recipient_in_reply}様\n\nいつもお世話になっております。{sender_intro}"
    return f"【宛名】様\n\nいつもお世話になっております。{sender_intro}"


def generate_closing(our_sender_name: Optional[str], company_name: str = "Speak") -> str:
    """Generate closing signature."""
    closing = f"\n{STANDARD_PHRASES['closing']}\n\n何卒よろしくお願いいたします。"
    closing += f"\n\n{STANDARD_PHRASES['cc_instruction']}"
    
    if our_sender_name:
        closing += f"\n\n{our_sender_name}"
    else:
        closing += f"\n\n【差出人名】"
    
    return closing


def generate_p0_response(analysis: AnalysisResult) -> str:
    """Generate P0 response - initial response with 3 confirmation items."""
    body = STANDARD_PHRASES["thanks"]
    body += "\nPR案件にご興味をお持ちいただき、誠にありがとうございます。\n\n"
    
    # Build confirmation request from negotiation_status
    missing_items = [
        item for item in NEGOTIATION_ITEMS 
        if analysis.negotiation_status.get(item["key"])
    ]
    
    if missing_items:
        body += "つきましては、以下の点についてお伺いできますと幸いです。\n\n"
        for i, item in enumerate(missing_items, 1):
            body += f"{i}. {item['question']}\n"
        body += "\n"
    
    # Add information about provided items
    if analysis.reward_info:
        body += f"ご報酬について{analysis.reward_info}とのこと、承知いたしました。\n"
    
    body += STANDARD_PHRASES["zoom_required"]
    
    return body


def generate_p1_response(analysis: AnalysisResult) -> str:
    """Generate P1 response - negotiation."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n条件についてご確認いただきありがとうございます。\n\n"
    
    if analysis.reward_info:
        body += f"ご報酬について{analysis.reward_info}にて承知いたしました。\n"
    
    if analysis.media_type:
        body += f"媒体は{analysis.media_type}でのご投稿とのこと、承知いたしました。\n"
    
    body += "\n" + STANDARD_PHRASES["zoom_required"]
    
    return body


def generate_p2_response(analysis: AnalysisResult) -> str:
    """Generate P2 response - Content alignment."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\nコンテンツの内容についてご確認いただきありがとうございます。\n\n"
    body += "ご相談いただいた点につきまして、認識のすり合わせをさせていただければと存じます。\n\n"
    body += "（詳細な回答を入力してください）\n\n"
    body += "ご確認のほど、よろしくお願いいたします。"
    
    return body


def generate_p3_response(analysis: AnalysisResult) -> str:
    """Generate P3 response - Musubime login questions."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n弊社ではPR進行をスムーズに行うため、PR管理サイト「Musubime」を使用しております。\n"
    body += "こちらのサイト上で、構成案・初稿の提出日の設定や、実際の提出を一括して行うことができます。\n\n"
    body += "つきましては、下記よりログインを行っていただけますでしょうか。\n"
    body += "（ログイン情報・URLをここに記載してください）\n\n"
    body += "ご不明な点がございましたら、お気軽にお知らせください。"
    
    return body


def generate_p4_response(analysis: AnalysisResult) -> str:
    """Generate P4 response - Zoom scheduling (via Musubime)."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n打ち合わせの日程についてご連絡いただきありがとうございます。\n\n"
    
    if analysis.dates_mentioned:
        dates_str = "、".join(analysis.dates_mentioned)
        body += f"ご提示いただいた日程（{dates_str}）にて、Musubimeよりご予約をお願いできますでしょうか。\n\n"
    else:
        body += "Musubimeよりご希望の日時をご予約いただけますと幸いです。\n\n"
    
    body += "Musubimeへのログイン方法がご不明な場合は、お気軽にお知らせください。"
    
    return body


def generate_p5_response(analysis: AnalysisResult) -> str:
    """Generate P5 response - draft submission."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n構成案のご提出ありがとうございます。\n\n"
    body += "内容を確認させていただき、QRコードおよびPR用URLを添付のうえ、Musubime上で返却させていただきます。\n\n"
    body += STANDARD_PHRASES["musubime_submission"]
    
    return body


def generate_p6_response(analysis: AnalysisResult) -> str:
    """Generate P6 response - first draft."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n初稿をご提出いただきありがとうございます。\n\n"
    body += "内容を確認させていただき、Musubime上で返却させていただきます。\n\n"
    body += "YouTube限定公開リンクでのご共有ありがとうございます。"
    
    return body


def generate_p7_response(analysis: AnalysisResult) -> str:
    """Generate P7 response - publication."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\n公開についてご連絡いただきありがとうございます。\n\n"
    
    # Check for specific inquiries about posting time
    if "posting_time" in analysis.specific_inquiries:
        body += STANDARD_PHRASES["posting_time"] + "\n\n"
    
    body += "公開URLは、公開後にMusubime上でご提出をお願いいたします。"
    
    return body


def generate_p8_response(analysis: AnalysisResult) -> str:
    """Generate P8 response - delay/health issues."""
    body = "お忙しい中ご連絡いただきありがとうございます。\n\n"
    body += "ご状況についてお知らせいただき、誠にありがとうございます。"
    body += "体調を崩されているとのこと、どうぞご無理をなさらずお大事になさってください。\n\n"
    body += "スケジュールにつきましては、ご回復後の目処がつきましたらお知らせいただけますと幸いです。\n\n"
    body += STANDARD_PHRASES["schedule_change"]
    
    return body


def generate_p9_response(analysis: AnalysisResult) -> str:
    """Generate P9 response - QR/URL inquiry."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\nQRコード/URLについてお問い合わせいただきありがとうございます。\n\n"
    body += STANDARD_PHRASES["qr_url_location"] + "\n\n"
    body += STANDARD_PHRASES["qr_url_not_visible"]
    
    return body


def generate_p10_response(analysis: AnalysisResult) -> str:
    body = STANDARD_PHRASES["consideration"]
    body += "ご確認のお願いをさせていただきます。\n\n"
    body += "先日ご連絡させていただいた件につきまして、進捗はいかがでしょうか。\n\n"
    body += "ご不明な点やご質問がございましたら、お気軽にお知らせください。"
    
    return body


def generate_c1_response(analysis: AnalysisResult) -> str:
    """Generate C1 response - premium account info."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\nプレミアムアカウントのログイン情報をお送りいたします。\n\n"
    body += "ログイン情報\n"
    body += "メールアドレス：◯◯◯◯◯◯@usespeak.com\n"
    body += "パスワード：◯◯◯◯◯◯◯◯\n"
    body += "上記アカウントにてスピークアプリにログインいただけます。\n"
    body += "※アプリはApp StoreまたはGoogle Playより「スピーク」で検索のうえ、ダウンロードいただけます\n\n"
    body += "ご確認のほどよろしくお願いいたします。"
    
    return body


def generate_unknown_response(analysis: AnalysisResult) -> str:
    """Generate response for unknown phase."""
    body = STANDARD_PHRASES["thanks"]
    body += "\n\nご連絡ありがとうございます。\n\n"
    body += "【※フェーズが判定できませんでした。内容をご確認の上、適切な返信をご作成ください。】"
    
    return body


# Phase to generator function mapping
PHASE_GENERATORS = {
    Phase.P0_INITIAL_RESPONSE: generate_p0_response,
    Phase.P1_NEGOTIATION: generate_p1_response,
    Phase.P2_CONTENT_ALIGNMENT: generate_p2_response,
    Phase.P3_MUSUBIME_LOGIN: generate_p3_response,
    Phase.P4_ZOOM_SCHEDULING: generate_p4_response,
    Phase.P5_DRAFT_SUBMISSION: generate_p5_response,
    Phase.P6_FIRST_DRAFT: generate_p6_response,
    Phase.P7_PUBLICATION: generate_p7_response,
    Phase.P8_DELAY: generate_p8_response,
    Phase.P9_QR_URL_INQUIRY: generate_p9_response,
    Phase.P10_REMINDER: generate_p10_response,
    Phase.C1_PREMIUM_ACCOUNT: generate_c1_response,
    Phase.UNKNOWN: generate_unknown_response,
}


def handle_specific_inquiries(analysis: AnalysisResult, body: str) -> str:
    """Add responses for specific inquiries."""
    additions = []
    
    if "posting_time" in analysis.specific_inquiries:
        if STANDARD_PHRASES["posting_time"] not in body:
            additions.append(f"\n\n投稿時間について: {STANDARD_PHRASES['posting_time']}")
    
    if "schedule_change" in analysis.specific_inquiries:
        if analysis.dates_mentioned:
            phrase = STANDARD_PHRASES["schedule_change_with_date"]
        else:
            phrase = STANDARD_PHRASES["schedule_change_no_date"]
        
        if phrase not in body:
            additions.append(f"\n\nスケジュール変更について: {phrase}")
    
    if "qr_location" in analysis.specific_inquiries:
        if STANDARD_PHRASES["qr_url_location"] not in body:
            additions.append(f"\n\nQRコード/URLについて: {STANDARD_PHRASES['qr_url_location']}")
    
    return body + "".join(additions)


def generate_reply(
    analysis: AnalysisResult,
    our_sender_name: Optional[str] = None,
    company_name: str = "Speak",
    add_c1: bool = False
) -> dict:
    """Generate reply based on analysis."""
    # Check if sender name is needed
    needs_sender = False
    if not our_sender_name:
        needs_sender = True
    
    # Generate components
    subject = generate_subject(analysis, our_sender_name)
    greeting = generate_greeting(analysis, our_sender_name)
    
    # Get phase-specific generator
    generator = PHASE_GENERATORS.get(analysis.phase, generate_unknown_response)
    body_content = generator(analysis)
    
    # Handle specific inquiries
    body_content = handle_specific_inquiries(analysis, body_content)
    
    # Add C1 content if requested and not already the primary phase
    if add_c1 and analysis.phase != Phase.C1_PREMIUM_ACCOUNT:
        body_content += f"\n\n{generate_c1_response(analysis)}"
    
    # Generate closing
    closing = generate_closing(our_sender_name, company_name)
    
    # Combine all parts
    full_body = f"{greeting}\n\n{body_content}{closing}"
    
    # Apply formatting rules
    full_body = format_reply(full_body)
    
    # Build result
    result = {
        "subject": subject,
        "body": full_body,
        "needs_confirmation": analysis.needs_user_confirmation or needs_sender,
        "confirmation_items": [],
    }
    
    if needs_sender:
        result["confirmation_items"].append("差出人名を入力してください")
    
    if analysis.confirmation_questions:
        result["confirmation_items"].extend(analysis.confirmation_questions)
    
    return result
