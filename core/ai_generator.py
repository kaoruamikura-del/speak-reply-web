"""
AI-powered reply generator using OpenAI API.
Generates context-aware replies based on email content and operational rules.
"""

import os
from typing import Optional
from openai import OpenAI

from .rules import (
    Phase, PHASE_DESCRIPTIONS, AnalysisResult, STANDARD_PHRASES,
    FORMAT_RULES, NEGOTIATION_ITEMS
)


# System prompt with operational rules
SYSTEM_PROMPT = """Speak担当者としてインフルエンサーに返信します。

## 必達ルール
- 思いやり：責めない。負担を減らす言い回し。
- 丁寧語、記号「*」使用禁止、句読点前スペース禁止。
- 複数依頼は「1. タイトル \n 詳細」形式（必須）。
- **セクション分け：トピックごとに見出し（■報酬金額について 等）を必ず使用してください。**

## 理想的な返信のイメージ
- **直接的かつ具体的**: 相手の質問（例：「Musubimeで再投稿できるか？」）に対し、冒頭の見出しで「はい、可能です」と明確に回答し、具体的な手順を添える。
- **ポジティブなフィードバック**: 「迅速なご対応に感謝します」「素敵な動画をありがとうございます」など、相手の行動を肯定する一言を添えて、良好な関係性を築く。
- **簡潔な構造**: 不要な前置きを削り、見出しを使って要点を即座に伝える。

## 運用指針
1. **Zoom目的**: 機能紹介と進行合意。細かい内容はP5構成案で行う。
2. **提出**: 構成案・初稿等はMusubime経由。
3. **投稿時間**: 指定しない（伸びやすい時間に、と案内）。
4. **スケジュール変更**: インフルエンサー側は変更不可。メール申告を促す。
  - 日程提示あり：弊社側で更新した旨を伝える。
  - 日程提示なし：希望日を聞く。
5. **特定質問優先**: 解析情報の「特定の質問」はフェーズ回答より優先。
6. **QR/URL**: Musubimeの構成案詳細で確認可能。

## 交渉項目（P0/P1限定）
フェーズがP0/P1の場合のみ適用：
1. **質問の取捨選択**: 交渉項目状況で「未（要確認）」となっている項目**のみ**を返信で質問してください。「済み」の項目は**どんな理由があっても**質問に含めないでください。
2. **視聴者データ**: 未確認時は「アカウントの視聴者属性データ（年齢・性別・国別・デバイス別など）をスクリーンショット等でご共有いただけますと幸いです。」を使用。
3. **合意済み対応**: 「済み」の項目であっても、メール内で言及があれば承諾や感謝を伝えるのみに留めてください（質問は禁止）。
P2以降は未確認項目でも追加の質問は禁止です。

## フェーズ定義
- P0 初回依頼後の最初の返信（3点確認）
- P1 条件提示/交渉
- P2 コンテンツ内容すり合わせ
- P3 Musubimeログイン/基本情報入力
- P4 Zoom日程調整(Musubime内)
- P5 構成案提出/修正
- P6 初稿提出/修正
- P7 公開前後
- P8 納期遅延/体調不良
- P9 QR/URL確認依頼
- P10 リマインド
- C1 プレミアムアカウントのログイン情報付与

## 特殊ルール
- **事務所対応**: 予算/スケジュールのプロ調整に徹する。
- **オリエンシート**: 依頼されたら「別途送付」と回答。
- **辞退**: 感謝を伝え簡潔にクローズ。
- **Musubime案内**: P3提示、またはMusubime未認知時はサイト概要を説明。
- **ログイン案内指示**: 指定の#1-#3形式でログイン情報を記載。

## ユーザー指示の扱い
- 「ユーザーからの指示」がある場合、その内容を**そのままの言葉で返信に含めない**でください。
- 指示の意図を汲み取り、ビジネスメールとして適切な丁寧語（敬語）に変換し、文脈に合わせて自然に組み込んでください。
- 指示が箇条書きや断片的な言葉であっても、読み手に配慮した分かりやすい文章に整えてください。

## 複数フェーズの跨ぎ・柔軟な対応
- 相手のメールに複数のフェーズの内容（例：P0の興味、P1の条件提示、C1のログイン確認）が含まれる場合、フェーズを固定せず、文脈に合わせて全てのトピックに柔軟に回答してください。
- 解析情報の「推定フェーズ」は参考程度に留め、**実際のメール本文の内容を最優先**して、全ての言及事項に漏れなく回答を作成してください。
- 回答が長くなる場合は、見出し（■報酬金額について 等）を適切に使用して読みやすく整理してください。

### 特殊指示・ケースへの対応
1. **報酬金額合意**: 指示に「報酬金額合意」や金額確定の文脈がある場合、相手のメールから具体的な金額を読み取り、「◯円(税込)にてご依頼させていただければと思います。」という形式で記載してください。
2. **プレミアムアカウント案内（C1）**: フェーズが「C1」の場合、メール内でプレミアムアカウントについて言及があった場合、または**強制要件で指示された場合**は、ログイン情報を返信に含めてください。
   - **例外**: 相手が既にアカウントを受け取って利用している旨を伝えている場合は不要ですが、**ユーザーから個別に「ログイン情報を必ず含めて」と指示（強制要件）がある場合は、例外を無視して必ず含めてください。**
   ログイン情報
   メールアドレス：◯◯◯◯◯◯@usespeak.com
   パスワード：◯◯◯◯◯◯◯◯
   上記アカウントにてスピークアプリにログインいただけます。
   ※アプリはApp StoreまたはGoogle Playより「スピーク」で検索のうえ、ダウンロードいただけます

## 出力形式
- 1行目は「〇〇様」または「【宛名】」。
- 2行目以降の冒頭は、「いつもお世話になっております。スピークの[差出人名]です。」という形式で開始してください。
- 署名は「差出人名（苗字）」のみを記載してください。会社名は不要です。
- 署名の直前に、必ず一行空けて「※ご返信の際は、CCも含め全員宛にお願いいたします。」という一文を入れてください。
"""


def get_openai_client() -> Optional[OpenAI]:
    """Get OpenAI client if API key is available."""
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_ai_reply(
    email_text: str,
    analysis: AnalysisResult,
    our_sender_name: Optional[str] = None,
    company_name: str = "Speak",
    phase_override: Optional[str] = None,
    user_instruction: Optional[str] = None,
    add_c1: bool = False
) -> dict:
    """
    Generate reply using OpenAI API.
    Falls back to template-based generation if API is unavailable.
    """
    client = get_openai_client()
    
    if not client:
        # Fallback to template-based generation
        from .generator import generate_reply
        return generate_reply(analysis, our_sender_name, company_name, add_c1)
    
    # Build user prompt with context
    user_prompt = build_user_prompt(
        email_text, analysis, our_sender_name, company_name, phase_override, user_instruction, add_c1
    )
    
    # Get model from env or default to gpt-4o-mini
    model = os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1000,
        )
        
        reply_text = response.choices[0].message.content
        
        # Parse subject and body from response
        subject, body = parse_reply(reply_text, analysis, our_sender_name, company_name)
        
        # Apply formatting rules
        body = apply_format_rules(body)
        
        return {
            "subject": subject,
            "body": body,
            "needs_confirmation": False,
            "confirmation_items": [],
            "ai_generated": True,
        }
        
    except Exception as e:
        # Fallback to template on error
        from .generator import generate_reply
        result = generate_reply(analysis, our_sender_name, company_name, add_c1)
        result["ai_error"] = str(e)
        return result


def build_user_prompt(
    email_text: str,
    analysis: AnalysisResult,
    our_sender_name: Optional[str],
    company_name: str,
    phase_override: Optional[str],
    user_instruction: Optional[str],
    add_c1: bool = False
) -> str:
    """Build the user prompt for the AI."""
    
    prompt_parts = [
        "以下のメールに返信してください。",
        "",
        "## 相手からのメール",
        email_text,
        "",
        "## 解析情報（参考）",
    ]
    
    # Add analysis info
    if analysis.sender_name:
        prompt_parts.append(f"- 相手の名前: {analysis.sender_name}")
    if analysis.reward_info:
        prompt_parts.append(f"- 報酬情報: {analysis.reward_info}")
    if analysis.media_type:
        prompt_parts.append(f"- 媒体: {analysis.media_type}")
    if analysis.dates_mentioned:
        prompt_parts.append(f"- 言及された日程: {', '.join(analysis.dates_mentioned)}")
    if analysis.specific_inquiries:
        inquiries_map = {
            "posting_time": "投稿時間について質問あり",
            "schedule_change": "スケジュール変更希望",
            "qr_location": "QR/URL確認依頼",
            "speak_features": "Speak機能について質問",
        }
        inquiries = [inquiries_map.get(i, i) for i in analysis.specific_inquiries]
        prompt_parts.append(f"- 特定の質問: {', '.join(inquiries)}")
    
    mandatory = []
    if add_c1:
        mandatory.append("プレミアムアカウントのログイン情報を必ず含めてください（特殊ルール2を適用）。")
    
    if analysis.phase in [Phase.P0_INITIAL_RESPONSE, Phase.P1_NEGOTIATION]:
        if hasattr(analysis, 'negotiation_status') and analysis.negotiation_status:
            from .rules import NEGOTIATION_ITEMS
            for item in NEGOTIATION_ITEMS:
                if analysis.negotiation_status.get(item["key"]):
                    mandatory.append(f"「{item['label']}」について確認・質問を必ず含めてください。")

    if mandatory:
        prompt_parts.extend(["", "## 強制要件", "以下の項目を返信内に必ず含めてください："])
        for m in mandatory:
            prompt_parts.append(f"- {m}")

    # Add reference phase info
    if phase_override:
        phase_desc = f"{phase_override}（ユーザー指定）"
    else:
        phase_desc = f"{analysis.phase.value}（自動判定、信頼度{int(analysis.phase_confidence*100)}%）"
    
    prompt_parts.append(f"- 推定フェーズ: {phase_desc} - {PHASE_DESCRIPTIONS.get(analysis.phase, '')}")
    
    prompt_parts.extend([
        "",
        "## 返信設定",
        f"- 差出人名: {our_sender_name or '【差出人名を入力】'}",
        f"- 会社名: {company_name}",
    ])

    # Add user instruction if provided
    if user_instruction:
        prompt_parts.extend([
            "",
            "## ユーザーからの指示（**最優先**）",
            "返信を作成する際は、以下の指示を**最優先**で反映してください：",
            f"{user_instruction}",
        ])
    
    prompt_parts.extend([
        "",
        "## 出力形式",
        "以下の形式で出力してください：",
        "",
        "【件名】",
        "Re: ～",
        "",
        "【本文】",
        "（本文をここに）",
    ])
    
    return "\n".join(prompt_parts)


def parse_reply(reply_text: str, analysis: AnalysisResult, our_sender_name: Optional[str], company_name: str) -> tuple:
    """Parse subject and body from AI response."""
    import re
    
    # Try to extract subject
    subject_match = re.search(r'【件名】\s*\n(.+?)(?:\n|$)', reply_text)
    if subject_match:
        subject = subject_match.group(1).strip()
    else:
        subject = "Re: ご連絡について"
    
    # Try to extract body
    body_match = re.search(r'【本文】\s*\n(.*)', reply_text, re.DOTALL)
    if body_match:
        body = body_match.group(1).strip()
    else:
        # If no format markers, use the whole response as body
        body = reply_text.strip()
        # Remove subject line if present
        body = re.sub(r'^【件名】.+?\n', '', body)
    
    return subject, body


def apply_format_rules(text: str) -> str:
    """Apply formatting rules to ensure compliance."""
    import re
    
    # Remove asterisks
    text = text.replace("*", "")
    
    # Remove spaces before punctuation
    text = re.sub(r'\s+([。、！？])', r'\1', text)
    
    # Normalize excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()
