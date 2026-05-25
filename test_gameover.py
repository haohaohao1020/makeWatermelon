import sys
sys.path.insert(0, '.')
from game import Game
from fruit import Fruit
from config import WARNING_LINE_Y, GAME_OVER_FRAMES

print('Testing game over detection...')
print(f'WARNING_LINE_Y = {WARNING_LINE_Y}')
print(f'GAME_OVER_FRAMES = {GAME_OVER_FRAMES}')

g = Game()
f = Fruit(5, 200, WARNING_LINE_Y - 50, vx=0, vy=0)
f.active = True
g.fruits.append(f)

print(f'Fruit at y={f.y:.1f}, top={f.y - f.radius:.1f} < {WARNING_LINE_Y}')
print(f'Speed: 0.0')

g._check_game_over()
print(f'After 1 check - Warning frames: {g.warning_frames}')

game_over_triggered = False
for i in range(150):
    g._check_game_over()
    if g.game_over:
        print(f'Game over triggered at frame {i}')
        game_over_triggered = True
        break

print(f'Game over: {g.game_over}')
print(f'Warning frames: {g.warning_frames}')

if game_over_triggered:
    print('Game over detection test passed!')
else:
    print('WARNING: Game over not triggered!')
    # 诊断信息
    for fruit in g.fruits:
        if fruit.active:
            print(f'  Fruit active: y={fruit.y:.1f}, top={fruit.y - fruit.radius:.1f}')
            speed = (fruit.vx**2 + fruit.vy**2)**0.5
            print(f'  Speed: {speed:.1f}')
            print(f'  Above warning: {fruit.y - fruit.radius < WARNING_LINE_Y}')
            print(f'  Level 5 radius: {fruit.radius}')
