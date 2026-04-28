import os
import random
import sys
import time
import math
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  # 爆弾の数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def auto(obj_rct: pg.Rect, target_rct: pg.Rect) -> tuple[int, int]:
    """"
    ビームが爆弾を追従するための関数
    引数1 obj_rct：ビームのRect
    引数2 target_rct：爆弾のRect
    戻り値：ビームの速度ベクトル（タプル）
    """
    diff_x = target_rct.centerx - obj_rct.centerx  # 差ベクトルの計算
    diff_y = target_rct.centery - obj_rct.centery

    distance = math.sqrt(diff_x**2 + diff_y**2)  # 距離の計算
    if distance == 0:  # 目標とビームが同じ位置にいる場合の処理
        return (0, 0)
    # 速度ベクトルを正規化して返す
    return (int(diff_x / distance * 5), int(diff_y / distance * 5))

class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)  # デフォルトのこうかとん（左向き）
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)  # こうかとんの向き（右向き）

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.dire = tuple(sum_mv)  # こうかとんの向きを更新
            self.img = __class__.imgs[self.dire]  # こうかとんの画像を更新
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird:"Bird"):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        self.vx, self.vy = bird.dire  # ビームの速度ベクトルはこうかとんの向きに基づく
        # atan2(-y, x) で角度を求め、degrees で度数法に変換
        theta = math.atan2(-self.vy, self.vx)
        angle = math.degrees(theta)

        # ビーム画像をこうかとんの向きに合わせて回転させる
        self.img = pg.transform.rotozoom(pg.image.load("fig/beam.png"), angle, 1.0)
        self.rct = self.img.get_rect()

        # 4. 初期位置の調整（指示の数式を適用）
        self.rct.centerx = bird.rct.centerx + bird.rct.width * self.vx / 5
        self.rct.centery = bird.rct.centery + bird.rct.height * self.vy / 5

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)
        else:
            self = None  # ビームが画面外に出たら消す    


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Score:
    """
    スコアに関するクラス
    """
    def __init__(self):
        self.font = pg.font.SysFont(None, 30)  # フォントの設定
        self.color = (0, 0, 255)  # 青色
        self.score = 0  # スコアの初期値
        self.img = self.font.render(f"SCORE: {self.score}", 0, self.color)  # スコア表示用の画像
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT-50)  # スコア表示位置
    
    def update(self, screen: pg.Surface):
        """
        スコアを更新し、画面に表示する
        引数 screen：画面Surface
        """
        self.img = self.font.render(f"SCORE: {self.score}", 0, self.color)  # スコア表示用の画像を更新
        screen.blit(self.img, self.rct)  # スコアを画面に転送
        

class Explosion:
    """
    爆発に関するクラス
    """
    def __init__(self, bomb: "Bomb"):
        self.img1 = pg.image.load("fig/explosion.gif")
        self.img2 = pg.transform.flip(self.img1, True, True)  # 爆発画像を反転させる
        self.rct = self.img1.get_rect()
        self.rct.center = bomb.rct.center  # 爆弾の位置に爆発を表示
        self.life = 20  # 爆発の寿命（フレーム数）
    def update(self, screen: pg.Surface):
        if self.life > 0:
            if self.life % 2 == 0:
                screen.blit(self.img1, self.rct)  # 爆発を画面に転送
            else:
                screen.blit(self.img2, self.rct)  # 爆発を画面に転送
            self.life -= 1  # 寿命を減らす
        else:
            self = None  # 爆発が寿命を迎えたら消す


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))    
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    beams = []  # ビームのリストを初期化
    beam = None  # ゲーム初期化時にはビームは存在しない
    score = Score()  # スコアクラスのインスタンスを生成
    explosions = []  # 爆発のリスト
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                # スペースキー押下でBeamクラスのインスタンス生成
                beams.append(Beam(bird))
        screen.blit(bg_img, [0, 0])
        
        for bomb in bombs:
            if bird.rct.colliderect(bomb.rct):
                # ゲームオーバー画面
                bird.change_img(8, screen)
                font = pg.font.Font(None, 80)
                txt = font.render("GAME OVER", True, (255, 0, 0))
                screen.blit(txt, (WIDTH//2-150, HEIGHT//2))
                pg.display.update()
                time.sleep(1)
                return
        
        # こうかとんと爆弾の衝突判定
        for i, bomb in enumerate(bombs):
            for j, beam in enumerate(beams):
                if bird.rct.colliderect(bomb.rct):
                    # ゲームオーバー時に，こうかとん画像を切り替え，1秒間表示させる
                    bird.change_img(8, screen)
                    pg.display.update()
                    time.sleep(1)
                    return

        # ビームと爆弾の衝突判定
        for i, bomb in enumerate(bombs):
            for j, beam in enumerate(beams):
                if beams[j] is not None and bombs[i] is not None:
                    if beams[j].rct.colliderect(bombs[i].rct):
                        explosions.append(Explosion(bombs[i]))  # 爆発を追加
                        # ビームと爆弾が衝突したら，爆弾を消す
                        bombs[i] = None
                        beams[j] = None
                        score.score += 1  # スコアを1点加算
                        #   pg.display.update()
        
        bombs = [bomb for bomb in bombs if bomb is not None]  # Noneの爆弾をリストから削除
        beams = [beam for beam in beams if beam is not None]  # Noneのビームをリストから削除
        explosions = [explosion for explosion in explosions if explosion is not None]  # Noneの爆発をリストから削除

        key_lst = pg.key.get_pressed()  
        bird.update(key_lst, screen)
        for beam in beams:
            beam.update(screen)
        for bomb in bombs:
            bomb.update(screen)
        for explosion in explosions:
            explosion.update(screen)
            score.update(screen)  # スコアを更新して画面に表示
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
