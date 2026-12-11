import random
import math
import settings
from enemy import Enemy

FORMATION_TYPES = ["linha", "coluna", "v", "diamante", "circular", "enxame"]

def _get_formation_offsets(formation_name, count, spacing_x, spacing_y):
    """Retorna lista de offsets (dx, dy) relativos ao centro do esquadrão."""
    offsets = []

    if formation_name == "linha":
        # 5 inimigos lado a lado
        n = max(3, count)
        start_x = -((n - 1) * spacing_x) / 2
        for i in range(n):
            offsets.append((start_x + i * spacing_x, 0))

    elif formation_name == "coluna":
        # 5 inimigos em fila indiana vertical
        n = max(3, count)
        for i in range(n):
            offsets.append((0, -i * spacing_y))

    elif formation_name == "v":
        # Ponta no meio embaixo e asas abrindo para cima (igual à imagem)
        n = max(3, count if count % 2 == 1 else count + 1)
        offsets.append((0, 0))  # Líder na ponta inferior
        for step in range(1, (n // 2) + 1):
            offsets.append((-step * spacing_x * 0.85, -step * spacing_y * 0.75))
            offsets.append((step * spacing_x * 0.85, -step * spacing_y * 0.75))

    elif formation_name == "diamante":
        # Topo, linha do meio com 3, e ponta inferior (5 inimigos)
        offsets = [
            (0, -spacing_y * 1.6),                   # Topo
            (-spacing_x * 0.9, -spacing_y * 0.8),    # Esquerda
            (0, -spacing_y * 0.8),                   # Centro
            (spacing_x * 0.9, -spacing_y * 0.8),     # Direita
            (0, 0),                                  # Base
        ]

    elif formation_name == "circular":
        # Anel de 6 inimigos distribuídos em 360 graus
        n = 6
        radius_x = spacing_x * 1.15
        radius_y = spacing_y * 1.05
        for i in range(n):
            ang = (2 * math.pi * i / n) - (math.pi / 2)
            offsets.append((math.cos(ang) * radius_x, math.sin(ang) * radius_y - radius_y))

    elif formation_name == "enxame":
        # Grupo disperso orgânico sem sobreposição
        n = max(5, count)
        for i in range(n):
            dx = random.uniform(-spacing_x * 1.4, spacing_x * 1.4)
            dy = -i * (spacing_y * 0.65) + random.uniform(-15, 15)
            offsets.append((dx, dy))

    return offsets


def spawn_squad(
    allowed_enemies,
    bounds,
    formation_name=None,
    move_pattern=None,
    enemy_type=None,
    count=5,
):
    """
    Cria um esquadrão completo na formação e padrão de movimento escolhidos.
    Retorna a lista de instâncias Enemy prontas para adicionar aos sprite groups.
    """
    formation = formation_name or random.choice(FORMATION_TYPES)
    chosen_type = enemy_type or random.choice(allowed_enemies)

    # Cria um protótipo só para ler o tamanho real do sprite e a velocidade base
    sample = Enemy(chosen_type, bounds)
    sprite_w = sample.rect.width
    sprite_h = sample.rect.height
    base_speed_y = sample.speed_y
    chosen_pattern = move_pattern or sample.move_pattern

    left_b = bounds[0] + 10 if bounds else 50
    right_b = bounds[1] - 10 if bounds else settings.WIDTH - 50
    lane_w = max(120, right_b - left_b)

    # Espaçamento proporcional ao tamanho da nave para nunca colidirem entre si
    spacing_x = min(sprite_w * 1.25, lane_w / 5.5)
    spacing_y = sprite_h * 1.15

    offsets = _get_formation_offsets(formation, count, spacing_x, spacing_y)

    # Descobre a largura total da formação para sortear um centro X que caiba 100% na pista
    min_dx = min(dx for dx, _ in offsets)
    max_dx = max(dx for dx, _ in offsets)
    min_center_x = left_b - min_dx
    max_center_x = (right_b - sprite_w) - max_dx

    if min_center_x >= max_center_x:
        center_x = (left_b + right_b - sprite_w) / 2
    else:
        center_x = random.uniform(min_center_x, max_center_x)

    base_y = -sprite_h - 20
    sync_angle = random.uniform(0, math.pi * 2)
    sync_dir = random.choice([-1, 1])

    squad = []
    for dx, dy in offsets:
        member = Enemy(chosen_type, bounds, move_pattern=chosen_pattern)
        member.configure_squad_member(
            x=center_x + dx,
            y=base_y + dy,
            pattern_name=chosen_pattern,
            speed_y=base_speed_y,
            sync_angle=sync_angle,
            sync_dir=sync_dir,
        )
        squad.append(member)

    return squad