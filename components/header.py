import customtkinter as ctk
from PIL import Image, ImageTk
import os

class Header(ctk.CTkFrame):
    def __init__(self, parent, title="Sistema de Reconhecimento Facial"):
        """
        Componente Header personalizado
        
        Args:
            parent: widget pai
            title: título da aplicação
        """
        super().__init__(parent, height=60)
        
        self.parent = parent
        self.title = title
        
        # Configurações
        self.corner_radius = 0
        self.border_width = 1
        self.border_color = ("gray70", "gray30")
        
        # Menu items
        self.menu_items = []
        self.user_menu_items = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface do header"""
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)  # Logo
        self.grid_columnconfigure(1, weight=1)  # Título
        self.grid_columnconfigure(2, weight=0)  # Menu
        self.grid_columnconfigure(3, weight=0)  # Usuário
        
        # Logo
        self.logo_frame = ctk.CTkFrame(self, fg_color="transparent", width=60)
        self.logo_frame.grid(row=0, column=0, padx=10, sticky="w")
        
        # Tenta carregar logo
        logo_path = "assets/logos/logo.png"
        if os.path.exists(logo_path):
            try:
                image = Image.open(logo_path)
                image = image.resize((40, 40), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.logo_label = ctk.CTkLabel(
                    self.logo_frame,
                    image=photo,
                    text="",
                    width=40,
                    height=40
                )
                self.logo_label.image = photo
                self.logo_label.grid(row=0, column=0)
                
            except Exception as e:
                print(f"Erro ao carregar logo: {e}")
                self.logo_label = ctk.CTkLabel(
                    self.logo_frame,
                    text="👁️",
                    font=("Arial", 24),
                    width=40,
                    height=40
                )
                self.logo_label.grid(row=0, column=0)
        else:
            # Logo padrão
            self.logo_label = ctk.CTkLabel(
                self.logo_frame,
                text="👁️",
                font=("Arial", 24),
                width=40,
                height=40
            )
            self.logo_label.grid(row=0, column=0)
        
        # Título
        self.title_label = ctk.CTkLabel(
            self,
            text=self.title,
            font=("Arial", 24, "bold"),
            anchor="w"
        )
        self.title_label.grid(row=0, column=1, padx=20, sticky="w")
        
        # Menu principal
        self.menu_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.menu_frame.grid(row=0, column=2, padx=10, sticky="e")
        
        # Menu do usuário
        self.user_frame = ctk.CTkFrame(self, fg_color="transparent", width=150)
        self.user_frame.grid(row=0, column=3, padx=10, sticky="e")
        
        # Ícone do usuário
        self.user_icon = ctk.CTkLabel(
            self.user_frame,
            text="👤",
            font=("Arial", 20),
            cursor="hand2"
        )
        self.user_icon.grid(row=0, column=0, padx=(0, 5))
        self.user_icon.bind("<Button-1>", self.show_user_menu)
        
        # Nome do usuário
        self.username_label = ctk.CTkLabel(
            self.user_frame,
            text="Visitante",
            font=("Arial", 12),
            cursor="hand2"
        )
        self.username_label.grid(row=0, column=1)
        self.username_label.bind("<Button-1>", self.show_user_menu)
        
        # Menu dropdown do usuário (inicialmente escondido)
        self.user_menu = None
    
    def set_title(self, title):
        """Atualiza título"""
        self.title = title
        self.title_label.configure(text=title)
    
    def set_username(self, username):
        """Atualiza nome do usuário"""
        self.username_label.configure(text=username)
    
    def add_menu_item(self, text, command):
        """
        Adiciona item ao menu principal
        
        Args:
            text: texto do item
            command: função a ser executada
        """
        btn = ctk.CTkButton(
            self.menu_frame,
            text=text,
            command=command,
            width=100,
            height=30,
            font=("Arial", 12),
            fg_color="transparent",
            hover_color=("gray80", "gray30")
        )
        
        # Posiciona o botão
        column = len(self.menu_frame.winfo_children())
        btn.grid(row=0, column=column, padx=5)
        
        self.menu_items.append({"text": text, "command": command, "button": btn})
    
    def add_user_menu_item(self, text, command):
        """
        Adiciona item ao menu do usuário
        
        Args:
            text: texto do item
            command: função a ser executada
        """
        self.user_menu_items.append({"text": text, "command": command})
    
    def show_user_menu(self, event=None):
        """Mostra menu dropdown do usuário"""
        # Remove menu anterior se existir
        if self.user_menu:
            self.user_menu.destroy()
        
        # Cria novo menu
        self.user_menu = ctk.CTkFrame(
            self.parent,
            width=200,
            height=len(self.user_menu_items) * 40 + 20,
            corner_radius=10,
            border_width=1,
            border_color=("gray70", "gray30")
        )
        
        # Posiciona abaixo do header
        header_x = self.winfo_rootx()
        header_y = self.winfo_rooty()
        header_height = self.winfo_height()
        
        self.user_menu.place(
            x=header_x + self.winfo_width() - 210,
            y=header_y + header_height + 5
        )
        
        # Adiciona itens do menu
        for i, item in enumerate(self.user_menu_items):
            btn = ctk.CTkButton(
                self.user_menu,
                text=item["text"],
                command=lambda cmd=item["command"]: self.execute_user_menu_command(cmd),
                width=180,
                height=35,
                font=("Arial", 12),
                fg_color="transparent",
                hover_color=("gray80", "gray30"),
                anchor="w"
            )
            btn.grid(row=i, column=0, padx=10, pady=5)
        
        # Vincula evento para fechar menu ao clicar fora
        self.parent.bind("<Button-1>", self.close_user_menu)
    
    def execute_user_menu_command(self, command):
        """Executa comando do menu do usuário e fecha menu"""
        self.close_user_menu()
        command()
    
    def close_user_menu(self, event=None):
        """Fecha menu dropdown do usuário"""
        if self.user_menu:
            # Verifica se clique foi fora do menu
            if event:
                menu_x = self.user_menu.winfo_rootx()
                menu_y = self.user_menu.winfo_rooty()
                menu_width = self.user_menu.winfo_width()
                menu_height = self.user_menu.winfo_height()
                
                click_x = event.x_root
                click_y = event.y_root
                
                # Se clique foi dentro do menu, não fecha
                if (menu_x <= click_x <= menu_x + menu_width and
                    menu_y <= click_y <= menu_y + menu_height):
                    return
            
            self.user_menu.destroy()
            self.user_menu = None
            self.parent.unbind("<Button-1>")
    
    def set_logo(self, image_path):
        """
        Define nova imagem de logo
        
        Args:
            image_path: caminho da imagem
        """
        if os.path.exists(image_path):
            try:
                image = Image.open(image_path)
                image = image.resize((40, 40), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.logo_label.configure(image=photo, text="")
                self.logo_label.image = photo
                
            except Exception as e:
                print(f"Erro ao carregar nova logo: {e}")
    
    def set_style(self, corner_radius=None, border_width=None, border_color=None, bg_color=None):
        """Aplica estilo personalizado"""
        if corner_radius is not None:
            self.corner_radius = corner_radius
            self.configure(corner_radius=corner_radius)
        
        if border_width is not None:
            self.border_width = border_width
            self.configure(border_width=border_width)
        
        if border_color is not None:
            self.border_color = border_color
            self.configure(border_color=border_color)
        
        if bg_color is not None:
            self.configure(fg_color=bg_color)
    
    def get_info(self):
        """Retorna informações do header"""
        return {
            "title": self.title,
            "username": self.username_label.cget("text"),
            "menu_items": len(self.menu_items),
            "user_menu_items": len(self.user_menu_items)
        }
