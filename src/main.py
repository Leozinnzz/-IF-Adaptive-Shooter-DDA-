import pygame
import os 
import sys
from pathlib import Path
import random
import settings 
from player import Player
from enemy import Enemy
from powerup import PowerUp
from explosion import Explosion     
from menu import Menu 
from audio import AudioManager
from map import mapManager 
from enemy_bullet import EnemyBullet
from settings_menu import SettingsMenu
from game_over_menu import GameOverMenu
from pause_menu import PauseMenu
from boss import Boss
from hud import HUD
from score_manager import ScoreManager
from ranking_menu import RankingMenu 
from name_entry_menu import NameEntryMenu
from play_flow_menu import PlayFlowMenu
from credits_menu import CreditsMenu

# Compilação do jogo
if getattr(sys, "frozen", False):
    os.chdir(Path(__file__).resolve().parent)

pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("IF Adaptive Shooter")

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22)
font_gameover = pygame.font.SysFont("arial", 50, bold=True)
font_instructions = pygame.font.SysFont("arial", 20)

# Controle de cadência de tiro
last_shot_time = 0
shoot_cooldown = 100

audio = AudioManager()
main_menu = Menu()
settings_menu = SettingsMenu(main_menu.background_frames)
map_manager = mapManager(1, audio=audio)
hud = HUD()
score_manager = ScoreManager(max_entries=5)
game_over_menu = GameOverMenu()
name_entry_menu = NameEntryMenu(score_manager)
ranking_menu = RankingMenu(score_manager, main_menu.background_frames)
pause_menu = PauseMenu()
play_flow_menu = PlayFlowMenu(main_menu.background_frames)
credits_menu = CreditsMenu(main_menu.background_frames)
map_music = []

# Configurações de escolha do jogador
selected_config = {
    "players": "UM JOGADOR",
    "mode": "ENDLESS DDA",
    "map": "ENTRADA_IFNMG",
    "ship": "IF-01 ALPHA"
}

def clamp_spawn_x(sprite, play_bounds):
    left_b, right_b, _, _ = play_bounds
    min_x = left_b + 10
    max_x = max(min_x + 1, right_b - sprite.rect.width - 10)
    sprite.rect.x = random.randint(min_x, max_x)

def reset_game(config=None): 
    global all_sprites, enemy_group, powerup_group, bullet_group, explosion_group, enemy_bullet_group, player, score, current_sanity, powerup_spawn_timer
    global current_wave, enemies_defeated_wave, enemies_required_wave
    global current_music_state, selected_config

    if config:
        selected_config = config.copy()

    all_sprites = pygame.sprite.Group()
    enemy_group = pygame.sprite.Group()
    powerup_group = pygame.sprite.Group()
    bullet_group = pygame.sprite.Group() 
    explosion_group = pygame.sprite.Group()
    enemy_bullet_group = pygame.sprite.Group()

    map_manager.set_map(selected_config.get("map", "ENTRADA_IFNMG"))
    map_manager.reset_scroll()          
    map_manager.play_map_music(audio)   
    current_music_state = "PLAYING"

    play_bounds = map_manager.get_play_bounds()

    player = Player(ship_type=selected_config.get("ship", "IF-01 ALPHA"))
    player.rect.centerx = settings.WIDTH // 2
    player.rect.bottom = play_bounds[3] - 10
    all_sprites.add(player)

    quantity = max(2, (play_bounds[1] - play_bounds[0]) // 180)

    # Inicialização das fases/inimigos
    allowed_enemies = map_manager.get_allowed_enemies()
    current_wave = 1
    enemies_defeated_wave = 0 
    enemies_required_wave = 5

    for _ in range(quantity):
        if current_wave == 1:
            enemy_type = random.choice(["bug", "drone_sintaxe"])
        elif current_wave == 2:
            enemy_type = random.choice(["AND_corrompido", "NOT_corrompido", "OR_corrompido"])
        else: 
            enemy_type = random.choice(allowed_enemies)

        enemy = Enemy(enemy_type)
        clamp_spawn_x(enemy, play_bounds)
        all_sprites.add(enemy)
        enemy_group.add(enemy)
    
    score = 0
    current_sanity = 100
    powerup_spawn_timer = 0
    settings.TIME_SCALE = 1.0

running = True
game_state = "MENU"
current_music_state = "MENU"

reset_game()

while running:

    # Música de menu no jogo
    if game_state == "MENU" and current_music_state != "MENU":
        audio.play_music("src/assets/sounds/Menu.mp3")
        current_music_state = "MENU"
        
    elif game_state == "PLAYING" and current_music_state not in ("PLAYING", "BOSS"):
        audio.stop_music()
        current_music_state = "PLAYING"
        map_manager.play_map_music(audio)

    elif game_state == "GAME_OVER" and current_music_state != "GAME_OVER":
        audio.stop_music()
        audio.play_music("src/assets/sounds/game_over.mp3")
        current_music_state = "GAME_OVER"
        map_manager.reset_scroll()

    # Eventos no teclado e mouse
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE: 
            settings.WIDTH = event.w
            settings.HEIGHT = event.h

            map_manager.resize()
            play_bounds = map_manager.get_play_bounds()

            player.resize(play_bounds)
            player.rect.bottom = play_bounds[3] - 10

            for enemy in enemy_group: 
                enemy.resize()
                enemy.rect.clamp_ip(pygame.Rect(play_bounds[0], play_bounds[2], play_bounds[1] - play_bounds[0], play_bounds[3] - play_bounds[2]))

        elif event.type in (pygame.KEYDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            if game_state == "MENU":
                escolha = main_menu.handle_input(event, audio)
                if escolha == "JOGAR":
                    play_flow_menu.reset()
                    game_state = "PLAY_FLOW"
                elif escolha == "RANKING":
                    ranking_menu.reset_selection()
                    game_state = "RANKING"
                elif escolha in ("CONFIGURAÇÕES", "OPÇÕES"):
                    game_state = "SETTINGS"
                elif escolha == "CRÉDITOS":
                    game_state = "CREDITS"
                elif escolha == "SAIR":
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            elif game_state == "SETTINGS":
                action = settings_menu.handle_input(event, audio)
                if action == "BACK" or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    game_state = "MENU"
                elif action == "TOGGLE_FULLSCREEN":
                    if settings_menu.fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                        settings.WIDTH, settings.HEIGHT = screen.get_size()
                    else:
                        settings.WIDTH = 1280
                        settings.HEIGHT = 720
                        screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)

                    map_manager.resize()
                    play_bounds = map_manager.get_play_bounds()

                    player.resize(play_bounds)
                    player.rect.centerx = settings.WIDTH // 2
                    player.rect.bottom = play_bounds[3] - 10

                    for enemy in enemy_group:
                        enemy.resize()
                        if isinstance(enemy, Boss):
                            enemy.resize()
                        enemy.rect.clamp_ip(pygame.Rect(play_bounds[0], play_bounds[2], play_bounds[1] - play_bounds[0], play_bounds[3] - play_bounds[2]))

            elif game_state == "RANKING":
                action = ranking_menu.handle_input(event, audio)
                if action == "MENU":
                    game_state = "MENU"

            elif game_state == "PLAYING":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                    pause_menu.selected_index = 0
                    game_state = "PAUSED"

            elif game_state == "NAME_ENTRY":
                done = name_entry_menu.handle_input(event, score, current_wave, audio)
                if done:
                    game_over_menu.selected_index = 0
                    game_state = "GAME_OVER"

            elif game_state == "GAME_OVER":
                escolha = game_over_menu.handle_input(event, audio)
                if escolha == "TENTAR NOVAMENTE":
                    reset_game()
                    game_state = "PLAYING"
                elif escolha == "VOLTAR AO MENU":
                    game_over_menu.selected_index = 0
                    game_state = "MENU"
                elif escolha == "SAIR DO JOGO":
                    running = False

            elif game_state == "PLAY_FLOW":
                result = play_flow_menu.handle_input(event, audio)
                if result:
                    if result["action"] == "BACK_TO_MENU":
                        game_state = "MENU"
                    elif result["action"] == "START_GAME":
                        reset_game(result["config"])
                        game_state = "PLAYING"

            elif game_state == "CREDITS":
                if credits_menu.handle_input(event, audio) == "MENU":
                    game_state = "MENU"

            elif game_state == "PAUSED" and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    audio.play_menu_move()

                pause_menu.handle_input(event)

                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    game_state = "PLAYING"

                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    escolha = pause_menu.get_selected_action()
                    if escolha == "CONTINUAR":
                        game_state = "PLAYING"
                    elif escolha == "REINICIAR":
                        reset_game()
                        game_state = "PLAYING"
                    elif escolha == "MENU PRINCIPAL":
                        pause_menu.selected_index = 0
                        game_state = "MENU"    

    keys = pygame.key.get_pressed()

    # Lógica de Gameplay
    if game_state == "PLAYING":
        play_bounds = map_manager.get_play_bounds()

        powerup_spawn_timer += 1
        if powerup_spawn_timer > 300:
            chosen_type = random.choice(['coffee', 'ticket', 'clock', 'shield'])
            powerup = PowerUp(chosen_type)
            clamp_spawn_x(powerup, play_bounds)
            all_sprites.add(powerup)
            powerup_group.add(powerup)
            powerup_spawn_timer = 0

        # Atualizações
        player.update(keys, audio, play_bounds)
        if keys[pygame.K_SPACE]:
            now = pygame.time.get_ticks()
            if now - last_shot_time >= shoot_cooldown:
                last_shot_time = now
                bullet = player.shoot()
                all_sprites.add(bullet)
                bullet_group.add(bullet)
                audio.play_sound("src/assets/sounds/laser.mp3", 0.3)

        enemy_group.update(enemy_group, enemy_bullet_group, play_bounds)
        powerup_group.update()
        bullet_group.update()
        explosion_group.update()
        enemy_bullet_group.update()
        map_manager.update()

        # Colisão tiros x inimigos
        hits = pygame.sprite.groupcollide(enemy_group, bullet_group, False, True, collided=pygame.sprite.collide_mask)
        for enemy in hits:
            enemy.health -= 30
            enemy.hit()
            
            if enemy.health <= 0:
                score += 100
                enemies_defeated_wave += 1 
                
                explosion = Explosion(enemy.rect.center)
                all_sprites.add(explosion)
                explosion_group.add(explosion)
                
                enemy.kill()

                # Validação de passagem de wave
                if enemies_defeated_wave >= enemies_required_wave:
                    current_wave += 1  
                    enemies_defeated_wave = 0
                    enemies_required_wave += 2

                    if current_wave == 2:
                        map_manager.trigger_scroll_transition(current_wave) 

                    elif current_wave == 3:
                        map_manager.trigger_scroll_transition(current_wave)

                    elif current_wave > 3:
                        map_manager.boss_triggered = True
                        if not any(isinstance(s, Boss) for s in enemy_group):
                            boss = Boss("ITERATOR-01")
                            boss.rect.centerx = settings.WIDTH // 2
                            all_sprites.add(boss)
                            enemy_group.add(boss)
                            audio.play_music("src/assets/sounds/boss_music.mp3")
                            current_music_state = "BOSS"
                        if map_manager.boss_triggered == False:
                            audio.stop_music()
                else:
                    if current_wave == 1:
                        enemy_type = random.choice(["bug", "drone_sintaxe"])
                    elif current_wave == 2:
                        enemy_type = random.choice(["AND_corrompido", "NOT_corrompido", "OR_corrompido"])
                    else: 
                        enemy_type = random.choice(map_manager.get_allowed_enemies())
                        
                    new_enemy = Enemy(enemy_type)
                    clamp_spawn_x(new_enemy, play_bounds)
                    all_sprites.add(new_enemy)
                    enemy_group.add(new_enemy)

        # Colisão Power-up
        powerup_collisions = pygame.sprite.spritecollide(player, powerup_group, True, collided=pygame.sprite.collide_mask)
        for p in powerup_collisions:
            ctx = {'score': score, 'sanity': current_sanity}
            p.apply_effect(player, ctx, audio)
            score = ctx['score']
            current_sanity = ctx['sanity']

        # Colisão do jogador com inimigo
        player_colision = pygame.sprite.spritecollide(player, enemy_group, False, collided=pygame.sprite.collide_mask)
        for p in player_colision: 
            if player.hit():
                audio.play_sound("src/assets/sounds/player_hit.mp3", 0.5)
                if not isinstance(p, Boss):
                    p.kill()
                current_sanity -= 32
                if current_sanity <= 0:
                    current_sanity = 0
                    if score_manager.is_high_score(score):
                        name_entry_menu.reset()
                        game_state = "NAME_ENTRY"
                    else:
                        game_over_menu.selected_index = 0
                        game_state = "GAME_OVER"

        # Colisão de projétil inimigo
        bullet_hits = pygame.sprite.spritecollide(player, enemy_bullet_group, False, collided=pygame.sprite.collide_mask)
        for b in bullet_hits:
            if player.hit():
                audio.play_sound("src/assets/sounds/player_hit.mp3", 0.7)
                b.kill() 
                current_sanity -= 16
                if current_sanity <= 0:
                    current_sanity = 0
                    if score_manager.is_high_score(score):
                        name_entry_menu.reset()
                        game_state = "NAME_ENTRY"
                    else:
                        game_over_menu.selected_index = 0
                        game_state = "GAME_OVER"

    # Renderização
    if game_state == "MENU": 
        main_menu.draw(screen)

    elif game_state == "SETTINGS":
        settings_menu.draw(audio, screen)

    elif game_state == "RANKING":
        ranking_menu.draw(screen)

    elif game_state in ("PLAYING", "PAUSED"):
        map_manager.draw(screen)
        all_sprites.draw(screen)
        enemy_bullet_group.draw(screen)

        # Barra de vida dos inimigos
        for enemy in enemy_group:
            if hasattr(enemy, "draw_health_bar"):
                enemy.draw_health_bar(screen)

        # 3. HUD - Wave (centralizado na plaquinha superior da moldura)
        hud.draw_wave_banner(screen, current_wave, enemies_defeated_wave, enemies_required_wave)

        # Moldura fina encaixada na tela inteira
        map_manager.draw_frame(screen)

        # Fontes proporcionais à resolução atual
        hud_font = pygame.font.SysFont("arial", max(15, int(settings.HEIGHT * 0.026)), bold=True)
        wave_font = pygame.font.SysFont("arial", max(14, int(settings.HEIGHT * 0.022)), bold=True)

        # 1. HUD - Sanidade (canto inferior esquerdo, acima da borda verde)
        scale_hud = (settings.WIDTH / 1280.0) * 0.55
        hud_x = int(settings.WIDTH * 0.045)
        hud_y = int(settings.HEIGHT * 0.915) - int(80 * scale_hud)
        hud.draw_sanity(screen, current_sanity, pos=(hud_x, hud_y), scale=scale_hud)

        # 2. HUD - Score (canto inferior direito, acima da borda verde)
        score_text = hud_font.render(f"Score: {score}", True, settings.WHITE)
        score_rect = score_text.get_rect()
        score_rect.right = int(settings.WIDTH * 0.955)
        score_rect.bottom = int(settings.HEIGHT * 0.945)
        screen.blit(score_text, score_rect)


        if game_state == "PAUSED":
            pause_menu.draw(screen)

    elif game_state == "NAME_ENTRY":
        name_entry_menu.draw(screen, score, current_wave)

    elif game_state == "PLAY_FLOW":
        play_flow_menu.draw(screen)

    elif game_state == "CREDITS":
        credits_menu.draw(screen)

    elif game_state == "GAME_OVER":
        game_over_menu.draw(screen, score, current_wave)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()