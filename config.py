# -*- coding: utf-8 -*-
"""
合成大西瓜游戏 - 配置文件
定义所有游戏常量、水果等级参数、物理参数等
"""

import os

# ============================================================
# 窗口配置
# ============================================================
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 720
FPS = 60
GAME_TITLE = "合成大西瓜"

# ============================================================
# 颜色配置 (R, G, B)
# ============================================================
COLOR_BG = (250, 245, 230)
COLOR_BG_DARK = (240, 235, 220)
COLOR_WALL = (139, 90, 43)
COLOR_WALL_FILL = (222, 184, 135)
COLOR_LINE = (255, 100, 100)
COLOR_LINE_DASH = (255, 180, 180)
COLOR_TEXT = (80, 60, 40)
COLOR_TEXT_LIGHT = (160, 130, 100)
COLOR_SCORE = (255, 140, 0)
COLOR_BUTTON = (255, 180, 100)
COLOR_BUTTON_HOVER = (255, 200, 130)
COLOR_BUTTON_TEXT = (255, 255, 255)
COLOR_PANEL = (255, 250, 240)
COLOR_PANEL_BORDER = (200, 170, 130)
COLOR_AIM_LINE = (100, 180, 255)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_SHADOW = (0, 0, 0, 50)

# ============================================================
# 水果等级配置
# 11个等级: 0-葡萄 1-樱桃 2-橘子 3-柠檬 4-猕猴桃
#          5-番茄 6-桃子 7-菠萝 8-椰子 9-西瓜 10-超大西瓜
# ============================================================
FRUIT_TYPES = [
    {
        "name": "葡萄",
        "radius": 18,
        "score": 1,
        "color": (147, 112, 219),
        "color_dark": (128, 0, 128),
        "emoji": "🍇"
    },
    {
        "name": "樱桃",
        "radius": 22,
        "score": 3,
        "color": (255, 50, 80),
        "color_dark": (200, 0, 50),
        "emoji": "🍒"
    },
    {
        "name": "橘子",
        "radius": 28,
        "score": 6,
        "color": (255, 165, 0),
        "color_dark": (230, 140, 0),
        "emoji": "🍊"
    },
    {
        "name": "柠檬",
        "radius": 32,
        "score": 10,
        "color": (255, 230, 0),
        "color_dark": (220, 200, 0),
        "emoji": "🍋"
    },
    {
        "name": "猕猴桃",
        "radius": 36,
        "score": 15,
        "color": (144, 238, 144),
        "color_dark": (85, 170, 85),
        "emoji": "🥝"
    },
    {
        "name": "番茄",
        "radius": 42,
        "score": 21,
        "color": (255, 80, 80),
        "color_dark": (220, 50, 50),
        "emoji": "🍅"
    },
    {
        "name": "桃子",
        "radius": 48,
        "score": 28,
        "color": (255, 180, 180),
        "color_dark": (230, 150, 150),
        "emoji": "🍑"
    },
    {
        "name": "菠萝",
        "radius": 56,
        "score": 36,
        "color": (255, 215, 0),
        "color_dark": (220, 180, 0),
        "emoji": "🍍"
    },
    {
        "name": "椰子",
        "radius": 64,
        "score": 45,
        "color": (160, 120, 90),
        "color_dark": (120, 80, 50),
        "emoji": "🥥"
    },
    {
        "name": "西瓜",
        "radius": 74,
        "score": 55,
        "color": (50, 200, 50),
        "color_dark": (30, 150, 30),
        "emoji": "🍉"
    },
    {
        "name": "超大西瓜",
        "radius": 90,
        "score": 66,
        "color": (0, 180, 0),
        "color_dark": (0, 130, 0),
        "emoji": "🍉"
    }
]

# 最大水果等级索引
MAX_FRUIT_LEVEL = len(FRUIT_TYPES) - 1

# 可生成的水果等级范围（初始生成的水果等级）
SPAWN_LEVEL_MIN = 0
SPAWN_LEVEL_MAX = 4

# ============================================================
# 物理参数配置
# ============================================================
GRAVITY = 0.45
FRICTION = 0.985
ELASTICITY = 0.35
MAX_SPEED = 15.0
RESTITUTION = 0.3

# 合成检测延迟帧数（防止快速重复合成）
MERGE_COOLDOWN = 8

# ============================================================
# 游戏区域配置
# ============================================================
GAME_AREA_LEFT = 30
GAME_AREA_RIGHT = SCREEN_WIDTH - 30
GAME_AREA_TOP = 120
GAME_AREA_BOTTOM = SCREEN_HEIGHT - 20
GAME_AREA_WIDTH = GAME_AREA_RIGHT - GAME_AREA_LEFT
GAME_AREA_HEIGHT = GAME_AREA_BOTTOM - GAME_AREA_TOP

# 警戒线位置（相对于游戏区域顶部）
WARNING_LINE_Y = GAME_AREA_TOP + 80

# 游戏结束判定时间（超过警戒线的帧数）
GAME_OVER_FRAMES = 120

# ============================================================
# 分数显示配置
# ============================================================
SCORE_POPUP_DURATION = 40
SCORE_POPUP_SPEED = -2.0

# ============================================================
# 合成动画配置
# ============================================================
MERGE_ANIM_DURATION = 20
MERGE_SCALE_START = 0.3
MERGE_FLASH_COUNT = 4

# ============================================================
# 文件路径配置
# ============================================================
SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "high_score.txt")

# ============================================================
# 按钮配置
# ============================================================
BUTTON_WIDTH = 160
BUTTON_HEIGHT = 50
BUTTON_RADIUS = 10

# ============================================================
# 字体配置
# ============================================================
FONT_PATH = None  # 使用默认字体
FONT_SIZES = {
    "small": 16,
    "normal": 20,
    "large": 28,
    "title": 40,
    "score": 36
}
