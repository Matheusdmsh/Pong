import pygame

from configuracoes import *


class HUD:
    """Classe responsável pela HUD do jogo."""
    def __init__(self, superficie):
        self.superficie = superficie
        self.fonte = pygame.font.Font(None, 74)

    def renderizar_placar(self, pontos, posicao) -> None:
        pontos_obj = self.fonte.render(
            str(pontos), 
            True, 
            BRANCO
        )
        pontos_rect = pontos_obj.get_rect()
        pontos_rect.center = posicao

        self.superficie.blit(pontos_obj, pontos_rect)

    def renderizar_cronometro(self, minutos: int, segundos: int) -> None:
        """Renderiza o cronômetro em estilo de futebol (MM:SS)."""
        texto = f"{minutos:02d}:{segundos:02d}"
        cronometro_obj = self.fonte.render(texto, True, BRANCO)

        cronometro_rect = cronometro_obj.get_rect()
        # posição no topo central da tela (ajusta se quiser outro lugar)
        cronometro_rect.center = (LARGURA_TELA // 2, 30)

        self.superficie.blit(cronometro_obj, cronometro_rect)
    
    def renderizar_linha_meio_campo(self) -> None:
        for pixel in range(0, ALTURA_TELA, 20):
            pygame.draw.rect(
                self.superficie,
                BRANCO,
                (LARGURA_TELA // 2 - 2, pixel, 4, 10)
            )
