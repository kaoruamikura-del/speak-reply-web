"""
Flask web application for Speak Influencer Email Reply System.
"""

from flask import Flask, render_template, request, jsonify
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.analyzer import analyze_email
from core.generator import generate_reply
from core.ai_generator import generate_ai_reply
from core.rules import PHASE_DESCRIPTIONS, NEGOTIATION_ITEMS


app = Flask(__name__)


@app.route('/')
def index():
    """Render the main form page."""
    # Check if API key is configured
    api_configured = bool(os.environ.get('OPENAI_API_KEY'))
    return render_template(
        'index.html', 
        api_configured=api_configured,
        negotiation_items=NEGOTIATION_ITEMS
    )


@app.route('/generate', methods=['POST'])
def generate():
    """Generate reply from email input."""
    data = request.json
    
    email_text = data.get('email_text', '').strip()
    sender_name = data.get('sender_name', '').strip() or None
    user_instruction = data.get('user_instruction', '').strip() or None
    company_name = data.get('company_name', 'Speak').strip()
    phase_override = data.get('phase_override')
    add_c1 = data.get('add_c1', False)
    use_ai = data.get('use_ai', True)  # Default to AI mode
    negotiation_status_override = data.get('negotiation_status')  # {key: bool}
    
    if not email_text:
        return jsonify({
            'error': 'メール本文を入力してください。'
        }), 400
    
    # Analyze email
    analysis = analyze_email(email_text)
    
    # Auto-fill sender name from email recipient if not provided
    if not sender_name and analysis.recipient_name:
        sender_name = analysis.recipient_name
    
    # Override phase if specified
    if phase_override:
        from core.rules import Phase
        phase_map = {
            'P0': Phase.P0_INITIAL_RESPONSE,
            'P1': Phase.P1_NEGOTIATION,
            'P2': Phase.P2_CONTENT_ALIGNMENT,
            'P3': Phase.P3_MUSUBIME_LOGIN,
            'P4': Phase.P4_ZOOM_SCHEDULING,
            'P5': Phase.P5_DRAFT_SUBMISSION,
            'P6': Phase.P6_FIRST_DRAFT,
            'P7': Phase.P7_PUBLICATION,
            'P8': Phase.P8_DELAY,
            'P9': Phase.P9_QR_URL_INQUIRY,
            'P10': Phase.P10_REMINDER,
            'C1': Phase.C1_PREMIUM_ACCOUNT,
        }
        if phase_override in phase_map:
            analysis.phase = phase_map[phase_override]
            analysis.phase_confidence = 1.0
            analysis.needs_user_confirmation = False
            
    # Apply negotiation status override if provided
    if negotiation_status_override:
        analysis.negotiation_status.update(negotiation_status_override)
        # Update confirmation questions based on new status
        from core.rules import Phase, NEGOTIATION_ITEMS
        if analysis.phase in [Phase.P0_INITIAL_RESPONSE, Phase.P1_NEGOTIATION]:
            analysis.confirmation_questions = []
            if analysis.phase_confidence < 0.3: # Keep low confidence warning
                 analysis.confirmation_questions.append(
                    f"メールのフェーズが判断しづらい状況です。{analysis.phase.value}として処理してよろしいでしょうか？"
                )
            for item in NEGOTIATION_ITEMS:
                if analysis.negotiation_status.get(item["key"]):
                    analysis.confirmation_questions.append(item["question"])
    
    # Generate reply (AI or template-based)
    if use_ai:
        reply = generate_ai_reply(email_text, analysis, sender_name, company_name, phase_override, user_instruction, add_c1)
    else:
        reply = generate_reply(analysis, sender_name, company_name, add_c1)
    
    # Build response
    response = {
        'subject': reply['subject'],
        'body': reply['body'],
        'needs_confirmation': reply.get('needs_confirmation', False),
        'confirmation_items': reply.get('confirmation_items', []),
        'ai_generated': reply.get('ai_generated', False),
        'ai_error': reply.get('ai_error'),
        'analysis': {
            'phase': analysis.phase.value,
            'phase_name': analysis.phase.name,
            'phase_description': PHASE_DESCRIPTIONS.get(analysis.phase, ''),
            'confidence': round(analysis.phase_confidence * 100, 1),
            'recipient_name': analysis.recipient_name,
            'sender_name': analysis.sender_name,
            'dates_mentioned': analysis.dates_mentioned,
            'reward_info': analysis.reward_info,
            'media_type': analysis.media_type,
            'specific_inquiries': analysis.specific_inquiries,
            'negotiation_status': analysis.negotiation_status,
            'phase_overridden': bool(phase_override),
        }
    }
    
    return jsonify(response)


@app.route('/phases')
def phases():
    """Return phase definitions."""
    from core.rules import Phase
    phases = [
        {
            'code': phase.value,
            'name': phase.name,
            'description': PHASE_DESCRIPTIONS.get(phase, '')
        }
        for phase in Phase
    ]
    return jsonify(phases)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
