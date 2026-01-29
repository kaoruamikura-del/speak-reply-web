#!/usr/bin/env python3
"""
Command-line interface for Speak Influencer Email Reply System.
"""

import argparse
import sys
import json
from core.analyzer import analyze_email
from core.generator import generate_reply
from core.rules import PHASE_DESCRIPTIONS


def main():
    parser = argparse.ArgumentParser(
        description='Speak Influencer Email Reply Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --email "お世話になっております。PR案件のご連絡ありがとうございます。"
  python cli.py --email-file input.txt --sender "田中太郎"
  python cli.py --email "..." --json
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--email', '-e',
        help='Email text to process'
    )
    input_group.add_argument(
        '--email-file', '-f',
        help='File containing email text'
    )
    
    # Optional parameters
    parser.add_argument(
        '--sender', '-s',
        help='Your name (sender of the reply)',
        default=None
    )
    parser.add_argument(
        '--company', '-c',
        help='Company name to use in signature',
        default='Speak',
        choices=['Speak', 'スピーク', 'Speakeasy Labs', 'スピークジャパン合同会社']
    )
    
    # Output options
    parser.add_argument(
        '--json', '-j',
        action='store_true',
        help='Output in JSON format'
    )
    parser.add_argument(
        '--analysis-only', '-a',
        action='store_true',
        help='Only show analysis, do not generate reply'
    )
    
    args = parser.parse_args()
    
    # Get email text
    if args.email:
        email_text = args.email
    else:
        try:
            with open(args.email_file, 'r', encoding='utf-8') as f:
                email_text = f.read()
        except FileNotFoundError:
            print(f"Error: File not found: {args.email_file}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    
    # Analyze email
    analysis = analyze_email(email_text)
    
    if args.analysis_only:
        output_analysis(analysis, args.json)
        return
    
    # Generate reply
    reply = generate_reply(analysis, args.sender, args.company)
    
    if args.json:
        output_json(analysis, reply)
    else:
        output_text(analysis, reply)


def output_analysis(analysis, as_json: bool):
    """Output analysis results only."""
    data = {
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
        'needs_confirmation': analysis.needs_user_confirmation,
        'confirmation_questions': analysis.confirmation_questions,
    }
    
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("=" * 50)
        print("📊 解析結果")
        print("=" * 50)
        print(f"フェーズ: {data['phase']} - {data['phase_description']}")
        print(f"信頼度: {data['confidence']}%")
        print(f"宛名: {data['sender_name'] or '（未検出）'}")
        print(f"差出人: {data['recipient_name'] or '（未検出）'}")
        print(f"日程: {', '.join(data['dates_mentioned']) if data['dates_mentioned'] else '（なし）'}")
        print(f"報酬: {data['reward_info'] or '（未検出）'}")
        print(f"媒体: {data['media_type'] or '（未検出）'}")
        if data['specific_inquiries']:
            print(f"特定の質問: {', '.join(data['specific_inquiries'])}")
        if data['needs_confirmation']:
            print("\n⚠️ 確認が必要:")
            for q in data['confirmation_questions']:
                print(f"  - {q}")


def output_json(analysis, reply: dict):
    """Output full results as JSON."""
    data = {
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
        },
        'reply': {
            'subject': reply['subject'],
            'body': reply['body'],
            'needs_confirmation': reply['needs_confirmation'],
            'confirmation_items': reply['confirmation_items'],
        }
    }
    print(json.dumps(data, ensure_ascii=False, indent=2))


def output_text(analysis, reply: dict):
    """Output full results as formatted text."""
    print("=" * 50)
    print("📊 解析結果")
    print("=" * 50)
    phase_desc = PHASE_DESCRIPTIONS.get(analysis.phase, '')
    print(f"フェーズ: {analysis.phase.value} - {phase_desc}")
    print(f"信頼度: {round(analysis.phase_confidence * 100, 1)}%")
    print(f"宛名（相手側差出人）: {analysis.sender_name or '（未検出）'}")
    print(f"差出人（相手側宛先）: {analysis.recipient_name or '（未検出）'}")
    
    if reply['needs_confirmation']:
        print("\n⚠️ 確認が必要:")
        for item in reply['confirmation_items']:
            print(f"  - {item}")
    
    print("\n" + "=" * 50)
    print("📧 生成された返信")
    print("=" * 50)
    print(f"\n【件名】\n{reply['subject']}")
    print(f"\n【本文】\n{reply['body']}")


if __name__ == '__main__':
    main()
