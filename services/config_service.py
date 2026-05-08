import json
import os
import shutil
from datetime import datetime

class ConfigService:
    def __init__(self):
        self.config_file = "config/settings.json"
        self.default_config = {
            'theme': 'dark',
            'confidence_threshold': 0.6,
            'min_face_size': 100,
            'autostart': False,
            'enable_logs': True,
            'auto_backup': True,
            'faces_dir': 'data/faces',
            'logs_dir': 'data/logs',
            'backup_dir': 'data/backups',
            'camera_index': 0,
            'recognition_interval': 100,  # ms
            'max_faces': 10,
            'notification_enabled': True,
            'sound_enabled': True
        }
        
        # Garante que o diretório config existe
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        
        # Carrega ou cria configuração
        self.config = self.load_config()
    
    def load_config(self):
        """Carrega configuração do arquivo"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # Mescla com configurações padrão para garantir todas as chaves
                merged_config = self.default_config.copy()
                merged_config.update(config)
                return merged_config
            else:
                # Cria arquivo com configurações padrão
                self.save_config(self.default_config)
                return self.default_config.copy()
                
        except Exception as e:
            print(f"Erro ao carregar configuração: {e}")
            return self.default_config.copy()
    
    def save_config(self, config):
        """Salva configuração no arquivo"""
        try:
            # Garante que o diretório existe
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            return {'success': True, 'message': 'Configurações salvas com sucesso!'}
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao salvar configurações: {str(e)}'}
    
    def get_config(self):
        """Retorna configuração atual"""
        return self.config.copy()
    
    def get_value(self, key, default=None):
        """Retorna valor de uma configuração específica"""
        return self.config.get(key, default)
    
    def set_value(self, key, value):
        """Define valor de uma configuração específica"""
        self.config[key] = value
        return self.save_config(self.config)
    
    def restore_defaults(self):
        """Restaura configurações padrão"""
        try:
            # Cria backup da configuração atual
            if os.path.exists(self.config_file):
                backup_file = f"{self.config_file}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(self.config_file, backup_file)
            
            # Restaura padrões
            self.config = self.default_config.copy()
            result = self.save_config(self.config)
            
            if result['success']:
                result['message'] = 'Configurações restauradas para os valores padrão!'
            
            return result
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao restaurar configurações: {str(e)}'}
    
    def clear_system_data(self):
        """Limpa dados do sistema (logs, cache, etc.)"""
        try:
            # Lista de diretórios para limpar
            dirs_to_clear = [
                'data/logs',
                'data/cache',
                'data/temp'
            ]
            
            cleared_count = 0
            
            for dir_path in dirs_to_clear:
                if os.path.exists(dir_path):
                    # Remove arquivos, mas mantém diretório
                    for filename in os.listdir(dir_path):
                        file_path = os.path.join(dir_path, filename)
                        try:
                            if os.path.isfile(file_path) or os.path.islink(file_path):
                                os.unlink(file_path)
                                cleared_count += 1
                            elif os.path.isdir(file_path):
                                shutil.rmtree(file_path)
                                cleared_count += 1
                        except Exception as e:
                            print(f"Erro ao limpar {file_path}: {e}")
            
            return {
                'success': True,
                'message': f'Dados do sistema limpos com sucesso! ({cleared_count} itens removidos)'
            }
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao limpar dados do sistema: {str(e)}'}
    
    def backup_config(self):
        """Cria backup da configuração"""
        try:
            if not os.path.exists(self.config_file):
                return {'success': False, 'message': 'Arquivo de configuração não encontrado.'}
            
            backup_dir = self.config.get('backup_dir', 'data/backups')
            os.makedirs(backup_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = os.path.join(backup_dir, f'settings_backup_{timestamp}.json')
            
            shutil.copy2(self.config_file, backup_file)
            
            return {
                'success': True,
                'message': f'Backup criado com sucesso: {backup_file}',
                'backup_file': backup_file
            }
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao criar backup: {str(e)}'}
    
    def export_config(self, filepath):
        """Exporta configuração para arquivo"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            
            return {'success': True, 'message': f'Configuração exportada para: {filepath}'}
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao exportar configuração: {str(e)}'}
    
    def import_config(self, filepath):
        """Importa configuração de arquivo"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            # Valida configuração importada
            if not isinstance(imported_config, dict):
                return {'success': False, 'message': 'Arquivo de configuração inválido.'}
            
            # Mescla com configurações atuais
            self.config.update(imported_config)
            result = self.save_config(self.config)
            
            if result['success']:
                result['message'] = 'Configuração importada com sucesso!'
            
            return result
            
        except Exception as e:
            return {'success': False, 'message': f'Erro ao importar configuração: {str(e)}'}