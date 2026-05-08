import json
import os
import customtkinter as ctk

class ThemeService:
    def __init__(self):
        self.data_dir = "data"
        self.theme_file = os.path.join(self.data_dir, "theme.json")
        
        # Criar diretório se não existir
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Tema padrão
        self.default_theme = {
            "mode": "dark",  # "dark", "light", "system"
            "color_theme": "blue",  # "blue", "green", "dark-blue"
            "scaling": "100%",
            "font_family": "Arial",
            "font_size": 14,
            "window_width": 1200,
            "window_height": 800,
            "camera_width": 640,
            "camera_height": 480
        }
        
        # Carrega ou cria tema
        self.load_theme()
    
    def load_theme(self):
        """Carrega o tema do arquivo ou cria padrão"""
        try:
            if os.path.exists(self.theme_file):
                with open(self.theme_file, 'r', encoding='utf-8') as f:
                    self.current_theme = json.load(f)
            else:
                self.current_theme = self.default_theme.copy()
                self.save_theme()
                
        except Exception as e:
            print(f"Erro ao carregar tema: {e}")
            self.current_theme = self.default_theme.copy()
    
    def save_theme(self):
        """Salva o tema atual no arquivo"""
        try:
            with open(self.theme_file, 'w', encoding='utf-8') as f:
                json.dump(self.current_theme, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar tema: {e}")
    
    def get_theme(self):
        """Retorna o tema atual"""
        return self.current_theme
    
    def update_theme(self, theme_updates):
        """
        Atualiza configurações do tema
        
        Args:
            theme_updates: dict com configurações a atualizar
        
        Returns:
            dict: tema atualizado
        """
        try:
            # Atualiza configurações
            for key, value in theme_updates.items():
                if key in self.current_theme:
                    self.current_theme[key] = value
            
            # Aplica mudanças no CustomTkinter
            self.apply_theme()
            
            # Salva no arquivo
            self.save_theme()
            
            return {
                "success": True,
                "message": "Tema atualizado com sucesso",
                "theme": self.current_theme
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao atualizar tema: {str(e)}"
            }
    
    def apply_theme(self):
        """Aplica o tema atual ao CustomTkinter"""
        try:
            # Aplica modo (dark/light)
            ctk.set_appearance_mode(self.current_theme['mode'])
            
            # Aplica cor do tema
            ctk.set_default_color_theme(self.current_theme['color_theme'])
            
            # Aplica scaling
            scaling_map = {
                "80%": 0.8,
                "90%": 0.9,
                "100%": 1.0,
                "110%": 1.1,
                "120%": 1.2
            }
            scaling = scaling_map.get(self.current_theme['scaling'], 1.0)
            ctk.set_widget_scaling(scaling)
            
        except Exception as e:
            print(f"Erro ao aplicar tema: {e}")
    
    def reset_to_default(self):
        """Reseta para tema padrão"""
        self.current_theme = self.default_theme.copy()
        self.apply_theme()
        self.save_theme()
        
        return {
            "success": True,
            "message": "Tema resetado para padrão",
            "theme": self.current_theme
        }
    
    def get_available_themes(self):
        """Retorna temas disponíveis"""
        return {
            "modes": ["dark", "light", "system"],
            "color_themes": ["blue", "green", "dark-blue"],
            "scaling_options": ["80%", "90%", "100%", "110%", "120%"],
            "font_families": ["Arial", "Helvetica", "Times New Roman", "Courier New", "Verdana"],
            "font_sizes": [10, 12, 14, 16, 18, 20]
        }
    
    def get_window_size(self):
        """Retorna tamanho da janela"""
        return (
            self.current_theme['window_width'],
            self.current_theme['window_height']
        )
    
    def get_camera_size(self):
        """Retorna tamanho da câmera"""
        return (
            self.current_theme['camera_width'],
            self.current_theme['camera_height']
        )
    
    def update_window_size(self, width, height):
        """Atualiza tamanho da janela"""
        self.current_theme['window_width'] = width
        self.current_theme['window_height'] = height
        self.save_theme()