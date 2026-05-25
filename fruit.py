# -*- coding: utf-8 -*-
"""
合成大西瓜游戏 - 水果实体类
定义水果对象的数据结构、绘制方法、碰撞检测
每种水果都有独特的视觉特征
"""

import math
import pygame
from config import (
    FRUIT_TYPES, GRAVITY, FRICTION, MAX_SPEED, ELASTICITY,
    GAME_AREA_LEFT, GAME_AREA_RIGHT, GAME_AREA_BOTTOM,
    COLOR_WHITE, COLOR_BLACK
)


class Fruit:
    """水果实体类 - 封装水果的所有属性和行为"""

    def __init__(self, level, x, y, vx=0, vy=0):
        """
        初始化水果

        参数:
            level: 水果等级 (0-10)
            x: 初始X坐标
            y: 初始Y坐标
            vx: 初始X方向速度
            vy: 初始Y方向速度
        """
        self.level = level
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = FRUIT_TYPES[level]["radius"]
        self.mass = self.radius * self.radius * 0.01
        self.color = FRUIT_TYPES[level]["color"]
        self.color_dark = FRUIT_TYPES[level]["color_dark"]
        self.name = FRUIT_TYPES[level]["name"]
        self.score = FRUIT_TYPES[level]["score"]
        self.emoji = FRUIT_TYPES[level]["emoji"]

        # 状态标志
        self.active = True
        self.merging = False
        self.merge_cooldown = 0
        self.merge_anim_progress = 0
        self.spawn_scale = 0.0

        # 旋转角度（用于视觉效果）
        self.rotation = 0
        self.rotation_speed = 0

    def update(self):
        """更新水果物理状态 - 重力、速度、位置、摩擦"""
        if not self.active or self.merging:
            return

        # 应用重力
        self.vy += GRAVITY

        # 限制最大速度
        speed = math.sqrt(self.vx ** 2 + self.vy ** 2)
        if speed > MAX_SPEED:
            scale = MAX_SPEED / speed
            self.vx *= scale
            self.vy *= scale

        # 更新位置
        self.x += self.vx
        self.y += self.vy

        # 应用摩擦力
        self.vx *= FRICTION
        self.vy *= FRICTION

        # 更新旋转（基于水平速度）
        self.rotation += self.vx * 0.05
        self.rotation_speed = self.vx * 0.05

        # 更新生成动画缩放
        if self.spawn_scale < 1.0:
            self.spawn_scale = min(1.0, self.spawn_scale + 0.1)

        # 减少合成冷却
        if self.merge_cooldown > 0:
            self.merge_cooldown -= 1

        # 更新合成动画
        if self.merge_anim_progress > 0:
            self.merge_anim_progress -= 1

    def check_wall_collision(self):
        """检测并处理与墙壁的碰撞"""
        if not self.active or self.merging:
            return

        # 左墙碰撞
        if self.x - self.radius < GAME_AREA_LEFT:
            self.x = GAME_AREA_LEFT + self.radius
            # 反弹：如果向左运动（vx < 0），则反弹向右
            if self.vx < 0:
                self.vx = -self.vx * ELASTICITY
            # 防止卡在墙内
            if self.vx < 0.5:
                self.vx = 0.5

        # 右墙碰撞
        if self.x + self.radius > GAME_AREA_RIGHT:
            self.x = GAME_AREA_RIGHT - self.radius
            # 反弹：如果向右运动（vx > 0），则反弹向左
            if self.vx > 0:
                self.vx = -self.vx * ELASTICITY
            # 防止卡在墙内
            if self.vx > -0.5:
                self.vx = -0.5

        # 底部碰撞
        if self.y + self.radius > GAME_AREA_BOTTOM:
            self.y = GAME_AREA_BOTTOM - self.radius
            # 反弹：如果向下运动（vy > 0），则反弹向上
            if self.vy > 0:
                self.vy = -self.vy * ELASTICITY * 0.8  # 底部反弹稍弱
            # 应用水平摩擦
            self.vx *= 0.85
            # 速度很小时停止，防止不停震动
            if abs(self.vy) < 1.5:
                self.vy = 0
            if abs(self.vx) < 0.5:
                self.vx = 0

    def check_fruit_collision(self, other):
        """
        检测与另一个水果的碰撞

        参数:
            other: 另一个水果对象

        返回:
            bool: 是否发生碰撞
        """
        if not self.active or not other.active:
            return False

        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        min_distance = self.radius + other.radius

        return distance < min_distance

    def resolve_fruit_collision(self, other):
        """
        处理与另一个水果的碰撞 - 分离和反弹

        参数:
            other: 另一个水果对象
        """
        if not self.active or not other.active:
            return

        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance == 0:
            distance = 0.0001
            dx = 0.0001

        min_distance = self.radius + other.radius

        if distance < min_distance:
            # 计算碰撞法线
            nx = dx / distance
            ny = dy / distance

            # 分离两个水果
            overlap = min_distance - distance
            total_mass = self.mass + other.mass
            self.x -= nx * overlap * (other.mass / total_mass)
            self.y -= ny * overlap * (other.mass / total_mass)
            other.x += nx * overlap * (self.mass / total_mass)
            other.y += ny * overlap * (self.mass / total_mass)

            # 计算相对速度
            dvx = other.vx - self.vx
            dvy = other.vy - self.vy
            dvn = dvx * nx + dvy * ny

            # 如果物体正在分离，跳过
            if dvn > 0:
                return

            # 应用碰撞冲量
            restitution = 0.3
            impulse = -(1 + restitution) * dvn / (1 / self.mass + 1 / other.mass)

            self.vx -= impulse * nx / self.mass
            self.vy -= impulse * ny / self.mass
            other.vx += impulse * nx / other.mass
            other.vy += impulse * ny / other.mass

    def draw(self, screen, font=None):
        """
        绘制水果 - 根据等级绘制独特的视觉特征

        参数:
            screen: pygame显示表面
            font: 字体对象（可选，用于显示表情符号）
        """
        if not self.active:
            return

        scale = self.spawn_scale if self.spawn_scale < 1.0 else 1.0
        current_radius = int(self.radius * scale)

        # 合成闪烁效果
        if self.merge_anim_progress > 0:
            flash = (self.merge_anim_progress // 3) % 2 == 0
            if flash:
                flash_surface = pygame.Surface(
                    (current_radius * 2 + 20, current_radius * 2 + 20),
                    pygame.SRCALPHA
                )
                pygame.draw.circle(
                    flash_surface,
                    (255, 255, 255, 180),
                    (current_radius + 10, current_radius + 10),
                    current_radius + 5
                )
                screen.blit(
                    flash_surface,
                    (int(self.x) - current_radius - 10,
                     int(self.y) - current_radius - 10)
                )

        # 绘制阴影
        shadow_offset = 3
        pygame.draw.circle(
            screen,
            (0, 0, 0, 60),
            (int(self.x) + shadow_offset, int(self.y) + shadow_offset),
            current_radius
        )

        # 根据等级绘制独特的水果特征
        draw_methods = [
            self._draw_grape,       # 0: 葡萄
            self._draw_cherry,      # 1: 樱桃
            self._draw_orange,      # 2: 橘子
            self._draw_lemon,       # 3: 柠檬
            self._draw_kiwi,        # 4: 猕猴桃
            self._draw_tomato,      # 5: 番茄
            self._draw_peach,       # 6: 桃子
            self._draw_pineapple,   # 7: 菠萝
            self._draw_coconut,     # 8: 椰子
            self._draw_watermelon,  # 9: 西瓜
            self._draw_big_watermelon  # 10: 超大西瓜
        ]

        if self.level < len(draw_methods):
            draw_methods[self.level](screen, current_radius)
        else:
            self._draw_default(screen, current_radius)

    def _draw_default(self, screen, r):
        """默认绘制方法"""
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)
        self._draw_highlight(screen, r)

    def _draw_highlight(self, screen, r):
        """绘制高光效果"""
        highlight_radius = max(3, r // 3)
        highlight_x = int(self.x - r // 3)
        highlight_y = int(self.y - r // 3)
        pygame.draw.circle(screen, COLOR_WHITE, (highlight_x, highlight_y), highlight_radius)

    def _draw_grape(self, screen, r):
        """绘制葡萄 - 一串小圆球"""
        # 绘制多颗葡萄组成的串
        positions = [
            (0, 0),
            (-r * 0.6, r * 0.3),
            (r * 0.6, r * 0.3),
            (-r * 0.3, r * 0.6),
            (r * 0.3, r * 0.6),
            (0, -r * 0.4),
        ]
        grape_r = int(r * 0.45)
        for px, py in positions:
            gx = int(self.x + px)
            gy = int(self.y + py)
            # 阴影
            pygame.draw.circle(screen, (80, 50, 120, 60), (gx + 2, gy + 2), grape_r)
            # 主体
            pygame.draw.circle(screen, self.color, (gx, gy), grape_r)
            # 边界
            pygame.draw.circle(screen, self.color_dark, (gx, gy), grape_r, 1)
            # 高光
            pygame.draw.circle(screen, (200, 180, 255),
                             (gx - grape_r // 3, gy - grape_r // 3), max(2, grape_r // 4))

        # 绘制葡萄梗
        stem_points = [
            (int(self.x), int(self.y - r * 0.5)),
            (int(self.x - r * 0.2), int(self.y - r * 0.9)),
            (int(self.x + r * 0.3), int(self.y - r * 0.7))
        ]
        pygame.draw.lines(screen, (100, 80, 60), False, stem_points, 2)

    def _draw_cherry(self, screen, r):
        """绘制樱桃 - 两个圆带叶子"""
        # 绘制两颗樱桃
        cherry_r = int(r * 0.55)
        offset = r * 0.35

        # 左樱桃
        lx = int(self.x - offset)
        ly = int(self.y + r * 0.1)
        pygame.draw.circle(screen, (150, 0, 30, 60), (lx + 2, ly + 2), cherry_r)
        pygame.draw.circle(screen, self.color, (lx, ly), cherry_r)
        pygame.draw.circle(screen, self.color_dark, (lx, ly), cherry_r, 1)
        pygame.draw.circle(screen, (255, 200, 200),
                         (lx - cherry_r // 3, ly - cherry_r // 3), max(2, cherry_r // 4))

        # 右樱桃
        rx = int(self.x + offset)
        ry = int(self.y + r * 0.1)
        pygame.draw.circle(screen, (150, 0, 30, 60), (rx + 2, ry + 2), cherry_r)
        pygame.draw.circle(screen, self.color, (rx, ry), cherry_r)
        pygame.draw.circle(screen, self.color_dark, (rx, ry), cherry_r, 1)
        pygame.draw.circle(screen, (255, 200, 200),
                         (rx - cherry_r // 3, ry - cherry_r // 3), max(2, cherry_r // 4))

        # 绘制梗
        pygame.draw.line(screen, (100, 80, 50),
                        (lx, ly - cherry_r), (int(self.x), int(self.y - r * 0.8)), 2)
        pygame.draw.line(screen, (100, 80, 50),
                        (rx, ry - cherry_r), (int(self.x), int(self.y - r * 0.8)), 2)

        # 绘制叶子
        leaf_surface = pygame.Surface((r, r), pygame.SRCALPHA)
        pygame.draw.ellipse(leaf_surface, (34, 139, 34),
                          pygame.Rect(r * 0.1, r * 0.2, r * 0.5, r * 0.35))
        pygame.draw.ellipse(leaf_surface, (50, 180, 50),
                          pygame.Rect(r * 0.15, r * 0.25, r * 0.4, r * 0.25))
        leaf_surface = pygame.transform.rotate(leaf_surface, -30)
        screen.blit(leaf_surface, (int(self.x - r * 0.3), int(self.y - r * 0.9)))

    def _draw_orange(self, screen, r):
        """绘制橘子 - 带纹理的圆"""
        # 主体
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制橘皮纹理（小点）
        dot_color = (230, 140, 0)
        for i in range(8):
            angle = i * math.pi / 4 + self.rotation
            dx = int(math.cos(angle) * r * 0.5)
            dy = int(math.sin(angle) * r * 0.5)
            pygame.draw.circle(screen, dot_color,
                             (int(self.x) + dx, int(self.y) + dy), max(2, r // 12))

        # 绘制叶子
        leaf_surface = pygame.Surface((r * 0.8, r * 0.5), pygame.SRCALPHA)
        pygame.draw.ellipse(leaf_surface, (34, 139, 34),
                          pygame.Rect(0, 0, r * 0.8, r * 0.5))
        pygame.draw.ellipse(leaf_surface, (50, 180, 50),
                          pygame.Rect(r * 0.05, r * 0.05, r * 0.7, r * 0.4))
        screen.blit(leaf_surface, (int(self.x - r * 0.1), int(self.y - r * 0.95)))

        # 高光
        self._draw_highlight(screen, r)

    def _draw_lemon(self, screen, r):
        """绘制柠檬 - 椭圆形带蒂"""
        # 主体（稍椭圆）
        lemon_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(lemon_surface, self.color,
                          pygame.Rect(r * 0.1, r * 0.2, r * 1.8, r * 1.6))
        pygame.draw.ellipse(lemon_surface, self.color_dark,
                          pygame.Rect(r * 0.1, r * 0.2, r * 1.8, r * 1.6), 2)
        lemon_surface = pygame.transform.rotate(lemon_surface, -15)
        screen.blit(lemon_surface, (int(self.x - r * 1.1), int(self.y - r * 1.1)))

        # 绘制柠檬蒂（两端尖）
        tip_points = [
            (int(self.x - r * 0.8), int(self.y + r * 0.3)),
            (int(self.x - r * 1.0), int(self.y + r * 0.1)),
            (int(self.x - r * 0.7), int(self.y - r * 0.1))
        ]
        pygame.draw.polygon(screen, (200, 180, 0), tip_points)

        # 高光
        highlight_r = max(3, r // 3)
        pygame.draw.ellipse(screen, COLOR_WHITE,
                          pygame.Rect(int(self.x - r * 0.5), int(self.y - r * 0.3),
                                     highlight_r, highlight_r // 2))

    def _draw_kiwi(self, screen, r):
        """绘制猕猴桃 - 带种子的横截面"""
        # 主体
        pygame.draw.circle(screen, (120, 100, 60), (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r - 3)

        # 绘制白色内心
        pygame.draw.circle(screen, (240, 240, 220), (int(self.x), int(self.y)), int(r * 0.55))

        # 绘制绿色辐射线
        for i in range(12):
            angle = i * math.pi / 6
            end_x = int(self.x + math.cos(angle) * r * 0.5)
            end_y = int(self.y + math.sin(angle) * r * 0.5)
            pygame.draw.line(screen, self.color,
                            (int(self.x), int(self.y)),
                            (end_x, end_y), max(1, r // 10))

        # 绘制种子
        seed_color = (30, 30, 30)
        for i in range(12):
            angle = i * math.pi / 6 + math.pi / 12
            sx = int(self.x + math.cos(angle) * r * 0.4)
            sy = int(self.y + math.sin(angle) * r * 0.4)
            pygame.draw.ellipse(screen, seed_color,
                              pygame.Rect(sx - 2, sy - 3, 4, 6))

        # 棕色外皮边界
        pygame.draw.circle(screen, (100, 80, 50), (int(self.x), int(self.y)), r, 3)

    def _draw_tomato(self, screen, r):
        """绘制番茄 - 带十字纹和蒂"""
        # 主体
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制十字纹
        pygame.draw.line(screen, (200, 50, 50),
                        (int(self.x), int(self.y - r * 0.7)),
                        (int(self.x), int(self.y + r * 0.7)),
                        max(1, r // 15))
        pygame.draw.line(screen, (200, 50, 50),
                        (int(self.x - r * 0.7), int(self.y)),
                        (int(self.x + r * 0.7), int(self.y)),
                        max(1, r // 15))

        # 绘制番茄蒂（绿色星状）
        for i in range(5):
            angle = i * math.pi * 2 / 5 - math.pi / 2
            tip_x = int(self.x + math.cos(angle) * r * 0.4)
            tip_y = int(self.y - r * 0.7 + math.sin(angle) * r * 0.3)
            pygame.draw.polygon(screen, (50, 150, 50), [
                (int(self.x), int(self.y - r * 0.8)),
                (tip_x, tip_y),
                (int(self.x + math.cos(angle + 0.3) * r * 0.2),
                 int(self.y - r * 0.7 + math.sin(angle + 0.3) * r * 0.2))
            ])

        # 高光
        self._draw_highlight(screen, r)

    def _draw_peach(self, screen, r):
        """绘制桃子 - 带缝合线和叶子"""
        # 主体
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制红晕
        blush_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(blush_surface, (255, 100, 120, 80),
                          (int(r * 0.5), int(r * 1.2)), int(r * 0.6))
        pygame.draw.circle(blush_surface, (255, 100, 120, 60),
                          (int(r * 1.5), int(r * 1.2)), int(r * 0.5))
        screen.blit(blush_surface, (int(self.x - r), int(self.y - r)))

        # 绘制缝合线
        pygame.draw.arc(screen, (200, 120, 120),
                       pygame.Rect(int(self.x - r * 0.8), int(self.y - r * 0.9),
                                  r * 1.6, r * 1.8),
                       math.pi * 0.1, math.pi * 0.9, max(2, r // 15))

        # 绘制叶子
        leaf_surface = pygame.Surface((r, r * 0.6), pygame.SRCALPHA)
        pygame.draw.ellipse(leaf_surface, (34, 139, 34),
                          pygame.Rect(0, 0, r, r * 0.6))
        pygame.draw.ellipse(leaf_surface, (50, 180, 50),
                          pygame.Rect(r * 0.05, r * 0.05, r * 0.9, r * 0.5))
        leaf_surface = pygame.transform.rotate(leaf_surface, 30)
        screen.blit(leaf_surface, (int(self.x + r * 0.2), int(self.y - r * 1.1)))

        # 高光
        self._draw_highlight(screen, r)

    def _draw_pineapple(self, screen, r):
        """绘制菠萝 - 格子纹理带冠"""
        # 主体（稍椭圆）
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制格子纹理
        for row in range(4):
            for col in range(5):
                offset_x = (r * 0.8) * (col - 2) / 4
                offset_y = (r * 0.7) * (row - 1.5) / 3
                px = int(self.x + offset_x)
                py = int(self.y + offset_y)
                if math.sqrt(offset_x ** 2 + offset_y ** 2) < r * 0.85:
                    pygame.draw.circle(screen, (200, 170, 0), (px, py), max(1, r // 12))

        # 绘制交叉线
        for i in range(3):
            angle = i * math.pi / 3
            end_x = int(math.cos(angle) * r * 0.8)
            end_y = int(math.sin(angle) * r * 0.8)
            pygame.draw.line(screen, self.color_dark,
                            (int(self.x), int(self.y)),
                            (int(self.x) + end_x, int(self.y) + end_y),
                            max(1, r // 20))

        # 绘制菠萝冠（叶子）
        for i in range(7):
            angle = math.pi + (i - 3) * 0.2
            leaf_len = r * 0.6
            base_x = int(self.x + math.cos(math.pi) * r * 0.3)
            base_y = int(self.y + math.sin(math.pi) * r * 0.3)
            tip_x = int(base_x + math.cos(angle + math.pi / 2) * leaf_len)
            tip_y = int(base_y + math.sin(angle + math.pi / 2) * leaf_len)
            pygame.draw.polygon(screen, (34, 139, 34), [
                (base_x - 5, base_y),
                (tip_x, tip_y),
                (base_x + 5, base_y)
            ])
            pygame.draw.polygon(screen, (50, 180, 50), [
                (base_x - 3, base_y - 2),
                (int(tip_x * 0.9 + base_x * 0.1), int(tip_y * 0.9 + base_y * 0.1)),
                (base_x + 3, base_y - 2)
            ])

    def _draw_coconut(self, screen, r):
        """绘制椰子 - 带三个孔"""
        # 主体
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r - 3)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制纤维纹理
        for i in range(8):
            angle = i * math.pi / 4 + self.rotation * 0.5
            start_x = int(self.x + math.cos(angle) * r * 0.3)
            start_y = int(self.y + math.sin(angle) * r * 0.3)
            end_x = int(self.x + math.cos(angle) * r * 0.85)
            end_y = int(self.y + math.sin(angle) * r * 0.85)
            pygame.draw.line(screen, (130, 90, 60),
                            (start_x, start_y), (end_x, end_y), max(1, r // 20))

        # 绘制三个孔（两眼一嘴）
        hole_color = (60, 40, 30)
        hole_r = max(3, r // 6)
        # 左眼
        pygame.draw.circle(screen, hole_color,
                         (int(self.x - r * 0.3), int(self.y - r * 0.15)), hole_r)
        # 右眼
        pygame.draw.circle(screen, hole_color,
                         (int(self.x + r * 0.3), int(self.y - r * 0.15)), hole_r)
        # 嘴
        pygame.draw.circle(screen, hole_color,
                         (int(self.x), int(self.y + r * 0.2)), hole_r)

        # 高光
        self._draw_highlight(screen, r)

    def _draw_watermelon(self, screen, r):
        """绘制西瓜 - 带条纹"""
        # 主体
        pygame.draw.circle(screen, (30, 120, 30), (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r - 3)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 2)

        # 绘制深绿色条纹
        for i in range(6):
            angle = i * math.pi / 3 + self.rotation * 0.3
            width = max(2, r // 8)
            stripe_surface = pygame.Surface((r * 2, width * 2), pygame.SRCALPHA)
            pygame.draw.ellipse(stripe_surface, (20, 100, 20),
                              pygame.Rect(0, 0, r * 2, width * 2))
            stripe_surface = pygame.transform.rotate(stripe_surface, angle * 180 / math.pi)
            rect = stripe_surface.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(stripe_surface, rect)

        # 绘制西瓜蒂
        stem_len = r * 0.3
        stem_color = (100, 150, 50)
        pygame.draw.line(screen, stem_color,
                        (int(self.x), int(self.y - r)),
                        (int(self.x + r * 0.15), int(self.y - r - stem_len)),
                        max(3, r // 10))

        # 高光
        highlight_r = max(4, r // 4)
        pygame.draw.ellipse(screen, (150, 255, 150),
                          pygame.Rect(int(self.x - r * 0.6), int(self.y - r * 0.6),
                                     highlight_r, highlight_r // 2))

    def _draw_big_watermelon(self, screen, r):
        """绘制超大西瓜 - 更粗的条纹"""
        # 主体
        pygame.draw.circle(screen, (20, 100, 20), (int(self.x), int(self.y)), r)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r - 4)
        pygame.draw.circle(screen, self.color_dark, (int(self.x), int(self.y)), r, 3)

        # 绘制更粗的深绿色条纹
        for i in range(8):
            angle = i * math.pi / 4 + self.rotation * 0.2
            width = max(4, r // 5)
            stripe_surface = pygame.Surface((r * 2, width * 2), pygame.SRCALPHA)
            pygame.draw.ellipse(stripe_surface, (15, 80, 15),
                              pygame.Rect(0, 0, r * 2, width * 2))
            stripe_surface = pygame.transform.rotate(stripe_surface, angle * 180 / math.pi)
            rect = stripe_surface.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(stripe_surface, rect)

        # 绘制西瓜蒂（更粗）
        stem_len = r * 0.35
        stem_color = (80, 120, 40)
        pygame.draw.line(screen, stem_color,
                        (int(self.x), int(self.y - r)),
                        (int(self.x + r * 0.15), int(self.y - r - stem_len)),
                        max(5, r // 8))

        # 高光
        highlight_r = max(6, r // 3)
        pygame.draw.ellipse(screen, (150, 255, 150),
                          pygame.Rect(int(self.x - r * 0.5), int(self.y - r * 0.5),
                                     highlight_r, highlight_r // 2))

        # 添加"大"字标记
        label_font = pygame.font.SysFont(None, max(12, r // 3))
        label_text = label_font.render("BIG", True, (255, 255, 255))
        label_rect = label_text.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(label_text, label_rect)

    def draw_preview(self, screen, x, y, scale=1.0):
        """
        在预览区域绘制水果

        参数:
            screen: pygame显示表面
            x: 中心X坐标
            y: 中心Y坐标
            scale: 缩放比例
        """
        current_radius = int(self.radius * scale * 0.5)

        # 绘制阴影
        pygame.draw.circle(
            screen,
            (0, 0, 0, 40),
            (int(x) + 2, int(y) + 2),
            current_radius
        )

        # 绘制主体
        pygame.draw.circle(
            screen,
            self.color,
            (int(x), int(y)),
            current_radius
        )

        # 绘制边界
        pygame.draw.circle(
            screen,
            self.color_dark,
            (int(x), int(y)),
            current_radius,
            2
        )

    def is_above_warning_line(self, warning_y):
        """
        检查水果是否在警戒线之上

        参数:
            warning_y: 警戒线Y坐标

        返回:
            bool: 是否在警戒线之上
        """
        return self.y - self.radius < warning_y

    def get_rect(self):
        """
        获取水果的外接矩形

        返回:
            pygame.Rect: 外接矩形
        """
        return pygame.Rect(
            int(self.x - self.radius),
            int(self.y - self.radius),
            int(self.radius * 2),
            int(self.radius * 2)
        )

    def __repr__(self):
        """字符串表示"""
        return (f"Fruit(level={self.level}, name={self.name}, "
                f"pos=({self.x:.1f}, {self.y:.1f}), "
                f"vel=({self.vx:.1f}, {self.vy:.1f}))")
