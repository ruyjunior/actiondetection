import customtkinter as ctk
import tkinter as tk
from views import MainView, FacesView, LoginView, UsersView, SettingsView, RegisterView
from services.theme_service import ThemeService

class AppController(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuração da janela
        self.title("Sistema de Reconhecimento Facial")
        self.geometry("1200x800")
        
        # Centraliza a janela
        self.center_window()
        
        # Estado da aplicação
        self.current_user = None
        self.current_view = None
        
        # Serviços
        self.theme_service = ThemeService()
        
        # Configura tema
        self.theme_service.apply_theme()
        
        # Configura grid principal
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Inicializa views
        self.views = {}
        self.init_views()
        
        # Mostra tela de login inicialmente
        self.show_login_view()
        
        # Configura evento de fechamento
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def init_views(self):
        """Inicializa todas as views"""
        # Login View
        self.views['login'] = LoginView(self, self)
        
        # Main View
        self.views['main'] = MainView(self, self)
        
        # Faces View
        self.views['faces'] = FacesView(self, self)
        
        # Users View
        self.views['users'] = UsersView(self, self)
        
        # Settings View
        self.views['settings'] = SettingsView(self, self)
        
        # Register View
        self.views['register'] = RegisterView(self, self)
    
    def show_view(self, view_name):
        """Mostra uma view específica"""
        # Esconde view atual
        if self.current_view:
            self.current_view.grid_forget()
        
        # Mostra nova view
        view = self.views[view_name]
        view.grid(row=0, column=0, sticky="nsew")
        self.current_view = view
        
        # Atualiza título da janela
        self.update_title(view_name)
        
        # Foca na nova view
        view.focus_set()
    
    def update_title(self, view_name):
        """Atualiza título da janela baseado na view atual"""
        titles = {
            'login': 'Login - Sistema de Reconhecimento Facial',
            'main': 'Reconhecimento Facial em Tempo Real',
            'faces': 'Gerenciamento de Faces',
            'users': 'Gerenciamento de Usuários',
            'settings': 'Configurações do Sistema',
            'register': 'Cadastro de Nova Face'
        }
        
        title = titles.get(view_name, 'Sistema de Reconhecimento Facial')
        if self.current_user:
            title = f"{title} - Usuário: {self.current_user.get('name', '')}"
        
        self.title(title)
    
    def show_login_view(self):
        """Mostra tela de login"""
        self.show_view('login')
    
    def show_main_view(self):
        """Mostra tela principal"""
        if not self.current_user:
            self.show_login_view()
            return
        
        self.show_view('main')
    
    def show_faces_view(self):
        """Mostra tela de gerenciamento de faces"""
        if not self.current_user:
            self.show_login_view()
            return
        
        self.show_view('faces')
    
    def show_users_view(self):
        """Mostra tela de gerenciamento de usuários"""
        if not self.current_user:
            self.show_login_view()
            return
        
        # Verifica permissões (apenas admin)
        if self.current_user.get('role') != 'admin':
            tk.messagebox.showwarning(
                "Acesso Restrito",
                "Apenas administradores podem acessar o gerenciamento de usuários."
            )
            return
        
        self.show_view('users')
    
    def show_settings_view(self):
        """Mostra tela de configurações"""
        if not self.current_user:
            self.show_login_view()
            return
        
        self.show_view('settings')
    
    def show_register_view(self):
        """Mostra tela de cadastro de faces"""
        if not self.current_user:
            self.show_login_view()
            return
        
        self.show_view('register')
    
    def logout(self):
        """Realiza logout"""
        self.current_user = None
        self.show_login_view()
    
    def refresh_data(self):
        """Atualiza dados em todas as views"""
        # Atualiza dados na view principal
        if hasattr(self.views['main'], 'refresh_data'):
            self.views['main'].refresh_data()
        
        # Atualiza dados na view de faces
        if hasattr(self.views['faces'], 'refresh_faces'):
            self.views['faces'].refresh_faces()
        
        # Atualiza dados na view de usuários
        if hasattr(self.views['users'], 'refresh_users'):
            self.views['users'].refresh_users()
    
    def update_theme(self):
        """Atualiza tema em todas as views"""
        self.theme_service.apply_theme()
        
        # Atualiza todas as views
        for view in self.views.values():
            if hasattr(view, 'update_theme'):
                view.update_theme()
    
    def on_closing(self):
        """Evento de fechamento da janela"""
        # Limpeza em todas as views
        for view_name, view in self.views.items():
            if hasattr(view, 'on_close'):
                try:
                    view.on_close()
                except:
                    pass
        
        # Fecha a aplicação
        self.destroy()
    
    def run(self):
        """Executa a aplicação"""
        self.mainloop()


if __name__ == "__main__":
    app = AppController()
    app.run()