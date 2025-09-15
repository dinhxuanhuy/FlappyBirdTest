import pygame
from sys import exit
import config
import components
import population
import player
pygame.init()
bird = player.Player()
clock = pygame.time.Clock()
def generate_pipe():
    config.pipes.append(components.Pipes(config.win_width))

def quit_game():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
def main():
    generation = 1
    scores = []            # lưu điểm từng generation (cho việc log)
    save_every = 20        # lưu q_table mỗi N generation
    pipe_spawn_timer = 10
    bird = player.Player() # tạo bird mới (Agent được load trong Player)
    clock = pygame.time.Clock()

    # Một biến để theo dõi pipe vừa được pass (để chỉ reward 1 lần)
    # Ta sẽ phát hiện khi p.passed chuyển từ False->True
    while True:
        # reset environment cho mỗi generation
        config.pipes.clear()
        pipe_spawn_timer = 10
        bird = player.Player()
        score = 0
        frames = 0

        # mỗi generation chạy tới khi bird chết
        while bird.alive:
            # sự kiện thoát
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    # lưu Q trước khi thoát
                    bird.Agent.save_q_table()
                    pygame.quit()
                    exit()

            # Vẽ nền & ground
            config.window.fill((0, 0, 0))
            config.ground.draw(config.window)

            # spawn pipe theo timer
            if pipe_spawn_timer <= 0:
                generate_pipe()
                pipe_spawn_timer = 200
            pipe_spawn_timer -= 1

            # update pipes: draw, update, check off_screen
            for p in list(config.pipes):
                p.draw(config.window)
                p.update()
                # nếu pipe off_screen thì remove
                if p.off_screen:
                    try:
                        config.pipes.remove(p)
                    except ValueError:
                        pass

            # --- AI quyết định mỗi frame ---
            # Lấy trạng thái trước (convert lưu trong player.think nội bộ)
            prev_state = bird.convert(config.pipes)
            action = bird.Agent.choose_action(prev_state)  # 0/1
            # thực hiện action
            if action == 1:
                bird.bird_flap()
            bird.prev_state = prev_state
            bird.prev_action = action

            # cập nhật vật lý & kiểm tra va chạm
            bird.update(config.ground)

            # tính reward:
            # mặc định reward mỗi frame sống = +1
            if bird.alive:
                reward = 1
            else:
                reward = -1000

            # cộng reward khi vừa pass pipe (chỉ 1 lần / pipe)
            # kiểm tra pipes trong config.pipes: nếu p.passed True và p chưa được tính reward
            # để đơn giản, khi p.passed True ta cộng score và reward (một lần)
            for p in config.pipes:
                if p.passed and not getattr(p, "reward_given", False):
                    score += 1
                    reward += 50   # extra reward khi pass pipe
                    p.reward_given = True

            # Lấy trạng thái mới
            new_state = bird.convert(config.pipes)

            # Gọi cập nhật Q
            bird.Agent.update_q(bird.prev_state, bird.prev_action, reward, new_state)

            # Vẽ bird
            bird.draw(config.window)

            # Hiển thị score + generation (tuỳ thích)
            # (dùng pygame Font nếu bạn có, hoặc bỏ qua)
            # update màn hình & tick
            pygame.display.flip()
            clock.tick(1000)
            frames += 1

        # Khi bird chết -> kết thúc generation
        print(f"Generation {generation} finished. Score: {score}, Frames: {frames}, Epsilon: {bird.Agent.epsilon:.4f}")
        scores.append(score)

        # lưu Q định kỳ (hoặc khi muốn)
        if generation % save_every == 0:
            bird.Agent.save_q_table()
            print(f"Saved Q-table at generation {generation}")

        # giảm epsilon để agent dần exploit nhiều hơn
        bird.Agent.epsilon = max(0.01, bird.Agent.epsilon * 0.995)

        # tăng generation, tiếp tục (một generation mới sẽ tạo bird mới và config.pipes.clear())
        generation += 1
if __name__ == "__main__":
    main()