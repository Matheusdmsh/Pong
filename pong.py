import pygame, sys

from configuracoes import *
from bola import Bola
from raquete import Raquete
from hud import HUD


class Pong:
    """Classe responsável pelo jogo."""
    def __init__(self):
        """Função responsável por inicializar a classe."""
        # Inicializar o Pygame 
        pygame.init()

        # Tela do jogo 
        self.TELA = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))

        #Definir o título da tela 
        pygame.display.set_caption('Pong')

        #Limitar o FPS
        self.clock = pygame.time.Clock()

        #Criar a bola
        self.bola = Bola(self.TELA)

        #Criar as raquetes 
        self.jogador_1 = Raquete(self.TELA, 'jogador_1')
        self.jogador_2 = Raquete(self.TELA, 'jogador_2')

        #Criar o HUD 
        self.hud = HUD(self.TELA)

        #Dificuldade por tempo
        self.nerfou_raquete = False       
        self.buffou_bola = False          
        self.restaurou_raquete = False    

        # Guardar altura inicial da raquete para restaurar depois
        self.altura_inicial_raquete = self.jogador_1.altura

        #FLAGS de dificuldade
        self.nerfou_raquete = False
        self.buffou_bola = False
    

        #Cronômetro
        self.inicio_ms = 0
    
    
    def menu_inicial(self):
        """Exibe o menu inicial do jogo"""
        fonte = pygame.font.Font(None, 60)

        try:
            pygame.mixer.music.load('./assets/intro.mp3')
            pygame.mixer.music.play(2)   
            pygame.mixer.music.set_volume(0.5)
        except:
            pass 

        while True:
            self.TELA.fill(PRETO)

            titulo = fonte.render("PONG", True, BRANCO)
            opc1 = fonte.render("1 - IA ", True, BRANCO)
            opc2 = fonte.render("2 - Multiplayer", True, BRANCO)
           

            self.TELA.blit(titulo, (LARGURA_TELA//2 - titulo.get_width()//2, 120))
            self.TELA.blit(opc1, (LARGURA_TELA//2 - opc1.get_width()//2, 250))
            self.TELA.blit(opc2, (LARGURA_TELA//2 - opc2.get_width()//2, 320))
            

            pygame.display.flip()

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN:
                    if evento.key in (pygame.K_1, pygame.K_KP1):
                        return False, "forte"    
                    if evento.key in (pygame.K_2, pygame.K_KP2):
                        return True, "forte"      
                  
        
    def executar(self):
        """Função responsável por executar o jogo."""
        #Game loop: coração do jogo 

        self.multiplayer, self.dificuldade = self.menu_inicial()

        pygame.mixer.music.stop()

        self.inicio_ms = pygame.time.get_ticks()


        while True:

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            #Obter o estado das teclas 
            teclas = pygame.key.get_pressed()

            #Raquete do jogador 1
            if teclas[pygame.K_w]:
                self.jogador_1.atualizar(True)
            if teclas[pygame.K_s]:
                self.jogador_1.atualizar(False)

            #Raquete do jogador 2
            if self.multiplayer:
                if teclas[pygame.K_UP]:
                    self.jogador_2.atualizar(True)
                if teclas[pygame.K_DOWN]:
                    self.jogador_2.atualizar(False)
            else:
                   self.ia_forte()
              

            #Atualizar a posição da bola
            self.bola.atualizar(self.jogador_1.rect(), self.jogador_2.rect())


            #Preencher a tela
            self.TELA.fill(PRETO)

            #Desenhar a bola na tela 
            self.bola.renderizar()

            #Desenhar as raquetes na tela 
            self.jogador_1.renderizar()
            self.jogador_2.renderizar()

            #Tempo de início da partida 
            tempo_ms = pygame.time.get_ticks() - self.inicio_ms
            total_segundos = tempo_ms // 1000
            minutos = total_segundos // 60
            segundos = total_segundos % 60

            # 1 min: raquetes ficam menores
            if total_segundos >= 60 and not self.nerfou_raquete:
                self.nerfou_raquete = True
                self.jogador_1.altura = max(40, self.jogador_1.altura // 2)
                self.jogador_2.altura = max(40, self.jogador_2.altura // 2)

            # 2 min: bola fica mais rápida
            if total_segundos >= 120 and not self.buffou_bola:
                self.buffou_bola = True
                self.bola.velocidade_x *= 1.5
                self.bola.velocidade_y *= 1.5

            # 2:30 raquetes voltam ao tamanho original
            if total_segundos >= 150 and not self.restaurou_raquete:
                self.restaurou_raquete = True
                self.jogador_1.altura = self.altura_inicial_raquete
                self.jogador_2.altura = self.altura_inicial_raquete

            #Jogo acaba aos 5min 
            if total_segundos >= 300: 
                p1 = self.bola.pontuacao_jogador_1
                p2 = self.bola.pontuacao_jogador_2

                if p1 > p2:
                    mensagem = "Jogador 1 venceu!"
                elif p2 > p1:
                    mensagem = "Jogador 2 venceu!"
                else:
                    mensagem = "Empate!"

                self.tela_fim_jogo(mensagem)
                return  


            self.hud.renderizar_cronometro(minutos, segundos)

            #Colocar o placar do jogador 1
            self.hud.renderizar_placar(self.bola.pontuacao_jogador_1, [LARGURA_TELA // 4, 50])

            #Colocar o placar do jogador 2 
            self.hud.renderizar_placar(self.bola.pontuacao_jogador_2, [LARGURA_TELA * 3 // 4, 50])

            #Colocar a linha de divisão do campo 
            self.hud.renderizar_linha_meio_campo()

            #Fixar o FPS 
            self.clock.tick(60)

            #Atualizar a tela
            pygame.display.flip()

    def ia_forte(self):
        rect_cpu = self.jogador_2.rect()
        margem = 10  

        # Só reage quando a bola está indo para a direita (lado da IA)
        if self.bola.velocidade_x > 0:
            if rect_cpu.centery < self.bola.bola_y - margem:
                self.jogador_2.raquete_y += self.jogador_2.velocidade
            elif rect_cpu.centery > self.bola.bola_y + margem:
                self.jogador_2.raquete_y -= self.jogador_2.velocidade

            self.jogador_2.colisao()
    
    def tela_fim_jogo(self, mensagem: str) -> None:
        """Mostra a tela final com o resultado da partida."""

        fonte_titulo = pygame.font.Font(None, 80)
        fonte_msg = pygame.font.Font(None, 50)
        fonte_info = pygame.font.Font(None, 36)

        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN or evento.type == pygame.MOUSEBUTTONDOWN:
                    pygame.quit()
                    sys.exit()

            self.TELA.fill(PRETO)

            titulo_surf = fonte_titulo.render("FIM DE JOGO", True, BRANCO)
            msg_surf = fonte_msg.render(mensagem, True, BRANCO)
            info_surf = fonte_info.render("Pressione qualquer tecla para sair", True, BRANCO)

            titulo_rect = titulo_surf.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 - 60))
            msg_rect = msg_surf.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2))
            info_rect = info_surf.get_rect(center=(LARGURA_TELA // 2, ALTURA_TELA // 2 + 60))

            self.TELA.blit(titulo_surf, titulo_rect)
            self.TELA.blit(msg_surf, msg_rect)
            self.TELA.blit(info_surf, info_rect)

            pygame.display.flip()
            self.clock.tick(30)

if __name__ == '__main__':
    Pong().executar()
