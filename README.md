# BiblioTech — Sistema de Gestão de Biblioteca

## Banco de dados: MariaDB / MySQL

### 1. Instale o MariaDB
Baixe em: https://mariadb.org/download/

### 2. Crie o banco
Abra o terminal (cmd) ou o HeidiSQL e rode:
```sql
CREATE DATABASE bibliotech CHARACTER SET utf8mb4;
```

### 3. Configure a senha de conexão
Abra `app.py` e troque `SUA_SENHA_AQUI` pela senha que você definiu na instalação do MariaDB:
```python
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'SUA_SENHA_AQUI')
```

### 4. Instale as dependências
```bash
pip install -r requirements.txt
```

### 5. Inicie o servidor
```bash
python app.py
```
As tabelas são criadas automaticamente na primeira execução (não precisa rodar SQL manual).

### 6. Acesse no navegador
```
http://localhost:5000
```

---

## Usuário padrão (criado automaticamente)

| Campo | Valor |
|-------|-------|
| E-mail | admin@biblioteca.com |
| Senha  | admin123 |
| Perfil | Administrador |

> **Troque a senha após o primeiro acesso!**

---

## Funcionalidades implementadas

| RF | Descrição | ✅ |
|----|-----------|---|
| RF01 | Cadastro de usuários pelo admin | ✅ |
| RF02 | Autenticação por login | ✅ |
| RF03 | Senhas criptografadas com hash | ✅ |
| RF04 | Cadastro, edição e exclusão de livros | ✅ |
| RF05 | Validação de ISBN duplicado e qtd negativa | ✅ |
| RF06 | Registro de empréstimo pelo bibliotecário | ✅ |
| RF07 | Prazo automático: 7 dias (aluno) / 15 dias (professor) | ✅ |
| RF08 | Limite: 3 livros (aluno) / 5 livros (professor) | ✅ |
| RF09 | Controle de estoque de exemplares | ✅ |
| RF10 | Acervo público com busca por título e categoria | ✅ |
| RF11 | Detalhes completos do livro | ✅ |
| RF12 | Painel do aluno com histórico e alertas | ✅ |
| RF13 | Painel do professor + sugestão de aquisição | ✅ |
| RF14 | Relatório com categorias, ativos e atrasados | ✅ |

---

## Estrutura do projeto

```
bibliotech/
├── app.py              # Inicialização e configuração
├── models.py           # Modelos do banco de dados
├── requirements.txt    # Dependências
├── routes/
│   ├── auth.py         # Login e logout
│   ├── admin.py        # Rotas do bibliotecário
│   ├── main.py         # Acervo público
│   └── user.py         # Painel aluno/professor
└── templates/
    ├── base.html
    ├── login.html
    ├── index.html
    ├── detalhe_livro.html
    ├── admin/
    │   ├── usuarios.html
    │   ├── form_usuario.html
    │   ├── livros.html
    │   ├── form_livro.html
    │   ├── emprestimos.html
    │   ├── relatorio.html
    │   └── sugestoes.html
    └── user/
        └── painel.html
```

## Tecnologias
- **Backend:** Python + Flask
- **Banco de dados:** SQLite (arquivo local `bibliotech.db`)
- **ORM:** SQLAlchemy
- **Autenticação:** Flask-Login
- **Segurança:** Werkzeug (hash de senha com PBKDF2)
- **Frontend:** Bootstrap 5 + Bootstrap Icons
