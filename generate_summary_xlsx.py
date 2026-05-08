"""產出『Podcast 時間軸產生器 - 功能彙整表』Excel 檔。"""

from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


FEATURES = [
    (
        "Streamlit 主應用首頁",
        "前端 / 主應用 (app.py)",
        1.0,
        "霓虹燈風格 UI；雙分頁設計：AI 自動產生時間軸 / 訪綱比對時間軸。",
    ),
    (
        "霓虹燈主題樣式",
        "前端 / 樣式 (app.py CSS)",
        1.0,
        "Neon Cyan / Pink / Purple 配色、磚牆背景、Pulse 動畫；Noto Sans TC + Orbitron + IBM Plex Mono 字型；支援響應式。",
    ),
    (
        "側邊欄設定面板",
        "前端 / 設定 (app.py sidebar)",
        0.5,
        "Whisper 模型選擇（tiny / base / small / medium / large）、ISO 語言代碼、Claude 模型名稱輸入。",
    ),
    (
        "音檔上傳與驗證模組",
        "後端 / 音訊處理 (utils/audio.py)",
        1.0,
        "支援 mp3 / wav / m4a / ogg / flac / webm / mp4；副檔名與 500MB 大小驗證；暫存目錄自動清理。",
    ),
    (
        "音檔預覽播放",
        "前端 / 播放器 (app.py)",
        0.3,
        "使用 st.audio 元件，提供多格式即時預覽，避免重複上傳。",
    ),
    (
        "時間戳格式化工具",
        "後端 / 共用工具 (utils/audio.py)",
        0.2,
        "format_timestamp：秒數 → HH:MM:SS（不足一小時自動切換 MM:SS）。",
    ),
    (
        "Whisper 語音轉文字",
        "後端 / 轉錄 (utils/transcriber.py)",
        1.5,
        "整合 faster-whisper（int8 CPU 模式）；VAD 過濾靜音段；TranscriptSegment dataclass；模型快取避免重複載入。",
    ),
    (
        "多語言自動偵測",
        "後端 / 轉錄 (utils/transcriber.py)",
        0.3,
        "支援指定 ISO-639-1 代碼（zh / en / ja...）或留空由 Whisper 自動偵測。",
    ),
    (
        "AI 章節自動產生",
        "後端 / AI 分析 (utils/question_detector.py)",
        2.0,
        "Anthropic Claude Messages API；依節目長度動態決定 3-20 個章節；強制首章為 00:00:00。",
    ),
    (
        "訪綱比對時間點",
        "後端 / AI 分析 (utils/question_detector.py)",
        1.5,
        "Claude 比對訪綱題目與逐字稿，輸出對應時間戳；未提及題目標記 not_found 並以灰階顯示。",
    ),
    (
        "LLM 回應 JSON 解析",
        "後端 / AI 分析 (utils/question_detector.py)",
        0.5,
        "容錯處理 markdown code fence 與巢狀字典；逐字稿超過 100k 字元自動截斷以避免 context 超限。",
    ),
    (
        "YouTube 描述欄格式輸出",
        "前端 / 結果展示 (app.py)",
        0.3,
        "format_youtube_chapters 一鍵組成『時間戳 標題』，可直接複製貼上至 YouTube 描述欄。",
    ),
    (
        "TXT / CSV 下載功能",
        "前端 / 結果下載 (app.py)",
        0.5,
        "TXT 純文字 + CSV（UTF-8-BOM 編碼，確保 Excel 開啟中文不亂碼）；章節與訪綱結果各自獨立下載。",
    ),
    (
        "兩階段進度條回饋",
        "前端 / UX (app.py)",
        0.3,
        "轉錄 0-50%、AI 分析 50-100%；以 on_progress callback 即時更新訊息。",
    ),
    (
        "API Key 安全管理",
        "部署 / 設定 (.streamlit/secrets.toml)",
        0.3,
        "Streamlit Cloud Secrets 與環境變數 ANTHROPIC_API_KEY 雙重支援；secrets.toml.example 範本。",
    ),
    (
        "FFmpeg 自動偵測與後備",
        "部署 / 環境檢查 (app.py)",
        0.5,
        "找不到系統 ffmpeg 時改用 imageio-ffmpeg 並動態加入 PATH；仍失敗則顯示安裝指引。",
    ),
    (
        "一鍵安裝執行腳本",
        "部署 / 自動化 (setup_and_run.sh)",
        0.5,
        "自動建立 venv、安裝 requirements、偵測 OPENAI_API_KEY（含 ~/.openclaw/openclaw.json）、啟動 Streamlit。",
    ),
    (
        "Streamlit Cloud 部署設定",
        "部署 / 設定 (requirements.txt, packages.txt)",
        0.3,
        "宣告 Python 依賴（streamlit / faster-whisper / anthropic / pandas / pydub）與系統依賴（ffmpeg）。",
    ),
]


PURPLE_DARK = "5B2B7E"
PURPLE_HEADER = "7B3FA0"
ROW_ALT = "F4ECF7"
WHITE = "FFFFFF"
BORDER_COLOR = "B89BC9"


def main(output_path: str) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "功能彙整表"

    headers = ["#", "功能名稱", "模組分類", "開發工時 (人天)", "備註"]
    col_widths = [6, 28, 36, 16, 72]

    for idx, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = width

    thin = Side(style="thin", color=BORDER_COLOR)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    title_font = Font(name="Microsoft JhengHei", size=18, bold=True, color=WHITE)
    title_fill = PatternFill("solid", fgColor=PURPLE_DARK)
    title_align = Alignment(horizontal="center", vertical="center")

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    title_cell = ws.cell(row=1, column=1, value="Podcast 時間軸產生器 - 功能彙整表")
    title_cell.font = title_font
    title_cell.fill = title_fill
    title_cell.alignment = title_align
    ws.row_dimensions[1].height = 38

    date_font = Font(name="Microsoft JhengHei", size=10, color="555555")
    date_align = Alignment(horizontal="left", vertical="center")
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
    date_cell = ws.cell(row=2, column=1, value=f"產出日期：{date.today().isoformat()}")
    date_cell.font = date_font
    date_cell.alignment = date_align
    ws.row_dimensions[2].height = 20

    header_font = Font(name="Microsoft JhengHei", size=11, bold=True, color=WHITE)
    header_fill = PatternFill("solid", fgColor=PURPLE_HEADER)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    header_row = 3
    for col, name in enumerate(headers, 1):
        c = ws.cell(row=header_row, column=col, value=name)
        c.font = header_font
        c.fill = header_fill
        c.alignment = header_align
        c.border = border
    ws.row_dimensions[header_row].height = 28

    body_font = Font(name="Microsoft JhengHei", size=10, color="222222")
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    alt_fill = PatternFill("solid", fgColor=ROW_ALT)

    total_days = 0.0
    for i, (name, module, days, note) in enumerate(FEATURES, 1):
        r = header_row + i
        values = [i, name, module, days, note]
        aligns = [center, left, left, center, left]
        for col, (val, align) in enumerate(zip(values, aligns), 1):
            cell = ws.cell(row=r, column=col, value=val)
            cell.font = body_font
            cell.alignment = align
            cell.border = border
            if i % 2 == 0:
                cell.fill = alt_fill
        ws.row_dimensions[r].height = 32
        total_days += days

    total_row = header_row + len(FEATURES) + 1
    total_font = Font(name="Microsoft JhengHei", size=11, bold=True, color=WHITE)
    total_fill = PatternFill("solid", fgColor=PURPLE_HEADER)

    ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=3)
    label = ws.cell(row=total_row, column=1, value="合計開發工時")
    label.font = total_font
    label.fill = total_fill
    label.alignment = Alignment(horizontal="right", vertical="center")
    label.border = border

    total_value = ws.cell(row=total_row, column=4, value=round(total_days, 1))
    total_value.font = total_font
    total_value.fill = total_fill
    total_value.alignment = center
    total_value.border = border

    unit = ws.cell(row=total_row, column=5, value="人天")
    unit.font = total_font
    unit.fill = total_fill
    unit.alignment = Alignment(horizontal="left", vertical="center")
    unit.border = border
    ws.row_dimensions[total_row].height = 28

    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)

    wb.save(output_path)
    print(f"已產出：{output_path}（共 {len(FEATURES)} 項功能、合計 {round(total_days, 1)} 人天）")


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "Podcast時間軸產生器_功能彙整表.xlsx"
    main(out)
