# -*- coding: utf-8 -*-
"""
合成大西瓜游戏 - 水果实体类
定义水果对象的数据结构、绘制方法、碰撞检测
"""

import math
import pygame
from config import (
    FRUIT_TYPES, GRAVITY, FRICTION, MAX_SPEED,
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
            self.vx = -self.vx * 0.5
            self.vx = min(self.vx, 0)

        # 右墙碰撞
        if self.x + self.radius > GAME_AREA_RIGHT:
            self.x = GAME_AREA_RIGHT - self.radius
            self.vx = -self.vx * 0.5
            self.vx = max(self.vx, 0)

        # 底部碰撞
        if self.y + self.radius > GAME_AREA_BOTTOM:
            self.y = GAME_AREA_BOTTOM - self.radius
            self.vy = -self.vy * 0.3
            self.vx *= 0.8
            if abs(self.vy) < 1.0:
                self.vy = 0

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
        绘制水果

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

        # 绘制主体
        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            current_radius
        )

        # 绘制边界
        pygame.draw.circle(
            screen,
            self.color_dark,
            (int(self.x), int(self.y)),
            current_radius,
            2
        )

        # 绘制高光
        highlight_radius = current_radius // 3
        highlight_x = int(self.x - current_radius // 3)
        highlight_y = int(self.y - current_radius // 3)
        pygame.draw.circle(
            screen,
            COLOR_WHITE,
            (highlight_x, highlight_y),
            highlight_radius
        )

        # 绘制水果名称（小水果用文字，大水果可能用emoji）
        if font and current_radius > 15:
            if self.level <= 2:
                # 小水果用文字
                text = font.render(self.name[0], True, COLOR_WHITE)
                text_rect = text.get_rect(center=(int(self.x), int(self.y)))
                screen.blit(text, text_rect)
            else:
                # 大水果可以用emoji或者文字
                text = font.render(self.emoji, True, COLOR_WHITE)
                text_rect = text.get_rect(center=(int(self.x), int(self.y)))
                screen.blit(text, text_rect)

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
