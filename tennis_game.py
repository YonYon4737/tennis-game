import pygame
import sys
import math
from enum import Enum

# ゲーム設定
WIDTH = 1400
HEIGHT = 700
FPS = 60
BALL_SIZE = 10
PADDLE_WIDTH = 18
PADDLE_HEIGHT = 120

# 色定義（プロフェッショナルなパレット）
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_GREEN = (15, 95, 30)      # コートの濃い緑
COURT_GREEN = (34, 150, 50)    # コートの明るい緑
NAVY = (25, 35, 70)             # 濃紺
GOLD = (255, 215, 0)            # ゴールド
LIGHT_GRAY = (220, 220, 220)   # ライトグレー
DARK_GRAY = (60, 60, 60)        # ダークグレー
ACCENT_GOLD = (255, 215, 0)    # アクセント色

class ScoreEnum(Enum):
    ZERO = 0
    FIFTEEN = 15
    THIRTY = 30
    FORTY = 40
    DEUCE = 40  # 40-40
    ADVANTAGE = 50
    GAME = 60

class Player:
    def __init__(self, x, y, is_left=True):
        self.x = x
        self.y = y
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.speed = 7
        self.is_left = is_left
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.hit_time = 0  # ラケット打撃のアニメーション用

    def move_up(self):
        if self.y > 0:
            self.y -= self.speed
            self.rect.y = self.y

    def move_down(self):
        if self.y + self.height < HEIGHT:
            self.y += self.speed
            self.rect.y = self.y

    def set_hit_animation(self):
        """打撃アニメーション開始"""
        self.hit_time = 5

    def draw(self, screen):
        """グラデーションパドルで描画"""
        # パドルのグラデーション効果
        rect = self.rect.copy()

        # グラデーション描画（複数のラインを重ねる）
        for i in range(self.width):
            # グラデーション計算
            color_intensity = int(255 * (1 - i / self.width * 0.3))
            color = (255, color_intensity, color_intensity) if self.is_left else (color_intensity, 200, 255)

            pygame.draw.line(screen, color,
                           (int(self.x + i), int(self.y)),
                           (int(self.x + i), int(self.y + self.height)), 1)

        # パドルの縁を強調
        pygame.draw.rect(screen, WHITE, rect, 2)

        # ハイライト
        highlight_rect = pygame.Rect(int(self.x + 1), int(self.y + 2), 2, self.height - 4)
        pygame.draw.rect(screen, (255, 255, 255), highlight_rect)

class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = -10
        self.vy = 8
        self.size = BALL_SIZE
        self.rect = pygame.Rect(x - self.size, y - self.size, self.size * 2, self.size * 2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (self.x, self.y)

        # 上下の壁との衝突
        if self.y - self.size < 0 or self.y + self.size > HEIGHT:
            self.vy = -self.vy
            self.y = max(self.size, min(HEIGHT - self.size, self.y))

    def check_paddle_collision(self, player):
        if self.rect.colliderect(player.rect):
            self.vx = -self.vx * 1.02  # 速度を少し上げる
            # パドルの上下位置によってボールの角度を調整
            paddle_center = player.y + player.height / 2
            hit_pos = (self.y - paddle_center) / (player.height / 2)
            self.vy = hit_pos * 8

            # ボールがパドルに埋まらないようにする
            if player.is_left:
                self.x = player.x + player.width + self.size
            else:
                self.x = player.x - self.size

            # 打撃アニメーション
            player.set_hit_animation()
            return True
        return False

    def is_out_of_bounds(self):
        return self.x < -50 or self.x > WIDTH + 50

    def draw(self, screen):
        """光沢を持つボールで描画"""
        # シャドウ（透明度付き）
        shadow_size = self.size * 2 + 4
        shadow_surface = pygame.Surface((shadow_size, shadow_size), pygame.SRCALPHA)
        pygame.draw.circle(shadow_surface, (0, 0, 0, 100), (shadow_size // 2, shadow_size // 2), self.size, 1)
        screen.blit(shadow_surface, (int(self.x + 2) - self.size, int(self.y + 3) - self.size))

        # ボール本体（グラデーション風）
        pygame.draw.circle(screen, GOLD, (int(self.x), int(self.y)), self.size)

        # ハイライト（光沢）
        highlight_x = int(self.x - self.size * 0.3)
        highlight_y = int(self.y - self.size * 0.3)
        pygame.draw.circle(screen, WHITE, (highlight_x, highlight_y), max(1, self.size // 3))

class TennisGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Professional Tennis Game")
        self.clock = pygame.time.Clock()

        # フォント定義（プロフェッショナル）
        try:
            self.font_display = pygame.font.Font(None, 96)  # スコア表示用（大）
            self.font_title = pygame.font.Font(None, 72)    # タイトル用
            self.font_large = pygame.font.Font(None, 48)    # 大きいテキスト
            self.font_medium = pygame.font.Font(None, 32)   # 中くらい
            self.font_small = pygame.font.Font(None, 20)    # 小さい
        except:
            self.font_display = pygame.font.Font(None, 96)
            self.font_title = pygame.font.Font(None, 72)
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 32)
            self.font_small = pygame.font.Font(None, 20)

        # アニメーション用カウンタ
        self.frame_count = 0
        self.last_point_time = 0
        self.point_flash_duration = 30  # フレーム数

        # プレイヤー初期化
        self.player1 = Player(30, HEIGHT // 2 - PADDLE_HEIGHT // 2, is_left=True)
        self.player2 = Player(WIDTH - 30 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2, is_left=False)
        self.ball = Ball(WIDTH // 2, HEIGHT // 2)

        # スコア管理
        self.p1_points = 0
        self.p2_points = 0
        self.p1_games = 0
        self.p2_games = 0
        self.p1_sets = 0
        self.p2_sets = 0
        self.match_over = False
        self.winner = None

        # ゲーム状態
        self.rally_over = False
        self.serve_side = 1  # 1 = player1, -1 = player2

    def reset_ball(self, winner):
        """ラリー後にボールをリセット"""
        self.ball = Ball(WIDTH // 2, HEIGHT // 2)
        if winner == 1:
            self.ball.vx = -10  # Player1がサーブ
        else:
            self.ball.vx = 10   # Player2がサーブ
        self.rally_over = False

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and (self.match_over or self.rally_over):
                    self.__init__()  # ゲーム再開

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player1.move_up()
        if keys[pygame.K_s]:
            self.player1.move_down()

        return True

    def update(self):
        if self.match_over or self.rally_over:
            return

        self.update_ai()
        self.ball.update()

        # パドルとの衝突判定
        self.ball.check_paddle_collision(self.player1)
        self.ball.check_paddle_collision(self.player2)

        # ボールが外に出た場合
        if self.ball.is_out_of_bounds():
            self.rally_over = True

            if self.ball.x < 0:
                # Player2が得点
                self.p2_points += 1
            else:
                # Player1が得点
                self.p1_points += 1

            # ゲームの判定
            self.check_game_over()

    def update_ai(self):
        """CPU AI - 予測ベースの追跡ロジック"""
        # ボールがCPU側(右)に向かっている場合
        if self.ball.vx > 0:
            # ボールがパドルに到達する時間を予測
            time_to_reach = (self.player2.x - self.ball.x) / self.ball.vx
            predicted_y = self.ball.y + (self.ball.vy * time_to_reach)

            # 画面外予測を補正（壁バウンド簡略化）
            while predicted_y < 0 or predicted_y > HEIGHT:
                if predicted_y < 0:
                    predicted_y = -predicted_y
                if predicted_y > HEIGHT:
                    predicted_y = 2 * HEIGHT - predicted_y

            # パドル中心位置
            paddle_center = self.player2.y + self.player2.height / 2
            diff = predicted_y - paddle_center

            # 反応閾値：20ピクセル以上の差がある場合のみ動く
            if abs(diff) > 20:
                if diff < 0:
                    self.player2.move_up()
                else:
                    self.player2.move_down()
        else:
            # ボールが離れている場合：中央に戻る（守備位置）
            center_y = HEIGHT / 2
            paddle_center = self.player2.y + self.player2.height / 2

            if abs(paddle_center - center_y) > 10:
                if paddle_center < center_y:
                    self.player2.move_down()
                else:
                    self.player2.move_up()

    def check_game_over(self):
        """テニスのスコアルールに基づいてゲーム終了を判定"""
        p1 = self.p1_points
        p2 = self.p2_points

        # どちらかが4ポイント以上で、且つ2ポイント以上の差がある場合
        if (p1 >= 4 or p2 >= 4) and abs(p1 - p2) >= 2:
            # ゲーム終了
            if p1 > p2:
                self.p1_games += 1
            else:
                self.p2_games += 1

            # ゲームをリセット
            self.p1_points = 0
            self.p2_points = 0

            # セットの判定
            self.check_set_over()

    def check_set_over(self):
        """セット終了を判定"""
        p1_g = self.p1_games
        p2_g = self.p2_games

        # 6ゲーム以上で且つ2ゲーム以上の差がある場合
        if (p1_g >= 6 or p2_g >= 6) and abs(p1_g - p2_g) >= 2:
            if p1_g > p2_g:
                self.p1_sets += 1
            else:
                self.p2_sets += 1

            # セットをリセット
            self.p1_games = 0
            self.p2_games = 0

            # マッチの判定（ベストオブ3セット）
            if self.p1_sets >= 2:
                self.match_over = True
                self.winner = 1
            elif self.p2_sets >= 2:
                self.match_over = True
                self.winner = 2

    def get_score_string(self, p1_pts, p2_pts):
        """テニスのスコア表記に変換"""
        scores = {0: "0", 1: "15", 2: "30", 3: "40"}

        if p1_pts < 3 and p2_pts < 3:
            return f"{scores[p1_pts]} - {scores[p2_pts]}"
        elif p1_pts == p2_pts:
            return "Deuce"
        elif p1_pts > p2_pts:
            return "Adv P1"
        else:
            return "Adv P2"

    def draw(self):
        # グラデーション背景（コート）
        self._draw_court_background()

        # プレイヤーと球を描画
        self.player1.draw(self.screen)
        self.player2.draw(self.screen)
        self.ball.draw(self.screen)

        # UI要素を描画
        self.draw_score()

        # マッチ終了メッセージ
        if self.match_over:
            self.draw_match_over()

        # ラリー終了メッセージ
        if self.rally_over and not self.match_over:
            self.draw_rally_over()

        self.frame_count += 1
        pygame.display.flip()

    def _draw_court_background(self):
        """プロフェッショナルなコート背景を描画"""
        # グラデーション背景
        self.screen.fill(COURT_GREEN)

        # コートの影効果（左側）
        dark_rect = pygame.Surface((WIDTH // 2, HEIGHT))
        dark_rect.fill(DARK_GREEN)
        dark_rect.set_alpha(30)
        self.screen.blit(dark_rect, (0, 0))

        # コート中央線（太い）
        pygame.draw.line(self.screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 3)

        # サービスライン
        service_line_left = int(WIDTH * 0.25)
        service_line_right = int(WIDTH * 0.75)
        pygame.draw.line(self.screen, WHITE, (service_line_left, 0), (service_line_left, HEIGHT), 1)
        pygame.draw.line(self.screen, WHITE, (service_line_right, 0), (service_line_right, HEIGHT), 1)

        # ベースライン
        pygame.draw.line(self.screen, WHITE, (0, 50), (WIDTH, 50), 2)
        pygame.draw.line(self.screen, WHITE, (0, HEIGHT - 50), (WIDTH, HEIGHT - 50), 2)

        # ネット（より詳細）
        net_x = WIDTH // 2
        net_top = int(HEIGHT * 0.2)
        net_bottom = int(HEIGHT * 0.8)
        pygame.draw.line(self.screen, WHITE, (net_x, net_top), (net_x, net_bottom), 6)

        # ネットの網目風効果
        net_pattern = pygame.Surface((4, net_bottom - net_top), pygame.SRCALPHA)
        net_pattern.fill((255, 255, 255, 50))
        for i in range(net_top, net_bottom, 15):
            pygame.draw.line(self.screen, (200, 200, 200), (net_x - 8, i), (net_x + 8, i), 1)

    def draw_score(self):
        """プロフェッショナルなスコア表示"""
        # スコアボックスの背景
        score_box_height = 140
        score_box = pygame.Surface((WIDTH, score_box_height), pygame.SRCALPHA)
        score_box.fill((0, 0, 0, 80))
        self.screen.blit(score_box, (0, 0))

        # 上部の区切り線
        pygame.draw.line(self.screen, GOLD, (0, score_box_height), (WIDTH, score_box_height), 2)

        # 現在のスコア（大）
        score_str = self.get_score_string(self.p1_points, self.p2_points)
        score_text = self.font_display.render(score_str, True, GOLD)
        score_x = WIDTH // 2 - score_text.get_width() // 2
        self.screen.blit(score_text, (score_x, 20))

        # ゲーム・セット情報
        game_str = f"Games: {self.p1_games} - {self.p2_games}   Sets: {self.p1_sets} - {self.p2_sets}"
        game_text = self.font_small.render(game_str, True, LIGHT_GRAY)
        game_x = WIDTH // 2 - game_text.get_width() // 2
        self.screen.blit(game_text, (game_x, 100))

        # プレイヤー情報パネル（左）
        self._draw_player_panel(True, 40, HEIGHT - 100)

        # プレイヤー情報パネル（右）
        self._draw_player_panel(False, WIDTH - 280, HEIGHT - 100)

        # ステータス情報
        if not self.rally_over and not self.match_over:
            status_text = self.font_small.render("Press W/S to move", True, LIGHT_GRAY)
            self.screen.blit(status_text, (20, HEIGHT - 30))

    def _draw_player_panel(self, is_player1, x, y):
        """プレイヤー情報パネルを描画"""
        panel_width = 240
        panel_height = 80

        # パネル背景
        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 100))
        self.screen.blit(panel, (x, y))

        # パネルの枠線
        pygame.draw.rect(self.screen, GOLD, (x, y, panel_width, panel_height), 2)

        # プレイヤー名
        player_name = "Player 1" if is_player1 else "CPU"
        name_text = self.font_medium.render(player_name, True, GOLD)
        name_x = x + (panel_width - name_text.get_width()) // 2
        self.screen.blit(name_text, (name_x, y + 10))

        # ゲーム数
        games = self.p1_games if is_player1 else self.p2_games
        games_text = self.font_small.render(f"Games: {games}", True, WHITE)
        games_x = x + (panel_width - games_text.get_width()) // 2
        self.screen.blit(games_text, (games_x, y + 45))

    def draw_rally_over(self):
        """ラリー終了メッセージ（プロフェッショナル）"""
        # オーバーレイ
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        # ポイント獲得メッセージ
        if self.ball.x < 0:
            msg = "CPU Point!"
            color = (100, 180, 255)  # 青系
        else:
            msg = "Player 1 Point!"
            color = (255, 100, 150)  # 赤系

        msg_text = self.font_title.render(msg, True, GOLD)
        msg_x = WIDTH // 2 - msg_text.get_width() // 2
        msg_y = HEIGHT // 2 - 80

        # テキストの背景
        text_bg = pygame.Surface((msg_text.get_width() + 40, msg_text.get_height() + 20), pygame.SRCALPHA)
        text_bg.fill((0, 0, 0, 120))
        self.screen.blit(text_bg, (msg_x - 20, msg_y - 10))

        # テキスト描画
        self.screen.blit(msg_text, (msg_x, msg_y))

        # 継続ヒント
        hint = self.font_medium.render("Press SPACE to continue", True, LIGHT_GRAY)
        hint_x = WIDTH // 2 - hint.get_width() // 2
        self.screen.blit(hint, (hint_x, HEIGHT // 2 + 40))

        # スペースキーで継続
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            winner = 2 if self.ball.x < 0 else 1
            self.reset_ball(winner)

    def draw_match_over(self):
        """マッチ終了メッセージ（プロフェッショナル）"""
        # オーバーレイ
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # 勝者メッセージ
        msg = f"{'Player 1' if self.winner == 1 else 'CPU'} Wins!" if self.winner else "Draw"
        msg_text = self.font_display.render(msg, True, GOLD)
        msg_x = WIDTH // 2 - msg_text.get_width() // 2
        msg_y = HEIGHT // 2 - 100

        # テキスト背景
        text_bg = pygame.Surface((msg_text.get_width() + 60, msg_text.get_height() + 40), pygame.SRCALPHA)
        text_bg.fill((0, 0, 0, 150))
        pygame.draw.rect(self.screen, GOLD,
                        (msg_x - 30, msg_y - 20, msg_text.get_width() + 60, msg_text.get_height() + 40), 3)
        self.screen.blit(text_bg, (msg_x - 30, msg_y - 20))

        # テキスト描画
        self.screen.blit(msg_text, (msg_x, msg_y))

        # マッチ情報
        match_info = f"Sets: {self.p1_sets} - {self.p2_sets}"
        info_text = self.font_medium.render(match_info, True, LIGHT_GRAY)
        info_x = WIDTH // 2 - info_text.get_width() // 2
        self.screen.blit(info_text, (info_x, HEIGHT // 2 + 20))

        # リスタートヒント
        hint = self.font_medium.render("Press R to restart", True, LIGHT_GRAY)
        hint_x = WIDTH // 2 - hint.get_width() // 2
        self.screen.blit(hint, (hint_x, HEIGHT // 2 + 80))

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = TennisGame()
    game.run()
