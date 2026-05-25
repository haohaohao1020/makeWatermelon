# -*- coding: utf-8 -*-
"""
合成大西瓜游戏 - 主入口
包含主循环、事件处理、界面渲染、UI组件
"""

import sys
import os
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE,
    COLOR_BG, COLOR_BG_DARK, COLOR_WALL, COLOR_WALL_FILL,
    COLOR_LINE, COLOR_TEXT, COLOR_TEXT_LIGHT, COLOR_SCORE,
    COLOR_BUTTON, COLOR_BUTTON_HOVER, COLOR_BUTTON_TEXT,
    COLOR_PANEL, COLOR_PANEL_BORDER, COLOR_AIM_LINE,
    GAME_AREA_LEFT, GAME_AREA_RIGHT, GAME_AREA_TOP, GAME_AREA_BOTTOM,
    WARNING_LINE_Y, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_RADIUS,
    FONT_SIZES
)
from game import Game


class Button:
    """按钮组件"""

    def __init__(self, x, y, text, width=BUTTON_WIDTH, height=BUTTON_HEIGHT):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.hovered = False
        self.normal_color = COLOR_BUTTON
        self.hover_color = COLOR_BUTTON_HOVER
        self.text_color = COLOR_BUTTON_TEXT

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen, font):
        color = self.hover_color if self.hovered else self.normal_color

        # 绘制阴影
        shadow_rect = self.rect.copy()
        shadow_rect.y += 3
        pygame.draw.rect(screen, (0, 0, 0, 60), shadow_rect, border_radius=BUTTON_RADIUS)

        # 绘制按钮
        pygame.draw.rect(screen, color, self.rect, border_radius=BUTTON_RADIUS)

        # 绘制边框
        pygame.draw.rect(screen, (200, 150, 80), self.rect, 2, border_radius=BUTTON_RADIUS)

        # 绘制文字
        text = font.render(self.text, True, self.text_color)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)

    def is_clicked(self, mouse_pos, mouse_click):
        return self.rect.collidepoint(mouse_pos) and mouse_click


class UIPanel:
    """UI面板组件"""

    def __init__(self, x, y, width, height, title=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title

    def draw(self, screen, font_title=None, font_content=None):
        # 绘制阴影
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(screen, (0, 0, 0, 30), shadow_rect, border_radius=8)

        # 绘制面板背景
        pygame.draw.rect(screen, COLOR_PANEL, self.rect, border_radius=8)

        # 绘制面板边框
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, self.rect, 2, border_radius=8)

        # 绘制标题
        if self.title and font_title:
            title_text = font_title.render(self.title, True, COLOR_TEXT)
            title_rect = title_text.get_rect(centerx=self.rect.centerx,
                                           top=self.rect.top + 10)
            screen.blit(title_text, title_rect)


def draw_game_area(screen, game=None):
    """绘制游戏区域背景和墙壁"""
    # 绘制游戏区域背景
    game_rect = pygame.Rect(
        GAME_AREA_LEFT, GAME_AREA_TOP,
        GAME_AREA_RIGHT - GAME_AREA_LEFT,
        GAME_AREA_BOTTOM - GAME_AREA_TOP
    )
    pygame.draw.rect(screen, COLOR_BG_DARK, game_rect)

    # 绘制左右墙壁
    wall_width = 15
    # 左墙
    left_wall = pygame.Rect(
        GAME_AREA_LEFT - wall_width, GAME_AREA_TOP - 10,
        wall_width, GAME_AREA_BOTTOM - GAME_AREA_TOP + 20
    )
    pygame.draw.rect(screen, COLOR_WALL_FILL, left_wall)
    pygame.draw.rect(screen, COLOR_WALL, left_wall, 2)

    # 右墙
    right_wall = pygame.Rect(
        GAME_AREA_RIGHT, GAME_AREA_TOP - 10,
        wall_width, GAME_AREA_BOTTOM - GAME_AREA_TOP + 20
    )
    pygame.draw.rect(screen, COLOR_WALL_FILL, right_wall)
    pygame.draw.rect(screen, COLOR_WALL, right_wall, 2)

    # 绘制底部
    bottom_rect = pygame.Rect(
        GAME_AREA_LEFT - wall_width, GAME_AREA_BOTTOM,
        GAME_AREA_RIGHT - GAME_AREA_LEFT + wall_width * 2,
        20
    )
    pygame.draw.rect(screen, COLOR_WALL_FILL, bottom_rect)
    pygame.draw.rect(screen, COLOR_WALL, bottom_rect, 2)

    # 绘制警戒线（虚线）
    dash_length = 10
    gap_length = 8
    x = GAME_AREA_LEFT

    # 如果有水果超出警戒线，添加闪烁警告效果
    warning_active = False
    if game and game.warning_frames > 0:
        warning_active = True
        # 警告区域闪烁
        flash_alpha = min(255, game.warning_frames * 3)
        warning_rect = pygame.Rect(
            GAME_AREA_LEFT, GAME_AREA_TOP,
            GAME_AREA_RIGHT - GAME_AREA_LEFT,
            WARNING_LINE_Y - GAME_AREA_TOP
        )
        warning_surface = pygame.Surface(
            (warning_rect.width, warning_rect.height),
            pygame.SRCALPHA
        )
        if (game.warning_frames // 10) % 2 == 0:
            warning_surface.fill((255, 100, 100, flash_alpha // 3))
        screen.blit(warning_surface, (warning_rect.left, warning_rect.top))

    line_color = COLOR_LINE if not warning_active else (255, 50, 50)
    line_width = 3 if warning_active else 2

    while x < GAME_AREA_RIGHT:
        end_x = min(x + dash_length, GAME_AREA_RIGHT)
        pygame.draw.line(screen, line_color, (x, WARNING_LINE_Y),
                        (end_x, WARNING_LINE_Y), line_width)
        x += dash_length + gap_length


def draw_top_bar(screen, game, font_title, font_score, font_small):
    """绘制顶部信息栏"""
    # 标题
    title_text = font_title.render(GAME_TITLE, True, COLOR_TEXT)
    title_rect = title_text.get_rect(centerx=SCREEN_WIDTH // 2, top=10)
    screen.blit(title_text, title_rect)

    # 分数面板
    score_rect = pygame.Rect(20, 55, 120, 45)
    pygame.draw.rect(screen, COLOR_PANEL, score_rect, border_radius=8)
    pygame.draw.rect(screen, COLOR_PANEL_BORDER, score_rect, 2, border_radius=8)

    score_label = font_small.render("当前分数", True, COLOR_TEXT_LIGHT)
    score_label_rect = score_label.get_rect(centerx=score_rect.centerx, top=score_rect.top + 5)
    screen.blit(score_label, score_label_rect)

    score_value = font_score.render(str(game.score), True, COLOR_SCORE)
    score_value_rect = score_value.get_rect(centerx=score_rect.centerx,
                                           top=score_rect.top + 22)
    screen.blit(score_value, score_value_rect)

    # 最高分面板
    high_score_rect = pygame.Rect(160, 55, 120, 45)
    pygame.draw.rect(screen, COLOR_PANEL, high_score_rect, border_radius=8)
    pygame.draw.rect(screen, COLOR_PANEL_BORDER, high_score_rect, 2, border_radius=8)

    high_label = font_small.render("最高记录", True, COLOR_TEXT_LIGHT)
    high_label_rect = high_label.get_rect(centerx=high_score_rect.centerx,
                                         top=high_score_rect.top + 5)
    screen.blit(high_label, high_label_rect)

    high_value = font_score.render(str(game.high_score), True, COLOR_SCORE)
    high_value_rect = high_value.get_rect(centerx=high_score_rect.centerx,
                                          top=high_score_rect.top + 22)
    screen.blit(high_value, high_value_rect)

    # 下一个水果预览面板
    next_rect = pygame.Rect(310, 55, 150, 45)
    pygame.draw.rect(screen, COLOR_PANEL, next_rect, border_radius=8)
    pygame.draw.rect(screen, COLOR_PANEL_BORDER, next_rect, 2, border_radius=8)

    next_label = font_small.render("下一个", True, COLOR_TEXT_LIGHT)
    next_label_rect = next_label.get_rect(x=next_rect.left + 10, centery=next_rect.centery)
    screen.blit(next_label, next_label_rect)

    # 绘制下一个水果图标
    game.draw_next_preview(screen, next_rect.right - 30, next_rect.centery, font_small)


def draw_game_over_screen(screen, game, font_title, font_score, font_normal, font_small):
    """绘制游戏结束界面"""
    # 半透明背景
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    # 结算面板
    panel_width = 320
    panel_height = 300
    panel_x = (SCREEN_WIDTH - panel_width) // 2
    panel_y = (SCREEN_HEIGHT - panel_height) // 2

    panel = UIPanel(panel_x, panel_y, panel_width, panel_height, "游戏结束")

    # 绘制面板阴影
    shadow_rect = panel.rect.copy()
    shadow_rect.y += 5
    pygame.draw.rect(screen, (0, 0, 0, 40), shadow_rect, border_radius=12)

    # 绘制面板
    pygame.draw.rect(screen, COLOR_PANEL, panel.rect, border_radius=12)
    pygame.draw.rect(screen, COLOR_PANEL_BORDER, panel.rect, 3, border_radius=12)

    # 绘制标题
    title_text = font_title.render("游戏结束", True, COLOR_TEXT)
    title_rect = title_text.get_rect(centerx=panel.rect.centerx,
                                     top=panel.rect.top + 25)
    screen.blit(title_text, title_rect)

    # 绘制分割线
    pygame.draw.line(screen, COLOR_PANEL_BORDER,
                    (panel.rect.left + 30, panel.rect.top + 75),
                    (panel.rect.right - 30, panel.rect.top + 75), 2)

    # 绘制得分
    score_label = font_normal.render("本次得分", True, COLOR_TEXT_LIGHT)
    score_label_rect = score_label.get_rect(centerx=panel.rect.centerx,
                                            top=panel.rect.top + 90)
    screen.blit(score_label, score_label_rect)

    score_text = font_score.render(str(game.score), True, COLOR_SCORE)
    score_rect = score_text.get_rect(centerx=panel.rect.centerx,
                                     top=panel.rect.top + 120)
    screen.blit(score_text, score_rect)

    # 绘制最高分
    high_label = font_normal.render("最高记录", True, COLOR_TEXT_LIGHT)
    high_label_rect = high_label.get_rect(centerx=panel.rect.centerx,
                                          top=panel.rect.top + 170)
    screen.blit(high_label, high_label_rect)

    high_text = font_score.render(str(game.high_score), True, COLOR_SCORE)
    high_rect = high_text.get_rect(centerx=panel.rect.centerx,
                                   top=panel.rect.top + 200)
    screen.blit(high_text, high_rect)

    # 绘制新纪录提示
    if game.score >= game.high_score and game.score > 0:
        new_record_text = font_small.render("恭喜！新纪录！", True, (255, 100, 100))
        new_record_rect = new_record_text.get_rect(centerx=panel.rect.centerx,
                                                    top=panel.rect.top + 240)
        screen.blit(new_record_text, new_record_rect)


def get_font(size):
    """获取字体 - 尝试使用支持中文的字体"""
    # 尝试多种中文字体
    font_candidates = [
        "microsoftyahei",
        "microsoftyaheiui",
        "simhei",
        "simsun",
        "kaiti",
        "fangsong",
        "dengxian",
        "stkaiti",
        "stheiti",
        "pingfangsc",
        "arialunicodems",
    ]

    for font_name in font_candidates:
        try:
            font_path = pygame.font.match_font(font_name)
            if font_path:
                font = pygame.font.Font(font_path, size)
                return font
        except Exception:
            continue

    # 如果找不到中文字体，使用默认字体
    return pygame.font.SysFont(None, size)


def main():
    """主函数 - 游戏入口"""
    # 初始化pygame
    pygame.init()
    pygame.mixer.init()

    # 创建窗口
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(GAME_TITLE)

    # 加载字体
    fonts = {}
    for name, size in FONT_SIZES.items():
        fonts[name] = get_font(size)

    # 创建时钟
    clock = pygame.time.Clock()

    # 创建游戏实例
    game = Game()

    # 创建按钮
    button_y = SCREEN_HEIGHT // 2 + 100
    restart_button = Button(
        (SCREEN_WIDTH - BUTTON_WIDTH) // 2 - 90,
        button_y,
        "重新开始"
    )
    quit_button = Button(
        (SCREEN_WIDTH - BUTTON_WIDTH) // 2 + 90,
        button_y,
        "退出游戏"
    )

    # 游戏状态
    mouse_pos = (0, 0)
    mouse_clicked = False

    # 主循环
    running = True
    while running:
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos
                if not game.game_over:
                    game.update_spawn_position(mouse_pos[0])

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键
                    mouse_clicked = True

                    if game.game_over:
                        # 检查按钮点击
                        if restart_button.is_clicked(mouse_pos, mouse_clicked):
                            game.reset()
                        elif quit_button.is_clicked(mouse_pos, mouse_clicked):
                            running = False
                    else:
                        # 释放水果
                        game.spawn_fruit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game.game_over:
                        game.spawn_fruit()
                elif event.key == pygame.K_r:
                    if game.game_over:
                        game.reset()
                elif event.key == pygame.K_ESCAPE:
                    running = False

        # 更新游戏逻辑
        game.update()

        # 更新按钮状态
        if game.game_over:
            restart_button.update(mouse_pos)
            quit_button.update(mouse_pos)

        # 清空屏幕
        screen.fill(COLOR_BG)

        # 绘制游戏区域
        draw_game_area(screen, game)

        # 绘制顶部信息栏
        draw_top_bar(screen, game, fonts["large"], fonts["score"], fonts["small"])

        # 绘制水果
        game.draw_fruits(screen, fonts["small"])

        # 绘制待投放水果预览
        game.draw_spawn_preview(screen, fonts["small"])

        # 绘制特效
        game.draw_effects(screen, fonts["normal"])

        # 绘制游戏结束界面
        if game.game_over:
            draw_game_over_screen(screen, game, fonts["title"], fonts["score"],
                                 fonts["normal"], fonts["small"])
            restart_button.draw(screen, fonts["normal"])
            quit_button.draw(screen, fonts["normal"])

        # 更新显示
        pygame.display.flip()

        # 控制帧率
        clock.tick(FPS)

        # 重置鼠标点击状态
        mouse_clicked = False

    # 退出游戏
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
