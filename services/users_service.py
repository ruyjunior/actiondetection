import json
import os
import hashlib
from datetime import datetime
from services.login_service import LoginService

class UsersService:
    def __init__(self):
        self.login_service = LoginService()
    
    def get_all_users(self):
        """
        Retorna todos os usuários
        
        Returns:
            list: lista de usuários
        """
        return self.login_service.get_all_users()
    
    def get_user(self, username):
        """
        Retorna um usuário específico
        
        Args:
            username: nome de usuário
        
        Returns:
            dict: dados do usuário ou None
        """
        return self.login_service.get_user(username)
    
    def create_user(self, user_data):
        """
        Cria um novo usuário
        
        Args:
            user_data: dict com dados do usuário
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.create_user(user_data)
    
    def update_user(self, username, user_data):
        """
        Atualiza dados de um usuário
        
        Args:
            username: nome de usuário
            user_data: novos dados
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.update_user(username, user_data)
    
    def delete_user(self, username):
        """
        Remove um usuário
        
        Args:
            username: nome de usuário
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.delete_user(username)
    
    def change_user_status(self, username, active):
        """
        Ativa/desativa um usuário
        
        Args:
            username: nome de usuário
            active: True para ativar, False para desativar
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.update_user(username, {"active": active})
    
    def change_user_role(self, username, role):
        """
        Altera papel (role) de um usuário
        
        Args:
            username: nome de usuário
            role: novo papel (admin, user, etc.)
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.update_user(username, {"role": role})
    
    def reset_user_password(self, username, new_password):
        """
        Reseta senha de um usuário (apenas admin)
        
        Args:
            username: nome de usuário
            new_password: nova senha
        
        Returns:
            dict: resultado da operação
        """
        return self.login_service.update_user(username, {"password": new_password})
    
    def search_users(self, search_term):
        """
        Busca usuários por nome ou username
        
        Args:
            search_term: termo de busca
        
        Returns:
            list: usuários encontrados
        """
        all_users = self.get_all_users()
        search_term = search_term.lower()
        
        filtered_users = []
        for user in all_users:
            if (search_term in user.get('name', '').lower() or 
                search_term in user.get('username', '').lower() or
                search_term in user.get('email', '').lower()):
                filtered_users.append(user)
        
        return filtered_users
    
    def get_user_stats(self):
        """
        Retorna estatísticas dos usuários
        
        Returns:
            dict: estatísticas
        """
        all_users = self.get_all_users()
        
        total_users = len(all_users)
        active_users = len([u for u in all_users if u.get('active', True)])
        admin_users = len([u for u in all_users if u.get('role') == 'admin'])
        
        # Calcula tempo desde criação
        now = datetime.now()
        user_ages = []
        
        for user in all_users:
            created_at = user.get('created_at')
            if created_at:
                try:
                    created_date = datetime.fromisoformat(created_at)
                    age_days = (now - created_date).days
                    user_ages.append(age_days)
                except:
                    pass
        
        avg_age = sum(user_ages) / len(user_ages) if user_ages else 0
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users,
            "admin_users": admin_users,
            "regular_users": total_users - admin_users,
            "average_account_age_days": round(avg_age, 1)
        }
    
    def export_users(self, filepath):
        """
        Exporta lista de usuários para JSON
        
        Args:
            filepath: caminho do arquivo
        
        Returns:
            dict: resultado da operação
        """
        try:
            users = self.get_all_users()
            
            export_data = {
                "export_date": datetime.now().isoformat(),
                "total_users": len(users),
                "users": users
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "message": f"Usuários exportados com sucesso: {len(users)} registros",
                "filepath": filepath
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao exportar usuários: {str(e)}"
            }
    
    def import_users(self, filepath, overwrite=False):
        """
        Importa usuários de arquivo JSON
        
        Args:
            filepath: caminho do arquivo
            overwrite: se True, sobrescreve usuários existentes
        
        Returns:
            dict: resultado da operação
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            imported_users = import_data.get('users', [])
            imported_count = 0
            skipped_count = 0
            errors = []
            
            for user_data in imported_users:
                username = user_data.get('username')
                
                if not username:
                    errors.append(f"Usuário sem username: {user_data.get('name', 'Desconhecido')}")
                    continue
                
                # Verifica se usuário já existe
                existing_user = self.get_user(username)
                
                if existing_user and not overwrite:
                    skipped_count += 1
                    continue
                
                # Prepara dados para criação/atualização
                user_to_save = {
                    "username": username,
                    "name": user_data.get('name', ''),
                    "email": user_data.get('email', ''),
                    "role": user_data.get('role', 'user'),
                    "active": user_data.get('active', True)
                }
                
                # Se tem senha no import, usa ela
                if 'password' in user_data:
                    user_to_save['password'] = user_data['password']
                else:
                    # Senha padrão
                    user_to_save['password'] = f"{username}123"
                
                if existing_user:
                    result = self.update_user(username, user_to_save)
                else:
                    result = self.create_user(user_to_save)
                
                if result['success']:
                    imported_count += 1
                else:
                    errors.append(f"{username}: {result['message']}")
            
            return {
                "success": True,
                "message": f"Importação concluída: {imported_count} importados, {skipped_count} ignorados",
                "imported_count": imported_count,
                "skipped_count": skipped_count,
                "errors": errors
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao importar usuários: {str(e)}"
            }