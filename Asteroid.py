import pygame
import math
import random

pygame.init()

NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
VERDE = (0, 255, 0)
AZUL = (0, 0, 255)

ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Asteroids")
reloj = pygame.time.Clock()

fuente_score = pygame.font.SysFont("Arial", 20)
fuente_gameover = pygame.font.SysFont("Arial", 40)

class Nave:
    def __init__(self):
        self.x = ANCHO // 2
        self.y = ALTO // 2
        self.angulo = 0 
        self.velocidad_giro = 5
        self.vel_x = 0
        self.vel_y = 0
        self.aceleracion = 0.2
        self.friccion = 0.98 
        self.puntos_base = [(0, -20), (-10, 10), (10, 10)] 

    def rotar(self, direccion):
        self.angulo += (direccion * self.velocidad_giro)

    def impulsar(self):
        rad = math.radians(self.angulo)
        self.vel_x += math.sin(-rad) * self.aceleracion
        self.vel_y += math.cos(-rad) * self.aceleracion

    def mover(self):
        self.x -= self.vel_x
        self.y -= self.vel_y
        
        self.vel_x *= self.friccion
        self.vel_y *= self.friccion
        if self.x > ANCHO: self.x = 0
        elif self.x < 0: self.x = ANCHO
        if self.y > ALTO: self.y = 0
        elif self.y < 0: self.y = ALTO

    def obtener_puntos_rotados(self):
        rad = math.radians(self.angulo)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        
        puntos_nuevos = []
        for px, py in self.puntos_base:
            rot_x = px * cos_a - py * sin_a
            rot_y = px * sin_a + py * cos_a
            
            final_x = rot_x + self.x
            final_y = rot_y + self.y
            puntos_nuevos.append((final_x, final_y))
            
        return puntos_nuevos

    def obtener_punta(self):
        puntos = self.obtener_puntos_rotados()
        return puntos[0] 

    def dibujar(self, superficie):
        pygame.draw.polygon(superficie, BLANCO, self.obtener_puntos_rotados(), 2)

class Bala:
    def __init__(self, x, y, angulo):
        self.x = x
        self.y = y
        self.velocidad = 10
        self.radio = 3
        rad = math.radians(angulo)
        self.dx = math.sin(-rad) * self.velocidad
        self.dy = math.cos(-rad) * self.velocidad 
        
    def mover(self):
        self.x -= self.dx
        self.y -= self.dy

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, BLANCO, (int(self.x), int(self.y)), self.radio)

class Asteroide:
    def __init__(self):
        self.x = random.randint(0, ANCHO)
        self.y = random.randint(-50, -10) 
        self.radio = random.randint(20, 50) 
        self.velocidad_y = random.randint(1, 4)
        self.velocidad_x = random.randint(-2, 2)
        self.vertices = []
        num_puntos = random.randint(8, 14) 
        
        for i in range(num_puntos):
            angulo = math.radians((i / num_puntos) * 360)
            variacion = random.uniform(0.7, 1.3)
            radio_actual = self.radio * variacion
            vx = radio_actual * math.cos(angulo)
            vy = radio_actual * math.sin(angulo)
            self.vertices.append((vx, vy))
    def mover(self):
        self.x += self.velocidad_x
        self.y += self.velocidad_y
        if self.y > ALTO + 50:
            self.y = -50
            self.x = random.randint(0, ANCHO)
        if self.x > ANCHO + 50: self.x = -50
        if self.x < -50: self.x = ANCHO + 50

    def dibujar(self, superficie):
        puntos_finales = []
        for vx, vy in self.vertices:
            puntos_finales.append((self.x + vx, self.y + vy))
        pygame.draw.polygon(superficie, VERDE, puntos_finales, 2)
        
nave = None
balas = []
asteroides = []
puntaje = 0
game_over = False

def reiniciar_juego():
    global nave, balas, asteroides, puntaje, game_over
    nave = Nave()
    balas = []
    asteroides = [Asteroide() for _ in range(6)]
    puntaje = 0
    game_over = False

def juego():
    global game_over, puntaje 
    
    reiniciar_juego() 
    corriendo = True

    while corriendo:
        reloj.tick(60) 
        pantalla.fill(NEGRO)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            
            if evento.type == pygame.KEYDOWN:
                if not game_over:
                    if evento.key == pygame.K_SPACE:
                        punta_x, punta_y = nave.obtener_punta()
                        balas.append(Bala(punta_x, punta_y, nave.angulo))
                else:
                    if evento.key == pygame.K_r:
                        reiniciar_juego()

        if not game_over:
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_LEFT]:
                nave.rotar(-1) 
            if teclas[pygame.K_RIGHT]:
                nave.rotar(1)
            if teclas[pygame.K_UP]:
                nave.impulsar()

            nave.mover() 

            for bala in balas[:]:
                bala.mover()
                if bala.x < 0 or bala.x > ANCHO or bala.y < 0 or bala.y > ALTO:
                    balas.remove(bala)

            for asteroide in asteroides:
                asteroide.mover()
                
                dist_nave = math.hypot(nave.x - asteroide.x, nave.y - asteroide.y)
                if dist_nave < asteroide.radio + 10: 
                    game_over = True
                    

                for bala in balas[:]:
                    dist_bala = math.hypot(bala.x - asteroide.x, bala.y - asteroide.y)
                    if dist_bala < asteroide.radio + bala.radio:
                        balas.remove(bala)
                        asteroide.y = -50 
                        asteroide.x = random.randint(0, ANCHO)
                        asteroide.velocidad_y = random.randint(1, 5)
                        puntaje += 10 
                        break 

        if not game_over:
            nave.dibujar(pantalla)
            for bala in balas:
                bala.dibujar(pantalla)
            for asteroide in asteroides:
                asteroide.dibujar(pantalla)
            
            texto_puntaje = fuente_score.render(f"Puntaje: {puntaje}", True, BLANCO)
            pantalla.blit(texto_puntaje, (10, 10))

        else:
            texto = fuente_gameover.render("GAME OVER", True, BLANCO)
            texto_rect = texto.get_rect(center=(ANCHO//2, ALTO//2))
            pantalla.blit(texto, texto_rect)
            
            texto_reintentar = fuente_score.render("Presiona 'R' para reiniciar", True, BLANCO)
            texto_r_rect = texto_reintentar.get_rect(center=(ANCHO//2, ALTO//2 + 50))
            pantalla.blit(texto_reintentar, texto_r_rect)

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    juego()