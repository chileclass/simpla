import pygame
import sys
import os
from pygame.locals import *

# Inicializar pygame
pygame.init()

# Configuración inicial de la ventana
INITIAL_WIDTH, INITIAL_HEIGHT = 1000, 700
screen = pygame.display.set_mode((INITIAL_WIDTH, INITIAL_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Animador de Imágenes")

# Ocultar el cursor del mouse
pygame.mouse.set_visible(False)

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (100, 100, 255, 150)
LIGHT_BLUE = (150, 150, 255, 200)

# Variables globales para el tamaño de la ventana
WIDTH, HEIGHT = INITIAL_WIDTH, INITIAL_HEIGHT

# Clase para manejar las imágenes
class ImageObject:
    def __init__(self, image_path, x, y):
        self.original_image = pygame.image.load(image_path).convert_alpha()
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.selected = False
        self.locked = False
        self.scale_factor = 1.0
        self.animation = None
        self.animation_progress = 0
        self.animation_speed = 0.05
        self.original_pos = (x, y)
        self.name = os.path.basename(image_path)
        
    def update(self):
        # Aplicar animación si está activa
        if self.animation:
            self.animation_progress += self.animation_speed
            if self.animation_progress >= 1.0:
                self.animation_progress = 0
                if self.animation != "loop":
                    self.animation = None
            
            if self.animation == "bounce":
                bounce_height = 50
                self.rect.y = self.original_pos[1] - abs(bounce_height * pygame.math.Vector2(0, 1).rotate(self.animation_progress * 360).y)
            
            elif self.animation == "slide":
                slide_distance = 200
                self.rect.x = self.original_pos[0] + slide_distance * (self.animation_progress - 0.5)
            
            elif self.animation == "rotate":
                self.image = pygame.transform.rotate(self.original_image, self.animation_progress * 360)
                old_center = self.rect.center
                self.rect = self.image.get_rect()
                self.rect.center = old_center
            
            elif self.animation == "pulse":
                pulse_factor = 1.0 + 0.3 * abs(pygame.math.Vector2(1, 0).rotate(self.animation_progress * 360).x)
                self.scale_image(pulse_factor)
            
            elif self.animation == "loop":
                radius = 100
                angle = self.animation_progress * 2 * 3.14159
                self.rect.x = self.original_pos[0] + radius * pygame.math.Vector2(1, 0).rotate(angle * 180 / 3.14159).x
                self.rect.y = self.original_pos[1] + radius * pygame.math.Vector2(0, 1).rotate(angle * 180 / 3.14159).y
    
    def draw(self, surface):
        surface.blit(self.image, self.rect)
    
    def scale_image(self, factor):
        self.scale_factor = factor
        new_width = int(self.original_image.get_width() * self.scale_factor)
        new_height = int(self.original_image.get_height() * self.scale_factor)
        self.image = pygame.transform.scale(self.original_image, (new_width, new_height))
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
    
    def start_animation(self, anim_type):
        self.animation = anim_type
        self.animation_progress = 0
        self.original_pos = (self.rect.x, self.rect.y)

# Clase para la biblioteca de imágenes
class ImageLibrary:
    def __init__(self):
        self.images = {}  # Diccionario: tecla -> (ruta, miniatura)
        self.selected_key = None
        self.thumbnail_size = (80, 60)
        self.load_library()
    
    def load_library(self):
        """Carga todas las imágenes de la carpeta 'library' en la biblioteca"""
        library_folder = "library"
        if not os.path.exists(library_folder):
            os.makedirs(library_folder)
            print(f"Carpeta '{library_folder}' creada. Coloca tus imágenes aquí.")
            return
        
        image_files = []
        for file in os.listdir(library_folder):
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                image_files.append(os.path.join(library_folder, file))
        
        # Asignar teclas QWERTYUIOP a las imágenes
        keys = [K_q, K_w, K_e, K_r, K_t, K_y, K_u, K_i, K_o, K_p]
        
        for i, img_path in enumerate(image_files[:10]):  # Máximo 10 imágenes
            if i < len(keys):
                try:
                    # Crear miniatura
                    original_img = pygame.image.load(img_path).convert_alpha()
                    thumbnail = pygame.transform.scale(original_img, self.thumbnail_size)
                    self.images[keys[i]] = (img_path, thumbnail, os.path.basename(img_path))
                    print(f"Imagen cargada en biblioteca: {keys[i]} -> {os.path.basename(img_path)}")
                except Exception as e:
                    print(f"Error cargando {img_path}: {e}")
    
    def get_image_for_key(self, key):
        return self.images.get(key)
    
    def draw_library_panel(self, surface, font, show_ui=True):
        """Dibuja el panel de la biblioteca en la parte inferior"""
        if not show_ui:
            return
            
        panel_height = 100
        panel_rect = pygame.Rect(0, HEIGHT - panel_height, WIDTH, panel_height)
        
        # Fondo del panel
        pygame.draw.rect(surface, GRAY, panel_rect)
        pygame.draw.line(surface, BLACK, (0, HEIGHT - panel_height), (WIDTH, HEIGHT - panel_height), 2)
        
        # Título
        title_text = font.render("BIBLIOTECA (Q W E R T Y U I O P)", True, BLACK)
        surface.blit(title_text, (10, HEIGHT - panel_height + 5))
        
        # Mostrar medidas del escenario
        stage_width, stage_height = WIDTH, HEIGHT - panel_height
        measures_text = font.render(f"Escenario: {stage_width} x {stage_height}", True, BLACK)
        surface.blit(measures_text, (WIDTH - 150, HEIGHT - panel_height + 5))
        
        # Dibujar miniaturas
        keys = [K_q, K_w, K_e, K_r, K_t, K_y, K_u, K_i, K_o, K_p]
        key_labels = ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"]
        
        for i, key in enumerate(keys):
            x_pos = 10 + i * 90
            y_pos = HEIGHT - panel_height + 30
            
            if key in self.images:
                # Dibujar miniatura
                surface.blit(self.images[key][1], (x_pos, y_pos))
                
                # Resaltar si está seleccionada
                if key == self.selected_key:
                    highlight_rect = pygame.Rect(x_pos - 2, y_pos - 2, 
                                               self.thumbnail_size[0] + 4, 
                                               self.thumbnail_size[1] + 4)
                    pygame.draw.rect(surface, BLUE, highlight_rect, 3)
                
                # Etiqueta de tecla
                key_text = font.render(key_labels[i], True, BLACK)
                surface.blit(key_text, (x_pos + 30, y_pos + self.thumbnail_size[1] + 5))
                
                # Nombre del archivo (recortado si es muy largo)
                name = self.images[key][2]
                if len(name) > 8:
                    name = name[:8] + "..."
                name_text = font.render(name, True, BLACK)
                surface.blit(name_text, (x_pos, y_pos + self.thumbnail_size[1] + 20))

# Clase para el menú de ratios
class RatioMenu:
    def __init__(self):
        self.ratios = {
            "16:9": (16, 9),
            "9:16": (9, 16),
            "1:1": (1, 1),
            "3:4": (3, 4),
            "4:3": (4, 3)
        }
        self.buttons = []
        self.font = pygame.font.SysFont(None, 24)
        self.update_buttons()
    
    def update_buttons(self):
        self.buttons = []
        x = 10
        y = 40
        for name, ratio in self.ratios.items():
            text_surf = self.font.render(name, True, BLACK)
            rect = text_surf.get_rect(topleft=(x, y))
            self.buttons.append((name, ratio, rect))
            x += rect.width + 10
    
    def draw(self, surface, show_ui=True):
        if not show_ui:
            return
            
        title = self.font.render("Ratios de Escenario:", True, BLACK)
        surface.blit(title, (10, 10))
        for name, ratio, rect in self.buttons:
            pygame.draw.rect(surface, LIGHT_BLUE, rect.inflate(10, 5))
            surface.blit(self.font.render(name, True, BLACK), rect)
    
    def check_click(self, pos, show_ui=True):
        if not show_ui:
            return None
            
        for name, ratio, rect in self.buttons:
            if rect.collidepoint(pos):
                return ratio
        return None

# Clase principal de la aplicación
class ImageAnimator:
    def __init__(self):
        self.images = []
        self.selected_images = []
        self.dragging = False
        self.last_mouse_pos = (0, 0)
        self.font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 18)
        self.library = ImageLibrary()
        self.ratio_menu = RatioMenu()
        
        self.help_text = [
            "CONTROLES:",
            "Click Izq: Seleccionar imagen bajo cursor",
            "Shift + Click: Seleccionar múltiples",
            "Q-P: Seleccionar de biblioteca + Ctrl+Click para spawn",
            "Ctrl+Click (sin tecla): Spawn imagen aleatoria",
            "DELETE/BACKSPACE: Despawnear imagen(es) seleccionada(s)",
            "Ctrl+DELETE: Despawnear TODAS las imágenes",
            "Espacio: Aplicar animación a seleccionadas",
            "+/-: Cambiar tamaño",
            "Ctrl+L: Bloquear/desbloquear imagen",
            "Ctrl+R: Resetear animaciones",
            "Ctrl+H: Mostrar/ocultar ayuda",
            "ESC: Limpiar selección",
            "Shift+V: Vista limpia (ocultar/mostrar interfaz)"
        ]
        self.show_help = True
        self.show_ui = True  # Controla si se muestra toda la interfaz
    
    def add_image(self, image_path, x, y):
        try:
            new_image = ImageObject(image_path, x, y)
            self.images.append(new_image)
            return True
        except Exception as e:
            print(f"Error añadiendo imagen: {e}")
            return False
    
    def spawn_library_image(self, key, pos):
        """Añade una imagen de la biblioteca en la posición especificada"""
        library_image = self.library.get_image_for_key(key)
        if library_image:
            image_path = library_image[0]
            # Ajustar posición para centrar la imagen
            temp_img = pygame.image.load(image_path)
            adjusted_x = pos[0] - temp_img.get_width() // 2
            adjusted_y = pos[1] - temp_img.get_height() // 2
            return self.add_image(image_path, adjusted_x, adjusted_y)
        return False
    
    def spawn_random_image(self, pos):
        """Añade una imagen aleatoria de la biblioteca"""
        if self.library.images:
            import random
            random_key = random.choice(list(self.library.images.keys()))
            return self.spawn_library_image(random_key, pos)
        return False
    
    def despawn_selected_images(self):
        """Elimina las imágenes seleccionadas de la escena"""
        if not self.selected_images:
            return False
        
        # Crear nueva lista excluyendo las imágenes seleccionadas
        self.images = [img for img in self.images if img not in self.selected_images]
        
        # Limpiar selección
        self.selected_images = []
        
        return True
    
    def despawn_all_images(self):
        """Elimina todas las imágenes de la escena"""
        if not self.images:
            return False
        
        self.images = []
        self.selected_images = []
        return True
    
    def select_image_at_pos(self, pos):
        for img in reversed(self.images):
            if img.rect.collidepoint(pos):
                self.selected_images = [img]
                for image in self.images:
                    image.selected = (image == img)
                return True
        return False
    
    def toggle_select_image_at_pos(self, pos):
        for img in reversed(self.images):
            if img.rect.collidepoint(pos):
                if img in self.selected_images:
                    self.selected_images.remove(img)
                    img.selected = False
                else:
                    self.selected_images.append(img)
                    img.selected = True
                return True
        return False
    
    def start_dragging(self, pos):
        self.dragging = True
        self.last_mouse_pos = pos
    
    def stop_dragging(self):
        self.dragging = False
    
    def drag_images(self, pos):
        if self.dragging and self.selected_images:
            dx = pos[0] - self.last_mouse_pos[0]
            dy = pos[1] - self.last_mouse_pos[1]
            
            for img in self.selected_images:
                if not img.locked:
                    img.rect.x += dx
                    img.rect.y += dy
            
            self.last_mouse_pos = pos
    
    def scale_selected(self, factor):
        for img in self.selected_images:
            img.scale_image(img.scale_factor * factor)
    
    def toggle_lock_selected(self):
        for img in self.selected_images:
            img.locked = not img.locked
    
    def apply_animation_to_selected(self, anim_type):
        for img in self.selected_images:
            img.start_animation(anim_type)
    
    def reset_animations(self):
        for img in self.images:
            img.animation = None
            img.animation_progress = 0
    
    def clear_selection(self):
        self.selected_images = []
        for img in self.images:
            img.selected = False
    
    def toggle_clean_view(self):
        """Alterna entre vista normal y vista limpia (sin interfaz)"""
        self.show_ui = not self.show_ui
        # En vista limpia también ocultamos la ayuda
        if not self.show_ui:
            self.show_help = False
    
    def set_window_ratio(self, ratio):
        """Ajusta la ventana a un ratio específico"""
        global WIDTH, HEIGHT
        
        panel_height = 100  # Altura del panel de biblioteca
        
        # Calcular nuevo tamaño manteniendo el área visible similar
        base_width = 800
        new_width = base_width
        new_height = int(new_width * ratio[1] / ratio[0]) + panel_height
        
        # Actualizar variables globales
        WIDTH, HEIGHT = new_width, new_height
        
        # Redimensionar ventana
        pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        
        # Actualizar botones del menú de ratios
        self.ratio_menu.update_buttons()
    
    def draw(self, surface):
        # Dibujar todas las imágenes en el lienzo
        for img in self.images:
            img.draw(surface)
        
        # Dibujar menú de ratios (solo si show_ui es True)
        self.ratio_menu.draw(surface, self.show_ui)
        
        # Dibujar información de estado (solo si show_ui es True)
        if self.show_ui:
            status_text = f"Imágenes: {len(self.images)} | Seleccionadas: {len(self.selected_images)} | Biblioteca: {len(self.library.images)}"
            status_surface = self.font.render(status_text, True, BLACK)
            surface.blit(status_surface, (10, HEIGHT - 120))
        
        # Dibujar ayuda si está activa
        if self.show_help and self.show_ui:
            for i, line in enumerate(self.help_text):
                text_surface = self.font.render(line, True, BLACK)
                surface.blit(text_surface, (WIDTH - 300, 10 + i * 25))
        
        # Dibujar panel de biblioteca (solo si show_ui es True)
        self.library.draw_library_panel(surface, self.small_font, self.show_ui)
        
        # Dibujar cursor personalizado (siempre visible)
        mouse_pos = pygame.mouse.get_pos()
        pygame.draw.line(surface, BLACK, (mouse_pos[0]-10, mouse_pos[1]), (mouse_pos[0]+10, mouse_pos[1]), 2)
        pygame.draw.line(surface, BLACK, (mouse_pos[0], mouse_pos[1]-10), (mouse_pos[0], mouse_pos[1]+10), 2)
        
        # Mostrar imagen seleccionada de biblioteca (solo si show_ui es True)
        if self.library.selected_key and self.show_ui:
            selection_text = self.font.render(f"Biblioteca: {self.library.images[self.library.selected_key][2]}", True, BLUE)
            surface.blit(selection_text, (WIDTH - 300, HEIGHT - 140))

# Función principal
def main():
    global WIDTH, HEIGHT, screen
    
    clock = pygame.time.Clock()
    animator = ImageAnimator()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            
            elif event.type == VIDEORESIZE:
                # Actualizar tamaño de ventana cuando el usuario redimensiona
                WIDTH, HEIGHT = event.size
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                animator.ratio_menu.update_buttons()
            
            elif event.type == KEYDOWN:
                # Teclas de biblioteca QWERTYUIOP
                if event.key in [K_q, K_w, K_e, K_r, K_t, K_y, K_u, K_i, K_o, K_p]:
                    animator.library.selected_key = event.key
                
                # DESPAWN - Eliminar imágenes seleccionadas (SIN FEEDBACK VISUAL)
                elif event.key == K_DELETE or event.key == K_BACKSPACE:
                    if pygame.key.get_mods() & KMOD_CTRL:
                        # Ctrl+Delete: Eliminar TODAS las imágenes
                        animator.despawn_all_images()
                    else:
                        # Delete normal: Eliminar solo las seleccionadas
                        animator.despawn_selected_images()
                
                # Cambiar tamaño
                elif event.key == K_PLUS or event.key == K_EQUALS:
                    animator.scale_selected(1.1)
                elif event.key == K_MINUS:
                    animator.scale_selected(0.9)
                
                # Aplicar animaciones
                elif event.key == K_SPACE:
                    animations = ["bounce", "slide", "rotate", "pulse", "loop", None]
                    current_anim = animator.selected_images[0].animation if animator.selected_images else None
                    next_anim = animations[(animations.index(current_anim) + 1) % len(animations)] if current_anim in animations else "bounce"
                    animator.apply_animation_to_selected(next_anim)
                
                # Bloquear/desbloquear con Ctrl+L
                elif event.key == K_l and pygame.key.get_mods() & KMOD_CTRL:
                    animator.toggle_lock_selected()
                
                # Resetear animaciones con Ctrl+R
                elif event.key == K_r and pygame.key.get_mods() & KMOD_CTRL:
                    animator.reset_animations()
                
                # Mostrar/ocultar ayuda con Ctrl+H
                elif event.key == K_h and pygame.key.get_mods() & KMOD_CTRL:
                    animator.show_help = not animator.show_help
                
                # Limpiar selección con ESC
                elif event.key == K_ESCAPE:
                    animator.clear_selection()
                    animator.library.selected_key = None
                
                # Alternar vista limpia con Shift+V
                elif event.key == K_v and pygame.key.get_mods() & KMOD_SHIFT:
                    animator.toggle_clean_view()
            
            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  # Click izquierdo
                    # Verificar si se hizo clic en el menú de ratios (solo si la UI está visible)
                    ratio = animator.ratio_menu.check_click(event.pos, animator.show_ui)
                    if ratio:
                        animator.set_window_ratio(ratio)
                    else:
                        if pygame.key.get_mods() & KMOD_CTRL:
                            # SPAWN DE IMÁGENES DESDE BIBLIOTECA
                            if animator.library.selected_key:
                                # Spawn de imagen específica de biblioteca
                                animator.spawn_library_image(animator.library.selected_key, event.pos)
                            else:
                                # Spawn de imagen aleatoria (comportamiento original)
                                animator.spawn_random_image(event.pos)
                        
                        elif pygame.key.get_mods() & KMOD_SHIFT:
                            # Selección múltiple
                            animator.toggle_select_image_at_pos(event.pos)
                        else:
                            # Selección simple
                            if not animator.select_image_at_pos(event.pos):
                                animator.selected_images = []
                                for img in animator.images:
                                    img.selected = False
                        
                        animator.start_dragging(event.pos)
            
            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:  # Click izquierdo
                    animator.stop_dragging()
            
            elif event.type == MOUSEMOTION:
                animator.drag_images(event.pos)
        
        # Actualizar animaciones
        for img in animator.images:
            img.update()
        
        # Dibujar
        screen.fill(WHITE)
        animator.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()