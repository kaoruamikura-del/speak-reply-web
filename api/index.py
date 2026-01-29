import sys
import os

# プロジェクトルートをパスに追加
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
# Vercel は 'app' という名前の変数を自動で認識します
