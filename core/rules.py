"""
Phase definitions and rule constants for email classification.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Phase(Enum):
    """Email phase classification P0-P10"""
    P0_INITIAL_RESPONSE = "P0"      # 初回依頼後の最初の返信
    P1_NEGOTIATION = "P1"           # 条件提示/交渉
    P2_CONTENT_ALIGNMENT = "P2"     # コンテンツ内容すり合わせ
    P3_MUSUBIME_LOGIN = "P3"        # Musubimeログイン/基本情報入力
    P4_ZOOM_SCHEDULING = "P4"       # Zoom日程調整(Musubime内)
    P5_DRAFT_SUBMISSION = "P5"      # 構成案提出/修正
    P6_FIRST_DRAFT = "P6"           # 初稿提出/修正
    P7_PUBLICATION = "P7"           # 公開前後
    P8_DELAY = "P8"                 # 納期遅延/体調不良
    P9_QR_URL_INQUIRY = "P9"        # QR/URL確認依頼
    P10_REMINDER = "P10"            # リマインド
    C1_PREMIUM_ACCOUNT = "C1"       # プレミアムアカウントのログイン情報付与
    UNKNOWN = "UNKNOWN"             # 判定不能


PHASE_DESCRIPTIONS = {
    Phase.P0_INITIAL_RESPONSE: "初回依頼後の最初の返信（報酬・視聴者データ・コンテンツ案の3点確認）",
    Phase.P1_NEGOTIATION: "条件提示/交渉（媒体・二次利用・税別税込など）",
    Phase.P2_CONTENT_ALIGNMENT: "コンテンツ内容すり合わせ",
    Phase.P3_MUSUBIME_LOGIN: "Musubimeログイン/基本情報入力の質問",
    Phase.P4_ZOOM_SCHEDULING: "Zoom日程調整(Musubime内)",
    Phase.P5_DRAFT_SUBMISSION: "構成案提出/修正（Musubime経由）",
    Phase.P6_FIRST_DRAFT: "初稿提出/修正（YouTube限定公開リンク）",
    Phase.P7_PUBLICATION: "公開前後（限定公開切替・URL差し替え・投稿報告）",
    Phase.P8_DELAY: "納期遅延/体調不良（配慮＋目処確認＋日程変更はメール申告）",
    Phase.P9_QR_URL_INQUIRY: "QR/URL確認依頼",
    Phase.P10_REMINDER: "リマインド（未提出/未返信）",
    Phase.C1_PREMIUM_ACCOUNT: "プレミアムアカウントのログイン情報付与",
    Phase.UNKNOWN: "判定不能（ユーザー確認が必要）",
}


# Classification keywords for each phase
PHASE_KEYWORDS = {
    Phase.P0_INITIAL_RESPONSE: [
        "ご連絡ありがとう", "ご依頼ありがとう", "お声がけいただき",
        "ご紹介いただき", "お話ありがとう", "ご提案ありがとう",
        "興味があります", "前向きに検討", "やってみたい",
    ],
    Phase.P1_NEGOTIATION: [
        "報酬", "金額", "予算", "ギャラ", "費用", "税込", "税別",
        "二次利用", "使用権", "媒体", "YouTube", "Instagram", "TikTok",
        "条件", "交渉", "オリエンシート", "企画書", "二次利用費", "使用料",
        "お受けします", "提示", "検討させていただきます",
    ],
    Phase.P2_CONTENT_ALIGNMENT: [
        "コンテンツの内容", "企画の内容", "方向性のすり合わせ", "構成の相談", "台本の相談",
        "内容の確認", "構成案の前", "動画の内容",
    ],
    Phase.P3_MUSUBIME_LOGIN: [
        "Musubime", "ログイン", "登録", "アカウント", "基本情報",
        "入力方法", "操作", "入れない", "パスワード", "ID", "ログインできない",
    ],
    Phase.P4_ZOOM_SCHEDULING: [
        "Zoom", "打ち合わせ", "ミーティング", "日程", "予定",
        "空いている", "都合", "お時間", "面談", "ビデオ通話",
    ],
    Phase.P5_DRAFT_SUBMISSION: [
        "構成案", "企画案", "台本", "シナリオ", "内容案",
        "提出", "確認お願い", "ご確認", "フィードバック", "修正", "反映",
    ],
    Phase.P6_FIRST_DRAFT: [
        "初稿", "動画", "限定公開", "YouTube", "リンク",
        "映像", "編集", "チェック",
    ],
    Phase.P7_PUBLICATION: [
        "公開", "アップ", "投稿", "URL", "完了", "差し替え",
        "報告", "お知らせ",
    ],
    Phase.P8_DELAY: [
        "遅延", "遅れ", "間に合わ", "体調", "病気", "入院",
        "延期", "すみません", "申し訳", "お詫び",
    ],
    Phase.P9_QR_URL_INQUIRY: [
        "QRコード", "QR", "PR用URL", "リンク", "どこ",
        "確認できない", "見つから", "場所",
    ],
    Phase.P10_REMINDER: [
        "リマインド", "催促", "その後", "進捗", "いかがでしょうか",
    ],
    Phase.C1_PREMIUM_ACCOUNT: [
        "プレミアムアカウント", "ログイン情報", "アカウント付与",
        "プレミアム", "付与", "ログイン", "パスワード", "提供", "使えるように", "垢",
    ],
}


# Keywords indicating they already have access (don't send login info)
ALREADY_HAVE_ACCOUNT_KEYWORDS = [
    "ありがとうございました", "ありがとうございます", "ログインできました",
    "ログインできました", "試しております", "試しています", "使っております",
    "確認できました", "届きました", "受領しました",
]


# Keywords that indicate specific requests
SPECIFIC_INQUIRY_KEYWORDS = {
    "posting_time": ["投稿時間", "何時", "時間帯", "いつ投稿", "アップする時間"],
    "schedule_change": ["日程変更", "スケジュール変更", "予定変更", "日にち変更", "提出日", "日付", "変更して", "アップデート", "延期", "後ろ倒し", "スケジュールの変更", "日程の変更", "日付を"],
    "speak_features": ["スピークの機能", "アプリの機能", "どんな機能", "使い方"],
    "qr_location": ["QRコード", "QRはどこ", "URLはどこ", "リンクはどこ"],
}


@dataclass
class AnalysisResult:
    """Result of email analysis"""
    phase: Phase
    phase_confidence: float  # 0.0 to 1.0
    recipient_name: Optional[str] = None
    sender_name: Optional[str] = None
    requirements: list = None
    dates_mentioned: list = None
    submission_status: Optional[str] = None
    reward_info: Optional[str] = None
    media_type: Optional[str] = None
    secondary_usage: Optional[str] = None
    specific_inquiries: list = None
    needs_user_confirmation: bool = False
    confirmation_questions: list = None
    negotiation_status: dict = None  # {key: bool}
    raw_email: str = ""

    def __post_init__(self):
        if self.requirements is None:
            self.requirements = []
        if self.dates_mentioned is None:
            self.dates_mentioned = []
        if self.specific_inquiries is None:
            self.specific_inquiries = []
        if self.confirmation_questions is None:
            self.confirmation_questions = []
        if self.negotiation_status is None:
            self.negotiation_status = {}


# Reply format rules
FORMAT_RULES = {
    "no_asterisk": True,            # 「*」禁止
    "no_space_before_punctuation": True,  # 句読点前スペース禁止
    "use_numbered_list": True,      # 箇条書きは連番
    "polite_language": True,        # 丁寧語
}


# Standard phrases
STANDARD_PHRASES = {
    "zoom_required": "打ち合わせにつきましては、Zoomでのお打ち合わせをお願いしております。Musubimeよりご希望の日時をご予約いただけますと幸いです。",
    "posting_time": "投稿時間につきましては、これまでの投稿の傾向から伸びやすい時間にご投稿ください。",
    "musubime_submission": "ご提出はMusubime上での共有をお願いいたします。",
    "schedule_change_with_date": "スケジュールの変更について承知いたしました。インフルエンサー様側ではMusubime上の日程変更ができないため、こちらでMusubimeの日程をアップデートさせていただきました。",
    "schedule_change_no_date": "スケジュールの変更について承知いたしました。インフルエンサー様側ではMusubime上の日程変更ができないため、お手数ですがご希望の日程を本メールの返信にてお知らせいただけますでしょうか。こちらで反映させていただきます。",
    "qr_url_location": "QRコードおよびPR用URLは、Musubime上で構成案をクリックしてご確認いただけます。",
    "qr_url_not_visible": "もしMusubime上でご確認いただけない場合は、お手数ですがメールにてお知らせください。",
    "consideration": "お忙しいところ恐れ入りますが、",
    "thanks": "ご連絡いただきありがとうございます。",
    "closing": "何かご不明な点がございましたら、お気軽にお知らせください。",
    "cc_instruction": "※ご返信の際は、CCも含め全員宛にお願いいたします。",
}


# Negotiation checklist items (P0/P1)
NEGOTIATION_ITEMS = [
    {
        "key": "reward",
        "label": "報酬（税別/税込）",
        "question": "ご報酬について（税別/税込も含めて）",
        "keywords": ["報酬", "金額", "ギャラ", "税込", "税別"],
    },
    {
        "key": "audience_data",
        "label": "視聴者データ",
        "question": "アカウントの視聴者属性データ（年齢・性別・国別・デバイス別など）をスクリーンショット等でご共有いただけますと幸いです。",
        "keywords": ["視聴者", "年齢", "性別", "国", "地域", "デバイス", "属性"],
    },
    {
        "key": "content_plan",
        "label": "コンテンツ案",
        "question": "コンテンツ案（構成・導線・紹介方法）",
        "keywords": ["構成", "導線", "紹介", "コンテンツ", "企画", "内容"],
    },
]
