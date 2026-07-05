import pygame

class Enemy(pygame.sprite.Sprite):
    def __init__(self, health, animation_list, x, y, speed):
        pygame.sprite.Sprite.__init__(self)
        self.alive = True
        self.speed = speed
        self.health = health
        self.max_health = health  # NEW: store starting HP for health bar
        self.last_attack = pygame.time.get_ticks()
        self.attack_cooldown = 1000
        self.animation_list = animation_list
        self.frame_index = 0
        self.action = 0  # 0: walk, 1: attack, 2: death
        self.update_time = pygame.time.get_ticks()

        # Load death sound effect
        self.death_sound = pygame.mixer.Sound("music/deathsc.mp3")
        self.death_sound.set_volume(0.8)

        # Load attack sound effect
        self.attack_sound = pygame.mixer.Sound("music/sword.mp3")
        self.attack_sound.set_volume(0.1)

        # Select starting image
        self.image = self.animation_list[self.action][self.frame_index]
        self.rect = pygame.Rect(0, 0, 25, 40)
        self.rect.center = (x, y)

    def update(self, surface, target, bullet_group):
        if self.alive:
            # Check for collision with bullets
            if pygame.sprite.spritecollide(self, bullet_group, True):
                self.health -= 25

            # Check if enemy reached the castle
            if self.rect.right > target.rect.left:
                self.update_action(1)

            # Movement
            if self.action == 0:
                self.rect.x += self.speed

            # Attack
            if self.action == 1:
                if pygame.time.get_ticks() - self.last_attack > self.attack_cooldown:
                    target.health -= 25
                    if target.health < 0:
                        target.health = 0
                    self.attack_sound.play()  # Play attack sound here
                    self.last_attack = pygame.time.get_ticks()

            # Death check
            if self.health <= 0:
                target.money += 100
                target.score += 100
                self.update_action(2)  # death
                self.death_sound.play()
                self.alive = False

        self.update_animation()
        surface.blit(self.image, (self.rect.x - 10, self.rect.y - 15))

    def update_animation(self):
        ANIMATION_COOLDOWN = 50
        self.image = self.animation_list[self.action][self.frame_index]
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 2:
                self.frame_index = len(self.animation_list[self.action]) - 1
            else:
                self.frame_index = 0

    def update_action(self, new_action):
        if new_action != self.action:
            self.action = new_action
            self.frame_index = 0
            self.update_time = pygame.time.get_ticks()
