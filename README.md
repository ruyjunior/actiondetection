# Sistema de Reconhecimento Facial

Aplicação desktop moderna para reconhecimento facial utilizando `face_recognition`, `OpenCV` e `CustomTkinter`.

## 📋 Funcionalidades

- ✅ **Reconhecimento Facial em Tempo Real** via webcam
- ✅ **Login por Reconhecimento Facial**
- ✅ **Cadastro de Novas Faces**
- ✅ **Gerenciamento de Usuários** (admin)
- ✅ **Gerenciamento de Faces**
- ✅ **Tema Claro/Escuro**
- ✅ **Interface Moderna** com CustomTkinter

## 🛠️ Tecnologias

- **Python 3.10+**
- **CustomTkinter** - Interface gráfica moderna
- **OpenCV** - Captura e processamento de vídeo
- **face_recognition** - Reconhecimento facial
- **Pillow** - Processamento de imagens
- **NumPy** - Computação numérica

## 📦 Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/seu-repositorio.git
cd seu-repositorio

# Crie um ambiente virtual
python -m venv .venv

# Ative o ambiente virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

## 🚀 Como Usar

```bash
python app.py
```

### Credenciais Padrão

| Usuário  | Senha | Papel  |
|----------|-------|--------|
| admin    | admin | Admin  |
| user     | user  | Usuário|

> 🔐 **Importante:** Altere as senhas padrão após o primeiro login.

## 📁 Estrutura do Projeto

```
├── app.py                 # Ponto de entrada
├── controller.py          # Controlador principal
├── requirements.txt       # Dependências
├── setup.py              # Setup do pacote de modelos
├── views/                # Telas da aplicação
│   ├── login.py          # Tela de login
│   ├── main.py           # Tela principal (reconhecimento)
│   ├── faces.py          # Gerenciamento de faces
│   ├── users.py          # Gerenciamento de usuários
│   ├── settings.py       # Configurações
│   └── register.py       # Cadastro de faces
├── services/             # Serviços da aplicação
│   ├── face_service.py   # Serviço de reconhecimento facial
│   ├── login_service.py  # Serviço de autenticação
│   ├── users_service.py  # Serviço de usuários
│   ├── config_service.py # Serviço de configuração
│   └── theme_service.py  # Serviço de temas
├── components/           # Componentes reutilizáveis
│   ├── cam.py            # Câmera
│   ├── camview.py        # Visualização da câmera
│   ├── card.py           # Cartão
│   ├── modal.py          # Modal
│   └── header.py         # Cabeçalho
├── style/               # Temas e estilos
│   ├── theme_1.py       # Tema claro
│   └── theme_2.py       # Tema escuro
├── data/                # Dados da aplicação
│   ├── users/           # Usuários cadastrados
│   └── faces/           # Faces registradas
└── assets/              # Recursos (imagens, etc.)
```

## 👥 Contribuição

1. Faça um fork do projeto
2. Crie uma branch: `git checkout -b minha-feature`
3. Commit suas mudanças: `git commit -m 'Minha nova feature'`
4. Push para a branch: `git push origin minha-feature`
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT.
