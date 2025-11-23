import pygame, sys, random

pygame.init()

# Screen setup
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Flappy Bird")

# Game Variables
gravity = 0.25
bird_movement = 0
game_active = True
score = 0
high_score = 0
pipe_list = []
SPAWNPIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWNPIPE, 1200)
pipe_height = [200, 300, 400]

# Colors
SKY_BLUE = (135, 206, 235)
GREEN = (0, 200, 0)
BROWN = (222, 184, 135)
WHITE = (255, 255, 255)

# Font
font = pygame.font.Font(pygame.font.get_default_font(), 36)

# Bird animation frames
bird_downflap = pygame.Surface((34, 24))
bird_midflap = pygame.Surface((34, 24))
bird_upflap = pygame.Surface((34, 24))

bird_downflap.fill((255, 255, 0))
bird_midflap.fill((255, 220, 0))
bird_upflap.fill((255, 180, 0))
bird_frames = [bird_downflap, bird_midflap, bird_upflap]
bird_index = 0
bird_surface = bird_frames[bird_index]
bird_rect = bird_surface.get_rect(center=(100, HEIGHT // 2))

BIRDFLAP = pygame.USEREVENT + 1
pygame.time.set_timer(BIRDFLAP, 200)

# Pipe
pipe_surface = pygame.Surface((60, 400))
pipe_surface.fill(GREEN)

# Floor
floor_surface = pygame.Surface((WIDTH, 100))
floor_surface.fill(BROWN)
floor_x_pos = 0

# Optional Sounds — safely handled
def safe_load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        class DummySound:
            def play(self): pass
        return DummySound()

flap_sound = safe_load_sound("flap.wav")
hit_sound = safe_load_sound("hit.wav")
score_sound = safe_load_sound("point.wav")

score_sound_countdown = 100

def draw_floor():
    screen.blit(floor_surface, (floor_x_pos, HEIGHT - 100))
    screen.blit(floor_surface, (floor_x_pos + WIDTH, HEIGHT - 100))

def create_pipe():
    random_pipe_pos = random.choice(pipe_height)
    bottom_pipe = pipe_surface.get_rect(midtop=(500, random_pipe_pos))
    top_pipe = pipe_surface.get_rect(midbottom=(500, random_pipe_pos - 150))
    return bottom_pipe, top_pipe

def move_pipes(pipes):
    for pipe in pipes:
        pipe.centerx -= 3
    return [pipe for pipe in pipes if pipe.right > -50]

def draw_pipes(pipes):
    for pipe in pipes:
        if pipe.bottom >= HEIGHT:
            screen.blit(pipe_surface, pipe)
        else:
            flip_pipe = pygame.transform.flip(pipe_surface, False, True)
            screen.blit(flip_pipe, pipe)

def check_collision(pipes):
    for pipe in pipes:
        if bird_rect.colliderect(pipe):
            hit_sound.play()
            return False
    if bird_rect.top <= -100 or bird_rect.bottom >= HEIGHT - 100:
        hit_sound.play()
        return False
    return True

def rotate_bird(bird):
    new_bird = pygame.transform.rotozoom(bird, -bird_movement * 3, 1)
    return new_bird

def bird_animation():
    new_bird = bird_frames[bird_index]
    new_bird_rect = new_bird.get_rect(center=(100, bird_rect.centery))
    return new_bird, new_bird_rect

def display_score(game_state):
    if game_state == 'main_game':
        score_surface = font.render(str(int(score)), True, WHITE)
        score_rect = score_surface.get_rect(center=(WIDTH / 2, 50))
        screen.blit(score_surface, score_rect)
    if game_state == 'game_over':
        score_surface = font.render(f'Score: {int(score)}', True, WHITE)
        score_rect = score_surface.get_rect(center=(WIDTH / 2, 50))
        screen.blit(score_surface, score_rect)

        high_score_surface = font.render(f'High Score: {int(high_score)}', True, WHITE)
        high_score_rect = high_score_surface.get_rect(center=(WIDTH / 2, HEIGHT / 2))
        screen.blit(high_score_surface, high_score_rect)

def update_score(score, high_score):
    if score > high_score:
        high_score = score
    return high_score

# Game loop
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and game_active:
                bird_movement = 0
                bird_movement -= 6
                flap_sound.play()
            if event.key == pygame.K_SPACE and not game_active:
                game_active = True
                pipe_list.clear()
                bird_rect.center = (100, HEIGHT // 2)
                bird_movement = 0
                score = 0

        if event.type == SPAWNPIPE:
            pipe_list.extend(create_pipe())

        if event.type == BIRDFLAP:
            bird_index = (bird_index + 1) % len(bird_frames)
            bird_surface, bird_rect = bird_animation()

    screen.fill(SKY_BLUE)

    if game_active:
        # Bird
        bird_movement += gravity
        rotated_bird = rotate_bird(bird_surface)
        bird_rect.centery += bird_movement
        screen.blit(rotated_bird, bird_rect)
        game_active = check_collision(pipe_list)

        # Pipes
        pipe_list = move_pipes(pipe_list)
        draw_pipes(pipe_list)

        # Score
        score += 0.01
        display_score('main_game')
        score_sound_countdown -= 1
        if score_sound_countdown <= 0:
            score_sound.play()
            score_sound_countdown = 100
    else:
        high_score = update_score(score, high_score)
        display_score('game_over')

    # Floor
    floor_x_pos -= 1
    draw_floor()
    if floor_x_pos <= -WIDTH:
        floor_x_pos = 0

    pygame.display.update()
    clock.tick(60)
