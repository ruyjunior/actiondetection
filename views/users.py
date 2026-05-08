import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime
from components.card import Card
from components.modal import Modal
from services.users_service import UsersService

class UsersView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.users_service = UsersService()
        
        # Estado
        self.selected_username = None
        self.filter_text = ""
        
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Configura a interface de gerenciamento de usuários"""
        # Configurar grid principal
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=0)  # Filtros
        self.grid_rowconfigure(2, weight=1)  # Lista
        self.grid_rowconfigure(3, weight=0)  # Ações
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Gerenciamento de Usuários",
            font=("Arial", 24, "bold")
        ).pack(side="left", padx=20)
        
        # Botão voltar
        ctk.CTkButton(
            header_frame,
            text="← Voltar",
            command=self.controller.show_main_view,
            width=100,
            height=30
        ).pack(side="right", padx=20)
        
        # Filtros e busca
        filter_frame = ctk.CTkFrame(self, height=50)
        filter_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        filter_frame.grid_columnconfigure(0, weight=1)
        filter_frame.grid_columnconfigure(1, weight=0)
        filter_frame.grid_columnconfigure(2, weight=0)
        
        # Campo de busca
        self.search_entry = ctk.CTkEntry(
            filter_frame,
            placeholder_text="Buscar por nome ou username...",
            height=35,
            font=("Arial", 12)
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self.on_search_changed)
        
        # Botão buscar
        ctk.CTkButton(
            filter_frame,
            text="🔍 Buscar",
            command=self.search_users,
            width=100,
            height=35,
            font=("Arial", 12)
        ).grid(row=0, column=1, padx=5, pady=10)
        
        # Botão novo
        ctk.CTkButton(
            filter_frame,
            text="➕ Novo Usuário",
            command=self.open_new_user_modal,
            width=120,
            height=35,
            font=("Arial", 12)
        ).grid(row=0, column=2, padx=(5, 10), pady=10)
        
        # Lista de usuários
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.list_frame.grid_rowconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        # Canvas com scrollbar
        self.canvas = tk.Canvas(
            self.list_frame,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = tk.Scrollbar(self.list_frame, command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.inner_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        # Ações em lote
        actions_frame = ctk.CTkFrame(self, height=60)
        actions_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            actions_frame,
            text="🔄 Atualizar",
            command=self.refresh_users,
            width=120,
            height=35,
            font=("Arial", 12)
        ).pack(side="left", padx=20, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="📊 Estatísticas",
            command=self.show_stats,
            width=120,
            height=35,
            font=("Arial", 12)
        ).pack(side="left", padx=5, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="📤 Exportar",
            command=self.export_users,
            width=120,
            height=35,
            font=("Arial", 12)
        ).pack(side="left", padx=5, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="🗑️ Excluir Selecionado",
            command=self.delete_selected,
            width=150,
            height=35,
            font=("Arial", 12),
            fg_color=("red", "darkred")
        ).pack(side="right", padx=20, pady=10)
    
    def load_users(self):
        """Carrega e exibe todos os usuários"""
        # Limpa lista anterior
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        
        # Busca usuários
        users = self.users_service.get_all_users()
        
        # Aplica filtro se houver
        if self.filter_text:
            users = self.users_service.search_users(self.filter_text)
        
        # Cria cards para cada usuário
        row = 0
        for user in users:
            # Ícone baseado no role
            role_icon = "👑" if user.get('role') == 'admin' else "👤"
            
            # Status
            is_active = user.get('active', True)
            status_text = "✅ Ativo" if is_active else "⛔ Inativo"
            status_color = ("green", "lightgreen") if is_active else ("red", "lightcoral")
            
            # Formata data
            created_at = user.get('created_at', '')
            if created_at:
                try:
                    dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d/%m/%Y")
                except:
                    date_str = created_at
            else:
                date_str = "N/A"
            
            # Último login
            last_login = user.get('last_login', '')
            if last_login:
                try:
                    dt = datetime.fromisoformat(last_login.replace('Z', '+00:00'))
                    login_str = dt.strftime("%d/%m/%Y %H:%M")
                except:
                    login_str = last_login
            else:
                login_str = "Nunca"
            
            # Cria card
            card = Card(
                self.inner_frame,
                title=f"{role_icon} {user.get('name', 'Sem nome')}",
                subtitle=f"@{user.get('username', 'N/A')} • {user.get('email', 'N/A')}",
                content=f"Role: {user.get('role', 'user')} • Cadastro: {date_str}\nÚltimo login: {login_str}",
                actions=[
                    {
                        "label": status_text,
                        "command": lambda u=user: self.toggle_user_status(u),
                        "style": "success" if is_active else "danger"
                    },
                    {
                        "label": "✏️ Editar",
                        "command": lambda u=user: self.edit_user(u)
                    }
                ],
                width=350,
                height=140
            )
            
            # Aplica cor de status
            card.set_style(bg_color=status_color if not is_active else None)
            
            # Marca como selecionável
            card.set_click_callback(lambda c=card, uname=user.get('username'): self.select_user(c, uname))
            
            # Posiciona na grade (3 colunas)
            col = row % 3
            card_row = row // 3
            
            card.grid(row=card_row, column=col, padx=10, pady=10, sticky="nsew")
            
            row += 1
        
        # Atualiza canvas
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Ajusta largura do canvas
        canvas_width = min(self.inner_frame.winfo_reqwidth(), 1200)
        self.canvas.configure(width=canvas_width)
        
        # Atualiza contador
        self.update_count(len(users))
    
    def update_count(self, count):
        """Atualiza contador de usuários"""
        if hasattr(self, 'count_label'):
            self.count_label.destroy()
        
        self.count_label = ctk.CTkLabel(
            self.list_frame,
            text=f"Total: {count} usuários",
            font=("Arial", 12),
            text_color=("gray50", "gray60")
        )
        self.count_label.grid(row=1, column=0, pady=(0, 10))
    
    def select_user(self, card, username):
        """Seleciona/desseleciona um usuário"""
        if self.selected_username == username:
            card.deselect()
            self.selected_username = None
        else:
            # Desseleciona anterior
            for widget in self.inner_frame.winfo_children():
                if isinstance(widget, Card) and widget.is_selected:
                    widget.deselect()
            
            card.select()
            self.selected_username = username
    
    def on_search_changed(self, event):
        """Evento de mudança no campo de busca"""
        self.filter_text = self.search_entry.get().strip()
        self.load_users()
    
    def search_users(self):
        """Busca usuários"""
        self.filter_text = self.search_entry.get().strip()
        self.load_users()
    
    def refresh_users(self):
        """Atualiza lista de usuários"""
        self.filter_text = ""
        self.search_entry.delete(0, tk.END)
        self.selected_username = None
        self.load_users()
        messagebox.showinfo("Sucesso", "Lista de usuários atualizada!")
    
    def open_new_user_modal(self):
        """Abre modal para criar novo usuário"""
        modal = NewUserModal(self.parent, self.users_service)
        modal.on_confirm(lambda: self.refresh_users())
        modal.show()
    
    def edit_user(self, user):
        """Edita um usuário"""
        modal = EditUserModal(self.parent, user, self.users_service)
        modal.on_confirm(lambda: self.refresh_users())
        modal.show()
    
    def toggle_user_status(self, user):
        """Ativa/desativa um usuário"""
        username = user.get('username')
        current_status = user.get('active', True)
        new_status = not current_status
        
        action = "ativar" if new_status else "desativar"
        
        if not messagebox.askyesno("Confirmar", f"Tem certeza que deseja {action} o usuário {username}?"):
            return
        
        result = self.users_service.change_user_status(username, new_status)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            self.refresh_users()
        else:
            messagebox.showerror("Erro", result['message'])
    
    def delete_selected(self):
        """Exclui usuário selecionado"""
        if not self.selected_username:
            messagebox.showwarning("Aviso", "Selecione um usuário para excluir.")
            return
        
        # Não permite deletar a si mesmo
        current_user = getattr(self.controller, 'current_user', None)
        if current_user and current_user.get('username') == self.selected_username:
            messagebox.showwarning("Aviso", "Você não pode excluir seu próprio usuário.")
            return
        
        # Confirmação
        if not messagebox.askyesno("Confirmar", f"Tem certeza que deseja excluir o usuário {self.selected_username}?"):
            return
        
        # Exclui
        result = self.users_service.delete_user(self.selected_username)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            self.refresh_users()
        else:
            messagebox.showerror("Erro", result['message'])
    
    def show_stats(self):
        """Mostra estatísticas dos usuários"""
        stats = self.users_service.get_user_stats()
        
        stats_text = (
            f"📊 Estatísticas de Usuários\n\n"
            f"• Total de usuários: {stats['total_users']}\n"
            f"• Usuários ativos: {stats['active_users']}\n"
            f"• Usuários inativos: {stats['inactive_users']}\n"
            f"• Administradores: {stats['admin_users']}\n"
            f"• Usuários regulares: {stats['regular_users']}\n"
            f"• Idade média das contas: {stats['average_account_age_days']} dias"
        )
        
        messagebox.showinfo("Estatísticas", stats_text)
    
    def export_users(self):
        """Exporta usuários para arquivo"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            result = self.users_service.export_users(filepath)
            
            if result['success']:
                messagebox.showinfo("Sucesso", result['message'])
            else:
                messagebox.showerror("Erro", result['message'])


# Modal para novo usuário
class NewUserModal(Modal):
    def __init__(self, parent, users_service):
        super().__init__(parent, "Criar Novo Usuário", 500, 500)
        
        self.users_service = users_service
        
        self.setup_content()
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        row = 0
        
        # Nome
        ctk.CTkLabel(
            self.content_area,
            text="Nome Completo:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.name_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite o nome completo",
            width=400,
            height=35
        )
        self.name_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Username
        ctk.CTkLabel(
            self.content_area,
            text="Nome de Usuário:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.username_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite o username",
            width=400,
            height=35
        )
        self.username_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Email
        ctk.CTkLabel(
            self.content_area,
            text="Email:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.email_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite o email",
            width=400,
            height=35
        )
        self.email_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Senha
        ctk.CTkLabel(
            self.content_area,
            text="Senha:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.password_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite a senha",
            show="•",
            width=400,
            height=35
        )
        self.password_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Confirmar senha
        ctk.CTkLabel(
            self.content_area,
            text="Confirmar Senha:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.confirm_password_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Confirme a senha",
            show="•",
            width=400,
            height=35
        )
        self.confirm_password_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
                # Role
        ctk.CTkLabel(
            self.content_area,
            text="Tipo de Usuário:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.role_var = tk.StringVar(value="user")
        role_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        role_frame.grid(row=row, column=0, pady=(0, 20), sticky="ew")
        
        ctk.CTkRadioButton(
            role_frame,
            text="👤 Usuário Regular",
            variable=self.role_var,
            value="user",
            font=("Arial", 12)
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            role_frame,
            text="👑 Administrador",
            variable=self.role_var,
            value="admin",
            font=("Arial", 12)
        ).pack(side="left", padx=10)
        row += 1
        
        # Status inicial
        ctk.CTkLabel(
            self.content_area,
            text="Status Inicial:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.active_var = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            self.content_area,
            text="Usuário ativo",
            variable=self.active_var,
            font=("Arial", 12)
        ).grid(row=row, column=0, pady=(0, 20), sticky="w")
        row += 1
        
        # Configura botões do modal
        self.set_confirm_button("Criar Usuário", "success")
        self.set_cancel_button("Cancelar", "secondary")
    
    def confirm(self):
        """Valida e cria novo usuário"""
        # Valida dados
        name = self.name_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not name or not username or not email or not password:
            messagebox.showerror("Erro", "Preencha todos os campos obrigatórios.")
            return
        
        if password != confirm_password:
            messagebox.showerror("Erro", "As senhas não coincidem.")
            return
        
        # Prepara dados
        user_data = {
            "name": name,
            "username": username,
            "email": email,
            "password": password,
            "role": self.role_var.get(),
            "active": self.active_var.get()
        }
        
        # Cria usuário
        result = self.users_service.create_user(user_data)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            super().confirm()
        else:
            messagebox.showerror("Erro", result['message'])


# Modal para editar usuário
class EditUserModal(Modal):
    def __init__(self, parent, user, users_service):
        super().__init__(parent, f"Editar: {user.get('name', '')}", 500, 550)
        
        self.user = user
        self.users_service = users_service
        
        self.setup_content()
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        row = 0
        
        # Nome
        ctk.CTkLabel(
            self.content_area,
            text="Nome Completo:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.name_entry = ctk.CTkEntry(
            self.content_area,
            width=400,
            height=35
        )
        self.name_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        self.name_entry.insert(0, self.user.get('name', ''))
        row += 1
        
        # Username (não editável)
        ctk.CTkLabel(
            self.content_area,
            text="Nome de Usuário:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        username_label = ctk.CTkLabel(
            self.content_area,
            text=f"@{self.user.get('username', 'N/A')}",
            font=("Arial", 14),
            text_color=("gray50", "gray60")
        )
        username_label.grid(row=row, column=0, pady=(0, 15), sticky="w")
        row += 1
        
        # Email
        ctk.CTkLabel(
            self.content_area,
            text="Email:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.email_entry = ctk.CTkEntry(
            self.content_area,
            width=400,
            height=35
        )
        self.email_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        self.email_entry.insert(0, self.user.get('email', ''))
        row += 1
        
        # Nova senha (opcional)
        ctk.CTkLabel(
            self.content_area,
            text="Nova Senha (opcional):",
            font=("Arial", 12)
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.password_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Deixe em branco para manter a senha atual",
            show="•",
            width=400,
            height=35
        )
        self.password_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Confirmar nova senha
        ctk.CTkLabel(
            self.content_area,
            text="Confirmar Nova Senha:",
            font=("Arial", 12)
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.confirm_password_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Confirme a nova senha",
            show="•",
            width=400,
            height=35
        )
        self.confirm_password_entry.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
        
        # Role
        ctk.CTkLabel(
            self.content_area,
            text="Tipo de Usuário:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.role_var = tk.StringVar(value=self.user.get('role', 'user'))
        role_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        role_frame.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        
        ctk.CTkRadioButton(
            role_frame,
            text="👤 Usuário Regular",
            variable=self.role_var,
            value="user",
            font=("Arial", 12)
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            role_frame,
            text="👑 Administrador",
            variable=self.role_var,
            value="admin",
            font=("Arial", 12)
        ).pack(side="left", padx=10)
        row += 1
        
        # Status
        ctk.CTkLabel(
            self.content_area,
            text="Status:",
            font=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.active_var = tk.BooleanVar(value=self.user.get('active', True))
        ctk.CTkCheckBox(
            self.content_area,
            text="Usuário ativo",
            variable=self.active_var,
            font=("Arial", 12)
        ).grid(row=row, column=0, pady=(0, 20), sticky="w")
        row += 1
        
        # Configura botões do modal
        self.set_confirm_button("Salvar Alterações", "success")
        self.set_cancel_button("Cancelar", "secondary")
    
    def confirm(self):
        """Valida e salva alterações"""
        # Valida dados
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not name or not email:
            messagebox.showerror("Erro", "Preencha todos os campos obrigatórios.")
            return
        
        if password and password != confirm_password:
            messagebox.showerror("Erro", "As senhas não coincidem.")
            return
        
        # Prepara dados
        user_data = {
            "name": name,
            "email": email,
            "role": self.role_var.get(),
            "active": self.active_var.get()
        }
        
        # Adiciona senha apenas se fornecida
        if password:
            user_data["password"] = password
        
        # Atualiza usuário
        result = self.users_service.update_user(self.user['username'], user_data)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            super().confirm()
        else:
            messagebox.showerror("Erro", result['message'])=("Arial", 12, "bold")
        ).grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.role_combobox = ctk.CTkComboBox(
            self.content_area,
            values=["regular", "admin"],
            width=400,
            height=35
        )
        self.role_combobox.grid(row=row, column=0, pady=(0, 15), sticky="ew")
        row += 1
