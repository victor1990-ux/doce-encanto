# Situação 2 · Como publicar (GitHub + Neon + Render)

Tudo pode ser feito pelo navegador, inclusive no celular. Leva uns 20 minutos.

## 1. Subir o código no GitHub

1. Crie uma conta em <https://github.com> (se ainda não tiver).
2. Clique em **New repository**. Nome: `doce-encanto`. Marque **Public** e clique em **Create repository**.
3. Clique em **uploading an existing file**. Arraste **o conteúdo** da pasta do projeto: as pastas `app`, `docs`, `tests` e os arquivos `run.py`, `requirements.txt`, `render.yaml` etc. Não arraste a pasta inteira, só o que está dentro dela.
4. Em "Commit changes", escreva `Versão inicial da PIT II` e confirme.

## 2. Criar o banco PostgreSQL gratuito (Neon)

1. Acesse <https://neon.tech> e entre com a conta do GitHub.
2. Crie um projeto chamado `doce-encanto` e escolha a região mais próxima do Brasil disponível.
3. Na tela do projeto, copie a **Connection string**. Ela começa com `postgresql://…`.

> O Neon foi escolhido porque o banco gratuito não expira. As tabelas e o cardápio inicial são criados sozinhos na primeira vez que a aplicação sobe.

## 3. Publicar a aplicação (Render)

1. Acesse <https://render.com> e entre com a conta do GitHub.
2. Clique em **New → Web Service** e escolha o repositório `doce-encanto`.
3. Preencha:
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn run:app --workers 2 --timeout 60`
   - **Instance type:** Free
4. Em **Environment Variables**, adicione:
   - `DATABASE_URL` = a connection string do Neon
   - `ADMIN_SENHA` = a senha que você quiser para o painel
   - `PYTHON_VERSION` = `3.12.7`
5. Clique em **Create Web Service** e aguarde o deploy (uns 3 a 5 minutos).
6. O endereço fica no formato `https://doce-encanto-xxxx.onrender.com`. Esse é o **link da solução em funcionamento**.

> No plano gratuito, o Render "dorme" depois de 15 minutos sem acesso. O primeiro acesso seguinte demora cerca de 50 segundos. Avise isso aos testadores. Os dados não se perdem, porque ficam no Neon.

## 4. Rodar no computador (opcional)

```bash
git clone https://github.com/SEU-USUARIO/doce-encanto.git
cd doce-encanto
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # abre em http://localhost:5000
pytest                           # roda os 55 testes
```

Sem `DATABASE_URL`, o sistema usa um arquivo SQLite local (`instance/doce_encanto.db`). A senha padrão do painel é `doce123`.
