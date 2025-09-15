import random
import pygame
import config

class Player:
    def __init__(self):
        # Bird
        self.x , self.y = 50, 200
        self.rect = pygame.Rect(self.x, self.y, 20, 20)
        self.color = random.randint(100,255), random.randint(100,255), random.randint(100,255)
        self.vel = 0
        self.flap = False
        self.alive = True

        # Ai
        from Agent import Agent
        self.Agent = Agent()
        self.decision = None

        # for RL bookkeeping
        self.prev_state = None
        self.prev_action = None

    def convert(self, pipes):
        """
        Trả về (x_idx, y_idx) đã diskretize:
        - x: khoảng cách ngang từ bird tới ống tiếp theo được chia làm 7 ô
        - y: khoảng cách dọc từ bird tới mép trên của bottom pipe chia làm 21 ô
        Hàm trả về index đã clamp trong khoảng hợp lệ của Q-table.
        """
        if not pipes:
            # nếu không có ống, trả default (furthest)
            dist_x = config.win_width
            bottom_y = config.ground_level
        else:
            # lấy ống đầu tiên chưa qua (pipes[0] theo cấu trúc của bạn)
            pipe = pipes[0]
            # khoảng cách ngang từ bird tới ống (dương nếu ống ở phía phải)
            dist_x = max(0, pipe.x - self.rect.x)
            # y của top của bottom pipe (vị trí bắt đầu rect bottom)
            bottom_y = config.ground.ground_level - pipe.bottom_height

        # chia thành 7 ô ngang
        seg_x = max(1, config.win_width // 7)   # tránh chia 0
        x_idx = int(dist_x / seg_x)
        x_idx = max(0, min(x_idx, 6))  # clamp 0..6

        # khoảng cách dọc: bottom pipe top y trừ bird y
        dy = bottom_y - self.rect.y
        # dịch chuyển để tránh âm: cho vào khoảng dương
        # ta map dy từ e.g. [-win_height..win_height] -> index 0..20
        seg_y = max(1, config.win_height // 21)
        # shift: thêm win_height để đảm bảo >=0
        y_shifted = dy + config.win_height
        y_idx = int(y_shifted / seg_y)
        y_idx = max(0, min(y_idx, 20))  # clamp 0..20

        return x_idx, y_idx

    def draw(self,window):
        pygame.draw.rect(window, self.color, self.rect)

    def ground_colission(self,ground):
        return pygame.Rect.colliderect(self.rect, ground)

    def sky_colission(self):
        return bool(self.rect.y < 30)

    def pipe_colission(self,pipes):
        # kiểm tra tất cả ống, trả True nếu va chạm
        for pipe in pipes:
            if pygame.Rect.colliderect(self.rect, pipe.top_rect) or pygame.Rect.colliderect(self.rect, pipe.bottom_rect):
                return True
        return False

    def update(self, ground):
        if not (self.ground_colission(ground.rect) or self.pipe_colission(config.pipes)):
            # gravity
            self.vel += 0.25
            self.rect.y += self.vel
            if self.vel >= 5:
                self.vel = 5
        else:
            self.alive = False
            self.flap = False
            self.vel = 0

    def bird_flap(self):
        if not self.flap and not self.sky_colission():
            self.flap = True
            self.vel = -5
        if self.vel >= 3:
            self.flap = False

    # ---- AI integration ----
    def think(self, pipes):
        """
        Gọi Agent để chọn action dựa trên trạng thái hiện tại.
        Trả về action (0 = no flap, 1 = flap).
        Cập nhật prev_state, prev_action để dùng khi làm Q-update sau khi nhận reward.
        """
        state = self.convert(config.pipes)
        action = self.Agent.choose_action(state)  # 0/1
        self.prev_state = state
        self.prev_action = action

        if action == 1:
            self.bird_flap()
        # lưu action để dùng cho Q update bên ngoài (sau khi tính reward)
        self.decision = action
        return action
