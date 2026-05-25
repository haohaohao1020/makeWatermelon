# -*- coding: utf-8 -*-
"""
合成大西瓜游戏 - 游戏主逻辑类
管理游戏状态、水果列表、物理系统、合成逻辑、分数统计
"""

import random
import math
import pygame
from config import (
    FRUIT_TYPES, MAX_FRUIT_LEVEL, SPAWN_LEVEL_MIN, SPAWN_LEVEL_MAX,
    GAME_AREA_LEFT, GAME_AREA_RIGHT, GAME_AREA_TOP, GAME_AREA_BOTTOM,
    WARNING_LINE_Y, GAME_OVER_FRAMES, MERGE_COOLDOWN,
    MERGE_ANIM_DURATION, MERGE_FLASH_COUNT, SCORE_FILE,
    SCORE_POPUP_DURATION, SCORE_POPUP_SPEED
)
from fruit import Fruit


class ScorePopup:
    """分数弹出提示效果"""

    def __init__(self, x, y, score, color=(255, 140, 0)):
        self.x = x
        self.y = y
        self.score = score
        self.color = color
        self.life = SCORE_POPUP_DURATION
        self.max_life = SCORE_POPUP_DURATION
        self.vy = SCORE_POPUP_SPEED

    def update(self):
        self.y += self.vy
        self.life -= 1
        return self.life > 0

    def draw(self, screen, font):
        alpha = max(0, min(255, int(255 * self.life / self.max_life)))
        text = font.render(f"+{self.score}", True, self.color)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(text, text_rect)


class MergeEffect:
    """合成特效"""

    def __init__(self, x, y, level):
        self.x = x
        self.y = y
        self.level = level
        self.radius = FRUIT_TYPES[level]["radius"]
        self.life = MERGE_ANIM_DURATION
        self.max_life = MERGE_ANIM_DURATION

    def update(self):
        self.life -= 1
        return self.life > 0

    def draw(self, screen):
        progress = self.life / self.max_life
        scale = 1.0 + (1.0 - progress) * 0.5
        current_radius = int(self.radius * scale)
        alpha = int(200 * progress)

        effect_surface = pygame.Surface(
            (current_radius * 2 + 40, current_radius * 2 + 40),
            pygame.SRCALPHA
        )
        pygame.draw.circle(
            effect_surface,
            (255, 255, 200, alpha),
            (current_radius + 20, current_radius + 20),
            current_radius
        )
        pygame.draw.circle(
            effect_surface,
            (255, 255, 255, alpha),
            (current_radius + 20, current_radius + 20),
            current_radius,
            3
        )
        screen.blit(
            effect_surface,
            (int(self.x) - current_radius - 20,
             int(self.y) - current_radius - 20)
        )


class Game:
    """游戏主逻辑类"""

    def __init__(self):
        """初始化游戏"""
        self.reset()

    def reset(self):
        """重置游戏状态"""
        self.fruits = []
        self.score = 0
        self.high_score = self._load_high_score()
        self.game_over = False
        self.warning_frames = 0
        self.can_spawn = True
        self.current_fruit_level = self._get_random_fruit_level()
        self.next_fruit_level = self._get_random_fruit_level()
        self.spawn_x = GAME_AREA_LEFT + (GAME_AREA_RIGHT - GAME_AREA_LEFT) // 2
        self.spawn_y = GAME_AREA_TOP - 30
        self.score_popups = []
        self.merge_effects = []
        self.pending_merges = []  # 等待处理的合成列表

    def _load_high_score(self):
        """从文件加载最高分"""
        try:
            with open(SCORE_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    return int(content)
        except (FileNotFoundError, ValueError, IOError):
            pass
        return 0

    def _save_high_score(self):
        """保存最高分到文件"""
        try:
            with open(SCORE_FILE, 'w', encoding='utf-8') as f:
                f.write(str(self.high_score))
        except IOError:
            pass

    def _get_random_fruit_level(self):
        """随机获取一个可生成的水果等级"""
        return random.randint(SPAWN_LEVEL_MIN, SPAWN_LEVEL_MAX)

    def update_spawn_position(self, mouse_x):
        """
        更新水果生成位置

        参数:
            mouse_x: 鼠标X坐标
        """
        min_x = GAME_AREA_LEFT + FRUIT_TYPES[self.current_fruit_level]["radius"]
        max_x = GAME_AREA_RIGHT - FRUIT_TYPES[self.current_fruit_level]["radius"]
        self.spawn_x = max(min_x, min(max_x, mouse_x))

    def spawn_fruit(self):
        """生成并释放当前水果"""
        if not self.can_spawn or self.game_over:
            return

        radius = FRUIT_TYPES[self.current_fruit_level]["radius"]
        fruit = Fruit(
            level=self.current_fruit_level,
            x=self.spawn_x,
            y=GAME_AREA_TOP + radius,
            vx=0,
            vy=0
        )
        self.fruits.append(fruit)

        # 切换到下一个水果
        self.current_fruit_level = self.next_fruit_level
        self.next_fruit_level = self._get_random_fruit_level()
        self.can_spawn = False

    def update(self):
        """更新游戏逻辑 - 物理、碰撞、合成、游戏状态"""
        if self.game_over:
            return

        # 更新所有水果
        for fruit in self.fruits:
            fruit.update()

        # 检测并处理墙壁碰撞
        for fruit in self.fruits:
            fruit.check_wall_collision()

        # 检测并处理水果之间的碰撞（多轮迭代确保稳定）
        for iteration in range(5):
            collisions_resolved = False
            for i in range(len(self.fruits)):
                for j in range(i + 1, len(self.fruits)):
                    fruit_a = self.fruits[i]
                    fruit_b = self.fruits[j]

                    if not fruit_a.active or not fruit_b.active:
                        continue

                    if fruit_a.check_fruit_collision(fruit_b):
                        # 检查是否可以合成
                        if self._can_merge(fruit_a, fruit_b):
                            self._queue_merge(fruit_a, fruit_b)
                        else:
                            fruit_a.resolve_fruit_collision(fruit_b)
                        collisions_resolved = True

            if not collisions_resolved:
                break

        # 处理待合成的水果
        self._process_merges()

        # 检查是否可以生成新水果
        if not self.can_spawn:
            # 检查是否有水果正在合成动画中
            has_merging = any(f.merging for f in self.fruits)
            if not has_merging and not self.pending_merges:
                self.can_spawn = True

        # 检测游戏结束条件
        self._check_game_over()

        # 更新特效
        self.score_popups = [p for p in self.score_popups if p.update()]
        self.merge_effects = [e for e in self.merge_effects if e.update()]

        # 清理非活跃水果
        self.fruits = [f for f in self.fruits if f.active or f.merging]

    def _can_merge(self, fruit_a, fruit_b):
        """
        检查两个水果是否可以合成

        参数:
            fruit_a: 第一个水果
            fruit_b: 第二个水果

        返回:
            bool: 是否可以合成
        """
        if fruit_a.merging or fruit_b.merging:
            return False

        if fruit_a.merge_cooldown > 0 or fruit_b.merge_cooldown > 0:
            return False

        if fruit_a.level != fruit_b.level:
            return False

        if fruit_a.level >= MAX_FRUIT_LEVEL:
            return False

        # 速度限制 - 只有相对速度足够慢时才合成（避免穿过时误触）
        dx = fruit_b.x - fruit_a.x
        dy = fruit_b.y - fruit_a.y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 0:
            nx = dx / distance
            ny = dy / distance
            dvx = fruit_b.vx - fruit_a.vx
            dvy = fruit_b.vy - fruit_a.vy
            dvn = dvx * nx + dvy * ny
            # 只有当水果相互靠近时才合成
            if dvn > 3:
                return False

        return True

    def _queue_merge(self, fruit_a, fruit_b):
        """
        将水果加入合成队列

        参数:
            fruit_a: 第一个水果
            fruit_b: 第二个水果
        """
        # 标记为正在合成
        fruit_a.merging = True
        fruit_b.merging = True
        self.pending_merges.append((fruit_a, fruit_b))

    def _process_merges(self):
        """处理所有待合成的水果对"""
        new_merges = []

        for fruit_a, fruit_b in self.pending_merges:
            # 跳过已经不活跃的水果
            if not fruit_a.active or not fruit_b.active:
                fruit_a.merging = False
                fruit_b.merging = False
                continue

            # 计算新水果位置（两个水果的中点）
            new_x = (fruit_a.x + fruit_b.x) / 2
            new_y = (fruit_a.y + fruit_b.y) / 2

            # 计算新等级
            new_level = min(fruit_a.level + 1, MAX_FRUIT_LEVEL)

            # 计算新速度（两个水果的平均速度）
            new_vx = (fruit_a.vx + fruit_b.vx) / 2
            new_vy = (fruit_a.vy + fruit_b.vy) / 2

            # 标记旧水果为不活跃
            fruit_a.active = False
            fruit_b.active = False
            fruit_a.merging = False
            fruit_b.merging = False

            # 创建新水果
            new_fruit = Fruit(
                level=new_level,
                x=new_x,
                y=new_y,
                vx=new_vx,
                vy=new_vy
            )
            new_fruit.merge_cooldown = MERGE_COOLDOWN
            new_fruit.merge_anim_progress = MERGE_ANIM_DURATION
            new_fruit.spawn_scale = 0.5  # 从小开始缩放

            self.fruits.append(new_fruit)

            # 增加分数
            score_gain = FRUIT_TYPES[new_level]["score"]
            self.score += score_gain

            # 添加分数弹出
            self.score_popups.append(ScorePopup(new_x, new_y, score_gain))

            # 添加合成特效
            self.merge_effects.append(MergeEffect(new_x, new_y, new_level))

            # 检查连锁合成（新水果是否可以和相邻水果合成）
            for other in self.fruits:
                if (other is not new_fruit and other.active
                        and not other.merging and other.merge_cooldown == 0):
                    if new_fruit.check_fruit_collision(other):
                        # 直接检查合成条件（跳过merging检查因为刚创建）
                        if (new_fruit.level == other.level
                                and new_fruit.level < MAX_FRUIT_LEVEL):
                            new_fruit.merging = True
                            other.merging = True
                            new_merges.append((new_fruit, other))
                            break  # 一次只和一个水果连锁合成

        self.pending_merges = new_merges

    def _check_game_over(self):
        """检测游戏结束条件"""
        if self.game_over:
            return

        # 检查是否有水果超过警戒线
        above_warning = False
        for fruit in self.fruits:
            # 跳过不活跃或正在合成的水果
            if not fruit.active or fruit.merging:
                continue

            # 检查水果顶部是否超过警戒线
            if fruit.y - fruit.radius < WARNING_LINE_Y:
                # 条件1：水果明显超出警戒线（超过一个小水果的半径）
                if fruit.y + fruit.radius < WARNING_LINE_Y:
                    above_warning = True
                    break

                # 条件2：水果顶部超出警戒线且速度很小（已稳定）
                speed = math.sqrt(fruit.vx ** 2 + fruit.vy ** 2)
                if speed < 3.0:
                    # 再检查是否已经稳定（位置变化很小）
                    above_warning = True
                    break

        if above_warning:
            self.warning_frames += 1
            if self.warning_frames >= GAME_OVER_FRAMES:
                self._end_game()
        else:
            # 如果水果不再超出警戒线，重置计时
            self.warning_frames = max(0, self.warning_frames - 2)

    def _end_game(self):
        """结束游戏"""
        self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()

    def draw_fruits(self, screen, font=None):
        """
        绘制所有水果

        参数:
            screen: pygame显示表面
            font: 字体对象
        """
        # 按Y坐标排序，后面的水果在上面
        sorted_fruits = sorted(
            [f for f in self.fruits if f.active or f.merging],
            key=lambda f: f.y
        )

        for fruit in sorted_fruits:
            fruit.draw(screen, font)

    def draw_spawn_preview(self, screen, font=None):
        """
        绘制待投放水果预览和瞄准线

        参数:
            screen: pygame显示表面
            font: 字体对象
        """
        if self.game_over:
            return

        # 绘制瞄准辅助线
        radius = FRUIT_TYPES[self.current_fruit_level]["radius"]
        pygame.draw.line(
            screen,
            (100, 180, 255),
            (self.spawn_x, GAME_AREA_TOP),
            (self.spawn_x, GAME_AREA_BOTTOM),
            2
        )

        # 绘制当前水果预览（在顶部）
        preview_x = self.spawn_x
        preview_y = GAME_AREA_TOP - 30

        # 绘制预览水果
        pygame.draw.circle(
            screen,
            (0, 0, 0, 60),
            (preview_x + 2, preview_y + 2),
            radius
        )
        pygame.draw.circle(
            screen,
            FRUIT_TYPES[self.current_fruit_level]["color"],
            (preview_x, preview_y),
            radius
        )
        pygame.draw.circle(
            screen,
            FRUIT_TYPES[self.current_fruit_level]["color_dark"],
            (preview_x, preview_y),
            radius,
            2
        )

        # 绘制水果名称
        if font and radius > 10:
            text = font.render(
                FRUIT_TYPES[self.current_fruit_level]["name"][0],
                True,
                (255, 255, 255)
            )
            text_rect = text.get_rect(center=(preview_x, preview_y))
            screen.blit(text, text_rect)

    def draw_next_preview(self, screen, x, y, font=None):
        """
        绘制下一个水果预览

        参数:
            screen: pygame显示表面
            x: 中心X坐标
            y: 中心Y坐标
            font: 字体对象
        """
        radius = int(FRUIT_TYPES[self.next_fruit_level]["radius"] * 0.4)

        # 绘制背景圆
        pygame.draw.circle(
            screen,
            (0, 0, 0, 40),
            (x + 1, y + 1),
            radius + 2
        )
        pygame.draw.circle(
            screen,
            FRUIT_TYPES[self.next_fruit_level]["color"],
            (x, y),
            radius
        )
        pygame.draw.circle(
            screen,
            FRUIT_TYPES[self.next_fruit_level]["color_dark"],
            (x, y),
            radius,
            2
        )

    def draw_effects(self, screen, font=None):
        """
        绘制所有特效

        参数:
            screen: pygame显示表面
            font: 字体对象
        """
        for effect in self.merge_effects:
            effect.draw(screen)

        if font:
            for popup in self.score_popups:
                popup.draw(screen, font)

    def get_fruit_count(self):
        """获取当前水果数量"""
        return len([f for f in self.fruits if f.active])
